"""Interactive simulated arm: move it joint by joint or by the grip-point pose.

Run: `uv run python -m robotic_arm.teleop_sim`. Needs matplotlib (dev dependency).

Left sliders: joints J1-J6 (forward kinematics). Right sliders: grip-point position and
orientation (inverse kinematics, nearest solution to the current angles, as the real
controller will do). Both sets always show the same pose.

Orientation is roll/pitch/yaw about world X/Y/Z, measured from the tool pointing straight
down (all zero = tool down): roll tilts the tool sideways, pitch tilts it forwards and back,
yaw spins it about the vertical. Why from tool-down: every 3-angle set has a singular
orientation, and this puts it at the tool horizontal (pitch +-90), not at the most used pose.
"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.widgets import Button, Slider

from robotic_arm.kinematics import (
    UnreachableError,
    _rot_x,
    _rot_y,
    _rot_z,
    forward,
    inverse,
    link_points,
    load_arm,
)
from robotic_arm.sim import Q_START, TOOL_DOWN

# Below this cos(pitch) the yaw and roll axes line up; roll is then set to 0.
_GIMBAL_LOCK = 1e-9


def rpy_to_rot(roll: float, pitch: float, yaw: float) -> np.ndarray:
    """Tool rotation for roll/pitch/yaw (rad) about world X/Y/Z, applied to tool-down.

    R = Rz(yaw) Ry(pitch) Rx(roll) TOOL_DOWN (fixed-axis X-Y-Z angles, Craig sec. 2.8).
    """
    return _rot_z(yaw) @ _rot_y(pitch) @ _rot_x(roll) @ TOOL_DOWN


def rot_to_rpy(rot: np.ndarray) -> tuple[float, float, float]:
    """Inverse of `rpy_to_rot`: (roll, pitch, yaw) in rad, pitch in [-pi/2, pi/2].

    At gimbal lock (pitch = +-90 deg) only yaw - roll or yaw + roll is defined, so roll = 0.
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


def main() -> None:
    """Open the interactive simulator with the configured arm."""
    arm = load_arm()
    q = Q_START.copy()

    # 3D view on top, two slider columns below.
    fig = plt.figure(figsize=(11, 9))
    ax = fig.add_axes((0.05, 0.36, 0.9, 0.62), projection="3d")
    reach = arm.upper_arm + arm.forearm + arm.tool
    z_top = arm.shoulder_height + reach
    ax.set(xlim3d=(-reach, reach), ylim3d=(-reach, reach), zlim3d=(0, z_top))
    ax.set(xlabel="X [m]", ylabel="Y [m]", zlabel="Z [m]")
    ax.set_box_aspect((2 * reach, 2 * reach, z_top))  # equal scale on all axes
    (arm_line,) = ax.plot([], [], [], "o-", lw=4, color="tab:blue")
    status = ax.set_title("")

    def column(x0: float, specs: list[tuple[str, float, float]]) -> list[Slider]:
        """One column of sliders: (label, min, max) each, top to bottom."""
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
            ("X [m]", -reach, reach),
            ("Y [m]", -reach, reach),
            ("Z [m]", 0, z_top),
            ("roll [deg]", -180, 180),
            ("pitch [deg]", -90, 90),
            ("yaw [deg]", -180, 180),
        ],
    )

    def set_quietly(sliders: list[Slider], values) -> None:
        """Move sliders without firing their callbacks (no FK <-> IK ping-pong)."""
        for s, v in zip(sliders, values, strict=True):
            s.eventson = False
            s.set_val(v)
            s.eventson = True

    def show(message: str = "", error: bool = False) -> None:
        """Redraw the arm at the current q and sync both slider sets to it."""
        arm_line.set_data_3d(link_points(arm, q).T)
        set_quietly(joint_sl, np.degrees(q))
        if not error:  # keep the unreachable target visible on the pose sliders
            set_quietly(pose_sl, _pose_values(forward(arm, q)))
        status.set_text(message)
        status.set_color("tab:red" if error else "black")
        fig.canvas.draw_idle()

    def on_joint(_value: float) -> None:
        """A joint slider moved: forward kinematics."""
        nonlocal q
        q = np.radians([s.val for s in joint_sl])
        show()

    def on_pose(_value: float) -> None:
        """A pose slider moved: inverse kinematics from the current angles."""
        nonlocal q
        x, y, z, roll, pitch, yaw = (s.val for s in pose_sl)
        target = np.eye(4)
        target[:3, :3] = rpy_to_rot(*np.radians([roll, pitch, yaw]))
        target[:3, 3] = [x, y, z]
        try:
            q = inverse(arm, target, q_current=q)[0]
        except UnreachableError as e:
            show(f"Unreachable: {e}", error=True)
            return
        show()

    def on_reset(_event) -> None:
        """Back to the start pose."""
        nonlocal q
        q = Q_START.copy()
        show()

    for s in joint_sl:
        s.on_changed(on_joint)
    for s in pose_sl:
        s.on_changed(on_pose)
    reset = Button(fig.add_axes((0.45, 0.02, 0.1, 0.04)), "Reset")
    reset.on_clicked(on_reset)

    show()
    plt.show()


if __name__ == "__main__":
    main()
