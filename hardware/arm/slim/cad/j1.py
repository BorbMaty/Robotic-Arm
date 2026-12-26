# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""J1 base, detail design. Part frame: arm axes with the origin on the shoulder axis: x forward, z up. Fixed = foot and housing, turning = turret; output turns by +q1."""

P1 = [
    ("r1_o", "50 mm", "J1 outside radius"),
    ("R1_ring", "38 mm", "ring pin circle"),
    ("E1", "1.9 mm", "eccentricity"),
    ("R1_out", "20.5 mm", "output pin circle"),
    ("d_b10", "50 mm", "6810"),
    ("D_b10", "65 mm", ""),
    ("B_b10", "7 mm", ""),
    ("z1_tt", "-48.5 mm", "top of the turret plate = underside of the J2 foot"),
    ("t_tur", "6 mm", "turret plate"),
    ("z1_col", "z1_tt - t_tur", "top of the column"),
    ("h1_ch", "33 mm", "plate plane to column top: encoder, then ribbon"),
    ("z1_f", "z1_col - h1_ch", "plate plane"),
    ("t1_spc", "4 mm", "ring between the outer rings"),
    ("z1_b2", "z1_f - B_b10", "upper 6810"),
    ("z1_a", "z1_b2 - t1_spc - B_b10", "lower 6810"),
    ("z1_h", "z1_a - 2.7 mm", "hub"),
    ("z1_d2", "z1_h - c_ax - b2_d", "disc 2"),
    ("z1_d1", "z1_d2 - 0.5 mm - b2_d", "disc 1"),
    ("z1_mf", "z1_d1 - 9.2 mm", "motor face"),
    ("t1_mp", "4.7 mm", "motor plate"),
    ("z1_mp", "z1_mf + t1_mp", ""),
    ("z1_g", "z1_f + 2.7 mm", "encoder gear"),
    ("z1_ch", "z1_f + 6 mm", "floor of the encoder pocket"),
    ("z1_rib", "z1_f + 17.2 mm", "ribbon, lower edge"),
    ("z1_0", "z1_mf - L_m2 - 5 mm", "table"),
    ("r1_foot", "75 mm", ""),
    ("r1_ch", "47 mm", "inside of the chamber"),
    ("m1_enc", "0.6 mm", ""),
    ("n_1g", "58 ul", ""),
    ("n_1gp", "51 ul", ""),
    ("a1_enc", "m1_enc * ( n_1g + n_1gp ) / 2 ul", ""),
    ("q_1stop", "153 deg", "hard stop each way"),
    ("L_ring1", "22 mm", ""),
    (
        "chk_1tip",
        "z1_h - z1_mf - L_sh2 - 1 mm",
        "shaft tip to the hub bearing, at least 1",
    ),
    (
        "chk_1rib",
        "z1_col - 0.5 mm - z1_rib - 14.3 mm - 0.5 mm",
        "ribbon 14.3 high under the turret",
    ),
    (
        "chk_1enc",
        "360 deg - 2 ul * q_1stop * n_1g / n_1gp - 5 deg",
        "encoder unambiguous",
    ),
    (
        "chk_1brd",
        "a1_enc - 23.3 mm / 2 ul - r2_col - 0.5 mm",
        "encoder board to the column",
    ),
    (
        "chk_1wall",
        "r1_o - ( R1_ring - d_ring / 2 ul + 2 ul * E1 ) - 4 mm",
        "wall outside the discs",
    ),
    (
        "chk_1web",
        "R1_out - D_b3 / 2 ul - d_ring / 2 ul - E1 - c_fit / 2 ul - 2.5 mm",
        "disc web to the bearing, at least 2.5",
    ),
    (
        "chk_1hub",
        "d_b10 / 2 ul - R1_out - d_ring / 2 ul - 1.8 mm",
        "hub wall outside the pin seats",
    ),
]
V1 = params(P1)
print({k: v for k, v in V1.items() if k[:5] == "chk_1" or k[:3] == "z1_"})
ENC1 = 125
DUCT = 60
A_S1 = [0, 100, 150, 210, 270, 315]  # joint screws, clear of the cable duct
STOP1 = (-75, -45)  # two radial M3x20: hard stop and upper bearing retainer in one


