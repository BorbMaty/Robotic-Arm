"""J5 options: side motor (now), flat side motor (B), motor lying across inside the roll part with a belt (A). mm, kg, N*m; masses of new parts estimated.
Run: uv run python hardware/arm/slim_study/j5_options.py"""

import json
from dataclasses import replace
from pathlib import Path

import numpy as np
from gate import gearstage
from layouts import X, Y, hold
from slim_loads import RATIO, parts

NEED5 = 0.71  # today's J5 value from docs/mechanics.md, more careful than the 0.57 calculated here


def shifted(j5, dL, k=1.0):
    """slim arm with the J5 group replaced and everything beyond J4 moved forward by dL"""
    if (
        j5 == "cad"
    ):  # variant A as modelled; motors, servo, bearings and steel as in slim_loads
        A = json.loads(Path(__file__).with_name("cad_masses_J5A.json").read_text())
        real = {
            "A_Motor_J5": 0.14,
            "A_Motor_J6": 0.14,
            "A_Servo": 0.055,
            "A_Brg_J5": 0.026,
            "A_Brg_J6": 0.036,
        }
        P = [(a, p, m) for a, p, m in parts(k) if a in (2, 3)] + [
            (g, tuple(x), real.get(n, m / 1000) * k) for n, g, x, m in A
        ]
        return P + [
            (4, (281, 30, 0), 0.030 * k),
            (5, (304, 0, 0), 0.015 * k),
            (6, (334, 0, 0), 0.04),
            (6, (381, 0, 20), 0.5),
        ]
    P = [
        (a, (p[0] + (dL if a >= 4 else 0), *p[1:]), m)
        for a, p, m in parts(k)
        if a >= 2 and not (a == 4 and j5)
    ]
    return P + [(4, (247 + dL + x, y, 0), m * k) for x, y, m in (j5 or [])]


BR = [(-15, -28, 0.035)]  # idler leg, spiral can, sensor
OPT = {  # name: (J5 masses at x,y from the wrist centre, extra length, ratio, +y reach, -y reach)
    "now: NEMA 14 on the axis, 25:1": (None, 0, 25, 95, 40),
    "B: C005 on the axis, flat 6 x 5 = 30:1, NEMA 14 on J4": (
        [(0, 60, 0.129), (0, 40, 0.135), (-15, 28, 0.03)] + BR,
        4,
        30,
        73,
        40,
    ),
    "A: NEMA 14 across, belt 16:68, planetary 7:1 = 29.75 (CAD)": (
        "cad",
        34,
        29.75,
        48.5,
        40,
    ),
    "A with the C005 across, NEMA 14 on J4": (
        [(-49, 11, 0.129), (0, 34, 0.105), (-38, 20, 0.05), (-65, 0, 0.03)] + BR,
        43,
        29.75,
        48,
        40,
    ),
}
if __name__ == "__main__":
    for n, (m5, dL, r5, yp, ym) in OPT.items():
        jt = [
            ((0, 0, 0), Y),
            ((90, 0, 0), Y),
            ((247 + dL, 0, 0), X),
            ((247 + dL, 0, 0), Y),
            ((247 + dL, 0, 0), X),
        ]
        t = hold(jt, shifted(m5, dL))
        h = hold(jt, shifted(m5, dL, 1.2))
        R = RATIO.copy().astype(float)
        R[4] = r5
        mass = sum(m for a, _, m in shifted(m5, dL) if a == 4)
        print(
            f"\n{n}\n  L3 {157 + dL}, reach {347 + dL}, +y {yp} (beyond the 32 mm tube {yp - 32}, beyond the 36 mm collar {yp - 36}), -y {ym}; J5 group {mass:.2f} kg"
        )
        print(
            "  need J2..J5",
            t[:4].round(2),
            " J5 SF at 0.71: "
            + " / ".join(f"{0.08 * r5 * e / NEED5:.2f}" for e in (0.7, 0.6)),
        )
        for q, r in (("J2", 66), ("J3", 36), ("J3 at 42:1", 42)):
            i = 0 if q == "J2" else 1
            print(
                f"  {q} SF 0.70/0.60/0.54: "
                + " / ".join(f"{0.25 * r * e / t[i]:.2f}" for e in (0.7, 0.6, 0.54))
                + "   masses +20 %: "
                + " / ".join(f"{0.25 * r * e / h[i]:.2f}" for e in (0.7, 0.6, 0.54))
            )
    print(
        "\nA planetary 12/30/72 m0.75 b8, sun 0.32 N*m at the motor limit: root {:.0f} contact {:.0f} MPa".format(
            *gearstage(0.08 * 4.25 * 0.95, 12, 30, 0.75, 8)
        )
    )
    print(
        "B last stage 12/24/60 m0.85 b8: root {:.0f} contact {:.0f} MPa".format(
            *gearstage(0.08 * 5 * 0.9, 12, 24, 0.85, 8)
        )
    )
    for m_x in (45.2,):
        p = 2.0
        d1, d2 = 16 * p / np.pi, 68 * p / np.pi
        L = 2 * m_x + np.pi * (d1 + d2) / 2 + (d2 - d1) ** 2 / 4 / m_x
        print(
            f"belt: centre distance {m_x}, pulleys {d1:.1f}/{d2:.1f}, length {L:.1f} mm = {L / 2:.1f} teeth; wrap on 16T {180 - 2 * np.degrees(np.arcsin((d2 - d1) / 2 / m_x)):.0f} deg; belt pull {0.08 * 1000 / (d1 / 2):.0f} N"
        )
    from robotic_arm.loads import Mass, load_arm, load_loads, tipping_factor

    cfg = load_loads()
    cfg["base"]["turret_kg"] = sum(m for g, _, m in parts() if g == 0)
    for n, m5, dL in (("now", None, 0), ("A", "cad", 34)):
        ar = replace(
            load_arm(),
            upper_arm=0.09,
            forearm=(157 + dL) / 1000,
            side_offset=0.0,
            shoulder_height=0.171,
        )
        O = {1: 0, 2: 0, 3: 90, 4: 247 + dL, 5: 247 + dL, 6: 247 + dL}
        ms = [
            Mass(str(i), g, ((x[0] - O[g]) / 1000, x[1] / 1000, x[2] / 1000), m)
            for i, (g, x, m) in enumerate(
                [a for a in parts() if a[0] == 1] + shifted(m5, dL)
            )
        ]
        print(
            n,
            f"tipping {tipping_factor(cfg, ar, ms)[0]:.2f} pushed {tipping_factor(cfg, ar, ms, 5.0)[0]:.2f}",
            "arm+base drive %.2f kg without payload"
            % (sum(m.kg for m in ms) - 0.5 + cfg["base"]["turret_kg"]),
        )
