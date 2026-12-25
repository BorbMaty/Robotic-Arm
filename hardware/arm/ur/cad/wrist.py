# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""J4, J5, J6 and the elbow. J4 can = front half of the forearm, J5 can = link L4 (hangs on the J4 column), J6 can = link L5 (stands on the J5 column).

Elbow = rear half of the forearm, drawn in the frame of J3. J4 36:1, J5 25:1, J6 5:1.
"""


# ---- elbow (link L3, rear half), frame of J3
def e_body(d):
    Z(d, "r_el", "z3_x", "z3_e + 4 mm")
    cyl(d, 1, "0 mm", "z3_e", "r_fore", "0 mm", "x_jf")
    cyl(d, 1, "0 mm", "z3_e", "r_fore - t_tube - c_slide", "x_jf - 5 mm", "x_jf + l_sf")
    ZC(d, "r_el - 3 mm", "z3_x + 6 mm", "z3_e + 40 mm")
    cyl(
        d,
        1,
        "0 mm",
        "z3_e",
        "r_fore - t_tube - c_slide - 3 mm",
        "0 mm",
        "x_jf + l_sf",
        CUT,
    )
    # the bore above also takes the tube away under the saddle of the cap: a thin tube goes on inwards, so that no cable shows there
    cyl(d, 1, "0 mm", "z3_e", "r_fore", "14 mm", "31 mm")
    cyl(d, 1, "0 mm", "z3_e", "r_fore - 1.6 mm", "13 mm", "28.5 mm", CUT)
    cyl(d, 1, "0 mm", "z3_e", "r_fore - t_tube - c_slide - 3 mm", "28 mm", "32 mm", CUT)
    r, n, a, dd = COLP[3]
    P(d, f"{r} mm", f"{a} deg", "1.7 mm", "z3_x", "z3_x + 6 mm", 3)
    P(d, f"{r} mm", f"{a} deg", "3.1 mm", "z3_x + 4 mm", "z3_x + 6 mm", 3)
    P(d, f"{r} mm", f"{dow(3)[0]} deg", "2.52 mm", "z3_x", "z3_x + 4.3 mm", 3)
    slot(d, 3, 3, "z3_x", "z3_x + 6 mm", "0 mm", "0 mm", 1, beta(3))
    # tie bridge for the wires beside the slot
    x, y = 24 * math.cos(math.radians(beta(3))), 24 * math.sin(math.radians(beta(3)))
    box(
        d,
        3,
        f"{x - 5:.2f} mm",
        f"{x + 5:.2f} mm",
        f"{y - 0.5:.2f} mm",
        f"{y + 2.5:.2f} mm",
        "z3_x + 5.5 mm",
        "z3_x + 13 mm",
    )
    box(
        d,
        3,
        f"{x - 1.7:.2f} mm",
        f"{x + 1.7:.2f} mm",
        f"{y - 1:.2f} mm",
        f"{y + 3:.2f} mm",
        "z3_x + 9 mm",
        "z3_x + 10.6 mm",
        CUT,
    )
    for a in (90, 180, 270):
        rcsk(d, a, "z3_e - 1 mm", "r_el", "29 mm")
    tube_screws(d, "x_jf + l_sf / 2 ul", "z3_e", "r_fore - t_tube - c_slide", "thread")


def e_cap(d):
    """round end of the elbow; behind it are the plugs and the screws of the J3 column"""
    z0, z1 = "z3_e + 4.1 mm", "z3_e + r_el"
    Z(d, "r_el", z0, z1)
    fillet_end(d, v_("z3_e") + v_("r_el"), v_("r_el"), 26)
    Z(d, "r_el - 3.1 mm", "z3_e - 5 mm", z0)
    ZC(d, "r_el - 6 mm", "z3_e - 5 mm", "z3_e + 9 mm")
    cone(d, "0 mm", "0 mm", "r_el - 6 mm", "z3_e + 9 mm", "z3_e + 27 mm")
    cyl(d, 1, "0 mm", "z3_e", "r_fore + 0.2 mm", "13.7 mm", "40 mm", CUT)
    for a in (90, 180, 270):
        rad(d, a, "z3_e - 1 mm", "1.25 mm", "26 mm", "33 mm")


def e_scr(d):
    for a in (90, 180, 270):
        cskr(d, a, "z3_e - 1 mm", "r_el", 6)
    tube_screws(d, "x_jf + l_sf / 2 ul", "z3_e", "r_fore", "screw")


def band(x, z, r, w=10):
    """black band over the four screws of a tube joint, open at the bottom so that it snaps on"""

    def f(d):
        a, b = f"{x} - {w / 2} mm", f"{x} + {w / 2} mm"
        cyl(d, 1, "0 mm", z, f"{r} + 1.2 mm", a, b)
        cyl(d, 1, "0 mm", z, f"{r} + 0.02 mm", a, b, CUT)
        box(d, 1, "-3 mm", "3 mm", z, f"{z} + 40 mm", a, b, CUT)

    return f


# ---- J4
def j4_house(d):
    Z(d, "r4_o", f"{CAPZ[4]} mm", "L4")
    xe = "x_jf - L_fore"
    cyl(d, 1, "0 mm", "z4_t", "r_fore", xe, "-15 mm")
    seat_end(d, 4)
    rear_cuts(d, 4)
    for a in RNG[4]:
        rcsk(d, a, "z4_c + t4_c / 2 ul", "r4_o", "25.5 mm")
    cyl(d, 1, "0 mm", "z4_t", "r_fore - t_tube", xe, "-30.2 mm", CUT)
    cyl(d, 1, "0 mm", "z4_t", "r_fore - t_tube + 1.6 mm", "-37 mm", "-30.2 mm", CUT)
    # 17 wires: tube -> window -> groove in the encoder layer -> chamber; 4 wires go to the motor
    q = math.degrees(6.6 / 27)
    sec(d, 25.5, 28.8, 180 - q, 180 + q, "z4_p + 0.2 mm", "z4_ch + 0.5 mm", CUT)
    rwin(d, 180, -6.5, 6.5, "z4_p + 0.2 mm", "z4_t + r_fore - 1.5 mm", "26 mm", "31 mm")
    rwin(d, 180, -4, 4, "z4_t - r_fore + 2.6 mm", "z4_f - 0.2 mm", "26 mm", "31 mm")
    tube_screws(d, f"{xe} + l_sf / 2 ul", "z4_t", "r_fore", "hole")


def j4_scr_fix(d):
    scr_common(d, 4)
    for a in RNG[4]:
        cskr(d, a, "z4_c + t4_c / 2 ul", "r4_o", 10)


J4P = (
    common_parts(4)
    + planet_parts(4)
    + [
        ("Housing", j4_house),
        ("Cap", u_cap(4)),
        ("ScrewsFixed", j4_scr_fix),
        ("ScrewsOut", lambda d: scr_out(d, 4, 30, 5.0)),
    ]
)


# ---- J5; J4 stands on its +y side, J4 frame (x, y) -> (x, z5_j + y)
def j5_house(d):
    Z(d, "r5_o", f"{CAPZ[5]} mm", "L5")
    cyl(d, 2, "0 mm", "z5_j", "r5_o - 0.5 mm", "8 mm", "r5_o")
    seat_end(d, 5)
    rear_cuts(d, 5)
    for a in RNG[5]:
        rcsk(d, a, "z5_c + t5_c / 2 ul", "r5_o", "20.5 mm")
    r, n, a, dd = COLP[4]
    P_ = lambda b: (
        f"{r * math.cos(math.radians(b)):.4f} mm",
        f"z5_j + {r * math.sin(math.radians(b)):.4f} mm",
    )
    for i in range(3):
        x, z = P_(a + 120 * i)
        cyl(d, 2, x, z, "1.7 mm", "19 mm", "r5_o", CUT)
        cyl(d, 2, x, z, "3.2 mm", "14 mm", "r5_o - 5 mm", CUT)
        w, sg, sk, o = _sk(d, 2, "r5_o - 5 mm")
        p = sk.ModelToSketchSpace(
            tg.CreatePoint(val(d, x), val(d, "r5_o - 5 mm"), val(d, z))
        )
        sk.SketchCircles.AddByCenterRadius(tg.CreatePoint2d(p.X, p.Y), 0.32)
        _tap(d, sk, sg, "r5_o - 5 mm", "r5_o - 3.3 mm", CUT)
        x, z = P_(dow(4)[i])
        cyl(d, 2, x, z, "2.02 mm", "r5_o - 3.3 mm", "r5_o", CUT)
    # wires: slot beside the J4 column -> duct in the wall, down to motor and multiplexer, up to the chamber
    slot(d, 4, 2, "r5_o - 6 mm", "r5_o + 0.5 mm", "0 mm", "z5_j", 1, beta(4))
    c = ANG[5]["DU"]
    sec(d, 22.9, 25.7, c - 12.9, c + 12.9, "z5_f - 10 mm", "z5_ch + 0.1 mm", CUT)
    sec(
        d, 22.9, 28, 115, 145, "z5_j - 7 mm", "z5_j + 9 mm", CUT
    )  # from the slot sideways into the duct, which has to pass beside the column screws
    # pocket for the multiplexer
    sec(d, 23.0, 24.6, 270 - 29, 270 + 29, f"{CAPZ[5] - 1} mm", "z5_f + t5_mp", CUT)
    sec(d, 20.5, 24.6, 270 - 29, 270 + 29, "z5_f - 0.1 mm", "z5_f + t5_mp", CUT)


def j5_mplate(d):
    u_mplate(5)(d)
    box(
        d,
        3,
        "-0.5 ul * mux_w - 0.4 mm",
        "0.5 ul * mux_w + 0.4 mm",
        "-23 mm",
        "-17.6 mm",
        "z5_f",
        "z5_f + t5_mp",
        CUT,
    )


def j5_mux(d):
    """PCA9548 no. 2, address 0x71: flat on the motor, on foam tape; wires soldered flat, no headers. Size assumed"""
    box(
        d,
        3,
        "-0.5 ul * mux_w",
        "0.5 ul * mux_w",
        "-17.7 mm - mux_h",
        "-17.7 mm",
        "w_cap + 0.5 mm",
        "w_cap + 0.5 mm + mux_l",
    )


def j5_cap(d):
    u_cap(5)(d)
    sec(d, 23.0, 24.6, 270 - 29, 270 + 29, "w_cap", f"{CAPZ[5]} mm", CUT)
    box(
        d,
        3,
        "-0.5 ul * mux_w - 0.3 mm",
        "0.5 ul * mux_w + 0.3 mm",
        "-22 mm",
        "-17 mm",
        "w_cap",
        f"{CAPZ[5]} mm",
        CUT,
    )


def j5_scr_fix(d):
    scr_common(d, 5)
    for a in RNG[5]:
        cskr(d, a, "z5_c + t5_c / 2 ul", "r5_o", 8)


J5P = (
    [(n, {"MotorPlate": j5_mplate}.get(n, f)) for n, f in common_parts(5)]
    + planet_parts(5)
    + [
        ("Housing", j5_house),
        ("Cap", j5_cap),
        ("Mux2", j5_mux),
        ("ScrewsFixed", j5_scr_fix),
        ("ScrewsOut", lambda d: scr_out(d, 5, 40, 5.0)),
    ]
)


# ---- J6; J5 stands on its -y side, J5 frame (x, y) -> (z6_j + x, x = y)
def j6_house(d):
    Z(d, "r6_o", f"{CAPZ[6]} mm", "L6")
    cyl(d, 2, "0 mm", "z6_j", "r6_o - 0.5 mm", "-1 ul * r6_o", "-8 mm")
    seat_end(d, 6)
    rear_cuts(d, 6)
    ZC(d, "14.6 mm", "z6_h - 0.1 mm", "z6_h + 0.1 mm")
    # keys of the ring gear
    q = math.degrees(3.15 / 21.6)
    for i in range(3):
        sec(d, 21, 23.2, 75 + 120 * i - q, 75 + 120 * i + q, "z6_f", "z6_h", CUT)
    f = "-1 ul * r6_o"
    cyl(d, 2, "0 mm", "z6_j", "2.2 mm", f, "-19 mm", CUT)
    cyl(d, 2, "0 mm", "z6_j", "4.1 mm", f"{f} + 5 mm", "-15 mm", CUT)
    w, sg, sk, o = _sk(d, 2, f"{f} + 5 mm")
    p = sk.ModelToSketchSpace(tg.CreatePoint(0, val(d, f"{f} + 5 mm"), val(d, "z6_j")))
    sk.SketchCircles.AddByCenterRadius(tg.CreatePoint2d(p.X, p.Y), 0.41)
    _tap(d, sk, sg, f"{f} + 5 mm", f"{f} + 3 mm", CUT)
    for s in (1, -1):
        a, b = sorted((s * 3.7, s * 6.2))
        box(
            d,
            2,
            "-2.5 mm",
            "2.5 mm",
            f"z6_j + {a} mm",
            f"z6_j + {b} mm",
            f"{f} - 0.1 mm",
            f"{f} + 2.6 mm",
            CUT,
        )
    # wires: slot beside the J5 column, frame (x, y) of J5 = (z, x) here
    slot6(d)
    c = ANG[6]["DU"]
    sec(d, 22.9, 25.7, c - 9.5, c + 9.5, "z6_f - 10 mm", "z6_ch + 0.1 mm", CUT)


def j6_lid(d):
    """0.6 mm lid of the encoder pocket, black, glued on: here the ring of the joint is the flange, and that turns"""
    rwin(
        d,
        180,
        -W12(6),
        W12(6),
        "z6_ch + 10.75 mm",
        "z6_ch + 11.35 mm",
        "a6_e - 9.8 mm",
        "a6_e + 13.6 mm",
        JOIN,
    )
    for u in (8, -8):  # the screw heads of the board reach into it
        for y in (8, -8):
            ZC(
                d,
                "2.2 mm",
                "z6_ch + 10 mm",
                "z6_ch + 12 mm",
                f"-1 ul * a6_e + {u} mm",
                f"{y} mm",
            )


def slot6(d):
    r0, r1 = v_("r5_col") + 0.2, v_("r5_col") + 4.6
    b0, b1 = beta(5) - 28, beta(5) + 50
    A_ = lins(b0, b1, 16)
    zj = v_("z6_j")
    pt = [
        (r * math.sin(math.radians(a)), zj + r * math.cos(math.radians(a)))
        for r, S in ((r1, A_), (r0, A_[::-1]))
        for a in S
    ]
    poly(d, 2, pt, "-1 ul * r6_o - 0.5 mm", "-1 ul * r6_o + 6 mm", CUT)


A_TL = [
    40,
    110,
    230,
]  # deg, screws of the gripper: the slim pattern turned by -90, so that the jaws open sideways at q6 = 0 as in the software


def j6_flange(d):
    """tool flange, the pattern of the slim arm: rim 52 mm centres the tool, three M3 hold it; black, it is the ring of this joint"""
    x = "z6_x"
    Z(d, "r6_o + 0.6 mm", x, f"{x} + 2.4 mm")
    Z(d, "26 mm", f"{x} + 2.4 mm", f"{x} + 4 mm")
    r, n, a, dd = COLP[6]
    P(d, f"{r} mm", f"{a} deg", "1.7 mm", x, f"{x} + 4 mm", 3)
    P(d, f"{r} mm", f"{a} deg", "3.05 mm", f"{x} + 1 mm", f"{x} + 4 mm", 3)
    P(d, f"{r} mm", f"{dow(6)[0]} deg", "1.52 mm", x, f"{x} + 4 mm", 3)
    for b in A_TL:
        u, v = at("21 mm", f"{b} deg")
        ZC(d, "2 mm", x, f"{x} + 4 mm", u, v)
    slot(
        d, 6, 3, x, f"{x} + 4 mm", "0 mm", "0 mm", 1, beta(6) - 10, 24, 24
    )  # reaches over the plug window of the gripper at 314 deg
    # seat of the WireCover: a 1 mm step along both side walls, 1.2 mm of flange stays behind it, and a V-groove for its snaps
    for s in (-1, 1):
        q = [(12.8, -0.5), (23.95, -0.5), (23.95, 1), (12.8, 1)]
        poly(d, 3, [wc_pt(s, *p) for p in q], f"{x} + 1.2 mm", f"{x} + 4 mm", CUT)
        wc_snap(d, s, -0.35, CUT, 2.15)


WC_Z = 2.6  # mm above the back of the flange, middle of the snaps


def wc_pt(s, r, t):
    """point (x, y) in mm at the side wall s (-1 or 1) of the flange window: r along the wall, t from the wall into the flange"""
    a = math.radians(beta(6) - 10 + 24 * s)
    return (
        r * math.cos(a) - s * t * math.sin(a),
        r * math.sin(a) + s * t * math.cos(a),
    )


def wc_snap(d, s, t, op, r=2):
    """double cone with its axis along z: the part that stands out of the side is a snap with 45 deg flanks, 0.8 mm deep"""
    u, v = (f"{c} mm" for c in wc_pt(s, 21.8, t))
    for h in (-0.8, 0.8):
        cone(d, u, v, f"{r} mm", f"z6_x + {WC_Z} mm", f"z6_x + {WC_Z + h} mm", op)


def j6_wirecover(d):
    """closes the window of the flange up to the strip where the gripper wires come out; snaps in from the front, before the gripper goes on.

    It stays inside the thickness of the flange: the fixed PodLid passes 0.55 mm behind it, the gripper lies on its front.
    0.2 mm gap to the side walls and in the groove (assumed fit). The snap at 298 deg sits on a 1.2 mm tongue, the other one is rigid.
    """
    z0, z1 = "z6_x + 1.3 mm", "z6_x + 3.8 mm"
    c, side = (
        beta(6) - 10,
        lambda r: 24 + math.degrees(math.asin(0.8 / r)),
    )  # 0.8 mm into the 1 mm step
    pt = [
        (r * math.cos(math.radians(c + a)), r * math.sin(math.radians(c + a)))
        for r, A_ in (
            (23.75, lins(-side(23.75), side(23.75), 16)),
            (12, lins(side(12), -side(12), 8)),
        )
        for a in A_
    ]
    poly(d, 3, pt, z0, z1)
    for s in (-1, 1):
        wc_snap(d, s, -0.4, JOIN)
    ZC(d, "13 mm", "z6_x + 1 mm", "z6_x + 4 mm")  # true arc: the wires lie on this edge
    # tongue: free at the rim, 8 mm from its root to the snap
    slit = [(14, -1.3), (25, -1.3), (25, -0.4), (14, -0.4)]
    poly(d, 3, [wc_pt(-1, *p) for p in slit], z0, z1, CUT)
    # notch for a small screwdriver
    a = math.radians(c)
    e, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    q = [(22.6, -2), (25, -2), (25, 2), (22.6, 2)]
    poly(d, 3, [(r * e[0] + t * n[0], r * e[1] + t * n[1]) for r, t in q], z0, z1, CUT)
    d.Update()
    fillet_end(d, v_("z6_x") + 3.8, 13, 1.0)
    fillet_end(d, v_("z6_x") + 1.3, 13, 0.5)


J6P = (
    common_parts(6)
    + planet_parts(6)
    + [
        ("Housing", j6_house),
        ("Cap", u_cap(6)),
        ("Flange", j6_flange),
        ("WireCover", j6_wirecover),
        ("PodLid", j6_lid),
        ("ScrewsFixed", lambda d: scr_common(d, 6)),
        ("ScrewsOut", lambda d: scr_out(d, 6, 25, 1.0)),
    ]
)


def extra(j, names, lead="Housing"):
    """add further parts to the open assembly"""
    for n in names:
        if n not in occ:
            fixp(n, FNU(j, n), lead)
