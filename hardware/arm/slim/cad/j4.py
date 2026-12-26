# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""J4 forearm roll, detail design. Part frame: z = forearm axis with the origin on the elbow axis, x = down, y = elbow axis (arm Y).
Fixed = rear tube and body (forearm), turning = hub, column and the J5 fork."""

E4 = 120
TIE4 = E4 + 76
A04 = E4 + 84
MID4 = E4 + 190
DU4 = E4 + 54
ENT4 = (
    157  # encoder, tie, ribbon start, column end at q4 = 0, wire duct, wire entry; deg
)
A_R4 = [20, 110, 250, 340]
A_B4 = [0, 90, 225, 315]
ST4 = [E4 - 180 - 107.6, E4 - 180 + 107.6]
LUG4 = E4 - 180
P4 = [
    ("r4_o", "32 mm", "forearm radius"),
    ("r4_c", "34 mm", "collar radius"),
    ("r4_ch", "31.5 mm", "inside of the cable chamber"),
    ("d_b8", "40 mm", "6808"),
    ("D_b8", "52 mm", ""),
    ("B_b8", "7 mm", ""),
    ("L_m4", "22.2 mm", "C005, measured"),
    ("L_sh4", "22.3 mm", "C005 shaft, measured"),
    ("z4_r", "x3_j4", "rear face, on the J3 saddle"),
    ("t4_bk", "3 mm", "rear wall"),
    ("z4_mb", "z4_r + t4_bk + 1 mm", "motor back"),
    ("z4_mf", "z4_mb + L_m4", "motor face"),
    ("t4_mp", "4.5 mm", "motor wall of the body"),
    ("z4_j", "z4_mf + 11 mm", "front end of the rear tube"),
    ("b4_1", "6 mm", "stage 1, 12/18/48 m1"),
    ("b4_2", "10 mm", "stage 2, 12/18/48 m1"),
    ("z4_1", "z4_mf + t4_mp + 0.5 mm", "planets 1"),
    ("z4_c", "z4_1 + b4_1 + 0.5 mm", "carrier 1"),
    ("z4_2", "z4_c + 4 mm", "planets 2"),
    ("z4_h", "z4_2 + b4_2 + 0.5 mm", "hub"),
    ("z4_a", "z4_h + 1.5 mm", "6808 rear"),
    ("z4_b", "z4_a + B_b8 + t_spc", "6808 front"),
    ("z4_f", "z4_b + B_b8", "plate plane"),
    ("z4_g", "z4_f + 2.7 mm", "encoder gear"),
    ("z4_ch", "z4_f + 6 mm", "floor of the cable chamber"),
    ("z4_e", "z4_ch + 16 mm", "end of the collar"),
    ("z4_col", "z4_e + 0.5 mm", "end of the column = fork"),
    ("r4_p", "15 mm", "centre distance, both stages"),
    ("r4_col", "11 mm", "column"),
    ("r4_sc", "7.3 mm", "column screws and dowels"),
    ("n_4g", "38 ul", ""),
    ("n_4gp", "29 ul", ""),
    ("a4_enc", "m_enc * ( n_4g + n_4gp ) / 2 ul", ""),
    ("L_pin4", "26 mm", "stage 2 dowel, 5 mm"),
    ("q_4stop", "95 deg", "hard stop each way, confirmed"),
    (
        "chk_4rim",
        "r4_o - 2.7 mm - c_slide - 1 mm * ( 24 + 1.25 - 0.15 ) - 2 mm",
        "ring rim inside the rear tube, at least 2",
    ),
    (
        "chk_4pass",
        "D_b8 / 2 ul - 1 mm * ( 24 + 1.25 - 0.15 )",
        "the gears go in through the bearing seat",
    ),
    ("chk_4tip", "z4_h - z4_mf - L_sh4 - 1 mm", "shaft tip to the hub, at least 1"),
    ("chk_4seat", "L_pin4 - b4_2 - 14 mm", "stage 2 pin seat, at least 14"),
    (
        "chk_4hub",
        "z4_f - c_pre - z4_h - ( L_pin4 - b4_2 - 0.5 mm ) - 0.1 mm",
        "pins end inside the hub",
    ),
    (
        "chk_4brd",
        "a4_enc - 23.3 mm / 2 ul - r4_col - 0.5 mm",
        "encoder board to the column",
    ),
    (
        "chk_4enc",
        "360 deg - 2 ul * q_4stop * n_4g / n_4gp - 5 deg",
        "encoder unambiguous",
    ),
    ("chk_4ch", "z4_e - z4_ch - 15.8 mm", "ribbon 14.3 wide + 1.5"),
    (
        "chk_4mot",
        "r4_o - 2.7 mm - 27 mm - 2 mm",
        "motor corners to the tube, at least 2",
    ),
]
V4 = params(P4)
print(
    {k: v for k, v in V4.items() if k[:5] == "chk_4" or k[:3] == "z4_" or k == "a4_enc"}
)


def j4_tube(d):
    """rear tube: screwed to the J3 saddle, holds the motor and the wires"""
    Z(d, "r4_o", "z4_r", "z4_j")
    ZC(d, "r4_o - 2.7 mm", "z4_r + t4_bk", "z4_j")
    ZC(d, "14 mm", "z4_r", "z4_mb")
    for x, y in (
        ("24 mm", "8 mm"),
        ("24 mm", "-8 mm"),
        ("-24 mm", "8 mm"),
        ("-24 mm", "-8 mm"),
        ("0 mm", "26.5 mm"),
    ):
        ZC(d, "1.7 mm", "z4_r", "z4_mb", x, y)
    rwin(d, 180, -4, 4, "z4_mb + 2.5 mm", "z4_mb + 9 mm", "27.8 mm", "30 mm", JOIN)
    rad(d, 180, "z4_mb + 5.7 mm", "1.25 mm", "27 mm", "33 mm", CUT, 0.0)
    rwin(d, ENT4, -6, 6, "z4_mb + 1 mm", "z4_mb + 11 mm", "26 mm", "34 mm")
    for a in (0, 90, 270):
        rwin(d, a, -9, 9, "z4_mb + 5 mm", "z4_mf - 5 mm", "28 mm", "34 mm")
    for a in A_R4:
        rcsk(d, a, "z4_mf + t4_mp / 2 ul", "r4_o", "29 mm")
    for a in A_B4:
        rcsk(d, a, "z4_mf + 7.7 mm", "r4_o", "29 mm")


def j4_body(d):
    """one ring gear for both stages, bearing seats, cable chamber: the gears go in from the front"""
    Z(d, "r4_o - 2.7 mm - c_slide", "z4_mf + t4_mp + 0.1 mm", "z4_j")
    Z(d, "r4_o", "z4_j + 0.1 mm", "z4_f - 3 mm")
    cone(d, "0 mm", "0 mm", "r4_c + 0 mm", "z4_f - 1 mm", "z4_f - 3 mm", JOIN)
    Z(d, "r4_c", "z4_f - 1 mm", "z4_e")
    ZC(d, "D_b8 / 2 ul + c_brg", "z4_a", "z4_ch")
    ZC(d, "D_b8 / 2 ul - 1.5 mm", "z4_h - 0.2 mm", "z4_a")
    int_(d, 48, 1.0, "z4_mf + t4_mp + 0.1 mm", "z4_h", -0.15)
    ZC(d, "r4_ch", "z4_ch", "z4_e")
    for a in A_B4:
        rad(d, a, "z4_mf + 7.7 mm", "1.25 mm", "25.6 mm", "30 mm")
    for t0 in (12.4, -21.9):
        rwin(
            d,
            E4,
            t0,
            t0 + 9.5,
            "z4_ch - 1 mm",
            "z4_ch + 10.7 mm",
            "22 mm",
            "28.6 mm",
            JOIN,
        )
    rwin(d, E4, -21.9, 21.9, "z4_g - 0.4 mm", "z4_ch + 11 mm", "28.6 mm", "40 mm")
    rwin(d, E4, -12.4, 12.4, "z4_g - 0.4 mm", "z4_ch + 11 mm", "18 mm", "40 mm")
    for t in (-17.1, 17.1):
        rad(d, E4, "z4_ch + 5.5 mm", "1.25 mm", "21 mm", "30 mm", CUT, t)
    sec(d, 27.4, 30.4, DU4 - 13, DU4 + 13, "z4_mf", "z4_ch + 12 mm", CUT)
    for a in ST4:
        rcsk(d, a, "z4_f + 1.6 mm", "r4_c", "31 mm")
        rad(d, a, "z4_f + 1.6 mm", "1.25 mm", "25 mm", "32 mm")
    rwin(d, TIE4, -1.8, 1.8, "z4_e - 1.6 mm", "z4_e", "30 mm", "36 mm")
    rwin(d, TIE4, -1.8, 1.8, "z4_ch - 0.6 mm", "z4_ch + 1.2 mm", "30 mm", "36 mm")
    rwin(d, TIE4, -1.8, 1.8, "z4_ch - 0.6 mm", "z4_e", "33 mm", "36 mm")


def j4_mplate(d):
    """carries the motor; a part of its own, because the screw heads do not pass the ring teeth"""
    Z(d, "r4_o - 2.7 mm - c_slide", "z4_mf", "z4_mf + t4_mp")
    ZC(d, "11.2 mm", "z4_mf", "z4_mf + t4_mp")
    sec(d, 27.4, 30.4, DU4 - 13, DU4 + 13, "z4_mf", "z4_mf + t4_mp", CUT)
    for i in range(4):
        x, y = at("21.92 mm", f"{45 + 90 * i} deg")
        ZC(d, "1.7 mm", "z4_mf", "z4_mf + t4_mp", x, y)
        cone(d, x, y, "3.2 mm", "z4_mf + t4_mp", "z4_mf + t4_mp - 1.7 mm")
    for a in A_R4:
        rad(d, a, "z4_mf + t4_mp / 2 ul", "1.25 mm", "25.5 mm", "30 mm")


def j4_spacer(d):
    Z(d, "D_b8 / 2 ul - c_slide", "z4_a + B_b8", "z4_b")
    ZC(d, "24.3 mm", "z4_a + B_b8", "z4_b")


def j4_sun(d):
    Z(d, "4.4 mm", "z4_mf + 2.4 mm", "z4_1")
    ext(d, 12, 1.0, "z4_1", "z4_1 + b4_1", 0.15)
    dbore(d, "z4_mf + 2.4 mm", "z4_1 + b4_1")


def j4_p1(d):
    ext(d, 18, 1.0, "z4_1", "z4_1 + b4_1", -0.15)
    ZC(d, "2 mm + c_pin", "z4_1", "z4_1 + b4_1")


def j4_p2(d):
    ext(d, 18, 1.0, "z4_2", "z4_2 + b4_2", -0.15)
    ZC(d, "2.5 mm + c_pin", "z4_2", "z4_2 + b4_2")


def j4_c1(d):
    Z(d, "20 mm", "z4_c", "z4_c + 3.5 mm")
    ext(d, 12, 1.0, "z4_c + 3.5 mm", "z4_2 + b4_2", 0.15)
    ZC(d, "2.7 mm", "z4_c", "z4_2 + b4_2")
    P(d, "r4_p", "0 deg", "2 mm - c_press / 2 ul", "z4_c", "z4_c + 3.5 mm", 3)


def j4_hub(d):
    Z(d, "21.5 mm", "z4_h", "z4_a")
    Z(d, "d_b8 / 2 ul", "z4_a", "z4_f - c_pre")
    P(
        d,
        "r4_p",
        "0 deg",
        "2.5 mm - c_press / 2 ul",
        "z4_h",
        "z4_h + L_pin4 - b4_2 - 0.4 mm",
        3,
    )
    P(d, "r4_sc", "60 deg", "2 mm", "z4_f - c_pre - 6 mm", "z4_f", 3)
    P(d, "r4_sc", "60 deg", "1.7 mm", "z4_f - 11 mm", "z4_f", 3)
    P(d, "r4_sc", "0 deg", "2.5 mm - c_press / 2 ul", "z4_f - c_pre - 8 mm", "z4_f", 3)
    P(d, "17 mm", "60 deg", "1.25 mm", "z4_f - c_pre - 8 mm", "z4_f", 3)


def j4_out(d):
    """plate, encoder gear and column. Built with the lug on angle 0; the hub pattern is turned by LUG4"""
    z = "z4_g + b_eg"
    Z(d, "21.8 mm", "z4_f", "z4_f + 2.3 mm")
    Z(d, "12.2 mm", "z4_f", "z4_g")
    ext(d, 38, 0.7, "z4_g", z)
    Z(d, "r4_col", z, "z4_col")
    sec(d, 21.0, 25.5, LUG4 - 9, LUG4 + 9, "z4_f + 0.4 mm", "z4_f + 2.6 mm")
    P(d, "r4_sc", "60 deg", "1.7 mm", "z4_f", "z4_col", 3)
    P(d, "r4_sc", "0 deg", "2.52 mm", "z4_f", "z4_f + 8.5 mm", 3)
    P(d, "r4_sc", "0 deg", "2.5 mm - c_press / 2 ul", "z4_col - 6.2 mm", "z4_col", 3)
    for i in range(3):
        x, y = at("17 mm", f"{60 + 120 * i} deg")
        ZC(d, "1.7 mm", "z4_f", "z4_f + 2.3 mm", x, y)
        cone(d, x, y, "3.2 mm", "z4_f + 2.3 mm", "z4_f + 0.6 mm")


def j4_epin(d):
    c = "z4_g + b_eg"
    ext(d, 29, 0.7, "z4_g + 0.1 mm", f"{c} - 0.1 mm")
    Z(d, "6.5 mm", f"{c} - 0.1 mm", "z4_ch + 0.4 mm")
    Z(d, "d_b0 / 2 ul", "z4_ch + 0.4 mm", "z4_ch + 5.6 mm")
    ZC(d, "2.05 mm", "z4_ch + 3.9 mm", "z4_ch + 5.6 mm")


def j4_eshim(d):
    o = "29 mm - a4_enc"
    for y in ("12.6 mm", "-21.6 mm"):
        box(
            d,
            3,
            f"{o} - 0.4 mm",
            o,
            y,
            f"{y} + 9 mm",
            "z4_ch + 0.8 mm",
            "z4_ch + 10.2 mm",
        )
    for y in ("17.1 mm", "-17.1 mm"):
        cyl(d, 1, y, "z4_ch + 5.5 mm", "1.7 mm", f"{o} - 1 mm", f"{o} + 1 mm", CUT)


def j4_motor(d):
    motor_(d, "z4_mf", "L_m4", "L_sh4", "2.2 mm")


def j4_dowels(d):
    P(d, "r4_sc", "0 deg", "2.5 mm", "z4_f - 8 mm", "z4_f + 8 mm", 3, JOIN)
    P(d, "r4_sc", "0 deg", "2.5 mm", "z4_col - 6 mm", "z4_col + 6 mm", 3, JOIN)


def j4_scr_fix(d):
    for x, y in (
        ("24 mm", "8 mm"),
        ("24 mm", "-8 mm"),
        ("-24 mm", "8 mm"),
        ("-24 mm", "-8 mm"),
        ("0 mm", "26.5 mm"),
    ):
        sock(d, x, y, "z4_r + t4_bk", 8, 1)
    for i in range(4):
        x, y = at("21.92 mm", f"{45 + 90 * i} deg")
        cskz(d, x, y, "z4_mf + t4_mp", 8, 1)
    for a in A_R4:
        cskr(d, a, "z4_mf + t4_mp / 2 ul", "r4_o", 6)
    for a in A_B4:
        cskr(d, a, "z4_mf + 7.7 mm", "r4_o", 6)
    for a in ST4:
        cskr(d, a, "z4_f + 1.6 mm", "r4_c", 10)
    for t in (-17.1, 17.1):
        rad(d, E4, "z4_ch + 5.5 mm", "1.45 mm", "23 mm", "31 mm", JOIN, t)
        rad(d, E4, "z4_ch + 5.5 mm", "2.75 mm", "31 mm", "32.6 mm", JOIN, t)
    cskr(d, 180, "z4_mb + 5.7 mm", "34.6 mm", 6)


def j4_scr_out(d):
    for i in range(3):
        x, y = at("17 mm", f"{60 + 120 * i} deg")
        cskz(d, x, y, "z4_f + 2.3 mm", 8, 1)
        x, y = at("r4_sc", f"{60 + 120 * i} deg")
        sock(d, x, y, "z4_col + 3 mm", 30, 1)


def j4_hood(d):
    """cover of the wires from the J3 barrel into the forearm; two screws"""
    box(d, 3, "-37 mm", "-24 mm", "-5 mm", "56 mm", "17 mm", "z4_mb + 12.5 mm")
    box(
        d,
        3,
        "-35.4 mm",
        "-25.6 mm",
        "6 mm",
        "54.4 mm",
        "26.6 mm",
        "z4_mb + 10.9 mm",
        CUT,
    )
    box(d, 3, "-35.4 mm", "-25.6 mm", "18.6 mm", "54.4 mm", "18.6 mm", "27 mm", CUT)
    cyl(d, 2, "0 mm", "0 mm", "r3_o + 0.15 mm", "-6 mm", "57 mm", CUT)
    ZC(d, "r4_o + 0.15 mm", "16 mm", "60 mm")
    box(d, 3, "-30.15 mm", "-20 mm", "-6 mm", "33.7 mm", "16 mm", "z4_r + 0.2 mm", CUT)
    box(d, 3, "-40 mm", "-34.6 mm", "-6 mm", "4.4 mm", "16 mm", "60 mm", CUT)
    rad(d, 180, "z4_mb + 5.7 mm", "1.7 mm", "30 mm", "36 mm")
    rad(d, 180, "z4_mb + 5.7 mm", "3.2 mm", "34.6 mm", "32.9 mm", CUT, 0.0, True)
    cyl(d, 1, "13 mm", "24.2 mm", "1.7 mm", "-41 mm", "-24 mm", CUT)
    cyl(d, 1, "13 mm", "24.2 mm", "3 mm", "-41 mm", "-33 mm", CUT)


# the ribbon runs the other way round than in J2 and J3: calculated at mirrored angles
LRIB4 = rlen(11.3, 31.2, -A04, -MID4, 95, 0.5)
RB4 = lambda q: (
    lambda d: poly(
        d,
        3,
        [(x, -y) for x, y in uloop(11.3, 31.2, 2.6, -A04, LRIB4, -(MID4 + q))[0]],
        "z4_ch + 1 mm",
        "z4_ch + 15.3 mm",
    )
)
J4P = [
    ("RearTube", j4_tube),
    ("Body", j4_body),
    ("MotorPlate", j4_mplate),
    ("Spacer", j4_spacer),
    ("Sun", j4_sun),
    ("Planet1", j4_p1),
    ("Planet2", j4_p2),
    ("Carrier1", j4_c1),
    ("Hub", j4_hub),
    ("OutPlate", j4_out),
    ("EncPinion", j4_epin),
    ("EncMount", emount("29 mm - a4_enc", "z4_ch", "z4_g", 12.3, 11.9, 13.6)),
    ("EncShim", j4_eshim),
    ("WireHood", j4_hood),
]
J4B = [
    ("Motor_C005", j4_motor),
    ("Brg6808", brg("d_b8", "D_b8", "B_b8")),
    ("AS5600", board("z4_ch")),
    ("Magnet", lambda d: Z(d, "2 mm", "z4_ch + 3.9 mm", "z4_ch + 5.6 mm")),
    ("PlanetPin1", lambda d: Z(d, "2 mm", "z4_c + 3.5 mm - 10 mm", "z4_c + 3.5 mm")),
    (
        "PlanetPin2",
        lambda d: Z(
            d, "2.5 mm", "z4_h - b4_2 - 0.5 mm", "z4_h - b4_2 - 0.5 mm + L_pin4"
        ),
    ),
    ("Dowels", j4_dowels),
    ("ScrewsFixed", j4_scr_fix),
    ("ScrewsOut", j4_scr_out),
    ("Ribbon_0", RB4(0)),
    ("Ribbon_p95", RB4(95)),
    ("Ribbon_m95", RB4(-95)),
]
FN4 = lambda n: jd(4) + f"\\S4_{n}.ipt"
# pinion phase at the contact direction E4 as in J1
_u4 = (E4 * 38 / 360) % 1
PH4 = round((E4 + 180 - (0.5 - _u4) * 360 / 29) % (360 / 29), 4)


def j4_asm():
    D = asm(4)
    U = AC.Parameters.UserParameters
    for n, e, c in (
        ("q_in", "0 deg", "motor angle"),
        ("q_c4", "q_in / 5", "carrier 1"),
        ("q_o4", "q_in / 25", "output = q4"),
    ):
        U.AddByExpression(n, e, "deg").Comment = c
    fixp("Body", FN4("Body"))
    for n in (
        "RearTube",
        "MotorPlate",
        "Spacer",
        "Motor_C005",
        "ScrewsFixed",
        "WireHood",
    ):
        fixp(n, FN4(n), "Body")
    for k, z in (("BrgA", "z4_a"), ("BrgB", "z4_b")):
        place(k, FN4("Brg6808"), IDENT, (0, 0, val(A, z) * 10))
        rigid(k, "Body", IDENT, ("0 mm", "0 mm", z))
    turnp("Sun", FN4("Sun"), "Body", "q_in")
    turnp("Carrier1", FN4("Carrier1"), "Body", "q_c4")
    turnp("Hub", FN4("Hub"), "Body", "q_o4")
    for n in ("OutPlate", "Dowels", "ScrewsOut"):
        fixp(n, FN4(n), "Hub")
    # 48 T ring: a tooth on 0, 120, 240 deg; the 18 T planet needs a space there
    for i in range(3):
        for st, le, q in ((1, "Carrier1", "q_c4"), (2, "Hub", "q_o4")):
            x, y = f"r4_p * cos( {120 * i} deg )", f"r4_p * sin( {120 * i} deg )"
            turnp(f"P{st}_{i}", FN4(f"Planet{st}"), le, f"10 deg - {q} * 48 / 18", x, y)
            turnp(f"PlanetPin{st}_{i}", FN4(f"PlanetPin{st}"), le, "0 deg", x, y)
    ex, ey = f"a4_enc * cos( {E4} deg )", f"a4_enc * sin( {E4} deg )"
    for n in ("EncMount", "AS5600"):
        turnp(n, FN4(n), "Body", f"{E4} deg", ex, ey)
    turnp("BrgEnc", FN2("Brg6800"), "Body", "0 deg", ex, ey, "z4_ch + 0.4 mm")
    turnp(
        "EncPinion",
        FN4("EncPinion"),
        "Body",
        f"{PH4} deg - q_o4 * n_4g / n_4gp",
        ex,
        ey,
    )
    fixp("Magnet", FN4("Magnet"), "EncPinion")
    fixp("EncShim", FN4("EncShim"), "EncMount")
    fixp("Ribbon_0", FN4("Ribbon_0"), "Body")
    finish(D)
    return D


IG4 = [
    ("ScrewsFixed", "RearTube"),
    ("ScrewsFixed", "Body"),
    ("ScrewsFixed", "MotorPlate"),
    ("ScrewsFixed", "Motor_C005"),
    ("Sun", "Motor_C005"),
    ("PlanetPin1", "Carrier1"),
    ("PlanetPin2", "Hub"),
    ("Dowels", "Hub"),
    ("Dowels", "OutPlate"),
    ("ScrewsOut", "Hub"),
]
OR4 = [
    ["ScrewsFixed"],
    ["RearTube", "WireHood"],
    ["Motor_C005"],
    ["MotorPlate"],
    ["Body", "EncMount", "AS5600", "EncPinion", "BrgEnc", "EncShim", "Magnet"],
    ["Sun"],
    ["P1_0", "P1_1", "P1_2"],
    ["Carrier1", "PlanetPin1_0", "PlanetPin1_1", "PlanetPin1_2"],
    ["P2_0", "P2_1", "P2_2"],
    ["Hub", "PlanetPin2_0", "PlanetPin2_1", "PlanetPin2_2"],
    ["BrgA"],
    ["Spacer"],
    ["BrgB"],
    ["Ribbon_0"],
    ["OutPlate", "Dowels", "ScrewsOut"],
]