def j1_foot(d):
    """motor bay and foot, printed on the foot"""
    Z(d, "r1_foot", "z1_0", "z1_0 + 5 mm")
    Z(d, "r1_o", "z1_0", "z1_mf")
    ZC(d, "r1_o - 3 mm", "z1_0", "z1_mf")
    for a in A_S1:
        x, y = at("45.5 mm", f"{a} deg")
        Z(d, "4.4 mm", "z1_0", "z1_mf", x=x, y=y)
        ZC(d, "3.2 mm", "z1_0", "z1_mf - 8 mm", x, y)
        ZC(d, "1.7 mm", "z1_0", "z1_mf", x, y)
    for i in range(8):
        x, y = at("67 mm", f"{22.5 + 45 * i} deg")
        ZC(d, "1.7 mm", "z1_0", "z1_0 + 5 mm", x, y)
        cone(d, x, y, "3.2 mm", "z1_0 + 5 mm", "z1_0 + 3.3 mm")
    for a in (180, 240, 300):
        rwin(d, a, -9, 9, "z1_0 + 9 mm", "z1_mf - 12 mm", "44 mm", "52 mm")


def j1_mplate(d):
    """motor plate, clamped between foot and housing; carries the lower eccentric bearing and the lower ends of the ring pins"""
    Z(d, "r1_o", "z1_mf", "z1_mp")
    Z(d, "13.5 mm", "z1_mp", "z1_mf + 8.5 mm")
    ZC(d, "11.2 mm", "z1_mf", "z1_mf + 2.2 mm")
    ZC(d, "9 mm", "z1_mf", "z1_mf + 9 mm")
    ZC(d, "D_b1 / 2 ul + c_brg", "z1_mf + 3.4 mm", "z1_mf + 9 mm")
    for i in range(4):
        x, y = at("21.92 mm", f"{45 + 90 * i} deg")
        ZC(d, "1.7 mm", "z1_mf", "z1_mp", x, y)
        cone(d, x, y, "3.2 mm", "z1_mp", "z1_mp - 1.7 mm")
    P(d, "R1_ring", "0 deg", "d_ring / 2 ul + 0.05 mm", "z1_mp - 2.3 mm", "z1_mp", 12)
    for a in A_S1:
        x, y = at("45.5 mm", f"{a} deg")
        ZC(d, "1.7 mm", "z1_mf", "z1_mp", x, y)
    for a in (125, 240):
        x, y = at("45.5 mm", f"{a} deg")
        ZC(d, "1.7 mm", "z1_mf", "z1_mp", x, y)
        cone(d, x, y, "3.2 mm", "z1_mf", "z1_mf + 1.7 mm")
    rwin(d, DUCT, -11, 11, "z1_mf", "z1_mp", "43.2 mm", "48 mm")


