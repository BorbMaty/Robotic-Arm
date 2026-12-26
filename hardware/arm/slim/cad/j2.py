# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""J2 shoulder, detail design. Part frame: x = arm X, y = down, z = shoulder axis (arm Y); output turns by -q2."""

P0 = [
    ("c_press", "0.05 mm", "FIT: steel dowel seats, undersize on diameter"),
    ("c_brg", "0 mm", "FIT: bearing seats, added to the radius"),
    ("c_slide", "0.1 mm", "FIT: parts that slide into each other, on radius"),
    ("c_pin", "0.1 mm", "FIT: planet on its pin, on radius"),
    (
        "c_tooth",
        "0.1 mm",
        "FIT: tooth thinning at the pitch circle; encoder gears get half. Rebuild the gears after a change",
    ),
    (
        "c_mesh",
        "0.15 mm",
        "FIT: cycloid disc profile clearance, as in J2v2. Rebuild the discs after a change",
    ),
    ("c_fit", "0.2 mm", "FIT: cycloid output holes, on diameter, as in J2v2"),
]
P2 = [
    ("r2_o", "42.5 mm", "J2 outside radius"),
    ("y_link", "57 mm", "plane between J2/J3 and the upper link, from the arm plane"),
    ("l_arm", "90 mm", "shoulder to elbow (L2)"),
    ("d_ring", "5 mm", "ring and output pins, steel dowel"),
    ("R2_ring", "36 mm", "ring pin circle"),
    ("n_pin2", "19 ul", "ring pins"),
    ("n_lob2", "n_pin2 - 1 ul", ""),
    ("E2", "1.4 mm", "eccentricity"),
    ("b2_d", "6 mm", "disc width"),
    ("R2_out", "22.5 mm", "output pin circle"),
    ("d_b1", "12 mm", "6801"),
    ("D_b1", "21 mm", ""),
    ("B_b1", "5 mm", ""),
    ("d_b3", "17 mm", "6803"),
    ("D_b3", "26 mm", ""),
    ("B_b3", "5 mm", ""),
    ("d_b11", "55 mm", "6811"),
    ("D_b11", "72 mm", ""),
    ("B_b11", "9 mm", ""),
    ("d_b0", "10 mm", "6800"),
    ("D_b0", "19 mm", ""),
    ("B_b0", "5 mm", ""),
    ("L_m2", "39.1 mm", "C003, measured"),
    ("L_sh2", "19.5 mm", "C003 shaft, measured"),
    ("c_ax", "0.4 mm", "axial gap between turning parts"),
    ("z2_mf", "-25.5 mm", "motor face"),
    ("t2_mp", "4.5 mm", "motor plate"),
    ("z2_wr", "z2_mf + t2_mp", "rear of the web ring"),
    ("b2_p", "6 mm", "planet width"),
    ("z2_p", "z2_wr + 0.8 mm", "planets"),
    ("z2_c", "z2_p + b2_p + c_ax", "carrier"),
    ("t2_c", "4 mm", ""),
    ("z2_w", "z2_c + t2_c + c_ax", "web"),
    ("t2_w", "6.2 mm", ""),
    ("z2_d1", "z2_w + t2_w + 0.6 mm", "disc 1"),
    ("z2_d2", "z2_d1 + b2_d + 0.5 mm", "disc 2"),
    ("z2_h", "z2_d2 + b2_d + c_ax", "output hub"),
    ("z2_a", "z2_h + 2.7 mm", "6811 rear"),
    ("t_spc", "0.5 mm", "ring between the outer rings"),
    ("z2_b", "z2_a + B_b11 + t_spc", "6811 front"),
    ("z2_f", "z2_b + B_b11", "plate plane"),
    ("c_pre", "0.3 mm", "clamp gap"),
    ("z2_pl", "z2_f + 2.3 mm", "top of the plate"),
    ("z2_g", "z2_f + 2.7 mm", "encoder gear"),
    ("b_eg", "2.5 mm", ""),
    ("z2_col", "57.5 mm", "column top = link floor"),
    ("m_enc", "0.7 mm", "encoder gears"),
    ("n_2g", "56 ul", ""),
    ("n_2gp", "37 ul", ""),
    ("a2_enc", "m_enc * ( n_2g + n_2gp ) / 2 ul", "centre distance"),
    ("r2_col", "20 mm", "column, inside of the ribbon"),
    ("r2_ch", "39.5 mm", "inside of the cable chamber"),
    ("z2_ch", "z2_f + 6 mm", "floor of the cable chamber"),
    ("q_2stop", "112 deg", "hard stop, each way from the middle"),
    ("L_ring2", "18 mm", "ring dowel"),
    ("L_out2", "26 mm", "output dowel"),
    ("L_seat2", "L_out2 + z2_d1 - 0.1 mm - z2_h", "output pin seat"),
    ("chk_2tip", "z2_d1 - z2_mf - L_sh2 - 1 mm", "shaft tip to disc 1, at least 1"),
    (
        "chk_2rim",
        "r2_o - R2_ring - d_ring / 2 ul - 3.5 mm",
        "wall behind the ring pins, at least 3.5",
    ),
    (
        "chk_2web",
        "R2_out - D_b3 / 2 ul - d_ring / 2 ul - E2 - c_fit / 2 ul - 3 mm",
        "disc web to the bearing, at least 3",
    ),
    (
        "chk_2tipd",
        "r2_o - ( R2_ring - d_ring / 2 ul + 2 ul * E2 ) - 4 mm",
        "wall outside the disc, at least 4",
    ),
    (
        "chk_2rib",
        "D_b11 / 2 ul + 2.5 mm - R2_ring - 2 mm",
        "ring pins held by the rib, at least 2",
    ),
    ("chk_2ch", "y_link - z2_ch - 18.5 mm", "ribbon 17 wide + 1.5"),
    (
        "chk_2enc",
        "360 deg - 2 ul * q_2stop * n_2g / n_2gp - 5 deg",
        "encoder unambiguous, 5 deg spare",
    ),
    (
        "chk_2brd",
        "a2_enc - 23.3 mm / 2 ul - r2_col - 0.5 mm",
        "encoder board to the column, at least 0.5",
    ),
    ("chk_2seat", "L_seat2 - 12 mm", "output pin seat, at least 12"),
    ("chk_2mot", "36 mm - 27 mm - 5 mm", "motor corner to the screw heads"),
]
V2 = params(P0 + P2)
print({k: v for k, v in V2.items() if k[:3] == "chk" or k[:3] == "z2_"})
ENC = 90.0
ZR = "0 mm"
A_RAD2 = [
    9.4737 + 18.94737 * k for k in (-9, -6, -4, -1)
]  # radial screws between two ring pins
A_CAN2 = [0, 180, -90]


