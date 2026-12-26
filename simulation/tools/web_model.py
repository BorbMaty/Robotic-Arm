"""Make the 3D model of the touchscreen page from the CAD meshes exported for Unity.

Run after every CAD export: `uv run python simulation/tools/web_model.py`.
Reads simulation/Assets/Models_UR, writes src/robotic_arm/web/model.json and model.bin (both out of git).

The full meshes (about 440 000 triangles) are too much for the Raspberry Pi 4. All parts that move together and
share a colour become one mesh, triangles nobody can see from outside are dropped, and details finer than CELL_MM are merged: one pixel of the 7" display shows about 1 mm.
"""

import json
from pathlib import Path

import numpy as np

from robotic_arm.kinematics import Arm, forward, load_arm

ROOT = Path(__file__).resolve().parents[2]
MODELS = ROOT / "simulation/Assets/Models_UR"
OUT = ROOT / "src/robotic_arm/web"
CELL_MM = 0.8
PIXEL_MM = 2.0  # grid of the visibility test
VIEWS = 60  # directions it looks from
LIMIT_MM = 0.5  # largest difference from the CAD, as in SimSetup.Check

# Same rules and order as PartMat in simulation/Assets/Scripts/Editor/SimSetup.cs: first match wins.
COLOURS = {
    "metal": "Brg Dowel Pins. Pin4x Pin5x PlanetPin Screw Motor_ Magnet AS5600 Servo _D_",
    "black": "Ribbon Belt Pad",
    "purple": "Can Cover Hood Front Lid",
}


def colour(part: dict) -> str:
    """Colour group of a part: the one in the export, else by its file name, "white" if no rule matches."""
    if "colour" in part:
        return part["colour"]
    name = part["file"].lower()
    for group, words in COLOURS.items():
        if any(w.lower() in name for w in words.split()):
            return group
    return "white"


def read_obj(path: Path) -> tuple[np.ndarray, np.ndarray]:
    """Corners of every triangle of an OBJ file, and their normals, both (n, 3, 3)."""
    v, vn, corners = [], [], []
    for line in path.read_text(encoding="utf-8").splitlines():
        key, *values = line.split() or [""]
        if key == "v":
            v.append([float(x) for x in values[:3]])
        elif key == "vn":
            vn.append([float(x) for x in values])
        elif key == "f":
            if len(values) != 3:
                raise ValueError(f"{path}: only triangles are supported")
            corners.append(
                [(int(c.split("/")[0]), int(c.split("/")[2])) for c in values]
            )
    index = np.array(corners) - 1
    return np.array(v)[index[..., 0]], np.array(vn)[index[..., 1]]


def gripper_places(
    export: dict, path: str, points: np.ndarray, steps: int = 9
) -> list[np.ndarray]:
    """Where the points of an arm part go while the gripper opens: `steps` copies, or one if it isn't a moving part.

    Args:
        export: arm.json. path: the part. points: (n, 3), mm, at its place with the gripper closed.
    """
    move = next((m for m in export["gripper"]["moves"] if path in m["paths"]), None)
    if move is None:
        return [points]
    x, y, z = move["axis"]
    cross = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    pivot, arm = np.array(move["pivot_mm"]), np.array(move["arm_mm"])
    places = []
    for deg in np.linspace(0, export["gripper"]["open_deg"], steps):
        turn = np.radians(move["ratio"] * deg)
        r = (
            np.eye(3) + np.sin(turn) * cross + (1 - np.cos(turn)) * cross @ cross
        )  # Rodrigues
        places.append(
            points + r @ arm - arm if arm.any() else (points - pivot) @ r.T + pivot
        )
    return places


