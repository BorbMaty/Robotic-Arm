"""Draw the figures of docs/kinematics.md from the real config and kinematics.

Run: uv run python docs/kinematics_figures.py (writes docs/img/kinematics_*.png)
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from robotic_arm.kinematics import UnreachableError, inverse, link_points, load_arm
from robotic_arm.sim import Q_START, TOOL_DOWN

OUT = Path(__file__).parent / "img"
BLUE, ORANGE, GREY = "#2a6fbb", "#d9730d", "#777777"


def geometry(arm) -> None:
    """Side view of the start pose with the lengths and angles used in the formulas."""
    p = link_points(arm, Q_START)[1:, [0, 2]] * 1000
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.plot([0, p[0, 0]], [0, p[0, 1]], "-", color=GREY, lw=5)
    ax.plot(*p[1:].T, "o-", color=BLUE, lw=4, ms=9)
    ax.axhline(0, color="black", lw=1)
    names = ["h", "L2", "L3", "Lt"]
    ends = [(np.zeros(2), p[0]), (p[1], p[2]), (p[2], p[3]), (p[3], p[4])]
    sides = [(10, 0), (-22, 6), (10, 8), (-24, 0)]  # away from the angle labels
    for name, (a, b), side in zip(names, ends, sides, strict=True):
        ax.annotate(name, (a + b) / 2, side, textcoords="offset points", fontsize=13)
    ax.annotate("shoulder J2", p[1], (-78, -14), textcoords="offset points")
    ax.annotate("elbow J3", p[2], (-75, 8), textcoords="offset points")
    ax.annotate("wrist centre J4 J5 J6", p[3], (12, 0), textcoords="offset points")
    ax.annotate("grip point", p[4], (12, -4), textcoords="offset points")
    # Angles: q2 from the horizontal, q3 from the upper arm's direction, q5 from the forearm's.
    q2, q3, q5 = Q_START[[1, 2, 4]]
    for at, start, turn, text in [
        (p[1], 0, q2, "q2 = +60°"),
        (p[2], q2, q3, "q3 = -90°"),
        (p[3], q2 + q3, q5, "q5 = -60°"),
    ]:
        far = at + 48 * np.array([np.cos(start), np.sin(start)])
        ax.plot(*np.array([at, far]).T, "--", color=GREY, lw=1)
        t = np.linspace(start, start + turn, 40)
        ax.plot(at[0] + 32 * np.cos(t), at[1] + 32 * np.sin(t), color=ORANGE)
        mid = at + 40 * np.array([np.cos(start + turn / 2), np.sin(start + turn / 2)])
        ax.annotate(text, mid, color=ORANGE)
    ax.set(xlabel="r [mm]", ylabel="z [mm]", xlim=(-90, 370), ylim=(-15, 300))
    ax.set_aspect("equal")
    fig.savefig(OUT / "kinematics_geometry.png", dpi=130, bbox_inches="tight")


def reach(arm) -> None:
    """Where the grip point can be with the tool straight down, J1 = 0."""
    hits = []
    for r in np.arange(0.0, 0.40, 0.004):
        for z in np.arange(0.0, 0.40, 0.004):
            pose = np.eye(4)
            pose[:3, :3] = TOOL_DOWN
            pose[:3, 3] = [r, 0, z]
            try:
                # J1 turned by 180 deg would be another place of the arm, not this slice.
                if any(abs(q[0]) < 1e-6 for q in inverse(arm, pose)):
                    hits.append((r * 1000, z * 1000))
            except UnreachableError:
                pass
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.scatter(*np.array(hits).T, s=9, marker="s", color=BLUE)
    ax.plot(0, arm.shoulder_height * 1000, "o", color=ORANGE)
    ax.annotate("shoulder", (6, arm.shoulder_height * 1000 + 6), color=ORANGE)
    ax.set(xlabel="distance from the J1 axis [mm]", ylabel="grip point z [mm]")
    ax.set(xlim=(-10, 400), ylim=(0, 260))
    ax.set_aspect("equal")
    ax.grid(alpha=0.3)
    fig.savefig(OUT / "kinematics_reach_tool_down.png", dpi=130, bbox_inches="tight")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    geometry(load_arm())
    reach(load_arm())