def j2_mplate(d):
    Z(d, "36.4 mm", "z2_mf", "z2_wr")
    ZC(d, "11.2 mm", "z2_mf", "z2_wr")
    for i in range(4):
        a = f"{45 + 90 * i} deg"
        x, y = at("21.92 mm", a)
        ZC(d, "1.7 mm", "z2_mf", "z2_wr", x, y)
        cone(d, x, y, "3.2 mm", "z2_wr", "z2_wr - 1.7 mm")
        x, y = at("32.5 mm", a)
        ZC(d, "1.7 mm", "z2_mf", "z2_wr", x, y)


def j2_webring(d):
    Z(d, "36.4 mm", "z2_wr", "z2_w + t2_w")
    int_(d, 48, 1.0, "z2_wr", "z2_w", tooth0=False)
    ZC(d, "9 mm", "z2_w", "z2_w + t2_w")
    ZC(d, "D_b1 / 2 ul + c_brg", "z2_w + t2_w - B_b1 - 0.2 mm", "z2_w + t2_w")
    P(
        d,
        "R2_ring",
        "0 deg",
        "d_ring / 2 ul + 0.05 mm",
        "z2_w + t2_w - 2.3 mm",
        "z2_w + t2_w",
        19,
    )
    for i in range(4):
        P(d, "32.5 mm", f"{45 + 90 * i} deg", "2 mm", "z2_wr", "z2_wr + 5.5 mm")
    for a in A_RAD2:
        rad(d, a, "z2_w + t2_w / 2 ul", "2 mm", "30.9 mm", "37 mm")
    for a in A_CAN2:
        rad(d, a, "z2_wr + 4.5 mm", "2 mm", "30.9 mm", "37 mm")