def j1_house(d):
    Z(d, "r1_o", "z1_mp", "z1_col - 0.5 mm")
    w0 = 16.8
    for t0 in (w0, -w0 - 9):
        rwin(
            d,
            ENC1,
            t0,
            t0 + 9.0,
            "z1_f - 1 mm",
            "z1_ch + 10.5 mm",
            "40 mm",
            "r1_o - 2.4 mm",
            JOIN,
        )
    ZC(d, "R1_ring - d_ring / 2 ul + 2 ul * E1 + 0.3 mm", "z1_mp", "z1_h + 0.2 mm")
    ZC(d, "30 mm", "z1_h", "z1_a")
    ZC(d, "D_b10 / 2 ul + c_brg", "z1_a", "z1_ch")
    ZC(d, "r1_ch", "z1_ch", "z1_col")
    for t0 in (w0, -w0 - 9):
        rwin(
            d,
            ENC1,
            t0,
            t0 + 9.0,
            "z1_ch - 1 mm",
            "z1_ch + 10.5 mm",
            "40 mm",
            "r1_o - 2.4 mm",
            JOIN,
        )
    rwin(
        d,
        ENC1,
        -w0 + 0.1,
        w0 - 0.1,
        "z1_g - 0.4 mm",
        "z1_ch + 11 mm",
        "24 mm",
        "55 mm",
        CUT,
    )
    for s in (-1, 1):
        rad(d, ENC1, "z1_ch + 5.5 mm", "1.25 mm", "39 mm", "50 mm", CUT, s * (w0 + 4.6))
    P(
        d,
        "R1_ring",
        "0 deg",
        "d_ring / 2 ul - c_press / 2 ul",
        "z1_mp",
        "z1_mp - 2.2 mm + L_ring1 + 0.1 mm",
        12,
    )
    for a in A_S1:
        x, y = at("45.5 mm", f"{a} deg")
        ZC(d, "2 mm", "z1_mp", "z1_mp + 6 mm", x, y)
        ZC(d, "1.7 mm", "z1_mp", "z1_mp + 10 mm", x, y)
    for a in (125, 240):
        x, y = at("45.5 mm", f"{a} deg")
        ZC(d, "1.25 mm", "z1_mp", "z1_mp + 6 mm", x, y)
    rwin(d, DUCT, -11, 11, "z1_mp", "z1_rib + 0.5 mm", "43.2 mm", "48 mm")
    rwin(d, DUCT, -11, 11, "z1_ch", "z1_col - 3 mm", "43.2 mm", "48 mm")
    for a in STOP1:
        rcsk(d, a, "z1_f + 1.6 mm", "r1_o", "42 mm")
        rad(d, a, "z1_f + 1.6 mm", "1.25 mm", "31 mm", "43 mm")
    # tie notches for the ribbon
    rwin(d, 43, -1.8, 1.8, "z1_col - 2.4 mm", "z1_col", "45 mm", "51 mm")
    rwin(d, 43, -1.8, 1.8, "z1_rib - 2 mm", "z1_rib - 0.2 mm", "45 mm", "51 mm")
    rwin(d, 43, -1.8, 1.8, "z1_rib - 2 mm", "z1_col", "48.8 mm", "51 mm")


def j1_spacer(d):
    Z(d, "D_b10 / 2 ul - c_slide", "z1_a + B_b10", "z1_b2")
    ZC(d, "30 mm", "z1_a + B_b10", "z1_b2")


def j1_ecc(d):
    f1 = "z1_d1 + b2_d + 0.25 mm - 0.5 mm"
    f2 = "z1_d1 + b2_d + 0.25 mm + 0.5 mm"
    Z(d, "d_b1 / 2 ul", "z1_mf + 2.6 mm", "z1_h + B_b1 - 0.1 mm")
    Z(d, "d_b3 / 2 ul", "z1_mf + 8.7 mm", f1, x="E1")
    Z(d, "9.4 mm", f1, f2)
    Z(d, "d_b3 / 2 ul", f2, "z1_h - 0.3 mm", x="-1 ul * E1")
    dbore(d, "z1_mf + 2.6 mm", "z1_mf + L_sh2 + 0.8 mm")


def j1_disc(d):
    spl(d, cyc_pts(38.0, 1.9, 12, 2.5, FIT["c_mesh"]), "z1_d1", "z1_d1 + b2_d")
    ZC(d, "11.5 mm", "z1_d1", "z1_d1 + b2_d")
    ZC(d, "D_b3 / 2 ul + c_brg", "z1_d1 + 0.75 mm", "z1_d1 + b2_d")
    P(
        d,
        "R1_out",
        "0 deg",
        "d_ring / 2 ul + E1 + c_fit / 2 ul",
        "z1_d1",
        "z1_d1 + b2_d",
        6,
    )


