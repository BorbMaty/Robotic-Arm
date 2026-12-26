"""UR3-type study, round 2: inside of J4, J5, J6 as section layouts, their masses, strength, options, cables, and what limits J1 to J3.

Motor torques (0.25 / 0.08 N*m) and efficiencies are ASSUMED, not measured. Layout masses are solid prints, 1.27 g/cm3.
Run: uv run python hardware/arm/ur_study/wrist.py
"""

import itertools
import math
import sys
from pathlib import Path

from shapes import num, values

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE.parent / "slim"), str(HERE.parent / "slim_study")]
RHO = 1.27e-3  # g/mm3, PETG
W, P, K, G, O, S = "white", "purple", "black", "grey", "orange", "blue"
HARD = {
    4: 45,
    5: 40,
    6: 25,
}  # g, screws, dowels, encoder parts; from the present joints
STEEL = {"motor": {4: 129, 5: 140, 6: 140}, "brg": {4: 33, 5: 26, 6: 18}}
M = 0.75  # module of every wrist gear


# ---------------------------------------------------------------- section layouts
def layout(j):
    """Parts of joint j as rows (kind, colour, name, numbers..., turning): expressions in mm, s from the outside of the cap.

    tube: r inside, r outside, s0, s1 around the joint axis; planet: centre radius, r, bore, s0, s1 (three of them); block: u0 u1 v0 v1 s0 s1.
    """
    c = f"r{j}_col"
    s = lambda n: f"s{j}_{n}"
    r = f"r{j}"
    end = f"L{j}c"
    zr, body, corner = (60, "21.15 mm", "r_c5") if j == 4 else (48, "17.5 mm", "r_n14")
    zs = 12
    zp = (zr - zs) // 2
    root = f"{M * (zr / 2 + 1.1):.3f} mm"  # ring gear, bottom of the teeth
    rs, rp, a = (
        f"{M * zs / 2 - 0.05:.3f} mm",
        f"{M * zp / 2 - 0.05:.3f} mm",
        f"{M * (zs + zp) / 2} mm",
    )
    d, D = {4: (20, 26), 5: (15, 21), 6: (10, 16)}[j]  # bearing radii 6808, 6806, 6804
    shaft = {4: 22.3, 5: 20.5, 6: 20.5}[j]
    inner = f"{corner} + 0.5 mm"
    out = [
        ("tube", P, "cap", "0 mm", f"{r} + 0.6 mm", "0 mm", "w_cap", 0),
        ("tube", P, "cap wall", inner, f"{r} + 0.6 mm", "w_cap", "10 mm", 0),
        ("tube", W, "motor tube", inner, r, "10 mm", s("f"), 0),
        ("motor", G, "motor", body, s("m"), s("f"), 0),
        ("tube", G, "shaft", "0 mm", "2.5 mm", s("f"), f"{s('f')} + {shaft} mm", 0),
        ("tube", W, "motor wall", "11.2 mm", r, s("f"), f"{s('f')} + w_mp", 0),
        ("tube", W, "ring gear", root, r, f"{s('f')} + w_mp", s("h"), 0),
        ("tube", O, "sun 1", "2.5 mm", rs, s("1"), f"{s('1')} + 6 mm", 0),
        (
            "planet",
            S,
            "planets 1",
            a,
            rp,
            "2.1 mm",
            s("1"),
            f"{s('1')} + 6 mm",
            0 if j < 6 else 1,
        ),
        ("tube", W, "bearing seat", f"{D} mm", r, s("a"), s("p"), 0),
        ("tube", W, "seat shoulder", f"{D - 1.5} mm", r, s("h"), s("a"), 0),
        ("tube", K, "bearing", f"{d} mm", f"{D} mm", s("a"), f"{s('a')} + 7 mm", 1),
        (
            "tube",
            K,
            "bearing",
            f"{d} mm",
            f"{D} mm",
            f"{s('a')} + 7.5 mm",
            f"{s('a')} + 14.5 mm",
            1,
        ),
        ("tube", W, "chamber wall", f"{r} - w_wall", r, s("p"), end, 0),
        (
            "tube",
            W,
            "chamber floor",
            f"{c} + 6 mm",
            f"{r} - w_wall",
            f"{s('ch')} - 1.2 mm",
            s("ch"),
            0,
        ),
        (
            "tube",
            S,
            "encoder gear",
            c,
            f"{c} + 3.8 mm",
            f"{s('p')} + 1.5 mm",
            f"{s('p')} + 4 mm",
            1,
        ),
    ]
    if j < 6:  # second stage; its carrier is the output hub
        b2 = {4: 10, 5: 8}[j]
        out += [
            (
                "tube",
                W,
                "carrier 1",
                "2.7 mm",
                f"{a} + 3.5 mm",
                s("c"),
                f"{s('c')} + 3.5 mm",
                0,
            ),
            ("tube", O, "sun 2", "2.7 mm", rs, s("2"), f"{s('2')} + {b2} mm", 0),
            (
                "planet",
                S,
                "planets 2",
                a,
                rp,
                "2.6 mm" if j == 4 else "2.1 mm",
                s("2"),
                f"{s('2')} + {b2} mm",
                1,
            ),
            ("tube", P, "hub", "0 mm", f"{d} mm", s("h"), s("p"), 1),
        ]
    else:  # the shaft ends in a bore of the hub
        tip = f"{s('f')} + {shaft} mm + 1 mm"
        out += [
            ("tube", P, "hub plate", "3 mm", "14 mm", s("h"), s("a"), 1),
            ("tube", P, "hub", "3 mm", f"{d} mm", s("a"), tip, 1),
            ("tube", P, "hub front", "0 mm", f"{d} mm", tip, s("p"), 1),
        ]
    rib = {4: 14.3, 5: 9.1, 6: 7.8}[j]
    lay = 1.3 if j == 6 else 2.6
    out += [
        ("tube", P, "column", "0 mm", c, s("p"), f"{end} + gap_r", 1),
        ("tube", P, "output plate", "0 mm", r, f"{end} + gap_r", f"{end} + 5 mm", 1),
        (
            "ribbon",
            O,
            "ribbon outside",
            f"{r} - w_wall - {lay} mm",
            f"{r} - w_wall",
            f"{s('ch')} + 0.7 mm",
            f"{s('ch')} + {0.7 + rib:.1f} mm",
            0,
        ),
        (
            "ribbon",
            O,
            "ribbon on the column",
            c,
            f"{c} + {lay} mm",
            f"{s('ch')} + 0.7 mm",
            f"{s('ch')} + {0.7 + rib:.1f} mm",
            1,
        ),
        (
            "block",
            S,
            "AS5600 board",
            f"-1 ul * ( {c} + 0.5 mm + 2 ul * b_enc )",
            f"-1 ul * ( {c} + 0.5 mm )",
            "-11.15 mm",
            "11.15 mm",
            f"{s('p')} + 13.5 mm",
            f"{s('p')} + 14.9 mm",
            0,
        ),
    ]
    return out