def j2_house(d):
    zr = "z2_wr + 9 mm"
    Z(d, "r2_o", zr, "y_link - 0.5 mm")
    box(d, 3, "-44 mm", "44 mm", "42 mm", "48.5 mm", zr, "z2_f")
    for s in ("28 mm", "-31 mm"):
        box(d, 3, s, f"{s} + 3 mm", "20 mm", "44 mm", zr, "z2_f")
    box(d, 3, "-28 mm", "28 mm", "38 mm", "42.5 mm", zr, "z2_f")
    ZC(d, "36.4 mm + c_slide", zr, "z2_d1 - 0.1 mm")
    ZC(
        d,
        "R2_ring - d_ring / 2 ul + 2 ul * E2 + 0.3 mm",
        "z2_d1 - 0.1 mm",
        "z2_h + 0.2 mm",
    )
    ZC(d, "33 mm", "z2_h", "z2_a")
    ZC(d, "D_b11 / 2 ul + c_brg", "z2_a", "z2_ch")
    ZC(d, "r2_ch", "z2_ch", "y_link")
    P(
        d,
        "R2_ring",
        "0 deg",
        "d_ring / 2 ul - c_press / 2 ul",
        "z2_w + t2_w - 2.3 mm",
        "z2_w + t2_w - 2.3 mm + L_ring2 + 0.1 mm",
        19,
    )
    for a in A_RAD2:
        rcsk(d, a, "z2_w + t2_w / 2 ul", "r2_o", "35 mm")
    for x in ("40 mm", "-40 mm"):
        for z in ("-7 mm", "10 mm", "26.5 mm"):
            cyl(d, 2, x, z, "1.7 mm", "40 mm", "49 mm", CUT)
    # encoder window and pads
    for t0 in (14.4, -23.5):
        rwin(
            d,
            ENC,
            t0,
            t0 + 9.1,
            "z2_f - 1 mm",
            "z2_ch + 10.5 mm",
            "37.5 mm",
            "r2_o - 0.4 mm",
            JOIN,
        )
    for s in (-1, 1):
        rad(d, ENC, "z2_ch + 5.5 mm", "1.25 mm", "34 mm", "44 mm", CUT, s * 18.6)
    rwin(d, ENC, -14.3, 14.3, "z2_g - 0.4 mm", "z2_ch + 11 mm", "30 mm", "44 mm", CUT)
    # stop blocks (two radial screws each), bearing set screws
    for s in (-1, 1):
        for q in (33.5, 47.5):
            rcsk(d, ENC + s * q, "z2_f + 2.9 mm", "r2_o", "35 mm")
    for a in (-45, -135):
        rad(d, a, "z2_f + 1.7 mm", "1.25 mm", "34 mm", "44 mm")
    # cable: tie notches at 32 deg, wire window
    rwin(d, 32, -1.8, 1.8, "y_link - 1.8 mm", "y_link", "38 mm", "44 mm")
    rwin(d, 32, -1.8, 1.8, "z2_ch + 0.1 mm", "z2_ch + 1.6 mm", "38 mm", "44 mm")
    rwin(d, 32, -1.8, 1.8, "z2_ch", "y_link", "41.3 mm", "44 mm")
    rwin(d, 48.5, -5.5, 5.5, "z2_ch + 1.2 mm", "y_link - 1.5 mm", "33 mm", "44 mm")


def j2_spacer(d):
    Z(d, "36 mm - c_slide", "z2_a + B_b11", "z2_b")
    ZC(d, "34.2 mm", "z2_a + B_b11", "z2_b")


def j2_stop(d):
    sec(d, 30.3, 35.9, ENC + 27 - 1.0, ENC + 54, "z2_f + 0.1 mm", "z2_ch - 0.3 mm")
    for q in (33.5, 47.5):
        rad(d, ENC + q, "z2_f + 2.9 mm", "1.25 mm", "30 mm", "36 mm")


def j2_sun(d):
    Z(d, "7 mm", "z2_mf + 2.4 mm", "z2_p")
    ext(d, 18, 1.0, "z2_p", "z2_p + b2_p")
    dbore(d, "z2_mf + 2.4 mm", "z2_p + b2_p")


