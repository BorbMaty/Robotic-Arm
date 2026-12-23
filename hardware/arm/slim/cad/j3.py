# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""J3 elbow, detail design. Part frame: x = forearm axis, y = down, z = elbow axis (arm Y). Fixed here = forearm, turning = upper link."""

P3 = [
    ("r3_o", "36 mm", "J3 outside radius"),
    ("r3_cup", "33.7 mm", "gear cup"),
    ("d_b9", "45 mm", "6809"),
    ("D_b9", "58 mm", ""),
    ("B_b9", "7 mm", ""),
    ("L_m3", "33.1 mm", "C004, measured"),
    ("L_sh3", "20.1 mm", "C004 shaft, measured"),
    ("z3_mf", "-14 mm", "motor face"),
    ("t3_mp", "4.5 mm", "rear wall of the cup"),
    ("z3_1", "z3_mf + t3_mp + 1 mm", "planets 1"),
    ("b3_1", "6.5 mm", "stage 1, 12/30/72 m0.85"),
    ("b3_2", "15 mm", "stage 2, 12/24/60 m1"),
    ("z3_c", "z3_1 + b3_1 + 0.5 mm", "carrier 1"),
    ("z3_2", "z3_c + 4 mm + 0.5 mm", "planets 2"),
    ("z3_h", "z3_2 + b3_2 + 0.5 mm", "hub"),
    ("z3_a", "z3_h + 1.5 mm", "6809 rear"),
    ("z3_b", "z3_a + B_b9 + t_spc", "6809 front"),
    ("z3_f", "z3_b + B_b9", "plate plane"),
    ("z3_pl", "z3_f + 2.3 mm", ""),
    ("z3_g", "z3_f + 2.7 mm", "encoder gear"),
    ("z3_ch", "z3_f + 6 mm", "floor of the cable chamber"),
    ("r3_1", "17.85 mm", "stage 1 centre distance"),
    ("r3_2", "18 mm", "stage 2 centre distance"),
    ("r3_col", "15 mm", "column"),
    ("r3_ch", "34 mm", "inside of the cable chamber"),
    ("n_3g", "44 ul", ""),
    ("n_3gp", "34 ul", ""),
    ("a3_enc", "m_enc * ( n_3g + n_3gp ) / 2 ul", ""),
    ("L_pin3", "30 mm", "stage 2 dowel, 5 mm"),
    ("q_3stop", "117 deg", "hard stop each way"),
    ("x3_j4", "38 mm", "plane between J3 and the J4 body"),
    (
        "chk_3rim1",
        "r3_cup - 0.85 mm * ( 36 + 1.25 - 0.15 ) - 2 mm",
        "ring 1 rim, at least 2",
    ),
    (
        "chk_3rim2",
        "r3_cup - 1 mm * ( 30 + 1.25 - 0.15 ) - 2 mm",
        "ring 2 rim, at least 2",
    ),
    (
        "chk_3shell",
        "r3_o - r3_cup - c_slide - 2 mm",
        "shell around the cup, at least 2",
    ),
    ("chk_3tip", "z3_h - z3_mf - L_sh3 - 1 mm", "shaft tip to the hub, at least 1"),
    ("chk_3seat", "L_pin3 - b3_2 - 14 mm", "stage 2 pin seat, at least 14"),
    (
        "chk_3hub",
        "z3_f - c_pre - z3_h - ( L_pin3 - b3_2 ) - 0.2 mm",
        "pins end inside the hub",
    ),
    (
        "chk_3brd",
        "a3_enc - 23.3 mm / 2 ul - r3_col - 0.5 mm",
        "encoder board to the column, at least 0.5",
    ),
    (
        "chk_3enc",
        "360 deg - 2 ul * q_3stop * n_3g / n_3gp - 5 deg",
        "encoder unambiguous",
    ),
    ("chk_3ch", "y_link - z3_ch - 15.8 mm", "ribbon 14.3 wide + 1.5"),
]
V3 = params(P3)
print({k: v for k, v in V3.items() if k[:4] == "chk_" or k[:3] == "z3_"})
A_RNG3 = [72, 126, 180, 234, 288]
A_CUP3 = [120, 180, 240]
A_CAN3 = [90, 210, 270]
LRIB3 = None


