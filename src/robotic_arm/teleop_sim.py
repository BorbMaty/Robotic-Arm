"""Interactive simulated arm: move it joint by joint or by the grip-point pose.

Run: `uv run python -m robotic_arm.teleop_sim`. Needs matplotlib (dev dependency).

Left sliders: joints J1-J6 (forward kinematics). Right sliders: grip-point position and
orientation (inverse kinematics, nearest solution to the current angles, as the real
controller will do). Both sets show the same pose, except after a refused target
(unreachable, or a configuration jump): the arm stays put, the pose sliders keep the
target, and the reason shows in red.

Orientation is roll/pitch/yaw about world X/Y/Z, measured from the tool pointing straight
down (all zero = tool down): roll tilts the tool sideways, pitch tilts it forwards and back,
yaw spins it about the vertical. Why from tool-down: every 3-angle set has a singular
orientation, and this puts it at the tool horizontal (pitch +-90), not at the most used pose.
"""

from collections.abc import Sequence
from dataclasses import dataclass

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backend_bases import Event
from matplotlib.figure import Figure
from matplotlib.text import Text
from matplotlib.widgets import Button, Slider

from robotic_arm.kinematics import (
    Arm,
    UnreachableError,
    forward,
    inverse,
    largest_step,
    link_points,
    load_arm,
    rot_x,
    rot_y,
    rot_z,
)
from robotic_arm.sim import Q_START, TOOL_DOWN

# Below this cos(pitch) the yaw and roll axes line up; roll is then set to 0.
_GIMBAL_LOCK = 1e-9
# Largest joint move one pose-slider event may cause. A drag event moves a slider by a
# few % of its range, which moves every joint by a few deg; more than this means the IK
# switched branch (e.g. a near-full wrist turn at a limit). UI heuristic, not hardware.
MAX_STEP_DEG = 25


def rpy_to_rot(roll: float, pitch: float, yaw: float) -> np.ndarray:
    """Tool rotation for roll/pitch/yaw about world X/Y/Z, applied to tool-down.

    R = Rz(yaw) Ry(pitch) Rx(roll) TOOL_DOWN (fixed-axis X-Y-Z angles, Craig sec. 2.8).

    Args:
        roll, pitch, yaw: rad.
    Returns:
        3x3 rotation matrix (tool X axis = approach direction).
    """
    return rot_z(yaw) @ rot_y(pitch) @ rot_x(roll) @ TOOL_DOWN


def rot_to_rpy(rot: np.ndarray) -> tuple[float, float, float]:
    """Inverse of `rpy_to_rot`.

    At gimbal lock (pitch = +-90 deg) only yaw - roll or yaw + roll is defined, so roll = 0.

    Args:
        rot: 3x3 tool rotation matrix.
    Returns:
        (roll, pitch, yaw) in rad, pitch in [-pi/2, pi/2].
    """
    m = rot @ TOOL_DOWN.T  # undo the tool-down offset, leaving Rz Ry Rx
    cp = np.hypot(m[0, 0], m[1, 0])
    pitch = np.arctan2(-m[2, 0], cp)
    if cp < _GIMBAL_LOCK:
        return 0.0, pitch, np.arctan2(-m[0, 1], m[1, 1])
    return np.arctan2(m[2, 1], m[2, 2]), pitch, np.arctan2(m[1, 0], m[0, 0])


def _pose_values(pose: np.ndarray) -> list[float]:
    """Slider values for a pose: x, y, z in m, then roll, pitch, yaw in deg."""
    return [*pose[:3, 3], *np.degrees(rot_to_rpy(pose[:3, :3]))]


@dataclass
class Ui:
    """The simulator's widgets. Keep a reference: matplotlib widgets stop responding
    once garbage-collected."""

    fig: Figure
    joint_sliders: list[Slider]  # J1..J6, deg
    pose_sliders: list[Slider]  # x, y, z (m), roll, pitch, yaw (deg)
    reset: Button
    status: Text