def j2_planet(d):
    ext(d, 15, 1.0, "z2_p", "z2_p + b2_p")
    ZC(d, "2 mm + c_pin", "z2_p", "z2_p + b2_p")


def hexcut(d, af, s0, s1, op):
    r = af / math.sqrt(3)
    poly(
        d,
        3,
        [
            (
                r * math.cos(math.radians(30 + 60 * i)),
                r * math.sin(math.radians(30 + 60 * i)),
            )
            for i in range(6)
        ],
        s0,
        s1,
        op,
    )


def j2_carrier(d):
    Z(d, "21 mm", "z2_c", "z2_c + t2_c")
    hexcut(d, 10.1, "z2_c", "z2_c + t2_c", CUT)
    P(d, "16.5 mm", "0 deg", "2 mm - c_press / 2 ul", "z2_c", "z2_c + t2_c", 3)


def j2_ecc(d):
    f1 = "z2_d1 + b2_d + 0.25 mm - 0.5 mm"
    f2 = "z2_d1 + b2_d + 0.25 mm + 0.5 mm"
    hexcut(d, 10.0, "z2_c + 0.1 mm", "z2_w - 0.1 mm", JOIN)
    Z(d, "d_b1 / 2 ul", "z2_w - 0.1 mm", "z2_h + B_b1 - 0.1 mm")
    Z(d, "d_b3 / 2 ul", "z2_d1 - 0.5 mm", f1, x="E2")
    Z(d, "9.4 mm", f1, f2)
    Z(d, "d_b3 / 2 ul", f2, "z2_h - 0.3 mm", x="-1 ul * E2")
    ZC(d, "3 mm", "z2_c", "z2_mf + L_sh2 + 1 mm")


def j2_disc(d):
    b0, b1 = "z2_d1", "z2_d1 + b2_d"
    spl(d, cyc_pts(36.0, 1.4, 19, 2.5, FIT["c_mesh"]), b0, b1)
    ZC(d, "11.5 mm", b0, b1)
    ZC(d, "D_b3 / 2 ul + c_brg", "z2_d1 + 0.75 mm", b1)
    P(d, "R2_out", "0 deg", "d_ring / 2 ul + E2 + c_fit / 2 ul", b0, b1, 8)


def j2_hub(d):
    Z(d, "29 mm", "z2_h", "z2_a")
    Z(d, "d_b11 / 2 ul", "z2_a", "z2_f - c_pre")
    ZC(d, "9 mm", "z2_h", "z2_f")
    ZC(d, "D_b1 / 2 ul + c_brg", "z2_h", "z2_h + B_b1")
    P(
        d,
        "R2_out",
        "0 deg",
        "d_ring / 2 ul - c_press / 2 ul",
        "z2_h",
        "z2_h + L_seat2 + 0.1 mm",
        8,
    )
    P(d, "23.5 mm", "0 deg", "2 mm", "z2_f - c_pre - 6 mm", "z2_f", 6)
    P(d, "15 mm", "30 deg", "2 mm", "z2_f - c_pre - 6 mm", "z2_f", 6)
    P(d, "15 mm", "30 deg", "1.7 mm", "z2_f - 12 mm", "z2_f", 6)
    P(
        d,
        "15 mm",
        "60 deg",
        "d_ring / 2 ul - c_press / 2 ul",
        "z2_f - c_pre - 8 mm",
        "z2_f",
        3,
    )