def j3_cup(d):
    """motor wall and ring 1, printed wall down"""
    Z(d, "r3_cup", "z3_mf", "z3_c - 0.1 mm")
    int_(d, 72, 0.85, "z3_mf + t3_mp", "z3_c - 0.1 mm", -0.15)
    ZC(d, "11.2 mm", "z3_mf", "z3_mf + t3_mp")
    for i in range(4):
        x, y = at("21.92 mm", f"{45 + 90 * i} deg")
        ZC(d, "1.7 mm", "z3_mf", "z3_mf + t3_mp", x, y)
        cone(d, x, y, "3.2 mm", "z3_mf + t3_mp", "z3_mf + t3_mp - 1.7 mm")
    for a in A_CUP3:
        rad(d, a, "z3_mf + t3_mp / 2 ul", "1.25 mm", "27 mm", "34 mm")


def j3_ring2(d):
    """ring 2; the collar at its rear runs over carrier 1 and takes the screws, so planets 2 go in from the front"""
    Z(d, "r3_cup", "z3_c + 0.1 mm", "z3_h - 0.2 mm")
    int_(d, 60, 1.0, "z3_2 - 0.4 mm", "z3_h", -0.15)
    ZC(d, "23 mm", "z3_c", "z3_2")
    for a in A_RNG3:
        rad(d, a, "z3_c + 2.2 mm", "1.25 mm", "25 mm", "34 mm")


def j3_house(d):
    """barrel of the forearm: gear cup from the rear, bearings from the front, saddle for J4"""
    Z(d, "r3_o", "z3_mf - 5 mm", "y_link - 0.5 mm")
    box(d, 3, "10 mm", "x3_j4", "-30 mm", "30 mm", "z3_mf", "z3_f - 1 mm")
    for t0 in (13.5, -22.5):
        rwin(
            d,
            0,
            t0,
            t0 + 9.0,
            "z3_f - 2 mm",
            "z3_ch + 10.5 mm",
            "31 mm",
            "r3_o - 0.4 mm",
            JOIN,
        )
    ZC(d, "r3_cup + c_slide", "z3_mf - 5 mm", "z3_h")
    ZC(d, "26.5 mm", "z3_h - 0.1 mm", "z3_a")
    ZC(d, "D_b9 / 2 ul + c_brg", "z3_a", "z3_ch")
    f = ZC(d, "r3_ch", "z3_ch", "y_link")
    for t0 in (13.5, -22.5):
        rwin(
            d,
            0,
            t0,
            t0 + 9.0,
            "z3_ch - 1 mm",
            "z3_ch + 10.5 mm",
            "31 mm",
            "r3_o - 0.4 mm",
            JOIN,
        )
    rwin(
        d,
        0,
        -13.2,
        13.2,
        "z3_g - 0.4 mm",
        "z3_ch + 11 mm",
        "24 mm",
        "x3_j4 + 1 mm",
        CUT,
    )
    for t in (-18.0, 18.0):
        rad(d, 0, "z3_ch + 5.5 mm", "1.25 mm", "28 mm", "37 mm", CUT, t)
    for a in A_RNG3:
        rcsk(d, a, "z3_c + 2.2 mm", "r3_o", "33 mm")
    for a in A_CUP3:
        rcsk(d, a, "z3_mf + t3_mp / 2 ul", "r3_o", "33 mm")
    for a in A_CAN3:
        rcsk(d, a, "z3_mf - 2.6 mm", "r3_o", "33 mm")
    for a in (43, -43):
        rcsk(d, a, "z3_f + 2.9 mm", "r3_o", "28 mm")
    for a in (135, -135):
        rad(d, a, "z3_f + 1.7 mm", "1.25 mm", "28 mm", "37 mm")
    for y in ("24 mm", "-24 mm"):
        for z in ("8 mm", "-8 mm"):
            cyl(d, 1, y, z, "2 mm", "x3_j4 - 6 mm", "x3_j4", CUT)
    cyl(d, 1, "0 mm", "26.5 mm", "2 mm", "x3_j4 - 6 mm", "x3_j4", CUT)
    box(d, 3, "27 mm", "31.5 mm", "-29 mm", "-22.8 mm", "z3_mf", "z3_f", CUT)
    cyl(
        d, 2, "24.2 mm", "13 mm", "1.25 mm", "-31 mm", "-24 mm", CUT
    )  # screw of the wire hood (J4)
    # cable: tie at -58 deg, wire window at -44
    rwin(d, -61, -1.8, 1.8, "y_link - 1.8 mm", "y_link", "33 mm", "37 mm")
    rwin(d, -61, -1.8, 1.8, "z3_ch - 0.4 mm", "z3_ch + 1.3 mm", "33 mm", "37 mm")
    rwin(d, -61, -1.8, 1.8, "z3_ch - 0.4 mm", "y_link", "35.2 mm", "37 mm")
    rwin(d, -46, -4, 4, "z3_ch + 0.8 mm", "y_link - 1.2 mm", "28 mm", "38 mm")