def visible(points: np.ndarray) -> np.ndarray:
    """Which triangles can be seen from outside, in at least one of VIEWS directions.

    A depth image per direction, made of sample points spread over every triangle: a triangle counts as seen if one of
    its samples is (nearly) the closest one in its pixel. Gaps between samples only keep too much.

    Args:
        points: corners (n, 3, 3), mm, of everything that moves together.
    """
    edge1, edge2 = points[:, 1] - points[:, 0], points[:, 2] - points[:, 0]
    area = np.linalg.norm(np.cross(edge1, edge2), axis=1) / 2
    count = 1 + np.ceil(area / (PIXEL_MM / 3) ** 2).astype(int)
    owner = np.repeat(np.arange(len(points)), count)
    ab = np.random.default_rng(0).random((len(owner), 2))
    ab[ab.sum(1) > 1] = 1 - ab[ab.sum(1) > 1]  # fold the square onto the triangle
    first = np.cumsum(count) - count
    ab[first] = 1 / 3  # every triangle has its middle, however small it is
    sample = points[owner, 0] + ab[:, :1] * edge1[owner] + ab[:, 1:] * edge2[owner]
    seen = np.zeros(len(points), dtype=bool)
    for i in range(VIEWS):
        # Fibonacci sphere: evenly spread directions.
        z, turn = 1 - (2 * i + 1) / VIEWS, i * np.pi * (3 - 5**0.5)
        view = np.array(
            [np.cos(turn) * (1 - z * z) ** 0.5, np.sin(turn) * (1 - z * z) ** 0.5, z]
        )
        right = np.cross(view, np.eye(3)[np.argmin(np.abs(view))])
        right /= np.linalg.norm(right)
        pixel = np.floor(
            sample @ np.stack([right, np.cross(view, right)], 1) / PIXEL_MM
        ).astype(int)
        pixel -= pixel.min(0)
        flat = pixel[:, 0] * (pixel[:, 1].max() + 1) + pixel[:, 1]
        depth = sample @ view  # largest = closest to the viewer
        nearest = np.full(flat.max() + 1, -np.inf)
        np.maximum.at(nearest, flat, depth)
        seen[owner[depth > nearest[flat] - PIXEL_MM]] = True
    return seen


def simplify(points: np.ndarray, normals: np.ndarray) -> tuple[np.ndarray, ...]:
    """Merge corners in the same CELL_MM cell and drop triangles that collapse.

    A cell has one position, so no gaps open, but keeps a separate normal per side, so edges stay sharp.

    Returns:
        positions (n, 3), normals (n, 3), triangles (m, 3) as indices.
    """
    # Normals count by the area of their triangle, or tiny edge fillets would shade the big flat faces next to them.
    area = np.linalg.norm(
        np.cross(points[:, 1] - points[:, 0], points[:, 2] - points[:, 0]), axis=1
    )
    p, n, weight = (
        points.reshape(-1, 3),
        normals.reshape(-1, 3),
        np.repeat(area + 1e-9, 3),
    )
    cells, cell = np.unique(
        np.round(p / CELL_MM).astype(int), axis=0, return_inverse=True
    )
    cell = cell.ravel()
    centre = np.stack([np.bincount(cell, p[:, k], len(cells)) for k in range(3)], 1)
    centre /= np.bincount(cell)[:, None]
    key = np.column_stack([cell, np.round(n * 6).astype(int)])
    keys, vertex = np.unique(key, axis=0, return_inverse=True)
    vertex = vertex.ravel()
    normal = np.stack(
        [np.bincount(vertex, n[:, k] * weight, len(keys)) for k in range(3)], 1
    )
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-12)
    c = cell.reshape(-1, 3)
    keep = (c[:, 0] != c[:, 1]) & (c[:, 1] != c[:, 2]) & (c[:, 2] != c[:, 0])
    triangles = np.unique(vertex.reshape(-1, 3)[keep], axis=0)
    used, triangles = np.unique(triangles, return_inverse=True)
    return centre[keys[used, 0]], normal[used], triangles.reshape(-1, 3)


def check(export: dict, arm: Arm, corners: np.ndarray, nodes: set[str]) -> None:
    """Stop before a wrong model is written.

    Args:
        export: arm.json. arm: geometry the controller uses.
        corners: (n, 3), mm, every corner of the arm's meshes in the zero pose.
        nodes: moving groups that have meshes.
    Raises:
        ValueError: a moving gripper part is missing (the page would draw it fixed), or the sizes differ.
    """
    if missing := {m["node"] for m in export["gripper"]["moves"]} - nodes:
        raise ValueError(
            f"no mesh for {sorted(missing)}: were the gripper parts renamed?"
        )
    grip_mm = (forward(arm, np.zeros(6))[:3, 3] - [0, 0, arm.shoulder_height]) * 1000
    for what, got, want in (
        ("mesh size", [*corners.min(0), *corners.max(0)], export["bbox_mm"]),
        ("shoulder height", export["origin_m"][2] * 1000, arm.shoulder_height * 1000),
        ("grip point", export["grip_mm"], grip_mm),
    ):
        if np.abs(np.subtract(got, want)).max() > LIMIT_MM:
            raise ValueError(
                f"{what}: {np.round(got, 2)} mm, expected {np.round(want, 2)}"
            )