def j1_hub(d):
    Z(d, "27 mm", "z1_h", "z1_a")
    Z(d, "d_b10 / 2 ul", "z1_a", "z1_f - c_pre")
    ZC(d, "9 mm", "z1_h", "z1_f")
    ZC(d, "D_b1 / 2 ul + c_brg", "z1_h", "z1_h + B_b1")
    P(
        d,
        "R1_out",
        "0 deg",
        "d_ring / 2 ul - c_press / 2 ul",
        "z1_h",
        "z1_h + 13.1 mm",
        6,
    )
    P(d, "22 mm", "30 deg", "1.25 mm", "z1_f - c_pre - 8 mm", "z1_f", 3)
    P(d, "13 mm", "30 deg", "2 mm", "z1_f - c_pre - 6 mm", "z1_f", 6)
    P(d, "13 mm", "30 deg", "1.7 mm", "z1_f - 12 mm", "z1_f", 6)
    P(
        d,
        "13 mm",
        "60 deg",
        "d_ring / 2 ul - c_press / 2 ul",
        "z1_f - c_pre - 8 mm",
        "z1_f",
        3,
    )


def j1_out(d):
    z = "z1_g + b_eg"
    Z(d, "27.5 mm", "z1_f", "z1_f + 2.3 mm")
    Z(d, "16.5 mm", "z1_f", "z1_g")
    ext(d, 58, 0.6, "z1_g", z)
    Z(d, "16.5 mm", z, f"{z} + 0.4 mm")
    cone(d, "0 mm", "0 mm", "r2_col", "z1_ch + 3.1 mm", "z1_ch - 0.4 mm", JOIN)
    Z(d, "r2_col", "z1_ch + 3.1 mm", "z1_col")
    sec(
        d, 27.0, 31.9, 240 - 9, 240 + 9, "z1_f + 0.4 mm", "z1_f + 2.3 mm"
    )  # at 120 deg when q1 = 0, opposite the stop screws
    ZC(d, "9 mm", "z1_f", "z1_col")
    P(d, "13 mm", "30 deg", "1.7 mm", "z1_f", "z1_col", 6)
    P(d, "13 mm", "60 deg", "2.52 mm", "z1_f", "z1_f + 8.5 mm", 3)
    P(d, "13 mm", "60 deg", "2.5 mm - c_press / 2 ul", "z1_col - 6.2 mm", "z1_col", 3)
    for i in range(3):
        x, y = at("22 mm", f"{30 + 120 * i} deg")
        ZC(d, "1.7 mm", "z1_f", "z1_f + 2.3 mm", x, y)
        cone(d, x, y, "3.2 mm", "z1_f + 2.3 mm", "z1_f + 0.6 mm")
    x, y = at("17 mm", "0 deg")
    ZC(d, "1.9 mm", "z1_rib - 1.6 mm", "z1_col", x, y)
    rwin(d, 0, -1.9, 1.9, "z1_rib - 1.6 mm", "z1_rib", "17 mm", "21 mm")


A_T = (
    -120
)  # turret frame: hub pattern and cable anchor of the column point this way at q1 = 0


def j1_turret(d):
    """plate that carries J2; lies on the column, J2 is screwed on from above"""
    Z(d, "r1_o", "z1_col", "z1_tt")
    box(d, 3, "-46 mm", "46 mm", "-13 mm", "32.5 mm", "z1_col", "z1_tt")
    ZC(
        d, "9 mm", "z1_col", "z1_tt"
    )  # corners under the J2 foot, so that its outer inserts have a wall
    for i in range(6):
        x, y = at("13 mm", f"{A_T + 30 + 60 * i} deg")
        ZC(d, "1.7 mm", "z1_col", "z1_tt", x, y)
        ZC(d, "3.1 mm", "z1_col + 2.5 mm", "z1_tt", x, y)
    for i in range(3):
        x, y = at("13 mm", f"{A_T + 60 + 120 * i} deg")
        ZC(d, "2.52 mm", "z1_col", "z1_tt - 0.2 mm", x, y)
    x, y = at("17 mm", f"{A_T} deg")
    ZC(d, "1.9 mm", "z1_col", "z1_tt", x, y)
    sec(d, 20.6, 33, A_T + 12, A_T + 72, "z1_col", "z1_tt", CUT)
    for x in ("40 mm", "-40 mm"):
        for y in ("-7 mm", "10 mm", "26.5 mm"):
            ZC(d, "2 mm", "z1_tt - 5.5 mm", "z1_tt", x, y)


