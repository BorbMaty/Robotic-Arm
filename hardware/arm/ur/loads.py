"""UR3-type arm, detail design: holding torque, safety factors, tipping, reach and free poses with the real CAD masses.

masses.json and pods.json come from U_Arm.iam (cad/arm.py): printed parts CAD volume x 1.27 g/cm3, solid; bought parts measured or catalogue.
Not in it: threaded inserts, solder, glue (about 30 g, covered by the +20 % line). Motor torques and efficiencies are assumed, not measured.
Kinematics, tipping and collision code are those of the layout study (../ur_study/study.py), with the real encoder pods and joint limits.
Run: uv run python hardware/arm/ur/loads.py           (about a minute)
     uv run python hardware/arm/ur/loads.py --quick   (without the collision grid)
"""

import itertools
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "ur_study"))
import study
from shapes import LINKS, values

RATIO = {2: 72, 3: 42, 4: 36, 5: 25, 6: 5}
LIMIT = {
    1: (-153, 153),
    2: (-36, 188),
    3: (-117, 117),
    4: (-152, 78),
    5: (-110, 110),
    6: (-112, 112),
}  # deg, hard stops
SOFT = 5  # deg, software limit in front of the stop
GRIPPER = (
    6,
    (76.5 - 13.5, -0.3, 6.9),
    0.1176,
    "parallel gripper",
)  # its flange face sits 13.5 mm further back than on the slim arm
ORIGIN_Z = {
    0: 196.0,
    1: 0.0,
}  # masses.json counts from the shoulder; the frame of link 0 is on the table


def masses(v, k=1.0, payload=study.PAYLOAD):
    """[(link, position mm, kg, name)] as study.masses, from the CAD; k scales everything but the payload"""
    rows = json.loads((HERE / "masses.json").read_text())
    out = []
    for a, n, x, y, z, g, _ in rows:
        # link 6 is measured from the J5 axis at shoulder height, its frame sits on the J6 axis
        z += ORIGIN_Z.get(a, 0.0) - (v["off_d5"] if a == 6 else 0.0)
        out.append((a, (x, y, z), g / 1000 * k, n))
    g = GRIPPER
    return [
        *out,
        (g[0], g[1], g[2] * k, g[3]),
        (6, (v["tool"], 0.0, study.GRIP_OFF), payload, "payload"),
    ]


def real_shapes():
    """study shapes with the encoder pods of the CAD instead of the estimated ones"""
    for n, rows in LINKS.items():
        if n != "L6_Tool":
            rows[:] = [r for r in rows if r[0] != "box"]
    for k, *b in json.loads((HERE / "pods.json").read_text()).values():
        LINKS[list(LINKS)[k]].append(("box", "white", *(f"{x} mm" for x in b)))


def main():
    """print everything; a missed pass limit stops the script"""
    v = values()
    ms = masses(v)
    by = {k: sum(m[2] for m in ms if m[0] == k) for k in range(7)}
    by[6] -= study.PAYLOAD
    print("mass per link, kg:", {k: round(m, 2) for k, m in by.items()})
    print(
        f"arm {sum(by.values()):.2f} kg without box and payload, moving with J2 {sum(m for k, m in by.items() if k >= 2):.2f} kg"
    )
    bad = []
    for k in (1.0, 1.2):
        need = study.need(v, masses(v, k))
        # J6: payload beside its axis, plus the own mass centre of the tool
        r6 = sum(m * np.array(x[1:]) for a, x, m, _ in masses(v, k) if a == 6)
        need = [*need, float(np.linalg.norm(r6)) * study.G / 1000]
        for j, t in zip(range(2, 7), need):
            m = {**study.MOTOR, 6: 0.08}[j]
            sf = [m * RATIO[j] * e / t for e in study.ETAS]
            print(
                f"  masses x{k} J{j} {RATIO[j]}:1 needs {t:.2f} N*m, SF "
                + " / ".join(f"{s:.2f}" for s in sf)
            )
            if k == 1.0 and sf[0] < 2:
                bad.append(f"J{j}")
            if j == 2:
                print(
                    "           J2 with 66:1 instead: "
                    + " / ".join(f"{m * 66 * e / t:.2f}" for e in study.ETAS)
                )
    t, g = study.need(v, ms), study.cross_check(v, ms)
    assert (g[:4] <= t + 1e-6).all() and (g[:3] > 0.93 * t[:3]).all(), (
        "pose grid disagrees"
    )
    inertia = (
        sum(
            m
            * (
                (x[0] + {3: 110, 4: 210, 5: 210, 6: 210}.get(a, 0)) ** 2
                + (x[1] + (v["y5"] if a > 4 else 0)) ** 2
            )
            for a, x, m, _ in ms
            if a
        )
        / 1e6
    )
    print(
        f"J1 11:1: inertia {inertia:.3f} kg*m2 stretched, {0.25 * 11 * 0.7:.2f} N*m: at most {0.25 * 11 * 0.7 / 2 / inertia * 57.3:.0f} deg/s2 at SF 2"
    )
    print(
        "moments across the axis, N*m (p = with a 5 N push):",
        {k: round(x, 2) for k, x in study.tilt(v, ms).items()},
    )
    for k in (1.0, 1.2):
        a, b = study.tipping(v, masses(v, k)), study.tipping(v, masses(v, k), push=5.0)
        print(
            f"tipping, masses x{k}: still {a[0]:.2f}, 5 N push {b[0]:.2f}, worst at J1/J4/J5 {b[1]}"
        )
        if k == 1.0 and (a[0] < 2 or b[0] < 1.5):
            bad.append("tipping")
    print(
        f"reach {v['L_up'] + v['L_fore'] + v['tool']:.0f} mm from the J2 axis to the grip point"
    )
    real_shapes()
    c = study.Checker(v)
    study.controls(c)
    # every pose in which the real CAD parts clash must be found here too; this check may find more: the gripper is taken fully open, box and table are in it
    for q, pairs in json.loads((HERE / "cad_check.json").read_text()):
        hit = [k for k, g in c.run([q]).items() if g[0] < study.HIT]
        print(f"  CAD {q}: clash of links {pairs or 'none'}, here {hit or 'none'}")
        assert hit or not pairs, "CAD clash not found"
    study.limits(c)
    study.table_reach(c, zs=(15, 50), tilts=(0, -20))
    if "--quick" not in sys.argv:
        L = {j: (a + SOFT, b - SOFT) for j, (a, b) in LIMIT.items()}
        ax = [np.linspace(*L[j], n) for j, n in zip(range(1, 7), (9, 9, 9, 7, 7, 3))]
        qs = np.array(list(itertools.product(*ax)))
        res = c.run(qs)
        hit = {
            n: np.min([g for k, g in res.items() if f(k)], axis=0) < study.HIT
            for n, f in {
                "table": lambda k: k[1] == "table",
                "box": lambda k: k[1] == "box",
                "arm with itself": lambda k: not isinstance(k[1], str),
            }.items()
        }
        free = ~np.any(list(hit.values()), axis=0)
        print(
            f"{len(qs)} poses inside the software limits: {free.mean():.0%} free; "
            + ", ".join(f"{n} {h.mean():.0%}" for n, h in hit.items())
        )
        for k in sorted(
            (k for k in res if not isinstance(k[1], str)),
            key=lambda k: -(res[k] < study.HIT).sum(),
        )[:6]:
            print(f"  links {k}: {(res[k] < study.HIT).mean():.1%}")
    assert not bad, f"STOP RULE: {bad}"
    print("all pass limits met")


if __name__ == "__main__":
    main()