def main() -> None:
    """Collect the triangles per moving group and colour, simplify them and write both files."""
    arm = json.loads((MODELS / "Arm/arm.json").read_text(encoding="utf-8"))
    joints = arm["joints"]
    pivots = {f"J{i + 1}": j["point_mm"] for i, j in enumerate(joints)}
    moves = arm["gripper"]["moves"]
    mover = {path: m["node"] for m in moves for path in m["paths"]}
    pivots |= {m["node"]: m["pivot_mm"] for m in moves}
    groups: dict[tuple[str, str], list] = {}
    before, arm_corners = 0, []
    for name in ("Arm", "Box"):  # not the display: the page is shown on it
        data = json.loads(
            (MODELS / name / f"{name.lower()}.json").read_text(encoding="utf-8")
        )
        shift = (np.array(data["origin_m"]) - arm["origin_m"]) * 1000
        for part in data["parts"]:
            m = np.array(part["matrix"]).reshape(4, 4)
            node = f"J{part['after_joint']}" if part["after_joint"] else "base"
            if name == "Box":
                node = "Box"  # its own group, so the page can paint it red
            if name == "Arm":
                node = mover.pop(part["path"], node)
            points, normals = read_obj(MODELS / name / part["obj"])
            before += len(points)
            points = points @ m[:3, :3].T * data["obj_unit_mm"] + m[:3, 3] + shift
            group = groups.setdefault((node, colour(part)), [])
            group.append((points, normals @ m[:3, :3].T))
            if name == "Arm":
                arm_corners.append(points.reshape(-1, 3))
    if mover:
        raise ValueError(
            f"the gripper moves parts that were not exported: {list(mover)}"
        )
    check(arm, load_arm(), np.concatenate(arm_corners), {n for n, _ in groups})
    blob, meshes, after = bytearray(), [], 0
    joined = {
        k: [np.concatenate(x) for x in zip(*parts, strict=True)]
        for k, parts in sorted(groups.items())
    }
    seen = {}
    for node in {n for n, _ in joined}:
        keys = [k for k in joined if k[0] == node]
        mask = visible(np.concatenate([joined[k][0] for k in keys]))
        seen |= dict(
            zip(
                keys,
                np.split(mask, np.cumsum([len(joined[k][0]) for k in keys])[:-1]),
                strict=True,
            )
        )
    for (node, group), (corners, corner_normals) in joined.items():
        mask = seen[node, group]
        if not mask.any():
            continue
        points, normals, triangles = simplify(corners[mask], corner_normals[mask])
        after += len(triangles)
        meshes.append(
            {
                "node": node,
                "colour": group,
                "vertices": len(points),
                "indices": triangles.size,
                "offset": len(blob),
            }
        )
        # Metres, relative to the pivot of the node. Every block is a multiple of 4 bytes, as the page's arrays need.
        blob += ((points - pivots.get(node, [0, 0, 0])) / 1000).astype("<f4").tobytes()
        blob += np.pad(np.round(normals * 127).astype("i1"), ((0, 0), (0, 1))).tobytes()
        blob += triangles.astype("<u4").tobytes()
    head = {
        "origin_m": arm["origin_m"],
        "pivots_m": {k: (np.array(v) / 1000).tolist() for k, v in pivots.items()},
        "reach_m": arm["grip_mm"][0] / 1000,  # stretched out, from the J1 axis
        "axes": [j["axis"] for j in joints],
        "gripper": {
            "moves": [
                {k: m[k] for k in ("node", "axis", "ratio")}
                | {"arm_m": [v / 1000 for v in m["arm_mm"]]}
                for m in moves
            ]
        },
        "meshes": meshes,
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "model.bin").write_bytes(blob)
    (OUT / "model.json").write_text(json.dumps(head), encoding="utf-8")
    print(
        f"{before} -> {after} triangles, {len(meshes)} meshes, {len(blob) / 1e6:.1f} MB"
    )


if __name__ == "__main__":
    main()
