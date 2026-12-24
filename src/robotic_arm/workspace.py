"""Where the gripper can get to: a grid around the arm, tried with the inverse kinematics and the collision check.

Run after a change in config/arm.toml or config/collision.toml: `uv run python -m robotic_arm.workspace`.
It takes a while, so the result is stored for the touchscreen page (web/workspace.json).

A point counts if the arm fits there. Whether it gets there from another pose in a straight joint move is checked by
the controller before each program.
"""

import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from robotic_arm.collision import PAIRS, Bodies
from robotic_arm.kinematics import (
    Arm,
    UnreachableError,
    inverse,
    load_arm,
    rot_y,
    rot_z,
)

OUT = Path(__file__).with_name("web") / "workspace.json"
CELL_M = 0.02
TOP_M = 0.60  # above shoulder height + full stretch
# Tool direction above the horizontal, deg. "down" is for picking up; "any" stops at the first one that works.
TILTS_DEG = {"down": (-90,), "any": (-90, -60, -30, 0, 30, 60, 90)}


def config_hash(arm: Arm, bodies: Bodies) -> str:
    """Changes with everything the map is made from, so an outdated one can be noticed. Not with encoder offsets
    or comments, which are in the same files. shortcut: a changed formula in the code isn't seen, only the test samples that."""
    lengths = [
        arm.shoulder_height,
        arm.upper_arm,
        arm.forearm,
        arm.tool,
        arm.side_offset,
        arm.min_height,
    ]
    data = [
        [
            round(float(x), 6)
            for x in (*lengths, *arm.q_min, *arm.q_max, bodies.margin_m)
        ],
        {
            n: [g.cylinders.round(6).tolist(), g.boxes.round(6).tolist()]
            for n, g in bodies.groups.items()
        },
        [PAIRS, TILTS_DEG, CELL_M, TOP_M],
    ]
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()[:12]


def grid(reach_m: float) -> np.ndarray:
    """Cell centres (n, 3), m, base frame, inside a cylinder of radius `reach_m`."""
    side = (
        np.arange(-np.floor(reach_m / CELL_M), np.floor(reach_m / CELL_M) + 1) * CELL_M
    )
    height = np.arange(CELL_M / 2, TOP_M, CELL_M)
    points = np.stack(np.meshgrid(side, side, height, indexing="ij"), -1).reshape(-1, 3)
    return points[np.hypot(points[:, 0], points[:, 1]) <= reach_m]


class Checker:
    """Tries grid points; one per process."""

    def __init__(self) -> None:
        self.arm = load_arm()
        self.bodies = Bodies(self.arm)

    def reaches(self, point: np.ndarray, tilt_deg: float) -> bool:
        """True if some joint solution puts the grip point at `point` (m) without a collision.

        The tool stays in the vertical plane through the base axis; turning it about its own axis is left to J6.
        """
        pose = np.eye(4)
        turn = np.arctan2(point[1], point[0])
        pose[:3, :3] = rot_z(turn) @ rot_y(-np.radians(tilt_deg))
        pose[:3, 3] = point
        try:
            solutions = inverse(self.arm, pose)
        except UnreachableError:
            return False
        margin = self.bodies.margin_m
        return any(self.bodies.clearance(q).distance_m >= margin for q in solutions)


def _column(points: np.ndarray) -> list[list[bool]]:
    """Results per tilt set for a block of points (runs in a worker process)."""
    checker = Checker()
    return [
        [any(checker.reaches(p, t) for t in tilts) for p in points]
        for tilts in TILTS_DEG.values()
    ]


def compute(workers: int = 6) -> dict[str, np.ndarray]:
    """Reachable grid points (n, 3), m, per tilt set."""
    arm = load_arm()
    points = grid(arm.upper_arm + arm.forearm + arm.tool)
    # Shuffled blocks take equally long.
    order = np.random.default_rng(0).permutation(len(points))
    blocks = np.array_split(points[order], workers * 4)
    with ProcessPoolExecutor(workers) as pool:
        parts = list(pool.map(_column, blocks))
    done = np.concatenate(blocks)
    found = {}
    for i, name in enumerate(TILTS_DEG):
        cells = done[np.concatenate([np.array(p[i], bool) for p in parts])]
        found[name] = cells[
            np.lexsort(cells.T)
        ]  # in order again, or the page draws them patchy
    return found


def main() -> None:
    """Compute, print a summary per height and store the map."""
    found = compute()
    for name, points in found.items():
        print(
            f"{name}: {len(points)} cells, {len(points) * CELL_M**3 * 1000:.1f} litres"
        )
        front = points[(points[:, 1] == 0) & (points[:, 0] > 0)]
        for z in np.unique(front[:, 2])[:: 3 if name == "any" else 1]:
            x = np.sort(front[front[:, 2] == z][:, 0]) * 100
            print(
                f"  z {z * 100:4.0f} cm: straight ahead {x[0]:.0f} to {x[-1]:.0f} cm ({len(x)} cells)"
            )
    checker = Checker()
    data = {
        "config": config_hash(checker.arm, checker.bodies),
        "cell_mm": CELL_M * 1000,
    }
    data |= {
        name: np.round(p * 1000).astype(int).ravel().tolist()
        for name, p in found.items()
    }
    OUT.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