def j3_can(d):
    zr = "z3_mf - L_m3 - 5 mm"
    Z(d, "r3_o", zr, "z3_mf - 5.05 mm")
    Z(d, "r3_cup", "z3_mf - 5.1 mm", "z3_mf - 0.3 mm")
    ZC(d, "30.5 mm", "z3_mf - 8 mm", "z3_mf")
    ZC(d, "33.5 mm", f"{zr} + 2.5 mm", "z3_mf - 11 mm")
    cone(d, "0 mm", "0 mm", "33.5 mm", "z3_mf - 11 mm", "z3_mf - 8 mm")
    for a in A_CAN3:
        rad(d, a, "z3_mf - 2.6 mm", "1.25 mm", "30 mm", "34 mm")
    for i in range(12):
        rwin(d, 30 * i, -3, 3, "z3_mf - L_m3 + 4 mm", "z3_mf - 14 mm", "32 mm", "37 mm")
    f = box(d, 3, "9 mm", "27 mm", "-2 mm", "2 mm", zr, f"{zr} + 2.5 mm", CUT)
    patt(d, f, 6)
    box(
        d, 3, "26 mm", "37 mm", "-24 mm", "-16 mm", "z3_mf - 14 mm", "z3_mf - 5 mm", CUT
    )


def j3_spacer(d):
    Z(d, "29 mm - c_slide", "z3_a + B_b9", "z3_b")
    ZC(d, "27.2 mm", "z3_a + B_b9", "z3_b")


def j3_stop(d):
    sec(d, 24.7, 28.9, 32, 54, "z3_f + 0.1 mm", "z3_ch - 0.3 mm")
    rad(d, 43, "z3_f + 2.9 mm", "1.25 mm", "24 mm", "30 mm")


def j3_sun(d):
    Z(d, "4.4 mm", "z3_mf + 2.2 mm", "z3_1")
    ext(d, 12, 0.85, "z3_1", "z3_1 + b3_1", 0.15)
    dbore(d, "z3_mf + 2.2 mm", "z3_1 + b3_1")


def j3_p1(d):
    ext(d, 30, 0.85, "z3_1", "z3_1 + b3_1", -0.15)
    ZC(d, "2 mm + c_pin", "z3_1", "z3_1 + b3_1")


def j3_p2(d):
    ext(d, 24, 1.0, "z3_2", "z3_2 + b3_2", -0.15)
    ZC(d, "2.5 mm + c_pin", "z3_2", "z3_2 + b3_2")


def j3_c1(d):
    Z(d, "22 mm", "z3_c", "z3_c + 4 mm")
    ext(d, 12, 1.0, "z3_c + 4 mm", "z3_2 + b3_2", 0.15)
    ZC(d, "2.7 mm", "z3_c", "z3_2 + b3_2")
    P(d, "r3_1", "0 deg", "2 mm - c_press / 2 ul", "z3_c", "z3_c + 4 mm", 3)


def j3_hub(d):
    Z(d, "24 mm", "z3_h", "z3_a")
    Z(d, "d_b9 / 2 ul", "z3_a", "z3_f - c_pre")
    ZC(d, "5.5 mm", "z3_h", "z3_f")
    P(
        d,
        "r3_2",
        "0 deg",
        "2.5 mm - c_press / 2 ul",
        "z3_h",
        "z3_h + L_pin3 - b3_2 + 0.1 mm",
        3,
    )
    P(d, "10.5 mm", "60 deg", "2 mm", "z3_f - c_pre - 6 mm", "z3_f", 3)
    P(d, "10.5 mm", "60 deg", "1.7 mm", "z3_f - 12 mm", "z3_f", 3)
    P(
        d,
        "10.5 mm",
        "0 deg",
        "2.5 mm - c_press / 2 ul",
        "z3_f - c_pre - 8 mm",
        "z3_f",
        3,
    )
    P(d, "19 mm", "60 deg", "2 mm", "z3_f - c_pre - 6 mm", "z3_f", 3)