def j1_epin(d):
    c = "z1_g + b_eg"
    ext(d, 51, 0.6, "z1_g + 0.1 mm", f"{c} - 0.1 mm")
    Z(d, "6.5 mm", f"{c} - 0.1 mm", "z1_ch + 0.4 mm")
    Z(d, "d_b0 / 2 ul", "z1_ch + 0.4 mm", "z1_ch + 5.6 mm")
    ZC(d, "2.05 mm", "z1_ch + 3.9 mm", "z1_ch + 5.6 mm")


def j1_eshim(d):
    o = "r1_o - 2 mm - a1_enc"
    for y in ("17 mm", "-25.8 mm"):
        box(
            d,
            3,
            f"{o} - 0.4 mm",
            o,
            y,
            f"{y} + 8.8 mm",
            "z1_ch + 0.8 mm",
            "z1_ch + 10.2 mm",
        )
    for y in ("21.4 mm", "-21.4 mm"):
        cyl(d, 1, y, "z1_ch + 5.5 mm", "1.7 mm", f"{o} - 1 mm", f"{o} + 1 mm", CUT)


def j1_motor(d):
    motor_(d, "z1_mf", "L_m2", "L_sh2", "1.9 mm")


def j1_scr_fix(d):
    for i in range(4):
        x, y = at("21.92 mm", f"{45 + 90 * i} deg")
        cskz(d, x, y, "z1_mp", 8, 1)
    for a in A_S1:
        x, y = at("45.5 mm", f"{a} deg")
        sock(d, x, y, "z1_mf - 8 mm", 20, -1)
    for a in (125, 240):
        x, y = at("45.5 mm", f"{a} deg")
        cskz(d, x, y, "z1_mf", 10, -1)
    for a in STOP1:
        cskr(d, a, "z1_f + 1.6 mm", "r1_o", 20)
    for t in (-21.4, 21.4):
        rad(d, ENC1, "z1_ch + 5.5 mm", "1.45 mm", "42 mm", "50 mm", JOIN, t)
        rad(d, ENC1, "z1_ch + 5.5 mm", "2.75 mm", "50.1 mm", "51.7 mm", JOIN, t)


def j1_scr_out(d):
    for i in range(3):
        x, y = at("22 mm", f"{30 + 120 * i} deg")
        cskz(d, x, y, "z1_f + 2.3 mm", 8, 1)
    for i in range(6):
        x, y = at("13 mm", f"{30 + 60 * i} deg")
        sock(d, x, y, "z1_col + 2.5 mm", 40, 1)


def j1_dowels(d):
    P(d, "13 mm", "60 deg", "2.5 mm", "z1_f - 8 mm", "z1_f + 8 mm", 3, JOIN)
    P(d, "13 mm", "60 deg", "2.5 mm", "z1_col - 6 mm", "z1_col + 5 mm", 3, JOIN)


def uloop3(ri, ro, th, a0, L, a1):
    r1, r0 = ri + th / 2, ro - th / 2
    aL = (
        (
            r0 * a0 * math.pi / 180
            + r1 * a1 * math.pi / 180
            + math.pi * (r0 - r1) / 2
            - L
        )
        / (r0 + r1)
        * 180
        / math.pi
    )
    return aL


A0R1 = 35
MID1 = A_T