def j2_out(d):
    z = "z2_g + b_eg"
    Z(d, "30 mm", "z2_f", "z2_pl")
    Z(d, "18.4 mm", "z2_pl", "z2_g")
    ext(d, 56, 0.7, "z2_g", z)
    Z(d, "r2_col", z, "z2_col")
    sec(d, 29.0, 34.0, -14, 14, "z2_f + 0.4 mm", "z2_ch - 0.9 mm")
    ZC(d, "9 mm", "z2_f", "z2_col")
    P(d, "15 mm", "30 deg", "1.7 mm", "z2_f", "z2_col", 6)
    P(d, "15 mm", "60 deg", "d_ring / 2 ul + 0.02 mm", "z2_f", "z2_f + 8.5 mm", 3)
    P(
        d,
        "15 mm",
        "60 deg",
        "d_ring / 2 ul - c_press / 2 ul",
        "z2_col - 6.2 mm",
        "z2_col",
        3,
    )
    for i in range(6):
        x, y = at("23.5 mm", f"{60 * i} deg")
        ZC(d, "1.7 mm", "z2_f", "z2_pl", x, y)
        cone(d, x, y, "3.2 mm", "z2_pl", "z2_pl - 1.7 mm")
    x, y = at("17 mm", "0 deg")
    ZC(d, "1.9 mm", "z2_ch + 0.6 mm", "z2_col", x, y)
    rwin(d, 0, -1.9, 1.9, "z2_ch + 0.6 mm", "z2_ch + 2.4 mm", "17 mm", "21 mm")


def j2_can(d):
    zr = "z2_mf - L_m2 - 5 mm"
    zf = "z2_wr + 8.9 mm"
    Z(d, "r2_o", zr, zf)
    ZC(d, "36.4 mm + c_slide + 0.1 mm", "z2_mf - 0.5 mm", zf)
    ZC(d, "39.5 mm", f"{zr} + 2.5 mm", "z2_mf - 4 mm")
    cone(d, "0 mm", "0 mm", "39.5 mm", "z2_mf - 4 mm", "z2_mf - 0.5 mm")
    for a in A_CAN2:
        rcsk(d, a, "z2_wr + 4.5 mm", "r2_o", "35 mm")
    for i in range(12):
        if i != 3:
            rwin(
                d,
                30 * i,
                -3,
                3,
                "z2_mf - L_m2 + 4 mm",
                "z2_mf - 10 mm",
                "38 mm",
                "44 mm",
            )
    f = box(d, 3, "10 mm", "32 mm", "-2 mm", "2 mm", zr, f"{zr} + 2.5 mm", CUT)
    patt(d, f, 6)
    rwin(d, 90, -6, 6, f"{zr} + 4 mm", f"{zr} + 14 mm", "38 mm", "44 mm")


def j2_epin(d):
    c = "z2_g + b_eg"
    ext(d, 37, 0.7, "z2_g + 0.1 mm", f"{c} - 0.1 mm")
    Z(d, "6.5 mm", f"{c} - 0.1 mm", "z2_ch + 0.4 mm")
    Z(d, "d_b0 / 2 ul", "z2_ch + 0.4 mm", "z2_ch + 5.6 mm")
    ZC(d, "2.05 mm", "z2_ch + 3.9 mm", "z2_ch + 5.6 mm")


def j2_emount(d):
    """origin on the pinion axis, +y outwards; bearing from the gear side, board from the front"""
    o = "r2_o - a2_enc"
    t = "z2_ch + 10.7 mm"
    b = "z2_ch + 0.3 mm"
    box(d, 3, "-14 mm", "14 mm", "-12 mm", "14.6 mm", b, t)
    box(d, 3, "-23.5 mm", "23.5 mm", o, f"{o} + 3 mm", b, t)
    box(d, 3, "-14 mm", "14 mm", f"{o} + 0.5 mm", "15.4 mm", "z2_g - 0.2 mm", b)
    ZC(d, "14 mm", "z2_g - 0.3 mm", b)
    ZC(d, "D_b0 / 2 ul + c_brg", b, "z2_ch + 5.4 mm")
    ZC(d, "8 mm", "z2_ch + 5 mm", "z2_ch + 6.5 mm")
    box(d, 3, "-11.8 mm", "11.8 mm", "-12.1 mm", "11.8 mm", "z2_ch + 6.4 mm", t, CUT)
    for x in ("8 mm", "-8 mm"):
        for y in ("8 mm", "-8 mm"):
            Z(d, "2.7 mm", "z2_ch + 6.2 mm", "z2_ch + 8.1 mm", x=x, y=y)
            ZC(d, "1.25 mm", "z2_ch + 4.5 mm", "z2_ch + 8.1 mm", x, y)
    for x in ("18.6 mm", "-18.6 mm"):
        cyl(d, 2, x, "z2_ch + 5.5 mm", "1.7 mm", f"{o} - 1 mm", f"{o} + 4 mm", CUT)
        cyl(d, 2, x, "z2_ch + 5.5 mm", "3.1 mm", f"{o} + 2 mm", f"{o} + 4 mm", CUT)
    box(d, 3, "-6 mm", "6 mm", "10 mm", "16 mm", "z2_ch + 7 mm", t, CUT)