def make_ui(arm: Arm) -> Ui:
    """Build the simulator figure and wire the sliders (shown by `plt.show()`).

    Args:
        arm: geometry and joint limits (the joint slider ranges).
    Returns:
        The widgets, so the caller can keep them alive (and tests can drive them).
    """
    q = Q_START.copy()

    # Ranges cover everything FK can produce: the side offset adds to the horizontal
    # reach, and the tool can point below the table.
    reach = arm.upper_arm + arm.forearm + arm.tool
    xy = np.hypot(reach, arm.side_offset)
    z_lo, z_hi = arm.shoulder_height - reach, arm.shoulder_height + reach

    # 3D view on top, two slider columns below.
    fig = plt.figure(figsize=(11, 9))
    ax = fig.add_axes((0.05, 0.36, 0.9, 0.62), projection="3d")
    ax.set(xlim3d=(-xy, xy), ylim3d=(-xy, xy), zlim3d=(z_lo, z_hi))
    ax.set(xlabel="X [m]", ylabel="Y [m]", zlabel="Z [m]")
    ax.set_box_aspect((2 * xy, 2 * xy, z_hi - z_lo))  # equal scale on all axes
    (arm_line,) = ax.plot([], [], [], "o-", lw=4, color="tab:blue")
    status = ax.set_title("")

    def column(x0: float, specs: list[tuple[str, float, float]]) -> list[Slider]:
        """One column of sliders: (label, min, max) each in the slider's unit, top to
        bottom."""
        return [
            Slider(
                fig.add_axes((x0, 0.29 - 0.04 * i, 0.3, 0.025)),
                lab,
                lo,
                hi,
                initcolor="none",
            )
            for i, (lab, lo, hi) in enumerate(specs)
        ]

    lo_deg, hi_deg = np.degrees(arm.q_min), np.degrees(arm.q_max)
    joint_sl = column(
        0.1, [(f"J{i + 1} [deg]", lo_deg[i], hi_deg[i]) for i in range(6)]
    )
    pose_sl = column(
        0.6,
        [
            ("X [m]", -xy, xy),
            ("Y [m]", -xy, xy),
            ("Z [m]", z_lo, z_hi),
            ("roll [deg]", -180, 180),
            ("pitch [deg]", -90, 90),
            ("yaw [deg]", -180, 180),
        ],
    )

    def set_quietly(sliders: list[Slider], values: Sequence[float]) -> None:
        """Move sliders without firing their callbacks (no FK <-> IK ping-pong)."""
        for s, v in zip(sliders, values, strict=True):
            s.eventson = False
            s.set_val(v)
            s.eventson = True

    def show(sync_pose: bool, error: str = "") -> None:
        """Redraw the arm at the current q and move the joint sliders to it.

        Args:
            sync_pose: also rewrite the pose sliders from FK. False after a pose-slider
                move: the IK reached that pose exactly, and rewriting it would re-express
                the angles (at gimbal lock roll moves into yaw), so a roll drag would add
                up on every event.
            error: reason a target was refused, shown in red; empty if none.
        """
        arm_line.set_data_3d(link_points(arm, q).T)
        set_quietly(joint_sl, np.degrees(q))
        if sync_pose:
            set_quietly(pose_sl, _pose_values(forward(arm, q)))
        status.set_text(error)
        status.set_color("tab:red")
        fig.canvas.draw_idle()

    def on_joint(_value: float) -> None:
        """A joint slider moved: forward kinematics."""
        nonlocal q
        q = np.radians([s.val for s in joint_sl])
        show(sync_pose=True)

    def on_pose(_value: float) -> None:
        """A pose slider moved: inverse kinematics from the current angles."""
        nonlocal q
        x, y, z, roll, pitch, yaw = (s.val for s in pose_sl)
        target = np.eye(4)
        target[:3, :3] = rpy_to_rot(*np.radians([roll, pitch, yaw]))
        target[:3, 3] = [x, y, z]
        try:
            q_new = inverse(arm, target, q_current=q)[0]
        except UnreachableError as e:
            show(sync_pose=False, error=f"Unreachable: {e}")
            return
        j, step = largest_step(q, q_new)
        if np.degrees(step) > MAX_STEP_DEG:
            show(
                sync_pose=False,
                error=f"Refused: J{j + 1} would jump {np.degrees(step):.0f} deg (other "
                "IK branch). Drag in smaller steps or use the joint sliders.",
            )
            return
        q = q_new
        show(sync_pose=False)

    def on_reset(_event: Event) -> None:
        """Back to the start pose."""
        nonlocal q
        q = Q_START.copy()
        show(sync_pose=True)

    for s in joint_sl:
        s.on_changed(on_joint)
    for s in pose_sl:
        s.on_changed(on_pose)
    reset = Button(fig.add_axes((0.45, 0.02, 0.1, 0.04)), "Reset")
    reset.on_clicked(on_reset)

    show(sync_pose=True)
    return Ui(fig, joint_sl, pose_sl, reset, status)


def main() -> None:
    """Open the interactive simulator with the configured arm."""
    _ui = make_ui(load_arm())
    plt.show()


if __name__ == "__main__":
    main()
