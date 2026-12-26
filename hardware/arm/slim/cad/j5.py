# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""J5 wrist pitch (variant A), detail design. Part frame: origin on the wrist centre, x = forward, y = down, z = J5 axis (arm Y).
Fixed = fork (turns with J4), turning = cradle, which also holds the J6 motor. Drive on the +z side, cable and sensor on the -z side."""


def gt2(d, n, s0, s1):
    """GT2 pulley: outside radius 0.254 mm inside the pitch line, round grooves (approximation, 0.05 mm looser than the belt)"""
    ro = n * 2 / math.pi / 2 - 0.254
    Z(d, f"{ro:.3f} mm", s0, s1)
    return P(d, f"{ro - 0.2:.3f} mm", "0 deg", "0.6 mm", s0, s1, n)


P5 = [
    (
        "a5_blt",
        "47.1 mm",
        "motor shaft to wrist centre, closed GT2 belt 200 mm, 18:80 (46.8 slack-free)",
    ),
    ("s5_ten", "0.7 mm", "belt tension, motor moves this much to the rear"),
    ("L_m5", "26 mm", "NEMA 14 body, to be bought: assumed"),
    ("L_sh5", "20.5 mm", "NEMA 14 shaft, shop data for 14HS10-0404S; 20 to 24 fits"),
    (
        "z_flat5",
        "4 mm",
        "round part of the shaft before the flat, shop data 20.5 - 16.5",
    ),
    (
        "L3",
        "z4_col + 6 mm + 0.2 mm + s5_ten + 17.5 mm + a5_blt",
        "elbow to wrist centre",
    ),
    ("x5_b", "z4_col - L3", "rear face of the fork, on the J4 column"),
    ("x5_t", "-28.3 mm", "front end of the fork tube"),
    ("z5_a", "22 mm", "6808"),
    ("z5_m", "25 mm", "motor face"),
    ("b5", "8 mm", "planetary 12/30/72 m0.75"),
    ("z5_g", "z5_a + B_b8 + 0.5 mm", "planets"),
    ("z5_p", "z5_g + b5 + 1 mm", "pulleys"),
    ("z5_c", "z5_p + 7.5 mm", "cover"),
    ("z5_o", "z5_c + 2.5 mm", "outside"),
    ("r5_p", "15.75 mm", "centre distance"),
    ("w5_d", "23.3 mm", "cable disc of the cradle, outside"),
    ("w5_r", "w5_d + 0.6 mm", "ribbon, 8 wide"),
    ("w5_f", "w5_r + 8.5 mm", "floor of the cable chamber"),
    ("w5_p", "w5_f - 1.2 mm", "seat of the idler arm on the fork"),
    ("w5_e", "w5_f + 5.4 mm", "end of the stub"),
    ("r5_col", "7 mm", "column"),
    ("r5_ch", "23.3 mm", "inside of the chamber"),
    ("q_5stop", "100 deg", "hard stop each way"),
    (
        "chk_5mot",
        "a5_blt - 17.5 mm - 26.25 mm - 1 mm",
        "motor to the swinging cradle, at least 1",
    ),
    ("chk_5seat", "z5_a + B_b8 - 20 mm - 7.5 mm", "planet pin seat, at least 7.5"),
    (
        "chk_5shaft",
        "z5_m + L_sh5 - z5_p - 6 mm",
        "motor shaft holds the pulley over at least 6",
    ),
    (
        "chk_5shell",
        "32.5 mm - 0.75 mm * ( 36 + 1.25 - 0.15 ) - 2.5 mm",
        "ring rim, at least 2.5",
    ),
    (
        "chk_5bend",
        "( r5_ch - r5_col ) / 2 ul - 1.3 mm - 6.5 mm",
        "ribbon bend radius, at least 6.5",
    ),
]
params(P5)
HUL = lambda r1, r2: hull(r1, -47.1, r2)  # centre distance as a5_blt
CS5 = [(0, 29.5), (75, 29.5), (-75, 29.5)]
XE5 = "-1 ul * a5_blt - 11.2 mm"  # cover screw behind the motor pulley
A05 = 150
MID5 = A05 - 112
ARM5 = [(-32.5, 9.5), (-32.5, -9.5), (-47, 9.5), (-47, -9.5)]
M = lambda e: f"-1 ul * ( {e} )"  # height on the -z side


def ZM(d, r, w0, w1, op=JOIN, x="0 mm", y="0 mm"):
    return cyl(d, 3, x, y, r, M(w1), M(w0), op)


def j5_fork(d):
    """tube with the J5 motor, gear side and pads for the idler arm; one piece"""
    cyl(d, 1, "0 mm", "0 mm", "r4_c", "x5_b", "x5_b + 3 mm")
    cyl(d, 1, "0 mm", "0 mm", "r4_o", "x5_b + 3 mm", "x5_t")
    cyl(d, 1, "0 mm", "0 mm", "r4_o - 2.2 mm", "x5_b + 6 mm", "x5_t", CUT)
    poly(d, 3, HUL(14, 32.5), "z5_a - 0.6 mm", "z5_c")
    for y in ("5.2 mm", "-14 mm"):
        box(d, 3, "-52 mm", "x5_t", y, f"{y} + 8.8 mm", M("w5_p"), M("w5_p - 6 mm"))
    box(d, 3, "x5_b + 6 mm", "x5_t + 1 mm", "-18 mm", "18 mm", "-10 mm", "z5_m", CUT)
    box(
        d, 3, "-52.3 mm", "x5_t + 1 mm", "-14.3 mm", "14.3 mm", "-40 mm", M("w5_p"), CUT
    )
    ZC(d, "24 mm", "z5_a - 1 mm", "z5_c")
    ZC(d, "D_b8 / 2 ul + c_brg", "z5_a", "z5_a + B_b8 + 0.2 mm")
    int_(d, 72, 0.75, "z5_a + B_b8 + 0.2 mm", "z5_p - 0.7 mm", -0.15)
    poly(d, 3, HUL(8.5, 27), "z5_p - 0.8 mm", "z5_c", CUT)
    m = "-1 ul * a5_blt"
    for dx in (0, -0.7):
        ZC(d, "11.2 mm", "z5_m", "z5_m + 2.3 mm", f"{m} + {dx} mm")
        ZC(d, "7.5 mm", "z5_m", "z5_c", f"{m} + {dx} mm")
    for x in (13, -13):
        for y in ("13 mm", "-13 mm"):
            for dx in (0, -0.35, -0.7):
                ZC(d, "1.7 mm", "z5_m", "z5_m + 3.5 mm", f"{m} + {x + dx} mm", y)
                ZC(d, "3.1 mm", "z5_m + 3.5 mm", "z5_c", f"{m} + {x + dx} mm", y)
    for a, r in CS5:
        x, y = at(f"{r} mm", f"{a} deg")
        ZC(d, "1.25 mm", "z5_c - 8 mm", "z5_c", x, y)
    ZC(d, "1.25 mm", "z5_c - 9 mm", "z5_c", XE5)
    for a in (60, -60):
        rad(d, a, "z5_a + 3.5 mm", "1.25 mm", "25 mm", "33.5 mm")
    for x, y in ARM5:
        ZM(d, "2 mm", "w5_p - 6 mm", "w5_p", CUT, f"{x} mm", f"{y} mm")
    for i in range(3):
        y, z = at("r4_sc", f"{60 + 120 * i} deg")
        cyl(d, 1, y, z, "1.7 mm", "x5_b", "x5_b + 6 mm", CUT)
        cyl(d, 1, y, z, "3.1 mm", "x5_b + 3 mm", "x5_b + 6 mm", CUT)
        y, z = at("r4_sc", f"{120 * i} deg")
        cyl(d, 1, y, z, "2.52 mm", "x5_b", "x5_b + 6 mm", CUT)
    box(d, 1, "8 mm", "21 mm", "-25 mm", "-10.5 mm", "x5_b", "x5_b + 6 mm", CUT)
    for y in ("-34 mm", "26 mm"):
        box(d, 3, "-56 mm", "-36 mm", y, f"{y} + 8 mm", "2 mm", "14 mm", CUT)


def j5_cover(d):
    poly(d, 3, HUL(14, 32.5), "z5_c", "z5_o")
    poly(d, 3, HUL(8.3, 26.8), "z5_c - 0.8 mm", "z5_c")
    poly(d, 3, HUL(6.8, 25.3), "z5_c - 0.8 mm", "z5_c", CUT)
    Z(d, "6.3 mm", "z5_c - 0.6 mm", "z5_c")
    Z(d, "d_b0 / 2 ul", "z5_c - 5.8 mm", "z5_c")
    for a, r in CS5:
        x, y = at(f"{r} mm", f"{a} deg")
        ZC(d, "1.7 mm", "z5_c - 1 mm", "z5_o", x, y)
        cone(d, x, y, "3 mm", "z5_o", "z5_o - 1.7 mm")
    ZC(
        d, "3.5 mm", "z5_c - 1 mm", "z5_o", "-1 ul * a5_blt"
    )  # a motor shaft up to 24 mm may look out
    ZC(d, "1.7 mm", "z5_c - 1 mm", "z5_o", XE5)
    cone(d, XE5, "0 mm", "3.2 mm", "z5_o", "z5_o - 1.7 mm")


def j5_sunp(d):
    """sun and 80 T pulley, turns on a 6800 in the cover and on a dowel in the cradle"""
    ext(d, 12, 0.75, "z5_g", "z5_p + 0.2 mm", 0.15)
    gt2(d, 80, "z5_p", "z5_p + 6.6 mm")
    ZC(d, "D_b0 / 2 ul + c_brg", "z5_p + 1.6 mm", "z5_p + 6.6 mm")
    ZC(d, "2.1 mm", "z5_g", "z5_g + 6 mm")


def j5_planet(d):
    ext(d, 30, 0.75, "z5_g", "z5_g + b5", -0.15)
    ZC(d, "2 mm + c_pin", "z5_g", "z5_g + b5")


def j5_pul(d):
    Z(d, "7 mm", "z5_p - 0.9 mm", "z5_p")
    gt2(d, 18, "z5_p", "z5_p + 6.6 mm")
    dbore(d, "z5_p - 0.9 mm", "z5_p + 6.6 mm")


def j5_cradle(d):
    """J5 output = carrier of the planets, and holder of the J6 motor (its front end is the J6 seat)"""
    box(d, 3, "-17 mm", "13.6 mm", "-20 mm", "20 mm", "-20 mm", "20 mm")
    Z(d, "21.5 mm", "19 mm", "z5_a - 0.6 mm + 0.5 mm")
    Z(d, "d_b8 / 2 ul", "19 mm", "z5_a + B_b8")
    ZM(d, "22 mm", "19 mm", "w5_d")
    ZM(d, "r5_col", "w5_d", "w5_f - 0.3 mm")
    ZM(d, "d_b0 / 2 ul", "w5_f - 0.3 mm", "w5_e")
    box(
        d, 3, "13.6 mm", "26 mm", "-25 mm", "25 mm", M("w5_d"), "21.6 mm", CUT
    )  # room for the J6 body
    box(d, 1, "-17.6 mm", "17.6 mm", "-17.6 mm", "17.6 mm", "-17 mm", "18 mm", CUT)
    sec(d, 20.0, 28.5, 32, 48, M("w5_d"), "-21.3 mm")
    sec(
        d, 25.5, 28.5, 32, 48, M("w5_d + 3.7 mm"), M("w5_d")
    )  # stop lug, outside the cable chamber
    P(d, "r5_p", "0 deg", "2 mm - c_press / 2 ul", "17.6 mm", "z5_a + B_b8", 3)
    ZC(d, "2 mm - c_press / 2 ul", "z5_g - 6 mm", "z5_a + B_b8")
    ZM(d, "2.05 mm", "w5_e - 1.7 mm", "w5_e", CUT)
    box(d, 3, "5.5 mm", "14 mm", "-3.7 mm", "3.7 mm", M("w5_d"), "-20.4 mm", CUT)
    for y in ("-7 mm", "7 mm - 3 mm"):
        box(d, 3, "9 mm", "11.6 mm", y, f"{y} + 3 mm", M("w5_d"), "-20.6 mm", CUT)
    for z in ("6.5 mm", "-6.5 mm"):
        cyl(
            d, 2, "11.25 mm", z, "1.7 mm", "-22 mm", "22 mm", CUT
        )  # one set of screws: J6 body + cradle + J6 motor plate


def j5_arm(d):
    """carries the -z bearing, the cable chamber, the sensor and the hard stop"""
    ZM(d, "25 mm", "w5_d + 0.3 mm", "w5_f + 2.4 mm")
    box(d, 3, "-52 mm", "-15 mm", "-14 mm", "14 mm", M("w5_f + 2.4 mm"), M("w5_p"))
    ZM(d, "12.5 mm", "w5_f", "w5_f + 5 mm")
    ZM(d, "r5_ch", "w5_d + 0.2 mm", "w5_f", CUT)
    ZM(d, "D_b0 / 2 ul + c_brg", "w5_f - 0.1 mm", "w5_f + 5 mm", CUT)
    for a, b in ((148, 158), (282, 292)):
        sec(d, 24.0, 28.6, a, b, M("w5_f + 1 mm"), M("w5_d + 0.6 mm"))  # 40 +- 115 deg
    sec(d, 20, 30, 168, 200, M("w5_p"), M("w5_d"), CUT)
    for x in ("8 mm", "-8 mm"):
        for y in ("8 mm", "-8 mm"):
            ZM(d, "2.7 mm", "w5_f + 2 mm", "w5_f + 7.9 mm", JOIN, x, y)
            ZM(d, "1.25 mm", "w5_f + 3 mm", "w5_f + 7.9 mm", CUT, x, y)
    ZM(d, "D_b0 / 2 ul + c_brg", "w5_f - 0.1 mm", "w5_f + 5 mm", CUT)
    for x, y in ARM5:
        ZM(d, "1.7 mm", "w5_p", "w5_f + 2.4 mm", CUT, f"{x} mm", f"{y} mm")
        cone(d, f"{x} mm", f"{y} mm", "3.2 mm", M("w5_f + 2.4 mm"), M("w5_f + 0.7 mm"))
    for w in ("w5_d + 0.3 mm", "w5_f - 1.9 mm"):
        rwin(d, A05 + 7, -1.8, 1.8, M(f"{w} + 1.8 mm"), M(w), "22 mm", "26 mm")
    for a in (100, -100):
        x, y = at("18 mm", f"{a} deg")
        ZM(d, "1.25 mm", "w5_f", "w5_f + 2.4 mm", CUT, x, y)


def j5_cap(d):
    """sensor cover"""
    ZM(d, "21 mm", "w5_f + 2.5 mm", "w5_f + 11 mm")
    ZM(d, "19.4 mm", "w5_f + 2.4 mm", "w5_f + 9.6 mm", CUT)
    for a in (100, -100):
        x, y = at("18 mm", f"{a} deg")
        ZM(d, "3 mm", "w5_f + 2.5 mm", "w5_f + 10 mm", JOIN, x, y)
        ZM(d, "1.7 mm", "w5_f + 2.5 mm", "w5_f + 11 mm", CUT, x, y)
        ZM(d, "2.9 mm", "w5_f + 4.5 mm", "w5_f + 11 mm", CUT, x, y)
    box(
        d,
        3,
        "-22 mm",
        "-15 mm",
        "-4 mm",
        "4 mm",
        M("w5_f + 5 mm"),
        M("w5_f + 2.4 mm"),
        CUT,
    )


def j5_motor(d):
    motor_(d, "0 mm", "L_m5", "L_sh5", "2 mm", "35 mm", "z_flat5")


def j5_scr(d):
    for a, r in CS5:
        x, y = at(f"{r} mm", f"{a} deg")
        cskz(d, x, y, "z5_o", 8, 1)
    cskz(d, XE5, "0 mm", "z5_o", 8, 1)
    for x in (13, -13):
        for y in ("13 mm", "-13 mm"):
            sock(d, f"-1 ul * a5_blt + {x} mm", y, "z5_m + 3.5 mm", 6, 1)
    for a in (60, -60):
        rad(d, a, "z5_a + 3.5 mm", "1.45 mm", "26.5 mm", "32 mm", JOIN)
    for x, y in ARM5:
        cskz(d, f"{x} mm", f"{y} mm", M("w5_f + 2.4 mm"), 8, -1)
    for a in (100, -100):
        x, y = at("18 mm", f"{a} deg")
        sock(d, x, y, M("w5_f + 4.5 mm"), 4, -1)


def j5_belt(d):
    poly(d, 3, HUL(5.73 + 0.6, 25.46 + 0.6), "z5_p + 0.3 mm", "z5_p + 6.3 mm")
    poly(d, 3, HUL(5.73 - 0.2, 25.46 - 0.2), "z5_p + 0.3 mm", "z5_p + 6.3 mm", CUT)


LRIB5 = rlen(7.3, 23.0, A05, MID5, 100, 0.5)
RB5 = lambda q: (
    lambda d: poly(
        d,
        3,
        uloop(7.3, 23.0, 2.6, A05, LRIB5, MID5 + q)[0],
        M("w5_r + 8 mm"),
        M("w5_r"),
    )
)
J5P = [
    ("Fork", j5_fork),
    ("Cover", j5_cover),
    ("SunPulley", j5_sunp),
    ("Planet", j5_planet),
    ("Pulley18", j5_pul),
    ("Cradle", j5_cradle),
    ("IdlerArm", j5_arm),
    ("SensorCap", j5_cap),
]
J5B = [
    ("Motor_N14", j5_motor),
    (
        "AS5600",
        lambda d: (
            box(
                d,
                3,
                "-11.65 mm",
                "11.65 mm",
                "-11.65 mm",
                "11.65 mm",
                M("w5_f + 9.3 mm"),
                M("w5_f + 7.9 mm"),
            ),
            box(
                d,
                3,
                "-2.5 mm",
                "2.5 mm",
                "-2 mm",
                "2 mm",
                M("w5_f + 7.9 mm"),
                M("w5_f + 6.4 mm"),
            ),
        ),
    ),
    ("Magnet", lambda d: ZM(d, "2 mm", "w5_e - 1.7 mm", "w5_e")),
    ("PlanetPin", lambda d: Z(d, "2 mm", "z5_g + b5 - 16 mm", "z5_g + b5")),
    ("SunPin", lambda d: Z(d, "2 mm", "z5_g - 5.5 mm", "z5_g + 4.5 mm")),
    ("Screws", j5_scr),
    ("Belt", j5_belt),
    ("Ribbon_0", RB5(0)),
    ("Ribbon_p100", RB5(100)),
    ("Ribbon_m100", RB5(-100)),
]
FN5 = lambda n: jd(5) + f"\\S5_{n}.ipt"


def j5_asm():
    D = asm(5)
    U = AC.Parameters.UserParameters
    for n, e, c in (
        ("q_in", "0 deg", "motor angle"),
        ("q_o5", "q_in * 18 / 560", "cradle against the fork = -q5"),
    ):
        U.AddByExpression(n, e, "deg").Comment = c
    fixp("Fork", FN5("Fork"))
    for n in ("Cover", "IdlerArm", "SensorCap", "AS5600", "Screws", "Belt", "Ribbon_0"):
        fixp(n, FN5(n), "Fork")
    for k, f, z in (
        ("BrgA", FN4("Brg6808"), "z5_a"),
        ("BrgSun", FN2("Brg6800"), "z5_p + 1.6 mm"),
        ("BrgIdler", FN2("Brg6800"), "-1 ul * w5_f - 5 mm"),
    ):
        place(k, f, IDENT, (0, 0, val(A, z) * 10))
        rigid(k, "Fork", IDENT, ("0 mm", "0 mm", z))
    turnp(
        "Motor_N14", FN5("Motor_N14"), "Fork", "0 deg", "-1 ul * a5_blt", "0 mm", "z5_m"
    )
    turnp("Pulley18", FN5("Pulley18"), "Fork", "q_in", "-1 ul * a5_blt", "0 mm")
    turnp("SunPulley", FN5("SunPulley"), "Fork", "q_o5 * 7")
    turnp("Cradle", FN5("Cradle"), "Fork", "q_o5")
    for n in ("Magnet", "SunPin"):
        fixp(n, FN5(n), "Cradle")
    for i in range(3):
        x, y = f"r5_p * cos( {120 * i} deg )", f"r5_p * sin( {120 * i} deg )"
        turnp(f"P_{i}", FN5("Planet"), "Cradle", "6 deg - q_o5 * 72 / 30", x, y)
        turnp(f"PlanetPin_{i}", FN5("PlanetPin"), "Cradle", "0 deg", x, y)
    finish(D)
    return D


IG5 = [
    ("Screws", "Fork"),
    ("Screws", "IdlerArm"),
    ("Screws", "Motor_N14"),
    ("PlanetPin", "Cradle"),
    ("SunPin", "Cradle"),
    ("Belt", "Pulley"),
    ("Pulley18", "Motor_N14"),
]
OR5 = [
    ["SensorCap"],
    ["AS5600"],
    ["BrgIdler"],
    ["IdlerArm"],
    ["Ribbon_0"],
    ["Cradle", "Magnet", "PlanetPin_0", "PlanetPin_1", "PlanetPin_2", "SunPin"],
    ["Motor_N14"],
    ["Fork"],
    ["BrgA"],
    ["P_0", "P_1", "P_2"],
    ["SunPulley", "Pulley18", "Belt"],
    ["BrgSun"],
    ["Cover", "Screws"],
]
TURN5 = (
    {"Cradle", "Magnet", "SunPin"}
    | {f"P_{i}" for i in range(3)}
    | {f"PlanetPin_{i}" for i in range(3)}
)