def j3_out(d):
    z = "z3_g + b_eg"
    Z(d, "24.3 mm", "z3_f", "z3_pl")
    Z(d, "14.3 mm", "z3_pl", "z3_g")
    ext(d, 44, 0.7, "z3_g", z)
    Z(d, "r3_col", z, "z2_col")
    sec(d, 24.0, 27.3, -9, 9, "z3_f + 0.4 mm", "z3_ch - 0.9 mm")
    ZC(d, "5.5 mm", "z3_f", "z2_col")
    P(d, "10.5 mm", "60 deg", "1.7 mm", "z3_f", "z2_col", 3)
    P(d, "10.5 mm", "0 deg", "2.52 mm", "z3_f", "z3_f + 8.5 mm", 3)
    P(d, "10.5 mm", "0 deg", "2.5 mm - c_press / 2 ul", "z2_col - 6.2 mm", "z2_col", 3)
    for i in range(3):
        x, y = at("19 mm", f"{60 + 120 * i} deg")
        ZC(d, "1.7 mm", "z3_f", "z3_pl", x, y)
        cone(d, x, y, "3.2 mm", "z3_pl", "z3_pl - 1.7 mm")
    x, y = at("12.4 mm", "30 deg")
    ZC(d, "1.6 mm", "z3_ch + 0.4 mm", "z2_col", x, y)
    rwin(d, 30, -1.6, 1.6, "z3_ch + 0.4 mm", "z3_ch + 2 mm", "12.4 mm", "16 mm")


def j3_epin(d):
    c = "z3_g + b_eg"
    ext(d, 34, 0.7, "z3_g + 0.1 mm", f"{c} - 0.1 mm")
    Z(d, "6.5 mm", f"{c} - 0.1 mm", "z3_ch + 0.4 mm")
    Z(d, "d_b0 / 2 ul", "z3_ch + 0.4 mm", "z3_ch + 5.6 mm")
    ZC(d, "2.05 mm", "z3_ch + 3.9 mm", "z3_ch + 5.6 mm")


def emount(o, ch, g, w, ri, bump):
    """encoder mount; origin on the pinion axis, +x outwards; o = flange plane, w = half window, ri = inner end, bump = outer face"""

    def f(d):
        t = f"{ch} + 10.7 mm"
        b = f"{ch} + 0.3 mm"
        ws = f"{w - 0.1} mm"
        mw = f"-{w - 0.1} mm"
        hw = f"{w + 9.2:.1f} mm"
        mh = f"-{w + 9.2:.1f} mm"
        box(d, 3, f"-{ri} mm", f"{bump - 0.8} mm", mw, ws, b, t)
        box(d, 3, o, f"{o} + 3 mm", mh, hw, b, t)
        box(d, 3, f"{o} + 0.5 mm", f"{bump} mm", mw, ws, f"{g} - 0.2 mm", b)
        ZC(d, f"{w - 0.4} mm", f"{g} - 0.3 mm", b)
        ZC(d, "D_b0 / 2 ul + c_brg", b, f"{ch} + 5.4 mm")
        ZC(d, "8 mm", f"{ch} + 5 mm", f"{ch} + 6.5 mm")
        box(
            d,
            3,
            f"-{ri + 0.1} mm",
            "11.8 mm",
            "-11.8 mm",
            "11.8 mm",
            f"{ch} + 6.4 mm",
            t,
            CUT,
        )
        for x in ("8 mm", "-8 mm"):
            for y in ("8 mm", "-8 mm"):
                Z(d, "2.7 mm", f"{ch} + 6.2 mm", f"{ch} + 8.1 mm", x=x, y=y)
                ZC(d, "1.25 mm", f"{ch} + 4.5 mm", f"{ch} + 8.1 mm", x, y)
        for y in (f"{w + 4.7:.1f} mm", f"-{w + 4.7:.1f} mm"):
            cyl(d, 1, y, f"{ch} + 5.5 mm", "1.7 mm", f"{o} - 1 mm", f"{o} + 4 mm", CUT)
            cyl(d, 1, y, f"{ch} + 5.5 mm", "3.1 mm", f"{o} + 2 mm", f"{o} + 4 mm", CUT)
        box(d, 3, "10 mm", "16 mm", "-6 mm", "6 mm", f"{ch} + 7 mm", t, CUT)

    return f


def j3_eshim(d):
    o = "r3_o - a3_enc"
    for y in ("13.6 mm", "-22.5 mm"):
        box(
            d,
            3,
            f"{o} - 0.4 mm",
            o,
            y,
            f"{y} + 8.9 mm",
            "z3_ch + 0.8 mm",
            "z3_ch + 10.2 mm",
        )
    for y in ("18 mm", "-18 mm"):
        cyl(d, 1, y, "z3_ch + 5.5 mm", "1.7 mm", f"{o} - 1 mm", f"{o} + 1 mm", CUT)