def mass(j, v=None):
    """(fixed side g, turning side g) of joint j from its layout"""
    v = v or values()
    out = [STEEL["motor"][j] + HARD[j] / 2, HARD[j] / 2]
    for k, _, name, *e, side in layout(j):
        x = [num(q, v) for q in e]
        if name == "bearing":
            out[side] += STEEL["brg"][j]
        elif k == "tube" and name != "shaft":
            out[side] += math.pi * (x[1] ** 2 - x[0] ** 2) * (x[3] - x[2]) * RHO
        elif k == "planet":
            out[side] += 3 * math.pi * x[1] ** 2 * (x[4] - x[3]) * RHO
    return tuple(out)


def overlaps(j, v=None):
    """pairs of layout parts that overlap; parts are rings around the axis, the motor counts with its corner radius"""
    v = v or values()
    rings = []
    for k, _, name, *e, _side in layout(j):
        x = [num(q, v) for q in e]
        if k in ("tube", "ribbon"):
            rings.append((name, *x))
        elif k == "motor":
            rings.append((name, 0, v["r_c5"] if j == 4 else v["r_n14"], x[1], x[2]))
        elif k == "planet":
            rings.append((name, x[0] - x[1], x[0] + x[1], x[3], x[4]))
    return [
        (a[0], b[0])
        for a, b in itertools.combinations(rings, 2)
        if min(a[2], b[2]) - max(a[1], b[1]) > 1e-6
        and min(a[4], b[4]) - max(a[3], b[3]) > 1e-6
    ]


