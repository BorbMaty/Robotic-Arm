"""Mains barrier of the flat box: can a probe get from the mains bay to anywhere else? On the meshes of the CAD parts.

All parts are drawn in the box frame (origin: middle of the box on the table, X forward, Y left, Z up, mm). The space is cut into 1 mm voxels.
The probe is a cube of 2 voxels: a gap of up to 1 mm never lets it pass, one of 3 mm always does. All screws are left out, so every
screw hole counts as open. This is a check of the geometry, not a release to switch the mains on.
Run: uv run python hardware/base_ur/probe.py <folder with one OBJ per part>
"""

import sys
from collections import deque
from pathlib import Path

import numpy as np

LO, HI = np.array([-160.0, -160.0, -6.0]), np.array([160.0, 160.0, 96.0])
SHAPE = tuple((HI - LO).astype(int))
OFF = np.array(
    [0.0137, 0.0219, 0.0]
)  # off the round numbers, so that no ray runs along an edge
SOLID = [
    *(
        "Tray_RL",
        "Tray_RR",
        "Tray_FL",
        "Tray_FR",
        "Bridge",
        "LidFront",
        "LidRight",
        "LidLeft",
    ),
    *("LidPSU", "LidMains", "TermCover", "LeadGate", "D_PSU", "D_Inlet", "D_Leads"),
]
SEEDS = {
    "mains": (-75, 88, 25),
    "front": (60, 0, 40),
    "left": (20, 100, 60),
    "right": (40, -100, 55),
    "under PSU": (-75, 0, 7),
    "over PSU": (-75, 0, 65),
    "outside": (-155, 0, 40),
}


def mesh(path):
    """triangles (n, 3, 3) of an OBJ file, mm"""
    v, f = [], []
    for line in path.read_text().splitlines():
        if line.startswith("v "):
            v.append([float(x) for x in line.split()[1:4]])
        elif line.startswith("f "):
            f.append([int(x.split("/")[0]) - 1 for x in line.split()[1:]])
    return np.array(v)[np.array(f)]


def voxels(tri):
    """True where the voxel centre lies inside the closed mesh (rays along z, even-odd rule)"""
    cross = np.zeros((*SHAPE[:2], SHAPE[2] + 1), dtype=np.int32)
    for a, b, c in tri:
        det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(det) < 1e-9:
            continue
        lo = np.maximum(np.floor(np.min([a, b, c], 0) - LO).astype(int) - 1, 0)
        hi = np.minimum(np.ceil(np.max([a, b, c], 0) - LO).astype(int) + 1, SHAPE)
        i, j = np.mgrid[lo[0] : hi[0], lo[1] : hi[1]]
        px, py = LO[0] + i + 0.5 + OFF[0], LO[1] + j + 0.5 + OFF[1]
        u = ((px - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (py - a[1])) / det
        w = ((b[0] - a[0]) * (py - a[1]) - (px - a[0]) * (b[1] - a[1])) / det
        m = (u >= 0) & (w >= 0) & (u + w <= 1)
        z = a[2] + u[m] * (b[2] - a[2]) + w[m] * (c[2] - a[2])
        k = np.clip(np.ceil(z - LO[2] - 0.5).astype(int), 0, SHAPE[2])
        np.add.at(cross, (i[m], j[m], k), 1)
    inside = np.cumsum(cross, axis=2)
    odd = int((inside[:, :, -1] % 2).sum())
    assert odd == 0, f"mesh is not closed: {odd} columns"
    return inside[:, :, :-1] % 2 == 1


def flood(solid, start):
    """set of voxels that the 2 mm probe reaches from start (bool array), or None if the start is not free"""
    s = solid.copy()
    for ax in range(
        3
    ):  # the probe fills this voxel and its next neighbour in x, y and z
        s |= np.roll(s, -1, axis=ax)
    s[[0, -1]] = s[:, [0, -1]] = s[:, :, [0, -1]] = True
    seen = bytearray(s.astype(np.uint8).tobytes())
    ny, nz = SHAPE[1:]
    c = (int(start[0]) * ny + int(start[1])) * nz + int(start[2])
    if seen[c]:
        return None
    q = deque([c])
    seen[c] = 2
    while q:
        c = q.popleft()
        for e in (c - 1, c + 1, c - nz, c + nz, c - ny * nz, c + ny * nz):
            if not seen[e]:
                seen[e] = 2
                q.append(e)
    return np.frombuffer(seen, dtype=np.uint8).reshape(SHAPE) == 2


def reached(vox, without=()):
    """(names of the places reached from the mains bay, reached voxels) with some parts taken off"""
    solid = np.zeros(SHAPE, dtype=bool)
    for n, v in vox.items():
        if n not in without:
            solid |= v
    at = {k: np.array(p) - LO for k, p in SEEDS.items()}
    way = flood(solid, at["mains"])
    assert way is not None, "the seed of the mains bay lies inside a part"
    for k, p in at.items():
        assert not solid[tuple(p.astype(int))], f"seed {k} lies inside a part"
    return {k for k, p in at.items() if k != "mains" and way[tuple(p.astype(int))]}, way


def main(folder):
    """print the result with everything closed, then the controls, which must all find a way out"""
    vox = {n: voxels(mesh(Path(folder) / f"{n}.obj")) for n in SOLID}
    out, way = reached(vox)
    print(
        "closed box, from the mains bay:",
        sorted(out) or "nothing reached",
        f"| free volume {way.sum() / 1000:.0f} cm3",
    )
    p = np.argwhere(way) + LO
    print("  reached x y z from", p.min(0), "to", p.max(0) + 1)
    bad = []
    for off in (["LeadGate", "D_Leads"], ["LidMains"], ["D_Inlet"], ["Bridge"]):
        r, _ = reached(vox, off)
        print("control without", "+".join(off), "->", sorted(r) or "NOTHING FOUND")
        if not r:
            bad.append(off)
    r, _ = reached(vox, ["TermCover"])
    print(
        "without the terminal cover (inside the bay):", sorted(r) or "nothing reached"
    )
    assert not bad, f"controls found nothing, the test is blind there: {bad}"
    assert not out, f"the mains bay is open towards: {sorted(out)}"


if __name__ == "__main__":
    main(sys.argv[1])