def j2_eshim(d):
    """under the flange of the encoder mount: print 0.2 / 0.4 / 0.6 thick, keep the one that meshes without play"""
    o = "r2_o - a2_enc"
    for s in ("14.4 mm", "-23.5 mm"):
        box(
            d,
            3,
            s,
            f"{s} + 9.1 mm",
            f"{o} - 0.4 mm",
            o,
            "z2_ch + 0.8 mm",
            "z2_ch + 10.2 mm",
        )
    for x in ("18.6 mm", "-18.6 mm"):
        cyl(d, 2, x, "z2_ch + 5.5 mm", "1.7 mm", f"{o} - 1 mm", f"{o} + 1 mm", CUT)


# ---- bought parts and fasteners, drawn in the joint frame
def j2_motor(d):
    motor_(d, "z2_mf", "L_m2", "L_sh2", "1.9 mm")


def brg(b, D, B):
    return lambda d: (Z(d, f"{D} / 2 ul", "0 mm", B), ZC(d, f"{b} / 2 ul", "0 mm", B))


def j2_board(d):
    box(
        d,
        3,
        "-11.65 mm",
        "11.65 mm",
        "-11.65 mm",
        "11.65 mm",
        "z2_ch + 8.1 mm",
        "z2_ch + 9.5 mm",
    )
    box(d, 3, "-2.5 mm", "2.5 mm", "-2 mm", "2 mm", "z2_ch + 6.6 mm", "z2_ch + 8.1 mm")


def j2_magnet(d):
    Z(d, "2 mm", "z2_ch + 3.9 mm", "z2_ch + 5.6 mm")


def j2_rpins(d):
    P(
        d,
        "R2_ring",
        "0 deg",
        "d_ring / 2 ul",
        "z2_w + t2_w - 2.2 mm",
        "z2_w + t2_w - 2.2 mm + L_ring2",
        19,
        JOIN,
    )


def j2_opins(d):
    P(
        d,
        "R2_out",
        "0 deg",
        "d_ring / 2 ul",
        "z2_h + L_seat2 - L_out2",
        "z2_h + L_seat2",
        8,
        JOIN,
    )


def j2_ppin(d):
    Z(d, "2 mm", "z2_c + t2_c - 10 mm", "z2_c + t2_c")


def j2_dowels(d):
    P(d, "15 mm", "60 deg", "d_ring / 2 ul", "z2_f - 8 mm", "z2_f + 8 mm", 3, JOIN)
    P(d, "15 mm", "60 deg", "d_ring / 2 ul", "z2_col - 6 mm", "z2_col + 6 mm", 3, JOIN)


def j2_scr_fix(d):
    """everything that holds the fixed parts together"""
    for i in range(4):
        x, y = at("21.92 mm", f"{45 + 90 * i} deg")
        cskz(d, x, y, "z2_wr", 8, 1)
        x, y = at("32.5 mm", f"{45 + 90 * i} deg")
        sock(d, x, y, "z2_mf", 8, -1)
    for a in A_RAD2:
        cskr(d, a, "z2_w + t2_w / 2 ul", "r2_o", 10)
    for a in A_CAN2:
        cskr(d, a, "z2_wr + 4.5 mm", "r2_o", 10)
    for s in (-1, 1):
        for q in (33.5, 47.5):
            cskr(d, ENC + s * q, "z2_f + 2.9 mm", "r2_o", 10)
    for a in (-45, -135):
        rad(d, a, "z2_f + 1.7 mm", "1.45 mm", "34.5 mm", "r2_o", JOIN)
    for t in (-18.6, 18.6):
        rad(d, ENC, "z2_ch + 5.5 mm", "1.45 mm", "35 mm", "43.4 mm", JOIN, t)
        rad(d, ENC, "z2_ch + 5.5 mm", "2.75 mm", "44.6 mm", "46.2 mm", JOIN, t)
        rad(d, ENC, "z2_ch + 5.5 mm", "1.45 mm", "43 mm", "45 mm", JOIN, t)


