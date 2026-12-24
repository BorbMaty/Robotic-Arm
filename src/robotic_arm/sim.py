"""Simulated arm: animates the real IK following a Cartesian path, before the hardware exists.

Run: `uv run python -m robotic_arm.sim`. Needs matplotlib (dev dependency).
"""

from itertools import pairwise

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation

from robotic_arm.kinematics import Arm, inverse, link_points, load_arm

# Tool X axis (approach) pointing straight down: a 90 deg rotation about +Y.
TOOL_DOWN = np.array([[0.0, 0, 1], [0, 1, 0], [-1, 0, 0]])
# Natural start pose (deg): upper arm up 60, forearm down, tool down (q2 + q3 + q5 = -90).
# Starting from all zeros instead makes the IK pick a folded pose whose wrist crosses
# +-180 deg on the path.
Q_START = np.radians([0, 60, -90, 0, -60, 0])


def square_path(
    centre: tuple[float, float, float] = (0.235, 0.0, 0.10),
    side: float = 0.08,
    steps_per_side: int = 40,
) -> list[np.ndarray]:
    """Grip-point poses tracing a horizontal square, tool pointing down.

    Args:
        centre: square centre, m. The default sits well inside the reach so every
            corner has an IK solution.
        side: side length, m.
        steps_per_side: poses per side (sets the animation speed).
    Returns:
        4x4 poses, closed loop (last corner = first).
    """
    c = np.asarray(centre)
    h = side / 2
    corners = [
        c + [dx, dy, 0] for dx, dy in [(-h, -h), (h, -h), (h, h), (-h, h), (-h, -h)]
    ]
    poses = []
    for a, b in pairwise(corners):
        for t in np.linspace(0, 1, steps_per_side, endpoint=False):
            pose = np.eye(4)
            pose[:3, :3] = TOOL_DOWN
            pose[:3, 3] = a + t * (b - a)
            poses.append(pose)
    return poses


def solve_path(arm: Arm, poses: list[np.ndarray], q_start=None) -> np.ndarray:
    """Joint angles for each pose, each step taking the solution closest to the last.

    Why: chaining `q_current` keeps the arm in one configuration (no elbow or wrist
    flips between frames), which is also what the real controller must do.

    Args:
        arm: geometry and limits.
        poses: 4x4 grip-point poses, in path order.
        q_start: joint angles before the first pose, rad (default `Q_START`).
    Returns:
        N x 6 joint angles, rad.
    Raises:
        UnreachableError: a pose on the path has no solution.
    """
    q = Q_START if q_start is None else np.asarray(q_start, dtype=float)
    qs = []
    for pose in poses:
        q = inverse(arm, pose, q_current=q)[0]
        qs.append(q)
    return np.array(qs)


def animate(arm: Arm, qs: np.ndarray, interval_ms: int = 40) -> FuncAnimation:
    """Draw the arm as a stick figure following `qs`, with the grip-point trace.

    Args:
        arm: geometry.
        qs: N x 6 joint angles, rad, one row per frame.
        interval_ms: time between frames, ms.
    Returns:
        The animation; keep a reference to it until `plt.show()` returns.
    """
    fig = plt.figure(figsize=(8, 7))
    ax = fig.add_subplot(projection="3d")
    reach = arm.upper_arm + arm.forearm + arm.tool
    ax.set(xlim3d=(-reach, reach), ylim3d=(-reach, reach), zlim3d=(0, reach + 0.1))
    ax.set(xlabel="X [m]", ylabel="Y [m]", zlabel="Z [m]")
    ax.set_box_aspect((2 * reach, 2 * reach, reach + 0.1))  # equal scale on all axes

    (arm_line,) = ax.plot([], [], [], "o-", lw=4, color="tab:blue")
    (trace,) = ax.plot([], [], [], "-", lw=1, color="tab:orange")
    label = ax.text2D(0.02, 0.95, "", transform=ax.transAxes, family="monospace")
    tips = np.array([link_points(arm, q)[-1] for q in qs])

    def update(i: int):
        """Move the arm to frame i."""
        arm_line.set_data_3d(link_points(arm, qs[i]).T)
        trace.set_data_3d(tips[: i + 1].T)
        label.set_text(
            "  ".join(f"J{j + 1} {a:7.1f}" for j, a in enumerate(np.degrees(qs[i])))
            + " deg"
        )
        return arm_line, trace, label

    # Keep a reference: matplotlib stops an animation that is garbage-collected.
    return FuncAnimation(fig, update, frames=len(qs), interval=interval_ms)


def main() -> None:
    """Animate the arm tracing a square with the configured geometry."""
    arm = load_arm()
    _anim = animate(arm, solve_path(arm, square_path()))
    plt.show()


if __name__ == "__main__":
    main()
