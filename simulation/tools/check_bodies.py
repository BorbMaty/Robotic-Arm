"""Compare the collision bodies (config/collision.toml) with the real CAD surfaces in random poses.

Run after a change to the bodies or the CAD: `uv run python simulation/tools/check_bodies.py [poses] [seed]`. Run a few
seeds side by side for more poses. Needs the CAD export (simulation/README.md). Exits with an error if a CAD contact was missed.

The gripper counts closed, half open and open at once, like its bodies. It looks at the pairs in `collision.PAIRS` and at the floor, and leaves out parts marked as internal. A contact is
less than 4 mm between CAD surfaces (points about 3 mm apart; 2 mm for J5-J3, which pass closely by design), or 1 mm
below the floor.
"""

import json
import sys
from collections import Counter, defaultdict

import numpy as np
from web_model import MODELS, gripper_places, read_obj

from robotic_arm.collision import PAIRS, WRIST, Bodies
from robotic_arm.kinematics import link_frames, load_arm

CELL_MM = 3
CONTACT_M = 0.004
WRIST_CONTACT_M = 0.002  # this pair passes with 2 mm by design, so 4 mm would call every pose a contact
FAR_M = 0.03  # distances above this are not needed exactly


def cad_points(rng: np.random.Generator) -> dict[str, np.ndarray]:
    """Points on the CAD surfaces per collision group, m, in the frame of the group's joint."""
    arm = json.loads((MODELS / "Arm/arm.json").read_text(encoding="utf-8"))
    # Where the frame of each group starts at the zero pose, from the shoulder, like in Bodies.frames.
    model = load_arm()
    starts = link_frames(model, np.zeros(6))[1] - [0, 0, model.shoulder_height]
    pivots = np.vstack([np.zeros(3), starts * 1000])
    found = defaultdict(list)
    for name in ("Arm", "Box", "Display"):
        data = json.loads(
            (MODELS / name / f"{name.lower()}.json").read_text(encoding="utf-8")
        )
        shift = (np.array(data["origin_m"]) - arm["origin_m"]) * 1000
        for part in data["parts"]:
            if part.get("internal"):
                continue
            joint = part["after_joint"] if name == "Arm" else 0
            group = f"J{joint}" if name == "Arm" else name
            m = np.array(part["matrix"]).reshape(4, 4)
            tri = (
                read_obj(MODELS / name / part["obj"])[0]
                @ m[:3, :3].T
                * data["obj_unit_mm"]
            )
            tri += m[:3, 3]
            if name == "Arm":
                tri = np.concatenate(
                    gripper_places(data, part["path"], tri.reshape(-1, 3), 3)
                ).reshape(-1, 3, 3)
            tri += shift - pivots[joint]
            # Corners, plus random points on each triangle: one per 16 mm^2.
            e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
            area = np.linalg.norm(np.cross(e1, e2), axis=1) / 2
            at = np.repeat(np.arange(len(tri)), 1 + np.ceil(area / 16).astype(int))
            uv = rng.random((len(at), 2))
            outside = uv.sum(1) > 1
            uv[outside] = 1 - uv[outside]
            inner = tri[at, 0] + uv[:, :1] * e1[at] + uv[:, 1:] * e2[at]
            found[group].append(np.concatenate([tri.reshape(-1, 3), inner]))
    clouds = {}
    for group, parts in found.items():
        points = np.concatenate(parts)
        keep = np.unique(
            np.round(points / CELL_MM).astype(int), axis=0, return_index=True
        )[1]
        clouds[group] = points[keep] / 1000
    return clouds


def gap(a: np.ndarray, b: np.ndarray) -> float:
    """Smallest distance between two point clouds, m, at most FAR_M."""
    a = a[np.all((a > b.min(0) - FAR_M) & (a < b.max(0) + FAR_M), axis=1)]
    if not len(a):
        return FAR_M
    b = b[np.all((b > a.min(0) - FAR_M) & (b < a.max(0) + FAR_M), axis=1)]
    if not len(b):
        return FAR_M
    b2, best = (b * b).sum(1), FAR_M**2
    for i in range(0, len(a), 400):
        x = a[i : i + 400]
        best = min(best, ((x * x).sum(1)[:, None] + b2 - 2 * x @ b.T).min())
    return float(np.sqrt(max(best, 0)))


def main() -> None:
    """Print the comparison."""
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    arm, rng = (
        load_arm(),
        np.random.default_rng(int(sys.argv[2]) if len(sys.argv) > 2 else 0),
    )
    bodies, clouds = Bodies(arm), cad_points(rng)
    blocked, contacts, missed, needless = Counter(), 0, [], 0
    for q in rng.uniform(arm.q_min, arm.q_max, (count, 6)):
        c = bodies.clearance(q)
        frames = bodies.frames(q)
        world = {n: p @ frames[n][0].T + frames[n][1] for n, p in clouds.items()}
        gaps = {
            (a, b): gap(world[a], world[b])
            for a, others in PAIRS.items()
            for b in others
        }
        near = min(gaps.values())
        touching = any(
            d < (WRIST_CONTACT_M if pair == WRIST else CONTACT_M)
            for pair, d in gaps.items()
        )
        floor = min(world[a][:, 2].min() for a in PAIRS)
        touches = touching or floor < -0.001
        contacts += touches
        if c.distance_m < bodies.margin_m:
            blocked[f"{c.a}-{c.b}"] += 1
            needless += near >= FAR_M and floor > 0.012
        elif touches:
            missed.append(np.degrees(q).round().astype(int).tolist())
    print(
        f"{count} poses: {contacts} CAD contacts, {len(missed)} missed; {blocked.total()} refused, "
        f"{needless} of them with more than {FAR_M * 1000:.0f} mm of room"
    )
    print("refused because of:", dict(blocked.most_common()))
    if missed:
        sys.exit(f"MISSED at (deg): {missed}")


if __name__ == "__main__":
    main()