# ---------------------------------------------------------------- options
def stack(j, motor, two, b2=8.0):
    """length of a can with another motor or gearbox, same rules as shapes.py: mm"""
    v = values()
    first = v["w_cap"] + v["w_air"] + motor + v["w_mp"] + v["w_ax"] + 6 + v["w_ax"]
    second = 3.5 + v["w_ax"] + b2 + v["w_ax"] + 1.5 if two else 4.2
    return first + second + 14.5 + v["w_enc"] + (15.8 if j == 4 else 11.4)


def options(need):
    """print motor and gearbox options for J4, J5, J6; need = {4: N*m, 5: ..., 6: ...}"""
    v = values()
    # usable torque: 57 % of the holding torque for bought motors, the share the 0.08 of a 0.14 N*m motor already assumes
    N14, LDO, N14F, N11 = 0.08, 0.57 * 0.088, 0.57 * 0.05, 0.57 * 0.06
    ldo_r = 50.85 / 2 + 0.5 + 2  # ears of the round motor
    base = {j: sum(mass(j)) for j in (4, 5, 6)}
    rows = [
        # joint, text, radius, length, ratio, usable torque, mass change of the motor
        (4, "C005 in 36:1, chosen", v["r4"], v["L4c"], 36, 0.08, 0),
        (4, "NEMA 14 26 mm, 36:1", v["r5"], stack(4, 26, True, 10), 36, N14, 11),
        (4, "C005, 25:1 as in the slim arm", v["r4"], v["L4c"], 25, 0.08, 0),
        (5, "NEMA 14 26 mm, 25:1, chosen", v["r5"], v["L5c"], 25, N14, 0),
        (5, "round LDO 36STH20, 25:1", ldo_r, stack(5, 20, True), 25, LDO, -48),
        (5, "flat NEMA 14 20 mm, 25:1", v["r5"], stack(5, 20, True), 25, N14F, -40),
        (5, "NEMA 11, 36:1", v["r5"], stack(5, 31.5, True), 36, N11, -30),
        (5, "NEMA 14 26 mm, one stage 7:1", 32.5, stack(5, 26, False), 7, N14, 0),
        (6, "NEMA 14 26 mm, 5:1, chosen", v["r6"], v["L6c"], 5, N14, 0),
        (6, "round LDO 36STH20, 5:1", ldo_r, stack(6, 20, False), 5, LDO, -48),
        (6, "flat NEMA 14 20 mm, 5:1", v["r6"], stack(6, 20, False), 5, N14F, -40),
        (6, "NEMA 11, 5:1", v["r6"], stack(6, 31.5, False), 5, N11, -30),
    ]
    for j, t, r, length, i, m, dm in rows:
        vol = math.pi * r * r * length
        old = {4: (33, 102), 5: (33, 102), 6: (29, 82)}[j]
        sf = m * i * 0.7 / need[j]
        g = f"{base[j] + dm:4.0f} g" if r == v[f"r{j}"] else "   -  "
        print(
            f"  J{j} {t:32} dia {2 * r:4.1f} x {length:5.1f}  volume {vol / (math.pi * old[0] ** 2 * old[1]) - 1:+.0%}"
            f"  {g}  SF {sf:.2f}{'' if sf >= 2 else '  FAILS'}"
        )