def j3_motor(d):
    motor_(d, "z3_mf", "L_m3", "L_sh3", "1.7 mm")


def board(ch):
    return lambda d: (
        box(
            d,
            3,
            "-11.65 mm",
            "11.65 mm",
            "-11.65 mm",
            "11.65 mm",
            f"{ch} + 8.1 mm",
            f"{ch} + 9.5 mm",
        ),
        box(
            d,
            3,
            "-2.5 mm",
            "2.5 mm",
            "-2 mm",
            "2 mm",
            f"{ch} + 6.6 mm",
            f"{ch} + 8.1 mm",
        ),
    )


def j3_pin1(d):
    Z(d, "2 mm", "z3_c + 4 mm - 10 mm", "z3_c + 4 mm")


def j3_pin2(d):
    Z(d, "2.5 mm", "z3_h - b3_2", "z3_h - b3_2 + L_pin3")


def j3_dowels(d):
    P(d, "10.5 mm", "0 deg", "2.5 mm", "z3_f - 8 mm", "z3_f + 8 mm", 3, JOIN)
    P(d, "10.5 mm", "0 deg", "2.5 mm", "z2_col - 6 mm", "z2_col + 6 mm", 3, JOIN)


def j3_scr_fix(d):
    for i in range(4):
        x, y = at("21.92 mm", f"{45 + 90 * i} deg")
        cskz(d, x, y, "z3_mf + t3_mp", 8, 1)
    for a in A_RNG3:
        cskr(d, a, "z3_c + 2.2 mm", "r3_o", 10)
    for a in A_CUP3:
        cskr(d, a, "z3_mf + t3_mp / 2 ul", "r3_o", 8)
    for a in A_CAN3:
        cskr(d, a, "z3_mf - 2.6 mm", "r3_o", 6)
    for a in (43, -43):
        cskr(d, a, "z3_f + 2.9 mm", "r3_o", 10)
    for a in (135, -135):
        rad(d, a, "z3_f + 1.7 mm", "1.45 mm", "27.5 mm", "r3_o - 0.5 mm", JOIN)
    for t in (-18.0, 18.0):
        rad(d, 0, "z3_ch + 5.5 mm", "1.45 mm", "29 mm", "38 mm", JOIN, t)
        rad(d, 0, "z3_ch + 5.5 mm", "2.75 mm", "38 mm", "39.6 mm", JOIN, t)


def j3_scr_out(d):
    for i in range(3):
        x, y = at("19 mm", f"{60 + 120 * i} deg")
        cskz(d, x, y, "z3_pl", 8, 1)
        x, y = at("10.5 mm", f"{60 + 120 * i} deg")
        sock(d, x, y, "z2_col + 6 mm", 35, 1)


def ribbon(ri, ro, a0, L, a1, z0, w):
    return lambda d: poly(d, 3, uloop(ri, ro, 2.6, a0, L, a1)[0], z0, f"{z0} + {w} mm")


def rlen(ri, ro, a0, mid, span, spare=5):
    """ribbon length so that the inner strand still has `spare` deg left at the far end"""
    r1, r0 = ri + 1.3, ro - 1.3
    aL = mid - span - spare
    return (
        r0 * math.radians(a0 - aL) + math.pi * (r0 - r1) / 2 + r1 * math.radians(spare)
    )


LRIB3 = rlen(15.3, 33.7, -69, -180, 117, 0.5)
RB3 = lambda q: ribbon(15.3, 33.7, -69, LRIB3, -180 + q, "z3_ch + 1 mm", 14.3)
J3P = [
    ("Housing", j3_house),
    ("GearCup", j3_cup),
    ("Ring2", j3_ring2),
    ("Can", j3_can),
    ("Spacer", j3_spacer),
    ("StopBlock", j3_stop),
    ("Sun", j3_sun),
    ("Planet1", j3_p1),
    ("Planet2", j3_p2),
    ("Carrier1", j3_c1),
    ("Hub", j3_hub),
    ("OutPlate", j3_out),
    ("EncPinion", j3_epin),
    ("EncMount", emount("r3_o - a3_enc", "z3_ch", "z3_g", 13.2, 11.9, 14.2)),
    ("EncShim", j3_eshim),
]
J3B = [
    ("Motor_C004", j3_motor),
    ("Brg6809", brg("d_b9", "D_b9", "B_b9")),
    ("AS5600", board("z3_ch")),
    ("Magnet", lambda d: Z(d, "2 mm", "z3_ch + 3.9 mm", "z3_ch + 5.6 mm")),
    ("PlanetPin1", j3_pin1),
    ("PlanetPin2", j3_pin2),
    ("Dowels", j3_dowels),
    ("ScrewsFixed", j3_scr_fix),
    ("ScrewsOut", j3_scr_out),
    ("Ribbon_0", RB3(0)),
    ("Ribbon_p117", RB3(117)),
    ("Ribbon_m117", RB3(-117)),
]
FN3 = lambda n: jd(3) + f"\\S3_{n}.ipt"


