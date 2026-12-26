"""Can a cable be seen from outside? Straight lines from points on every cable to far away, on the meshes in simulation/Assets/Models_UR/Arm.

Works at the zero pose; the parts round the elbow gap all belong to link 3, so the J3 angle changes nothing there.
Run: uv run python hardware/arm/ur/visible.py
"""

import json
from pathlib import Path

import numpy as np

ARM = Path(__file__).parents[3] / "simulation/Assets/Models_UR/Arm"
CABLE = ("Wires", "Ribbon")


def mesh(p):
    """triangles (n, 3, 3) of a part in the arm frame"""
    v, f = [], []
    for line in (ARM / p["obj"]).read_text().splitlines():
        if line.startswith("v "):
            v.append([float(x) for x in line.split()[1:4]])
        elif line.startswith("f "):
            f.append([int(x.split("/")[0]) - 1 for x in line.split()[1:]])
    m = np.array(p["matrix"]).reshape(4, 4)
    return (np.array(v) @ m[:3, :3].T + m[:3, 3])[np.array(f)]


def directions(n):
    """n directions spread evenly over the sphere (Fibonacci spiral)"""
    i = np.arange(n) + 0.5
    z, a = 1 - 2 * i / n, np.pi * (1 + 5**0.5) * i
    r = np.sqrt(1 - z * z)
    return np.stack([r * np.cos(a), r * np.sin(a), z], 1)


def free_lines(points, tri, dirs):
    """(points, directions) table: True where nothing stands between the point and the outside"""
    out = np.zeros((len(points), len(dirs)), bool)
    for k, d in enumerate(dirs):
        u = np.cross(d, [1, 0, 0] if abs(d[0]) < 0.9 else [0, 1, 0])
        u /= np.linalg.norm(u)
        w = np.cross(d, u)
        T, P = tri @ np.stack([u, w, d], 1), points @ np.stack([u, w, d], 1)
        a, b, c = T[:, 0], T[:, 1], T[:, 2]
        det = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (
            b[:, 1] - a[:, 1]
        )
        ok = np.abs(det) > 1e-9
        a, b, c, det = a[ok], b[ok], c[ok], det[ok]
        lo, hi = np.minimum(np.minimum(a, b), c), np.maximum(np.maximum(a, b), c)
        for i, p in enumerate(P):
            s = (
                (lo[:, 0] <= p[0])
                & (hi[:, 0] >= p[0])
                & (lo[:, 1] <= p[1])
                & (hi[:, 1] >= p[1])
                & (hi[:, 2] > p[2] + 0.02)
            )
            A, B, C, D = a[s], b[s], c[s], det[s]
            s1 = (
                (p[0] - A[:, 0]) * (C[:, 1] - A[:, 1])
                - (C[:, 0] - A[:, 0]) * (p[1] - A[:, 1])
            ) / D
            s2 = (
                (B[:, 0] - A[:, 0]) * (p[1] - A[:, 1])
                - (p[0] - A[:, 0]) * (B[:, 1] - A[:, 1])
            ) / D
            z = A[:, 2] + s1 * (B[:, 2] - A[:, 2]) + s2 * (C[:, 2] - A[:, 2])
            out[i, k] = not np.any(
                (s1 >= 0) & (s2 >= 0) & (s1 + s2 <= 1) & (z > p[2] + 0.02)
            )
    return out


def judge(counts):
    """print the free lines of every cable, then pass or fail: {part path or "control": free lines}"""
    for path, n in counts.items():
        print(f"{path:16} {n:5} free lines")
    assert counts["control"] > 0, "control found nothing: the test is blind"
    # The limit is for the elbow only: its cable must be hidden, and the 1 line found lies in the 0.6 mm running
    # gap of the joint. The other cables have no limit, they are only listed; some leave their can on purpose.
    n = counts["U3/WiresElbow"]
    assert n <= 5, f"the elbow cable shows: {n} lines"


def main(n_points=80, n_dirs=300):
    """table of all cables, then the control with the elbow cap taken off"""
    parts = json.loads((ARM / "arm.json").read_text(encoding="utf-8"))["parts"]
    M = {p["path"]: mesh(p) for p in parts if p["path"][:3] != "SG/"}
    rng, dirs, counts = np.random.default_rng(1), directions(n_dirs), {}
    for path in [p for p in M if any(c in p for c in CABLE)] + ["control"]:
        control = path == "control"
        t = M["U3/WiresElbow" if control else path]
        area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)
        i = rng.choice(len(t), n_points, p=area / area.sum())
        s = rng.random((n_points, 2))
        s = np.where(s.sum(1, keepdims=True) > 1, 1 - s, s)
        pts = t[i, 0] + s[:, :1] * (t[i, 1] - t[i, 0]) + s[:, 1:] * (t[i, 2] - t[i, 0])
        j = 3 if control else int(path[1])
        # the cables themselves do not hide a cable, except for its own body
        wall = [
            m
            for q, m in M.items()
            if int(q[1]) in (j - 1, j, j + 1)
            and (not any(c in q for c in CABLE) or q == path)
            and not (control and q == "U3/ElbowCap")
        ]
        see = free_lines(pts, np.concatenate(wall), dirs)
        print(
            f"{path if not control else 'control: U3/WiresElbow without ElbowCap':42} {see.sum():5} of {see.size} lines free"
        )
        if see.any() and not control:
            k = np.argwhere(see)
            print(
                "      at",
                pts[k[:, 0]].mean(0).round(0),
                "towards",
                dirs[k[:, 1]].mean(0).round(1),
            )
        counts[path] = int(see.sum())
    judge(counts)


if __name__ == "__main__":
    main()