def j2_scr_out(d):
    """turn with the output: 6 M3x8 csk for the preload, 6 M3x40 through the link"""
    for i in range(6):
        x, y = at("23.5 mm", f"{60 * i} deg")
        cskz(d, x, y, "z2_pl", 8, 1)
        x, y = at("15 mm", f"{30 + 60 * i} deg")
        sock(d, x, y, "z2_col + 6 mm", 40, 1)


def uloop(ri, ro, th, a0, L, a1):
    """flat ribbon: outer strand from a0 downwards to aL, U-turn, inner strand back up to a1; length L on the middle line (geometry only)"""
    r1, r0 = ri + th / 2, ro - th / 2
    Rm = (r0 - r1) / 2
    # lengths: r0*(a0-aL)+pi*Rm+r1*(a1-aL)=L
    aL = math.degrees(
        (r0 * math.radians(a0) + r1 * math.radians(a1) + math.pi * Rm - L) / (r0 + r1)
    )
    rm = (ri + ro) / 2
    a = math.radians(aL)
    c = (rm * math.cos(a), rm * math.sin(a))
    arc = lambda r, p, q: [
        (r * math.cos(math.radians(x)), r * math.sin(math.radians(x)))
        for x in lins(p, q, max(4, int(abs(q - p) / 4)))
    ]
    U = lambda q, rev: [
        (
            c[0] + q * (math.cos(t) * math.cos(a) + math.sin(t) * math.sin(a)),
            c[1] + q * (math.cos(t) * math.sin(a) - math.sin(t) * math.cos(a)),
        )
        for t in (
            [math.pi * i / 18 for i in range(1, 18)][::-1]
            if rev
            else [math.pi * i / 18 for i in range(1, 18)]
        )
    ]
    R = (ro - ri) / 2
    return arc(ro, a0, aL) + U(R, 0) + arc(ri, aL, a1) + arc(ri + th, a1, aL) + U(
        R - th, 1
    ) + arc(ro - th, aL, a0), aL


LRIB2 = 180.7


def j2_ribbon(q):
    def f(d):
        poly(
            d,
            3,
            uloop(20.3, 39.2, 2.6, 24, LRIB2, -90 + q)[0],
            "z2_ch + 1.2 mm",
            "z2_ch + 18.2 mm",
        )

    return f


J2P = [
    ("MotorPlate", j2_mplate),
    ("WebRing", j2_webring),
    ("Housing", j2_house),
    ("Spacer", j2_spacer),
    ("StopBlock", j2_stop),
    ("Sun", j2_sun),
    ("Planet", j2_planet),
    ("Carrier", j2_carrier),
    ("Eccentric", j2_ecc),
    ("Disc", j2_disc),
    ("Hub", j2_hub),
    ("OutPlate", j2_out),
    ("Can", j2_can),
    ("EncPinion", j2_epin),
    ("EncMount", j2_emount),
    ("EncShim", j2_eshim),
]
J2B = [
    ("Motor_C003", j2_motor),
    ("Brg6801", brg("d_b1", "D_b1", "B_b1")),
    ("Brg6803", brg("d_b3", "D_b3", "B_b3")),
    ("Brg6811", brg("d_b11", "D_b11", "B_b11")),
    ("Brg6800", brg("d_b0", "D_b0", "B_b0")),
    ("AS5600", j2_board),
    ("Magnet", j2_magnet),
    ("RingPins", j2_rpins),
    ("OutPins", j2_opins),
    ("PlanetPin", j2_ppin),
    ("Dowels", j2_dowels),
    ("ScrewsFixed", j2_scr_fix),
    ("ScrewsOut", j2_scr_out),
    ("Ribbon_0", j2_ribbon(0)),
    ("Ribbon_p112", j2_ribbon(112)),
    ("Ribbon_m112", j2_ribbon(-112)),
]

FN2 = lambda n: jd(2) + f"\\S2_{n}.ipt"