def j3_asm():
    D = asm(3)
    U = AC.Parameters.UserParameters
    for n, e, c in (
        ("q_in", "0 deg", "motor angle"),
        ("q_c3", "q_in / 7", "carrier 1"),
        (
            "q_o3",
            "q_in / 42",
            "output against the forearm; the upper link points to 180 deg + q_o3",
        ),
    ):
        U.AddByExpression(n, e, "deg").Comment = c
    fixp("Housing", FN3("Housing"))
    for n in (
        "GearCup",
        "Ring2",
        "Can",
        "Spacer",
        "StopBlock",
        "Motor_C004",
        "ScrewsFixed",
    ):
        fixp(n, FN3(n), "Housing")
    place(
        "StopBlockB",
        FN3("StopBlock"),
        ((1, 0, 0), (0, -1, 0), (0, 0, -1)),
        (0, 0, 2 * val(A, "z3_f + 2.9 mm") * 10),
    )
    rigid(
        "StopBlockB",
        "Housing",
        ((1, 0, 0), (0, -1, 0), (0, 0, -1)),
        ("0 mm", "0 mm", "2 ul * ( z3_f + 2.9 mm )"),
    )
    for k, z in (("BrgA", "z3_a"), ("BrgB", "z3_b")):
        place(k, FN3("Brg6809"), IDENT, (0, 0, val(A, z) * 10))
        rigid(k, "Housing", IDENT, ("0 mm", "0 mm", z))
    turnp("Sun", FN3("Sun"), "Housing", "q_in")
    turnp("Carrier1", FN3("Carrier1"), "Housing", "q_c3")
    turnp("Hub", FN3("Hub"), "Housing", "q_o3 + 180 deg")
    for n in ("OutPlate", "Dowels", "ScrewsOut"):
        fixp(n, FN3(n), "Hub")
    for i in range(3):
        for st, le, r, e in (
            (1, "Carrier1", "r3_1", "6 deg - q_c3 * 72 / 30"),
            (2, "Hub", "r3_2", "( 7.5 deg - ( q_o3 + 180 deg ) * 60 / 24 )"),
        ):
            x, y = f"{r} * cos( {120 * i} deg )", f"{r} * sin( {120 * i} deg )"
            turnp(f"P{st}_{i}", FN3(f"Planet{st}"), le, e, x, y)
            turnp(f"PlanetPin{st}_{i}", FN3(f"PlanetPin{st}"), le, "0 deg", x, y)
    for n in ("EncMount", "AS5600"):
        turnp(n, FN3(n), "Housing", "0 deg", "a3_enc", "0 mm")
    turnp(
        "BrgEnc", FN2("Brg6800"), "Housing", "0 deg", "a3_enc", "0 mm", "z3_ch + 0.4 mm"
    )
    turnp("EncPinion", FN3("EncPinion"), "Housing", ENC3, "a3_enc", "0 mm")
    fixp("Magnet", FN3("Magnet"), "EncPinion")
    fixp("EncShim", FN3("EncShim"), "EncMount")
    fixp("Ribbon_0", FN3("Ribbon_0"), "Housing")
    finish(D)
    return D


# contact direction 0 deg: a tooth of the output gear at 180 deg + q (44 teeth: also one at 0), so the pinion needs a space at 180 deg; 34 teeth put a tooth there
ENC3 = "180 deg / n_3gp - q_o3 * n_3g / n_3gp"
IG3 = [
    ("Ring2", "ScrewsFixed"),
    ("GearCup", "ScrewsFixed"),
    ("ScrewsFixed", "Can"),
    ("ScrewsFixed", "Housing"),
    ("ScrewsFixed", "StopBlock"),
    ("ScrewsFixed", "Motor_C004"),
    ("Sun", "Motor_C004"),
    ("PlanetPin1", "Carrier1"),
    ("PlanetPin2", "Hub"),
    ("Dowels", "Hub"),
    ("Dowels", "OutPlate"),
]
