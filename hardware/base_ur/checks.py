"""Flat box: tipping, strength, stiffness, heat and air, with the CAD masses of the arm and of the printed box parts. N, mm, MPa.

Assumed, not measured: PSU 0.95 kg (0.80 as the careful case), other parts 0.40 kg, fan 1.5 l/s, PSU efficiency 0.85, PETG 20 MPa allowed in
bending (about 45 breaking, less across the layers) and E = 2000 MPa, 150 N per M3 in a heat-set insert, 100 N per M3 cut into plastic.
Run: uv run python hardware/base_ur/checks.py <folder with one OBJ per part>
"""

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path[:0] = [
    str(HERE),
    str(HERE.parent / "arm" / "ur"),
    str(HERE.parent / "arm" / "ur_study"),
]
import loads
import probe
import study
from shapes import values

PRINTED = [
    "Tray_RL",
    "Tray_RR",
    "Tray_FL",
    "Tray_FR",
    "Bridge",
    "LidFront",
    "LidRight",
    "LidLeft",
]
PRINTED += ["LidPSU", "LidMains", "TermCover", "LeadGate", "UnoClip"]
RHO = 1.27e-6  # kg/mm3, counted as solid
E, SIGMA, INSERT, SELF = 2000.0, 20.0, 150.0, 100.0


def mass_centre(path):
    """(kg, centre) of a closed mesh, from signed tetrahedra"""
    t = probe.mesh(path)
    v = np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])) / 6
    return v.sum() * RHO, (t.sum(1) / 4 * v[:, None]).sum(0) / v.sum()


def foot_moment(v, ms, push=5.0):
    """largest moment on the foot about its own centre at bridge height, N*mm: arm level and stretched, push at the grip point"""
    q = np.radians(
        [[0, 0, 0, a, b, 0] for a in range(-90, 91, 45) for b in range(-90, 91, 45)]
    ).T
    m = np.zeros((q.shape[1], 2))
    for k in range(7):
        r, t = study.chain(v, q, 0, k)
        for a, x, kg, *n in ms:
            if a == k:
                p = r @ np.array(x) + t
                m += (kg * study.G + (push if n == ["payload"] else 0)) * p[..., :2]
    # a sideways push at the grip point acts on the height of the shoulder above the bridge
    return float(np.linalg.norm(m, axis=1).max()), push * (196.0 - 78.0)


def main(folder):
    """print everything; a missed limit stops the script"""
    bad = []

    def chk(name, x, lim, unit="MPa", low=False):
        ok = x >= lim if low else x <= lim
        print(f"  {name}: {x:.2f} {unit}, limit {lim}{'' if ok else '   <-- FAILS'}")
        if not ok:
            bad.append(name)

    v = values()
    ms = loads.masses(v)
    box = [(n, *mass_centre(Path(folder) / f"{n}.obj")) for n in PRINTED]
    printed = sum(k for _, k, _ in box)
    c = sum(k * x for _, k, x in box) / printed
    print(f"printed box {printed:.2f} kg solid, centre x {c[0]:.0f} y {c[1]:.0f}")
    old = study.box_masses(v)
    for psu, light in ((0.95, 1.0), (0.80, 0.85)):
        rows = [
            (*old[0][:2], psu),
            old[1],
            (c[0] - v["arm_fwd"], c[1], printed * light),
        ]
        study.box_masses = lambda _, rows=rows: rows
        a, b = study.tipping(v, ms)[0], study.tipping(v, ms, push=5.0)[0]
        print(f"tipping, PSU {psu} kg, print {light:.0%} of solid:")
        chk("still", a, 2.0, "", low=True)
        chk("5 N push", b, 1.5, "", low=True)

    m, side = foot_moment(v, ms)
    m += side
    w = (sum(x[2] for x in ms) + 0.267) * study.G
    print(
        f"moment on the bridge {m / 1000:.1f} N*m, weight {w:.0f} N (weight not used to help the screws)"
    )
    # to the side: the two rib screws of one side pull, the columns of the other side are the pivot
    chk("rib screws, arm to the side, each", m / (71 + 66) / 2, INSERT, "N")
    # to the front: rear posts and the rear rib screws pull, pivot on the front columns; pull grows with the distance
    d = np.array([90 + 136.5, 90 + 136.5, 88, 88])
    f = m * d / (d**2).sum()
    chk("rear bridge screws, arm to the front, each", f[0], SELF, "N")
    chk("rear rib screws, arm to the front, each", f[2], INSERT, "N")
    # to the back: the front rib screws pull, pivot only at the rear rib posts, the PSU strip is left out
    chk("front rib screws, arm to the back, each", m / 60 / 2, INSERT, "N")
    # weakest section of the bridge is through the opening: two strips of 25 mm, the foot (9 mm thick or more) is left out
    chk(
        "bridge beside the opening, foot not counted",
        m / 2 / (2 * 25 * 10**2 / 6),
        SIGMA,
    )
    chk("column, all on one", (m / 137 + w) / (np.pi * 7**2), SIGMA)
    chk("rib post at its insert", m / 60 / 2 / (np.pi * (5.5**2 - 2**2)), SIGMA)
    # seams: the whole moment through one row of screws alone, although floor and bridge carry most of it
    pull = m / (58 - 16) / 8
    chk("mains wall seam, 8 screws at z 58 against 8 at z 16, each", pull, INSERT, "N")
    chk(
        "mains wall between two screws, 4 + 3 mm double wall",
        pull * 30 / 4 / (30 * 4**2 / 6),
        SIGMA,
    )
    chk(
        "front seam, bolts at z 56 and 30 against the floor, each",
        m * 56 / (56**2 + 30**2 + 4 * 6.7**2),
        400,
        "N",
    )
    # stiffness: columns and posts as springs, bridge strips bending between the columns
    k_col, k_post = E * np.pi * 7**2 / 65, E * np.pi * 5.5**2 / 65
    tilt = m / 137**2 * (1 / (2 * k_col) + 1 / (2 * k_post))
    bend = m / 2 * 48 / (3 * E * 2 * 25 * 10**3 / 12)
    print(
        f"  grip point moves {(tilt + bend) * 296:.2f} mm: posts {tilt * 296:.2f}, bridge {bend * 296:.2f} (foot not counted, table and screws rigid)"
    )

    for p, room in ((100, 25), (150, 30)):
        case, under, _ = study.heat(p, room)
        print(f"PSU {p} W out, room {room} C, its own fan standing: case {case:.0f} C")
        chk("underside of the bridge", under, 55, "C")
    # one 40 mm fan; it splits like the free areas of the three ways out, two openings in a row count 1 / sqrt(1/a2 + 1/b2)
    row = lambda a, b: 1 / np.hypot(1 / a, 1 / b)
    passage = 12 * 24 + 44 * 30
    ways = {
        "front, Uno A": 9 * 3 * 46,
        "left, Uno B": row(passage, 9 * 3 * 40),
        "right, Pi": row(passage, 6 * 3 * 34),
    }
    for n, a in ways.items():
        q = 1.5e-3 * a / sum(ways.values())
        heat = {"f": 5.0, "l": 4.0, "r": 5.0}[n[0]]
        print(
            f"  air {n}: {q * 1000:.2f} l/s, {heat:.0f} W assumed, {heat / (1.2 * 1005 * q):.0f} K warmer"
        )
    assert not bad, f"limits missed: {bad}"
    print("all limits met")


if __name__ == "__main__":
    main(sys.argv[1])