def _rib1(q):
    ri, ro, th = 20.3, 46.7, 3.9
    r1, r0 = ri + th / 2, ro - th / 2
    aLm = MID1 - 150 - 1
    L = r0 * math.radians(A0R1 - aLm) + math.pi * (r0 - r1) / 2 + r1 * math.radians(1)
    aL = uloop3(ri, ro, th, A0R1, L, MID1 + q)
    rm = (ri + ro) / 2
    a = math.radians(aL)
    c = (rm * math.cos(a), rm * math.sin(a))
    R = (ro - ri) / 2
    arc = lambda r, p, q_: [
        (r * math.cos(math.radians(x)), r * math.sin(math.radians(x)))
        for x in lins(p, q_, max(4, int(abs(q_ - p) / 4)))
    ]
    U = lambda q_, rev: [
        (
            c[0] + q_ * (math.cos(t) * math.cos(a) + math.sin(t) * math.sin(a)),
            c[1] + q_ * (math.cos(t) * math.sin(a) - math.sin(t) * math.cos(a)),
        )
        for t in (
            [math.pi * i / 18 for i in range(1, 18)][::-1]
            if rev
            else [math.pi * i / 18 for i in range(1, 18)]
        )
    ]
    return (
        arc(ro, A0R1, aL)
        + U(R, 0)
        + arc(ri, aL, MID1 + q)
        + arc(ri + th, MID1 + q, aL)
        + U(R - th, 1)
        + arc(ro - th, aL, A0R1),
        L,
        aL,
    )


def j1_rib(q):
    return lambda d: poly(d, 3, _rib1(q)[0], "z1_rib", "z1_rib + 14.3 mm")


J1P = [
    ("Foot", j1_foot),
    ("MotorPlate", j1_mplate),
    ("Housing", j1_house),
    ("Spacer", j1_spacer),
    ("Eccentric", j1_ecc),
    ("Disc", j1_disc),
    ("Hub", j1_hub),
    ("OutPlate", j1_out),
    ("Turret", j1_turret),
    ("EncPinion", j1_epin),
    ("EncMount", emount("r1_o - 2 mm - a1_enc", "z1_ch", "z1_g", 16.7, 11.95, 17.2)),
    ("EncShim", j1_eshim),
]
J1B = [
    ("Motor_C003", j1_motor),
    ("Brg6810", brg("d_b10", "D_b10", "B_b10")),
    ("AS5600", board("z1_ch")),
    ("Magnet", lambda d: Z(d, "2 mm", "z1_ch + 3.9 mm", "z1_ch + 5.6 mm")),
    (
        "RingPins",
        lambda d: P(
            d,
            "R1_ring",
            "0 deg",
            "d_ring / 2 ul",
            "z1_mp - 2.2 mm",
            "z1_mp - 2.2 mm + L_ring1",
            12,
            JOIN,
        ),
    ),
    (
        "OutPins",
        lambda d: P(
            d,
            "R1_out",
            "0 deg",
            "d_ring / 2 ul",
            "z1_h + 13 mm - L_out2",
            "z1_h + 13 mm",
            6,
            JOIN,
        ),
    ),
    ("Dowels", j1_dowels),
    ("ScrewsFixed", j1_scr_fix),
    ("ScrewsOut", j1_scr_out),
    ("Ribbon_0", j1_rib(0)),
    ("Ribbon_p150", j1_rib(150)),
    ("Ribbon_m150", j1_rib(-150)),
]
FN1 = lambda n: jd(1) + f"\\S1_{n}.ipt"


# pinion: direction ENC1 seen from the output gear; its tooth phase there is (ENC1 - A_T - q) * 58/360, the pinion needs the opposite half pitch at ENC1 + 180
def _enc1():
    u = ((ENC1 - A_T) * 58 / 360) % 1
    return round((ENC1 + 180 - (0.5 - u) * 360 / 51) % (360 / 51), 4)


PH1 = _enc1()
DA1 = {"1": 0, "2": 180}