# ---------------------------------------------------------------- strength
def strength(tilt4, tilt5):
    """teeth, pins and column screws at the motor limit with the formulas and limits of slim/strength.py; tilt in N*m, pushed"""
    import strength as st

    v = values()
    print("J4, 0.08 N*m, 12/24/60 twice = 36:1")
    st.planetary("stage 1", 0.08, 12, 24, M, 6, 4, 3.4, 3.5, 0.15)
    st.planetary("stage 2", 0.08 * 6 * 0.88, 12, 24, M, 10, 5, 15.5, 5.5, 0.15)
    st.chk(
        "column screws, pull each", tilt4 * 1000 / ((v["r4_col"] - 2.5) * 1.5), 500, "N"
    )
    st.chk("6808 force, one bearing", tilt4 * 1000 / 7.5, 1500, "N")
    print("J5, 0.08 N*m, 12/18/48 twice = 25:1")
    st.planetary("stage 1", 0.08, 12, 18, M, 6, 4, 3.4, 3.5, 0.15)
    st.planetary("stage 2", 0.08 * 5 * 0.88, 12, 18, M, 8, 4, 15.0, 4.5, 0.15)
    st.chk(
        "column screws, pull each", tilt5 * 1000 / ((v["r5_col"] - 2.5) * 1.5), 500, "N"
    )
    st.chk("6806 force, one bearing", tilt5 * 1000 / 7.5, 1200, "N")
    print("J6, 0.08 N*m, 12/18/48 = 5:1, unchanged")
    st.planetary("planetary", 0.08, 12, 18, M, 6, 4, 3.5, 3.5, 0.15)
    return st


def j2_gate(need):
    """J2 ratios in the 85 mm can: lobe contact, pin seats, sun teeth. need = N*m at masses x1.0 and x1.2"""
    import strength as st
    from gate import cyc
    from j3_gears import root

    print(
        f"  needed {need[0]:.2f}, masses x1.2 {need[1]:.2f} N*m; limits contact 68, seat 33, root 45 MPa"
    )
    for text, i1, zs, zp, lobes, ecc, rp, b in (
        ("now 18/15/48 x 18, discs 6", 11 / 3, 18, 15, 18, 1.4, 2.5, 6.0),
        ("15/15/45 x 18, discs 6", 4.0, 15, 15, 18, 1.4, 2.5, 6.0),
        ("15/15/45 x 18, discs 7", 4.0, 15, 15, 18, 1.4, 2.5, 7.0),
        ("18/15/48 x 20, discs 6", 11 / 3, 18, 15, 20, 1.4, 2.0, 6.0),
        ("18/15/48 x 20, discs 7", 11 / 3, 18, 15, 20, 1.4, 2.0, 7.0),
    ):
        i = i1 * lobes
        t = 0.25 * i * 0.7
        _, contact, lobe = cyc(t, lobes + 1, 36, ecc, rp, b)
        q = 4 * t * 1000 / (8 * 22.5)
        # the output pins pass both discs: thicker discs also lengthen the lever arm
        seat = st.seat(q, 5, 13, 6.65 + (b - 6))
        tooth = 0.25 * 1000 / (zs / 2) / 2
        sun = max(root(tooth, zs, 1.0, 6, 0), root(tooth, zp, 1.0, 6, 0))
        ok = contact <= 68 and seat <= 33 and sun <= 45
        print(
            f"  {text:28} {i:5.1f}:1  SF {t / need[0]:.2f}, masses x1.2 {t / need[1]:.2f}  contact {contact:.0f}, lobe radius {lobe:.1f}, seat {seat:.0f}, root {sun:.0f}"
            f"  can +{2 * (b - 6):.0f} mm  {'ok' if ok else 'FAILS'}"
        )


