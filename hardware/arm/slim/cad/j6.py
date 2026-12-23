# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""J6 tool roll, tool flange and gripper, detail design. Part frame: z = J6 axis with the origin on the wrist centre, x = down, y = J5 axis.
Fixed = motor plate and body (on the J5 cradle), turning = hub, column, flange, gripper."""

E6 = 216
TIE6 = E6 + 76
A06 = E6 + 84
MID6 = E6 + 188
DU6 = 270
ST6 = [E6 - 180 - 110, E6 - 180 + 110]
LUG6 = E6 - 180
P6 = [
    ("z6_mf", "9 mm", "motor face"),
    ("t6_mp", "4.5 mm", "motor plate"),
    ("z6_r", "z6_mf + t6_mp + 0.2 mm", "rear of the body"),
    ("b6", "6 mm", "planetary 12/18/48 m0.75"),
    ("z6_g", "z6_r + 0.5 mm", "planets"),
    ("z6_h", "z6_g + b6 + 0.5 mm", "hub"),
    ("d_b4", "20 mm", "6804"),
    ("D_b4", "32 mm", ""),
    ("B_b4", "7 mm", ""),
    ("z6_a", "z6_h + 4.2 mm", "6804 rear"),
    ("z6_b", "z6_a + B_b4 + t_spc", "6804 front"),
    ("z6_f", "z6_b + B_b4", "plate plane"),
    ("z6_g2", "z6_f + 2.7 mm", "encoder gear"),
    ("z6_ch", "z6_f + 6 mm", "floor of the cable chamber"),
    ("z6_e", "z6_ch + 11.4 mm", "end of the body"),
    ("z6_col", "z6_e + 0.5 mm", "flange"),
    ("z6_t", "z6_col + 4 mm", "tool face"),
    ("r6_p", "11.25 mm", "centre distance"),
    ("r6_o", "20.9 mm", "body radius"),
    ("r6_c", "28.3 mm", "collar radius"),
    ("r6_ch", "26.3 mm", "inside of the chamber"),
    ("r6_col", "10 mm", "column"),
    ("r6_sc", "6.3 mm", "column screws and dowels"),
    ("n_6g", "36 ul", ""),
    ("n_6gp", "28 ul", ""),
    ("a6_enc", "m_enc * ( n_6g + n_6gp ) / 2 ul", ""),
    ("q_6stop", "95 deg", "hard stop each way"),
    ("z6_s", "z6_t + 13.15 mm", "servo and finger pivots"),
    ("y6_p", "12 mm", "finger pivots, 24 T m1"),
    ("L_grip", "100 mm", "wrist centre to grip point"),
    (
        "chk_6rim",
        "r6_o - 0.75 mm * ( 24 + 1.25 - 0.15 ) - 2 mm",
        "ring rim, at least 2",
    ),
    (
        "chk_6tip",
        "z6_f - z6_mf - L_sh5 - 1 mm",
        "shaft tip inside the hub bore, at least 1",
    ),
    (
        "chk_6flat",
        "z6_g + b6 - z6_mf - z_flat5 - 1 mm - 5 mm",
        "sun held on the flat over at least 5",
    ),
    ("chk_6seat", "10 mm - b6 - 0.5 mm - 3.4 mm", "planet pin seat, at least 3.4"),
    (
        "chk_6brd",
        "a6_enc - 23.3 mm / 2 ul - r6_col - 0.5 mm",
        "encoder board to the column",
    ),
    (
        "chk_6enc",
        "360 deg - 2 ul * q_6stop * n_6g / n_6gp - 5 deg",
        "encoder unambiguous",
    ),
    (
        "chk_6bend",
        "( r6_ch - r6_col - 0.7 mm ) / 2 ul - 1.3 mm - 6.45 mm",
        "ribbon bend radius, at least 6.45",
    ),
    (
        "chk_6grip",
        "L_grip - z6_s - 9.85 mm - 5 mm",
        "finger length free in front of the servo",
    ),
]
params(P6)


def j6_mplate(d):
    box(d, 3, "-17.5 mm", "17.5 mm", "-17.5 mm", "17.5 mm", "z6_mf", "z6_mf + t6_mp")
    ZC(d, "11.2 mm", "z6_mf", "z6_mf + t6_mp")
    for x in ("13 mm", "-13 mm"):
        for y in ("13 mm", "-13 mm"):
            ZC(d, "1.7 mm", "z6_mf", "z6_mf + t6_mp", x, y)
            cone(d, x, y, "3.2 mm", "z6_mf + t6_mp", "z6_mf + t6_mp - 1.7 mm")
    for y in ("6.5 mm", "-6.5 mm"):
        cyl(d, 1, y, "z6_mf + t6_mp / 2 ul", "1.25 mm", "-18 mm", "18 mm", CUT)


def j6_body(d):
    """ring gear, bearing seats, cable chamber; two tabs over the cradle"""
    Z(d, "r6_o", "z6_r", "z6_e")
    cone(d, "0 mm", "0 mm", "r6_c", "z6_f + 3.6 mm", "z6_f - 3.8 mm", JOIN)
    Z(d, "r6_c", "z6_f + 3.6 mm", "z6_e")
    box(d, 3, "-22.6 mm", "22.6 mm", "-11 mm", "11 mm", "z6_r", "z6_r + 4 mm")
    for x0, x1 in (("20.1 mm", "22.6 mm"), ("-22.6 mm", "-20.1 mm")):
        box(d, 3, x0, x1, "-11 mm", "11 mm", "z6_mf - 2 mm", "z6_r")
    box(d, 3, "-6.2 mm", "6.2 mm", "-26 mm", "-15 mm", "30.3 mm", "z6_f + 3.6 mm")
    int_(d, 48, 0.75, "z6_r", "z6_h", -0.15)
    ZC(d, "14.6 mm", "z6_r", "z6_a")
    ZC(d, "D_b4 / 2 ul + c_brg", "z6_a", "z6_ch")
    ZC(d, "r6_ch", "z6_ch", "z6_e")
    box(d, 3, "-4.4 mm", "4.4 mm", "-26 mm", "-20.4 mm", "z6_r", "30.3 mm", CUT)
    box(d, 3, "-4.4 mm", "4.4 mm", "-23.8 mm", "-20.4 mm", "30 mm", "z6_ch + 1 mm", CUT)
    for y in ("6.5 mm", "-6.5 mm"):
        cyl(d, 1, y, "z6_mf + t6_mp / 2 ul", "1.7 mm", "-23 mm", "23 mm", CUT)
        for s_ in (1, -1):
            a, b = ("22.6 mm", "20.9 mm") if s_ > 0 else ("-22.6 mm", "-20.9 mm")
            cone1(d, y, "z6_mf + t6_mp / 2 ul", "3.2 mm", a, b)
    for t0 in (12.4, -21.9):
        rwin(
            d,
            E6,
            t0,
            t0 + 9.5,
            "z6_ch - 1 mm",
            "z6_ch + 10.7 mm",
            "20.5 mm",
            "26.8 mm",
            JOIN,
        )
    rwin(d, E6, -21.9, 21.9, "z6_g2 - 0.4 mm", "z6_e", "26.8 mm", "40 mm")
    rwin(d, E6, -12.4, 12.4, "z6_g2 - 0.4 mm", "z6_e", "11 mm", "40 mm")
    for t in (-17.1, 17.1):
        rad(d, E6, "z6_ch + 5.5 mm", "1.25 mm", "19 mm", "28 mm", CUT, t)
    for a in ST6:
        rad(d, a, "z6_f + 1.6 mm", "1.25 mm", "15 mm", "30 mm")
    for w in ("z6_ch - 0.4 mm", "z6_ch + 6.4 mm"):
        rwin(d, TIE6, -1.8, 1.8, w, f"{w} + 1.8 mm", "25 mm", "30 mm")


def cone1(d, u, v, rb, s0, s1, op=CUT):
    """45 deg cone along x"""
    w, s, sk, o = _sk(d, 1, s0)
    q = sk.ModelToSketchSpace(tg.CreatePoint(val(d, s0), val(d, u), val(d, v)))
    sk.SketchCircles.AddByCenterRadius(tg.CreatePoint2d(q.X, q.Y), val(d, rb))
    return _tap(d, sk, s, s0, s1, op)


def j6_spacer(d):
    Z(d, "D_b4 / 2 ul - c_slide", "z6_a + B_b4", "z6_b")
    ZC(d, "14.4 mm", "z6_a + B_b4", "z6_b")


def j6_sun(d):
    Z(d, "3.6 mm", "z6_mf + 2.3 mm", "z6_g")
    ext(d, 12, 0.75, "z6_g", "z6_g + b6", 0.15)
    ZC(
        d, "2.55 mm", "z6_mf + 2.3 mm", "z6_mf + z_flat5 + 1 mm"
    )  # the shaft is round here
    dbore(d, "z6_mf + z_flat5 + 1 mm", "z6_g + b6")


def j6_planet(d):
    ext(d, 18, 0.75, "z6_g", "z6_g + b6", -0.15)
    ZC(d, "2 mm + c_pin", "z6_g", "z6_g + b6")


def j6_hub(d):
    Z(d, "14 mm", "z6_h", "z6_a - 0.3 mm")
    Z(d, "11.5 mm", "z6_a - 0.3 mm", "z6_a")
    Z(d, "d_b4 / 2 ul", "z6_a", "z6_f - c_pre")
    ZC(d, "3.2 mm", "z6_h", "z6_f")
    P(d, "r6_p", "0 deg", "2 mm - c_press / 2 ul", "z6_h", "z6_h + 3.6 mm", 3)
    P(d, "r6_sc", "60 deg", "2 mm", "z6_f - c_pre - 6 mm", "z6_f", 3)
    P(d, "r6_sc", "0 deg", "2 mm - c_press / 2 ul", "z6_f - c_pre - 5 mm", "z6_f", 3)


def j6_out(d):
    z = "z6_g2 + b_eg"
    Z(d, "11.8 mm", "z6_f", "z6_g2")
    ext(d, 36, 0.7, "z6_g2", z)
    Z(d, "r6_col", z, "z6_col")
    sec(d, 11.0, 15.6, LUG6 - 9, LUG6 + 9, "z6_f + 0.4 mm", "z6_f + 2.6 mm")
    P(d, "r6_sc", "60 deg", "1.7 mm", "z6_f", "z6_col", 3)
    P(d, "r6_sc", "0 deg", "2.02 mm", "z6_f", "z6_f + 5.5 mm", 3)
    P(d, "r6_sc", "0 deg", "2 mm - c_press / 2 ul", "z6_col - 6.2 mm", "z6_col", 3)


def j6_epin(d):
    c = "z6_g2 + b_eg"
    ext(d, 28, 0.7, "z6_g2 + 0.1 mm", f"{c} - 0.1 mm")
    Z(d, "6.5 mm", f"{c} - 0.1 mm", "z6_ch + 0.4 mm")
    Z(d, "d_b0 / 2 ul", "z6_ch + 0.4 mm", "z6_ch + 5.6 mm")
    ZC(d, "2.05 mm", "z6_ch + 3.9 mm", "z6_ch + 5.6 mm")


def j6_eshim(d):
    o = "27.2 mm - a6_enc"
    for y in ("12.6 mm", "-21.6 mm"):
        box(
            d,
            3,
            f"{o} - 0.4 mm",
            o,
            y,
            f"{y} + 9 mm",
            "z6_ch + 0.8 mm",
            "z6_ch + 10.2 mm",
        )
    for y in ("17.1 mm", "-17.1 mm"):
        cyl(d, 1, y, "z6_ch + 5.5 mm", "1.7 mm", f"{o} - 1 mm", f"{o} + 1 mm", CUT)


A_TL = [130, 200, 320]


def j6_flange(d):
    """tool flange: rim centres the tool, three M3 hold it"""
    Z(d, "r6_c", "z6_col", "z6_col + 2.4 mm")
    Z(d, "26 mm", "z6_col + 2.4 mm", "z6_t")
    for i in range(3):
        x, y = at("r6_sc", f"{60 + 120 * i} deg")
        ZC(d, "1.7 mm", "z6_col", "z6_t", x, y)
        ZC(d, "3.05 mm", "z6_col + 1 mm", "z6_t", x, y)
        x, y = at("r6_sc", f"{120 * i} deg")
        ZC(d, "2.02 mm", "z6_col", "z6_t", x, y)
    for a in A_TL:
        x, y = at("21 mm", f"{a} deg")
        ZC(d, "2 mm", "z6_col", "z6_t", x, y)
    sec(d, 11, 24, MID6 - 360 - 16, MID6 - 360 + 16, "z6_col", "z6_t", CUT)


def j6_motor(d):
    motor_(d, "z6_mf", "L_m5", "L_sh5", "2 mm", "35 mm", "z_flat5")


def j6_dow(d):
    P(d, "r6_sc", "0 deg", "2 mm", "z6_f - 5 mm", "z6_f + 5 mm", 3, JOIN)
    P(d, "r6_sc", "0 deg", "2 mm", "z6_col - 6 mm", "z6_col + 4 mm", 3, JOIN)


def j6_scr_fix(d):
    for x in ("13 mm", "-13 mm"):
        for y in ("13 mm", "-13 mm"):
            cskz(d, x, y, "z6_mf + t6_mp", 8, 1)
    for y in ("6.5 mm", "-6.5 mm"):
        for a, b, c in (
            ("22.6 mm", "21 mm", "12.6 mm"),
            ("-22.6 mm", "-21 mm", "-12.6 mm"),
        ):
            cone1(d, y, "z6_mf + t6_mp / 2 ul", "2.9 mm", a, b, JOIN)
            lo, hi = (c, b) if c[0] != "-" else (b, c)
            cyl(d, 1, y, "z6_mf + t6_mp / 2 ul", "1.45 mm", lo, hi)
    for a in ST6:
        rad(d, a, "z6_f + 1.6 mm", "1.45 mm", "13.6 mm", "21.6 mm", JOIN)
    for t in (-17.1, 17.1):
        rad(d, E6, "z6_ch + 5.5 mm", "1.45 mm", "21.2 mm", "29.2 mm", JOIN, t)
        rad(d, E6, "z6_ch + 5.5 mm", "2.75 mm", "29.2 mm", "30.8 mm", JOIN, t)


def j6_scr_out(d):
    for i in range(3):
        x, y = at("r6_sc", f"{60 + 120 * i} deg")
        sock(d, x, y, "z6_col + 1 mm", 25, 1)


def j6_base(d):
    """gripper base: rim over the flange, frame for the MG996R, pin of the second finger"""
    Z(d, "r6_c", "z6_t - 1.5 mm", "z6_t + 3 mm")
    ZC(d, "26.1 mm", "z6_t - 1.5 mm", "z6_t")
    sec(d, 11, 24, MID6 - 360 - 16, MID6 - 360 + 16, "z6_t", "z6_t + 3 mm", CUT)
    for a in A_TL:
        x, y = at("21 mm", f"{a} deg")
        ZC(d, "1.7 mm", "z6_t", "z6_t + 3 mm", x, y)
        cone(d, x, y, "3.2 mm", "z6_t + 3 mm", "z6_t + 1.3 mm")
    c = "z6_s"
    box(d, 1, "-26.5 mm", "30.5 mm", "z6_t + 1 mm", f"{c} + 12.4 mm", "12 mm", "16 mm")
    box(d, 1, "-19.5 mm", "-4 mm", "z6_t + 1 mm", f"{c} + 12.4 mm", "16 mm", "21.8 mm")
    box(
        d,
        1,
        "-18.8 mm",
        "22.5 mm",
        f"{c} - 10.1 mm",
        f"{c} + 10.1 mm",
        "8 mm",
        "18.3 mm",
        CUT,
    )
    box(
        d, 3, "23.9 mm", "30 mm", "-30 mm", "30 mm", "z6_t", "z6_t + 4 mm", CUT
    )  # room for the finger gears
    for y in ("-22.7 mm", "26.8 mm"):
        for z in ("5 mm", "-5 mm"):
            cyl(d, 1, y, f"{c} + {z}", "1.25 mm", "11 mm", "17 mm", CUT)
    cyl(d, 1, "-1 ul * y6_p", c, "2 mm - c_press / 2 ul", "18 mm", "22 mm", CUT)


def fin(sg, ph):
    """finger with a 24 T gear, origin on its pivot; sg = side, ph = tooth phase; blade in the middle of the tool"""

    def f(d):
        w = lambda y0, y1: (
            (f"{y0} mm - y6_p", f"{y1} mm - y6_p")
            if sg > 0
            else (f"y6_p - {y1} mm", f"y6_p - {y0} mm")
        )
        cyl(d, 1, "0 mm", "0 mm", "10.75 mm", "24.2 mm", "29.2 mm")
        for i in range(24):
            a = 2 * math.pi * i / 24 + ph
            poly(
                d,
                1,
                [
                    (
                        x * math.cos(a) - y * math.sin(a),
                        x * math.sin(a) + y * math.cos(a),
                    )
                    for x, y in tooth_(24, 1.0, 0.0, 0.15)
                ],
                "24.2 mm",
                "29.2 mm",
            )
        box(d, 1, *w(2, 14), "0 mm", "18 mm", "24.2 mm", "29.2 mm")
        box(d, 1, *w(0.4, 8.5), "13.2 mm", "18 mm", "-8 mm", "29.2 mm")
        box(d, 1, *w(0.4, 4.4), "13.2 mm", "L_grip - z6_s + 6 mm", "-8 mm", "8 mm")
        cyl(
            d,
            1,
            "0 mm",
            "0 mm",
            "2 mm + c_pin" if sg < 0 else "3.2 mm",
            "20 mm",
            "30 mm",
            CUT,
        )
        if sg > 0:
            for z in ("7 mm", "-7 mm"):
                cyl(d, 1, "0 mm", z, "0.8 mm", "20 mm", "30 mm", CUT)

    return f


def j6_servo(d):
    """MG996R, typical size, not measured; round horn"""
    c = "z6_s"
    box(
        d,
        1,
        "-18.5 mm",
        "22.2 mm",
        f"{c} - 9.85 mm",
        f"{c} + 9.85 mm",
        "-19 mm",
        "18 mm",
    )
    box(
        d,
        1,
        "-25.4 mm",
        "29.1 mm",
        f"{c} - 9.85 mm",
        f"{c} + 9.85 mm",
        "9.4 mm",
        "11.9 mm",
    )
    cyl(d, 1, "y6_p", c, "3 mm", "18 mm", "23.5 mm")
    cyl(d, 1, "y6_p", c, "9.5 mm", "21.8 mm", "24 mm")


LRIB6 = rlen(10.3, 26.0, -A06, -MID6, 95, 0.5)
RB6 = lambda q: (
    lambda d: poly(
        d,
        3,
        [(x, -y) for x, y in uloop(10.3, 26.0, 2.6, -A06, LRIB6, -(MID6 + q))[0]],
        "z6_ch + 1 mm",
        "z6_ch + 6.2 mm",
    )
)
_ph6 = math.pi / 24
J6P = [
    ("MotorPlate", j6_mplate),
    ("Body", j6_body),
    ("Spacer", j6_spacer),
    ("Sun", j6_sun),
    ("Planet", j6_planet),
    ("Hub", j6_hub),
    ("OutPlate", j6_out),
    ("EncPinion", j6_epin),
    ("EncMount", emount("27.2 mm - a6_enc", "z6_ch", "z6_g2", 12.3, 11.9, 13.6)),
    ("EncShim", j6_eshim),
    ("ToolFlange", j6_flange),
    ("GripBase", j6_base),
    ("FingerA", fin(1, 0.0)),
    ("FingerB", fin(-1, _ph6)),
]
J6B = [
    ("Motor_N14", j6_motor),
    ("Brg6804", brg("d_b4", "D_b4", "B_b4")),
    ("AS5600", board("z6_ch")),
    ("Magnet", lambda d: Z(d, "2 mm", "z6_ch + 3.9 mm", "z6_ch + 5.6 mm")),
    ("PlanetPin", lambda d: Z(d, "2 mm", "z6_h + 3.5 mm - 10 mm", "z6_h + 3.5 mm")),
    ("Dowels", j6_dow),
    ("ScrewsFixed", j6_scr_fix),
    ("ScrewsOut", j6_scr_out),
    ("Servo", j6_servo),
    (
        "FingerPin",
        lambda d: cyl(d, 1, "-1 ul * y6_p", "z6_s", "2 mm", "18.4 mm", "28.4 mm"),
    ),
    ("Ribbon_0", RB6(0)),
    ("Ribbon_p95", RB6(95)),
    ("Ribbon_m95", RB6(-95)),
]
FN6 = lambda n: jd(6) + f"\\S6_{n}.ipt"
_u6 = (E6 * 36 / 360) % 1
PH6 = round((E6 + 180 - (0.5 - _u6) * 360 / 28) % (360 / 28), 4)


def turnx(k, path, lead, expr, y, z):
    """turning about an axis parallel to x at y, z of the lead"""
    place(k, path, IDENT, (0, val(A, y) * 10, val(A, z) * 10))
    L = occ[lead]
    o = occ[k]
    C.AddFlushConstraint(pwp(L, 1), pwp(o, 1), 0)
    C.AddMateConstraint(wA(o, 1), pwp(L, 2), y)
    C.AddMateConstraint(wA(o, 1), pwp(L, 3), z)
    C.AddAngleConstraint(pwp(L, 2), pwp(o, 2), expr, 78593)


def j6_asm():
    D = asm(6)
    U = AC.Parameters.UserParameters
    for n, e, c in (
        ("q_in", "0 deg", "motor angle"),
        ("q_o6", "q_in / 5", "output = q6"),
        ("q_grip", "0 deg", "fingers, 0 = closed"),
    ):
        U.AddByExpression(n, e, "deg").Comment = c
    fixp("Body", FN6("Body"))
    for n in ("MotorPlate", "Spacer", "Motor_N14", "ScrewsFixed"):
        fixp(n, FN6(n), "Body")
    for k, z in (("BrgA", "z6_a"), ("BrgB", "z6_b")):
        place(k, FN6("Brg6804"), IDENT, (0, 0, val(A, z) * 10))
        rigid(k, "Body", IDENT, ("0 mm", "0 mm", z))
    turnp("Sun", FN6("Sun"), "Body", "q_in")
    turnp("Hub", FN6("Hub"), "Body", "q_o6")
    for n in (
        "OutPlate",
        "Dowels",
        "ScrewsOut",
        "ToolFlange",
        "GripBase",
        "Servo",
        "FingerPin",
    ):
        fixp(n, FN6(n), "Hub")
    turnx("FingerA", FN6("FingerA"), "Hub", "-1 ul * q_grip", "y6_p", "z6_s")
    turnx("FingerB", FN6("FingerB"), "Hub", "q_grip", "-1 ul * y6_p", "z6_s")
    for i in range(3):
        x, y = f"r6_p * cos( {120 * i} deg )", f"r6_p * sin( {120 * i} deg )"
        turnp(f"P_{i}", FN6("Planet"), "Hub", "10 deg - q_o6 * 48 / 18", x, y)
        turnp(f"PlanetPin_{i}", FN6("PlanetPin"), "Hub", "0 deg", x, y)
    ex, ey = f"a6_enc * cos( {E6} deg )", f"a6_enc * sin( {E6} deg )"
    for n in ("EncMount", "AS5600"):
        turnp(n, FN6(n), "Body", f"{E6} deg", ex, ey)
    turnp("BrgEnc", FN2("Brg6800"), "Body", "0 deg", ex, ey, "z6_ch + 0.4 mm")
    turnp(
        "EncPinion",
        FN6("EncPinion"),
        "Body",
        f"{PH6} deg - q_o6 * n_6g / n_6gp",
        ex,
        ey,
    )
    fixp("Magnet", FN6("Magnet"), "EncPinion")
    fixp("EncShim", FN6("EncShim"), "EncMount")
    fixp("Ribbon_0", FN6("Ribbon_0"), "Body")
    finish(D)
    return D


IG6 = [
    ("ScrewsFixed", "MotorPlate"),
    ("ScrewsFixed", "Body"),
    ("ScrewsFixed", "Motor_N14"),
    ("Sun", "Motor_N14"),
    ("PlanetPin", "Hub"),
    ("Dowels", "Hub"),
    ("Dowels", "OutPlate"),
    ("ScrewsOut", "Hub"),
    ("FingerPin", "GripBase"),
]
OR6 = [
    ["Motor_N14"],
    ["MotorPlate"],
    ["Sun"],
    ["P_0", "P_1", "P_2"],
    ["Hub", "PlanetPin_0", "PlanetPin_1", "PlanetPin_2"],
    [
        "Body",
        "ScrewsFixed",
        "EncMount",
        "AS5600",
        "EncPinion",
        "BrgEnc",
        "EncShim",
        "Magnet",
    ],
    ["BrgA"],
    ["Spacer"],
    ["BrgB"],
    ["OutPlate", "Dowels"],
    ["Ribbon_0"],
    ["ToolFlange", "ScrewsOut"],
    ["GripBase"],
    ["Servo", "FingerPin"],
    ["FingerA", "FingerB"],
]
TURN6 = (
    {
        "Hub",
        "OutPlate",
        "Dowels",
        "ScrewsOut",
        "ToolFlange",
        "GripBase",
        "Servo",
        "FingerPin",
        "FingerA",
        "FingerB",
    }
    | {f"P_{i}" for i in range(3)}
    | {f"PlanetPin_{i}" for i in range(3)}
)