def j1_asm():
    D = asm(1)
    U = AC.Parameters.UserParameters
    for n, e, c in (
        ("q_in", "0 deg", "motor and eccentric angle"),
        ("q_o1", "-1 ul * q_in / 11", "turret = q1"),
    ):
        U.AddByExpression(n, e, "deg").Comment = c
    fixp("Housing", FN1("Housing"))
    for n in ("Foot", "MotorPlate", "Spacer", "Motor_C003", "RingPins", "ScrewsFixed"):
        fixp(n, FN1(n), "Housing")
    for k, z in (("BrgA", "z1_a"), ("BrgB", "z1_b2")):
        place(k, FN1("Brg6810"), IDENT, (0, 0, val(A, z) * 10))
        rigid(k, "Housing", IDENT, ("0 mm", "0 mm", z))
    place("BrgPlate", FN2("Brg6801"), IDENT, (0, 0, val(A, "z1_mf + 3.4 mm") * 10))
    rigid("BrgPlate", "Housing", IDENT, ("0 mm", "0 mm", "z1_mf + 3.4 mm"))
    turnp("Eccentric", FN1("Eccentric"), "Housing", "q_in")
    turnp("Hub", FN1("Hub"), "Housing", f"q_o1 + ( {A_T} deg )")
    for n in ("OutPlate", "OutPins", "Dowels", "ScrewsOut"):
        fixp(n, FN1(n), "Hub")
    turnp("Turret", FN1("Turret"), "Housing", "q_o1")
    place("BrgHub", FN2("Brg6801"), IDENT, (0, 0, val(A, "z1_h") * 10))
    rigid("BrgHub", "Hub", IDENT, ("0 mm", "0 mm", "z1_h"))
    # 11 lobes and 6 holes line up at 0 (disc 1) and 180 deg (disc 2), so the hub must stand at a multiple of 60 deg
    for k, s, z in (("1", "", "0 mm"), ("2", "-1 ul * ", "z1_d2 - z1_d1")):
        x, y = s + "E1 * cos( q_in )", s + "E1 * sin( q_in )"
        turnp("Disc" + k, FN1("Disc"), "Housing", f"q_o1 + {DA1[k]} deg", x, y, z)
        turnp(
            "BrgDisc" + k,
            FN2("Brg6803"),
            "Housing",
            "q_in",
            x,
            y,
            "z1_d1 + 0.75 mm" if k == "1" else "z1_d2 + 0.75 mm",
        )
    for n in ("EncMount", "AS5600"):
        turnp(
            n,
            FN1(n),
            "Housing",
            f"{ENC1} deg",
            f"a1_enc * cos( {ENC1} deg )",
            f"a1_enc * sin( {ENC1} deg )",
        )
    turnp(
        "BrgEnc",
        FN2("Brg6800"),
        "Housing",
        "0 deg",
        f"a1_enc * cos( {ENC1} deg )",
        f"a1_enc * sin( {ENC1} deg )",
        "z1_ch + 0.4 mm",
    )
    turnp(
        "EncPinion",
        FN1("EncPinion"),
        "Housing",
        f"{PH1} deg - q_o1 * n_1g / n_1gp",
        f"a1_enc * cos( {ENC1} deg )",
        f"a1_enc * sin( {ENC1} deg )",
    )
    fixp("Magnet", FN1("Magnet"), "EncPinion")
    fixp("EncShim", FN1("EncShim"), "EncMount")
    fixp("Ribbon_0", FN1("Ribbon_0"), "Housing")
    finish(D)
    return D


IG1 = [
    ("ScrewsFixed", "Housing"),
    ("ScrewsFixed", "Motor_C003"),
    ("Eccentric", "Motor_C003"),
    ("RingPins", "Housing"),
    ("OutPins", "Hub"),
    ("Dowels", "Hub"),
    ("Dowels", "OutPlate"),
    ("ScrewsOut", "Hub"),
]