def j2_asm():
    D = asm(2)
    U = AC.Parameters.UserParameters
    for n, e, c in (
        ("q_in", "0 deg", "motor angle, turns the whole drive"),
        ("q_c2", "q_in * 3 / 11", "carrier and eccentric"),
        ("q_o2", "-1 ul * q_c2 / 18", "output, = -q2"),
    ):
        U.AddByExpression(n, e, "deg").Comment = c
    fixp("Housing", FN2("Housing"))
    for n in (
        "WebRing",
        "MotorPlate",
        "Can",
        "Spacer",
        "StopBlock",
        "Motor_C003",
        "RingPins",
        "ScrewsFixed",
    ):
        fixp(n, FN2(n), "Housing")
    flipy("StopBlockB", FN2("StopBlock"), "Housing", "2 ul * ( z2_f + 2.9 mm )")
    for k, n, z in (
        ("BrgWeb", "Brg6801", "z2_w + t2_w - B_b1 - 0.2 mm"),
        ("BrgA", "Brg6811", "z2_a"),
        ("BrgB", "Brg6811", "z2_b"),
    ):
        place(k, FN2(n), IDENT, (0, 0, val(A, z) * 10))
        rigid(k, "Housing", IDENT, ("0 mm", "0 mm", z))
    turnp("Sun", FN2("Sun"), "Housing", "q_in")
    turnp("Carrier", FN2("Carrier"), "Housing", "q_c2")
    turnp("Eccentric", FN2("Eccentric"), "Housing", "q_c2")
    turnp("Hub", FN2("Hub"), "Housing", "q_o2")
    for n in ("OutPlate", "OutPins", "Dowels", "ScrewsOut"):
        fixp(n, FN2(n), "Hub")
    place("BrgHub", FN2("Brg6801"), IDENT, (0, 0, val(A, "z2_h") * 10))
    rigid("BrgHub", "Hub", IDENT, ("0 mm", "0 mm", "z2_h"))
    for i in range(3):
        x, y = f"16.5 mm * cos( {120 * i} deg )", f"16.5 mm * sin( {120 * i} deg )"
        turnp(f"Planet{i}", FN2("Planet"), "Carrier", "-1 ul * q_c2 * 48 / 15", x, y)
        turnp(f"PlanetPin{i}", FN2("PlanetPin"), "Carrier", "0 deg", x, y)
    for k, s, z, o in (
        ("1", "", "0 mm", "0 deg"),
        ("2", "-1 ul * ", "z2_d2 - z2_d1", "90 deg"),
    ):
        x, y = s + "E2 * cos( q_c2 )", s + "E2 * sin( q_c2 )"
        turnp("Disc" + k, FN2("Disc"), "Housing", f"q_o2 + {o}", x, y, z)
        b = "z2_d1 + 0.75 mm" if k == "1" else "z2_d2 + 0.75 mm"
        turnp("BrgDisc" + k, FN2("Brg6803"), "Housing", "q_c2", x, y, b)
    for n in ("EncMount", "AS5600"):
        turnp(n, FN2(n), "Housing", "0 deg", "0 mm", "a2_enc")
    turnp(
        "BrgEnc", FN2("Brg6800"), "Housing", "0 deg", "0 mm", "a2_enc", "z2_ch + 0.4 mm"
    )
    turnp(
        "EncPinion",
        FN2("EncPinion"),
        "Housing",
        "2.4324 deg - q_o2 * n_2g / n_2gp",
        "0 mm",
        "a2_enc",
    )
    fixp("Magnet", FN2("Magnet"), "EncPinion")
    fixp("EncShim", FN2("EncShim"), "EncMount")
    fixp("Ribbon_0", FN2("Ribbon_0"), "Housing")
    for n in ("Link", "LinkCover", "ScrewsLink", "PlugLink"):
        if os.path.exists(FN2(n)):
            fixp(n, FN2(n), "Hub")
    finish(D)
    return D


IG2 = [
    ("Sun", "Motor_C003"),
    ("ScrewsLink", "Link"),
    ("Link", "Dowels"),
    ("RingPins", "Housing"),
    ("OutPins", "Hub"),
    ("PlanetPin", "Carrier"),
    ("Dowels", "Hub"),
    ("Dowels", "OutPlate"),
    ("ScrewsFixed", "Housing"),
    ("ScrewsFixed", "StopBlock"),
    ("ScrewsFixed", "Motor_C003"),
]