def j1_j3(need3):
    """what limits J1 and J3, and the smaller variants that still pass; need3 = J3 N*m at masses x1.0 and x1.2"""
    import strength as st
    from gate import cyc

    print("  J1, 11:1, smaller ring:")
    t = 0.25 * 11 * 0.7
    for ring, ecc in ((38, 1.9), (36, 1.9), (34, 1.8)):
        _, contact, lobe = cyc(t, 12, ring, ecc, 2.5, 6)
        # outside: 6810 seat 32.5 + 4, ring pins + 4 wall, chamber = column 16 + four ribbon layers + wall
        can = max(32.5 + 4, ring + 2.5 + 4, 16 + 23.4 + 3)
        print(
            f"    ring radius {ring}: contact {contact:.0f} of 68, lobe radius {lobe:.1f}, can at least dia {2 * can:.0f}"
        )
    print("  J3, two stages 12/24/60, 36:1, both rings the same:")
    for m in (0.85, 0.9, 1.0):
        # ring + rim 2 + slide 0.1 + shell 2.2, against 6809 seat and chamber with column 12
        can = max(m * 31.1 + 4.3, 29 + 3, 12 + 18.2 + 2)
        t3 = 0.25 * 36 * 0.7
        print(
            f"    module {m}: can at least dia {2 * can:.0f}, SF {t3 / need3[0]:.2f}, masses x1.2 {t3 / need3[1]:.2f}"
        )
        st.planetary("stage 2", 0.25 * 6 * 0.88, 12, 24, m, 15, 5, 15.0, 8.0, 0.15)


# ---------------------------------------------------------------- cables
def cables():
    """ribbons in the chambers and ducts: 28 AWG silicone, 1.3 mm outside (assumed), inside bend radius 6.5 mm (5 x diameter, assumed)"""
    v, d, ok = values(), 1.3, True
    for text, n, layers, gap, high, duct in (
        ("J1, 33 wires as today", 33, 3, 25.0, 14.8, (22, 4.8)),
        ("J1, 37 wires, 3 layers", 37, 3, 25.0, 14.8, (22, 4.8)),
        ("J1, 37 wires, 4 layers", 37, 4, 25.0, 14.8, (14.3, 6.1)),
        ("J4, 19 wires", 19, 2, v["r4"] - v["w_wall"] - v["r4_col"], 14.8, (14.3, 3)),
        ("J5, 13 wires", 13, 2, v["r5"] - v["w_wall"] - v["r5_col"], 10.9, (10, 3)),
        ("J6, 6 wires", 6, 1, v["r6"] - v["w_wall"] - v["r6_col"], 10.9, (8.8, 2)),
    ):
        wide = math.ceil(n / layers) * d
        bend = (gap - 2 * layers * d) / 2
        good = bend >= 6.5 - 1e-9 and wide <= high and wide <= duct[0]
        ok &= good or "3 layers" in text
        print(
            f"  {text:24} {n * math.pi * d * d / 4:3.0f} mm2 of wire in a {duct[0]} x {duct[1]} duct ({n * math.pi * d * d / 4 / (duct[0] * duct[1]):.0%} full);"
            f" ribbon {wide:.1f} wide, room {high}; bend radius {bend:.1f} (needs 6.5){'' if good else '   FAILS'}"
        )
    return ok


def main():
    """print everything; stop when the chosen wrist fails"""
    import strength as st
    import study

    v = values()
    print("layouts: parts that overlap:", {j: overlaps(j) or "none" for j in (4, 5, 6)})
    assert not any(overlaps(j) for j in (4, 5, 6))
    assert overlaps(5, {**v, "s5_1": v["s5_1"] - 3}), (
        "control: planets pushed 3 mm into the motor wall must be found"
    )
    for j in (4, 5, 6):
        a, b = mass(j)
        print(f"J{j}: fixed side {a:.0f} g, turning side {b:.0f} g, sum {a + b:.0f} g")
    t = [study.need(v, study.masses(v, k)) for k in (1.0, 1.2)]
    need = {4: t[0][2], 5: t[0][3], 6: 0.10}  # J6 from docs/mechanics.md
    print("options (usable torque of bought motors = 57 % of holding torque, assumed):")
    options(need)
    tilt = study.tilt(v, study.masses(v))
    print(
        f"largest moment across the axis: J4 {tilt[4]:.2f}, J5 {tilt[5]:.2f} N*m; with 5 N push {tilt['4p']:.2f}, {tilt['5p']:.2f}"
    )
    strength(tilt["4p"], tilt["5p"])
    print("over the limits in the wrist:", st.BAD or "none")
    assert not st.BAD
    print("J2 gate:")
    j2_gate((t[0][0], t[1][0]))
    print("J1 and J3:")
    j1_j3((t[0][1], t[1][1]))
    print("cables:")
    assert cables()


if __name__ == "__main__":
    main()
