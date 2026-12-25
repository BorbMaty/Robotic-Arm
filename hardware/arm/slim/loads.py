"""Slim arm, detailed design: holding torque and safety factor of J1-J6 with the real CAD masses.

masses.json comes from the joint assemblies (printed parts: CAD volume x 1.27 g/cm3, solid; bought parts: measured or catalogue).
Joints that are not detailed yet are taken from the layout study. Efficiencies and motor torques are assumed, not measured.
Run: uv run python hardware/arm/slim/loads.py
"""

import json
import sys
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "slim_study"))
from j5_options import shifted
from layouts import X, Y, hold

from robotic_arm.loads import Mass, load_arm, load_loads, tipping_factor

HERE = Path(__file__).parent
L2, XW, TOOL = 90.0, 290.2, 100.0  # mm: elbow, wrist centre and tool from the shoulder
AXES = [
    ((0, 0, 0), Y),
    ((L2, 0, 0), Y),
    ((XW, 0, 0), X),
    ((XW, 0, 0), Y),
    ((XW, 0, 0), X),
]
RATIO = {2: 66, 3: 42, 4: 25, 5: 80 / 18 * 7, 6: 5}
MOTOR = {2: 0.25, 3: 0.25, 4: 0.08, 5: 0.08, 6: 0.08}  # usable N*m, assumed
PAYLOAD = 0.5


# masses.json still lists the first gripper; the parallel one replaces it here (gripper_parallel/README.md, closed).
OLD_GRIPPER = ("GripBase", "Servo", "FingerPin", "FingerA", "FingerB")
GRIPPER = [6, "ParallelGripper", 6, 366.7, -0.3, 6.9, 117.6]


def cad_rows():
    """Rows of masses.json with the present gripper: joint assembly, part, moving group, x, y, z in mm, mass in g."""
    rows = json.loads((HERE / "masses.json").read_text())
    return [r for r in rows if not (r[0] == 6 and r[1] in OLD_GRIPPER)] + [GRIPPER]


def parts(k=1.0):
    """Moving masses as (group, xyz mm, kg); k scales everything but the payload."""
    rows = cad_rows()
    done = {r[0] for r in rows}
    out = [(r[2], tuple(r[3:6]), r[6] / 1000 * k) for r in rows if r[2] >= 2]
    # the study stops at 281 mm: move its wrist to the detailed forearm length
    study = [
        (g, (x + (XW - 281.0) * (g >= 4), y, z), m)
        for g, (x, y, z), m in shifted("cad", 34, k)
    ]
    if (
        4 not in done
    ):  # the study's forearm group holds J3 and J4: keep only what lies beyond the elbow barrel
        out += [p for p in study if p[0] == 3 and p[1][0] > L2 + 38 and p[2] != 0.5]
        out.append(
            (3, (178, 0, 0), 0.060 * k)
        )  # its J4 tube, est (the study models it together with the elbow barrel)
    for g in (4, 5, 6):
        if (
            g + 1 not in done
            and not (g == 6 and 6 in done)
            and not (g == 5 and 6 in done)
        ):
            out += [p for p in study if p[0] == g and p[2] != PAYLOAD]
    out.append((6, (XW + TOOL, 0, 20), PAYLOAD))
    return out, done


def tipping():
    """Print the tipping factor on the present base box footprint (docs/: box mass and footprint from config/loads.toml)."""
    rows = cad_rows()
    cfg = load_loads()
    cfg["base"]["turret_kg"] = sum(r[6] for r in rows if r[2] <= 1) / 1000
    arm = replace(
        load_arm(),
        upper_arm=L2 / 1000,
        forearm=(XW - L2) / 1000,
        side_offset=0.0,
        shoulder_height=0.1744,
    )
    origin = {2: 0, 3: L2, 4: XW, 5: XW, 6: XW}
    ms = [
        Mass(str(i), g, ((x - origin[g]) / 1000, y / 1000, z / 1000), m)
        for i, (g, (x, y, z), m) in enumerate(parts()[0])
    ]
    for push in (0.0, 5.0):
        f, deg = tipping_factor(cfg, arm, ms, push)
        print(f"tipping, {push:.0f} N push: {f:.2f} at J1 = {deg:.0f} deg")
    total = sum(r[6] for r in rows) / 1000
    print(f"arm without base box and payload: {total:.2f} kg")


def main():
    """Print the needed torque and SF for expected and +20 % masses."""
    rows = cad_rows()
    p, _ = parts()
    inertia = sum(m * (x * x + y * y) for _, (x, y, _), m in p) / 1e6
    inertia += (
        sum(r[6] / 1000 * (r[3] ** 2 + r[4] ** 2) for r in rows if r[2] == 1) / 1e6
    )
    torque = 0.25 * 11 * 0.70
    print(
        f"J1: inertia {inertia:.3f} kg*m2 with the arm level, {torque:.2f} N*m available: at most {torque / 2 / inertia * 57.3:.0f} deg/s2 with SF 2"
    )
    tipping()
    for k in (1.0, 1.2):
        p, done = parts(k)
        need = hold(AXES, p)
        print(
            f"masses x{k}: moving {sum(m for *_, m in p) - PAYLOAD:.2f} kg + {PAYLOAD} kg payload; from detailed CAD: {sorted(done)}"
        )
        for i, t in enumerate(need[:4], 2):
            sf = " / ".join(
                f"{MOTOR[i] * RATIO[i] * e / t:.2f}" for e in (0.70, 0.60, 0.54)
            )
            print(f"  J{i} needs {t:.2f} N*m, SF {sf}")
        if k == 1.0:
            assert MOTOR[2] * RATIO[2] * 0.7 / need[0] >= 2, "STOP RULE: J2 below 2"
            assert MOTOR[3] * RATIO[3] * 0.7 / need[1] >= 2, "STOP RULE: J3 below 2"


if __name__ == "__main__":
    main()
