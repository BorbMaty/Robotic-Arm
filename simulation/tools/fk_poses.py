"""Write poses with their kinematics to simulation/Logs/fk_poses.json, for SimSetup.Check in Unity.

Run: uv run python simulation/tools/fk_poses.py
"""

import json
from pathlib import Path

import numpy as np

from robotic_arm.kinematics import forward, link_points, load_arm

OUT = Path(__file__).parents[1] / "Logs" / "fk_poses.json"


def main() -> None:
    """Zero pose, each joint alone (so a wrong axis or sign shows by itself) and 50 random poses."""
    arm = load_arm()
    rng = np.random.default_rng(0)
    qs = [np.zeros(6), *np.diag(arm.q_max), *np.diag(arm.q_min)]
    qs += list(rng.uniform(arm.q_min, arm.q_max, (50, 6)))
    poses = []
    for q in qs:
        tip = forward(arm, q)
        # Shoulder, elbow, wrist centre, grip point, and a point 0.1 m to the tool's left (shows roll).
        points = [*link_points(arm, q)[2:], tip[:3, 3] + 0.1 * tip[:3, 1]]
        poses.append(
            {
                "q_deg": np.degrees(q).tolist(),
                "points_m": np.concatenate(points).tolist(),
            }
        )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"poses": poses}), encoding="utf-8")
    print(f"{len(poses)} poses -> {OUT}")


if __name__ == "__main__":
    main()
