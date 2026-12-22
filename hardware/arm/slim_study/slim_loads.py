"""Slim arm as modelled: masses, torque reserve, tipping. Printed masses from CAD (cad_masses.json, solid PETG); motors measured
(J5/J6 shop values); bearings and screws typical values; efficiencies assumed.  Run: uv run python hardware/arm/slim_study/slim_loads.py"""

import copy
import json
from dataclasses import replace
from pathlib import Path

import numpy as np
from layouts import LAY, X, Y, hold

from robotic_arm.loads import (
    Mass,
    jacobians,
    load_arm,
    load_drives,
    load_loads,
    masses,
    sample_poses,
    tipping_factor,
    torque_cases,
)

CAD = {
    n: [g, p, m / 1000]
    for n, g, p, m in json.loads(
        Path(__file__).with_name("cad_masses.json").read_text()
    )
}
REAL = {
    "Motor_J1": 0.280,
    "Motor_J2": 0.280,
    "Motor_J3": 0.218,
    "Motor_J4": 0.129,
    "Motor_J5": 0.14,
    "Motor_J6": 0.14,
    "Mux": 0.005,
    "Servo": 0.055,
    "Brg_J1": 0.104 + 0.022,
    "Brg_J2": 0.166 + 0.030,
    "Brg_J3": 0.080,
    "Brg_J4": 0.066,
    "Brg_J5": 0.052,
    "Brg_J6": 0.036,
}
STEEL = {
    "J1": (0, (0, 0, -105), 0.075),
    "J2": (1, (0, 0, 0), 0.109),
    "J3": (3, (90, 5, 0), 0.045),
    "J4": (3, (170, 0, 0), 0.033),
    "J5": (4, (247, 45, 0), 0.030),
    "J6": (5, (270, 0, 0), 0.015),
}  # dowels + screws + inserts


def parts(k=1.0):
    p = [
        (g, tuple(x), REAL.get(n, m) * (k if n != "Servo" else 1))
        for n, (g, x, m) in CAD.items()
    ] + [(g, x, m * k) for g, x, m in STEEL.values()]
    return p + [
        (3, (150, 0, 0), 0.02),
        (6, (300, 0, 0), 0.04),
        (6, (347, 0, 20), 0.5),
    ]  # loose cables, gripper mechanism, payload


JT = [
    ((0, 0, 0), Y),
    ((90, 0, 0), Y),
    ((247, 0, 0), X),
    ((247, 0, 0), Y),
    ((247, 0, 0), X),
]
RATIO = np.array([11, 66, 36, 25, 25, 5])
MOT = np.array([0.25, 0.25, 0.25, 0.08, 0.08, 0.08])
if __name__ == "__main__":
    names = [
        "J1 fixed",
        "turret + J2",
        "upper link",
        "forearm + J3 + J4",
        "fork + J5",
        "cradle + J6",
        "tool + servo",
    ]
    P = parts()
    for g, n in enumerate(names):
        print(
            f"{n:20}{sum(m for a, _, m in P if a == g) - (0.5 if g == 6 else 0):.2f} kg"
        )
    print(
        "J1 parts to table + arm: %.2f kg without payload"
        % (sum(m for *_, m in P) - 0.5)
    )
    for k in (1.0, 1.2):
        q = [a for a in parts(k) if a[0] >= 2]
        t = hold(JT, q)
        print(
            f"\nmasses x{k}: moving {sum(a[2] for a in q) - 0.5:.2f} + 0.5 kg. need J2..J6",
            t.round(2),
        )
        for e in (0.70, 0.60, 0.54):
            print(
                f"  eta {e}: SF "
                + " ".join(
                    f"J{i + 2} {MOT[i + 1] * RATIO[i + 1] * e / t[i]:.2f}"
                    for i in range(5)
                )
            )
    j, p = LAY["today (V1 J4, wrist B)"]
    p = [(a, b, 0.505 if c == 0.62 else c) for a, b, c in p]
    t = hold(j, p)
    print(
        "\ntoday, printed J4 planetary, same method: need",
        t.round(2),
        "SF J2",
        [round(0.25 * 60 * e / t[0], 2) for e in (0.7, 0.6, 0.54)],
        "J3",
        [round(0.25 * 30 * e / t[1], 2) for e in (0.7, 0.6, 0.54)],
    )
    arm = load_arm()
    cfg = load_loads()
    dr = load_drives()
    s = replace(
        arm, upper_arm=0.09, forearm=0.157, side_offset=0.0, shoulder_height=0.171
    )
    O = {
        1: (0, 0, 0),
        2: (0, 0, 0),
        3: (90, 0, 0),
        4: (247, 0, 0),
        5: (247, 0, 0),
        6: (247, 0, 0),
    }
    pm = [
        Mass(str(i), g, tuple((np.array(x) - O[g]) / 1000), m)
        for i, (g, x, m) in enumerate(parts())
        if g >= 1
    ]
    c2 = copy.deepcopy(cfg)
    c2["base"]["turret_kg"] = sum(m for g, _, m in parts() if g == 0)
    print(
        f"tipping slim {tipping_factor(c2, s, pm)[0]:.2f} pushed {tipping_factor(c2, s, pm, 5.0)[0]:.2f}",
        "| today {:.2f} pushed {:.2f}".format(
            tipping_factor(cfg, arm, masses(cfg, "expected", 0.5))[0],
            tipping_factor(cfg, arm, masses(cfg, "expected", 0.5), 5.0)[0],
        ),
    )
    for nm, a, ms, r in (
        ("today", arm, masses(cfg, "expected", 0.5), np.array(dr.gear_ratio)),
        ("slim", s, pm, RATIO),
    ):
        poses = [q for q in sample_poses(a)][::7]
        J = np.array([jacobians(a, q, ms)[1] for q in poses])
        d = replace(dr, gear_ratio=r) if nm == "slim" else dr
        tc = torque_cases(cfg, d, np.array([m.kg for m in ms]), J)
        print(
            nm,
            "J1 SF at 0.7:",
            {
                k: round(float(0.25 * r[0] * 0.7 / v.max(0)[0]), 2)
                for k, v in tc.items()
                if k != "hold"
            },
        )
    print(
        "no-ramp speed at 2400 steps/s, 1/8 step [deg/s]: today",
        (2400 / 1600 * 360 / np.array(dr.gear_ratio)).round(1),
        "slim",
        (2400 / 1600 * 360 / RATIO).round(1),
    )
