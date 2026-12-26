# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""Foot, bridge interface, elbow and bands, and the wires where they lie still: in ducts, windows and tubes (orange). The moving part is the ribbon in every joint."""


def tapr(d, r0, z0, z1, r1, op=JOIN):
    """truncated cone about z, radius r0 at z0 to r1 at z1"""
    w, s, sk, o = _sk(d, 3, z0)
    q = sk.ModelToSketchSpace(tg.CreatePoint(0, 0, val(d, z0)))
    sk.SketchCircles.AddByCenterRadius(tg.CreatePoint2d(q.X, q.Y), val(d, r0))
    d.Update()
    E = d.ComponentDefinition.Features.ExtrudeFeatures
    df = E.CreateExtrudeDefinition(sk.Profiles.AddForSolid(), op)
    l = val(d, z1) - val(d, z0)
    df.SetDistanceExtent(abs(l), 20993 if (l > 0) == (s > 0) else 20994)
    df.TaperAngle = math.atan((val(d, r1) - val(d, r0)) / abs(l))
    f = E.Add(df)
    sk.Visible = False
    if f.HealthStatus != OK_:
        print("HEALTH tapr", f.HealthStatus)


def l_foot(d):
    """fixed foot under J1; its own screws come from below through the bridge, so nothing shows"""
    e = "z1_x + h_foot"
    tapr(d, "r_foot", e, "z1_x", "r1_o")
    tapr(d, "r_foot - 4 mm", e, "z1_x + 7 mm", "r1_o - 0.4 mm", CUT)
    P(d, "58 mm", "0 deg", "5 mm", "z1_x + 22 mm", e, 8, JOIN)
    P(d, "58 mm", "0 deg", "2 mm", f"{e} - 6 mm", e, 8)
    P(d, "58 mm", "0 deg", "1.7 mm", f"{e} - 10 mm", e, 8)
    r, n, a, dd = COLP[1]
    P(d, f"{r} mm", f"{a} deg", "1.7 mm", "z1_x", "z1_x + 7 mm", n)
    P(d, f"{r} mm", f"{a} deg", "3.1 mm", "z1_x + 4 mm", "z1_x + 7 mm", n)
    P(d, f"{r} mm", f"{dow(1)[0]} deg", "2.52 mm", "z1_x", "z1_x + 4.3 mm", 3)
    slot(d, 1, 3, "z1_x", "z1_x + 7 mm", "0 mm", "0 mm", 1, beta(1))
    b = math.radians(beta(1))  # tie bridge beside the slot
    for k, op, z0, z1, h in ((2, JOIN, 6, 14, 6.0), (2.6, CUT, 9.5, 11.2, 1.7)):
        m, t = 31, h
        pt = [(m - k, -t), (m + k, -t), (m + k, t), (m - k, t)]
        poly(
            d,
            3,
            [
                (x * math.cos(b) - y * math.sin(b), x * math.sin(b) + y * math.cos(b))
                for x, y in pt
            ],
            f"z1_x + {z0} mm",
            f"z1_x + {z1} mm",
            op,
        )


BR = [
    ("arm_fwd", "30 mm", "J1 axis in front of the box centre"),
    ("br_t", "10 mm", "bridge"),
]


def l_bridge(d):
    """interface to the box only: outline of the bridge with foot screws, wire opening, seats of the four columns and the two rear posts"""
    z0, z1 = "z1_x + h_foot", "z1_x + h_foot + 10 mm"
    Z(d, "r_foot + 1 mm", z0, z1)
    box(d, 3, "-169.5 mm", "0 mm", "-50 mm", "50 mm", z0, z1)
    box(d, 3, "-37.8 mm", "0 mm", "-78 mm", "78 mm", z0, z1)
    ZC(d, "48 mm", z0, z1)
    for i in range(8):
        x, y = at("58 mm", f"{45 * i} deg")
        ZC(d, "1.7 mm", z0, z1, x, y)
        ZC(d, "3.1 mm", f"{z0} + 5 mm", z1, x, y)
    for x, y in ((1, 66), (1, -66), (58, 28), (58, -28)):
        x, y = (x, y) if x == 1 else (62, 34 if y > 0 else -34)
        ZC(d, "1.7 mm", z0, z1, f"{x} mm", f"{y} mm")
        cone(d, f"{x} mm", f"{y} mm", "3.2 mm", z0, f"{z0} + 1.7 mm")
    for y in (42, -42):
        ZC(d, "1.7 mm", z0, z1, "-167 mm", f"{y} mm")
        cone(d, "-167 mm", f"{y} mm", "3.2 mm", z0, f"{z0} + 1.7 mm")


def l_footscr(d):
    for i in range(8):
        x, y = at("58 mm", f"{45 * i} deg")
        sock(d, x, y, "z1_x + h_foot + 5 mm", 10, 1)


# ---- wires at rest
def arc_(d, j, a0, a1):
    """ribbon lying on the chamber wall between its fixed end and the duct"""
    th = LAY[j][0] * 1.3
    r = v_(f"r{j}_ch") - 0.3
    sec(
        d,
        r - th,
        r,
        min(a0, a1),
        max(a0, a1),
        f"z{j}_rib",
        f"z{j}_rib + {LAY[j][1]} mm",
    )


def w1(d):
    arc_(d, 1, ANG[1]["A0"] + 0.2, 215)
    rwin(
        d,
        215,
        -7.15,
        7.15,
        "z1_f - 13.5 mm",
        "z1_rib + 14.3 mm",
        "43.4 mm",
        "47.3 mm",
        JOIN,
    )
    # round the back of the motor (plugs of motor and multiplexer lie here), then through the slot to J2
    sec(d, 39.2, 43.6, 212, 248, "20 mm", "z1_f - 13.6 mm")
    r0, r1 = v_("r2_col") + 0.5, v_("r2_col") + 4.4
    A_ = lins(beta(2) - 21, beta(2) + 21, 10)
    zj = v_("z1_j2")
    poly(
        d,
        2,
        [
            (r * math.cos(math.radians(a)), zj - r * math.sin(math.radians(a)))
            for r, S in ((r1, A_), (r0, A_[::-1]))
            for a in S
        ],
        "-1 ul * r1_o - 3 mm",
        "-36 mm",
    )


def w2(d):
    arc_(d, 2, -11, ANG[2]["A0"] - 0.2)
    rwin(
        d,
        0,
        -7.4,
        7.4,
        "z2_rib",
        "z2_t + r_up - t_tube - 1.8 mm",
        "37 mm",
        "x_ju - l_sp - 1 mm",
        JOIN,
    )
    box(
        d,
        3,
        "x_ju - l_sp - 1.5 mm",
        "x_ju",
        "-7.4 mm",
        "7.4 mm",
        "z2_rib",
        "z2_t + r_up - t_tube - 5.5 mm",
    )
    rwin(d, 0, -2.6, 2.6, "z2_f - 7.5 mm", "z2_t - 20.5 mm", "38.7 mm", "40 mm", JOIN)
    rwin(d, 0, -2.6, 2.6, "z2_t - 24.5 mm", "z2_t - 23.2 mm", "38.7 mm", "52 mm", JOIN)


def w3(d):
    arc_(d, 3, ANG[3]["A0"] + 0.2, 194)
    q = math.degrees(7.7 / 32)
    sec(d, 30.6, 33.2, 180 - q, 180 + q, "z3_t + 15.6 mm", "z3_rib + 1 mm")
    rwin(d, 180, -7.7, 7.7, "z3_t + 15.6 mm", "z3_t + 18.5 mm", "31 mm", "57 mm", JOIN)
    rwin(d, 180, -2.6, 2.6, "z3_f - 7.2 mm", "z3_f - 5.9 mm", "28 mm", "57 mm", JOIN)


def w4(d):
    arc_(d, 4, ANG[4]["A0"] + 0.2, 192)
    q = math.degrees(6.2 / 27)
    sec(d, 26.0, 28.6, 180 - q, 180 + q, "z4_p + 0.5 mm", "z4_ch + 0.4 mm")
    sec(d, 26.0, 28.0, 180 - q, 180 + q, "z4_ch", "z4_rib + 1 mm")
    # behind the can wall they step inwards, past the spigot of the elbow
    rwin(
        d,
        180,
        -6,
        6,
        "z4_p + 0.5 mm",
        "z4_t + r_fore - 2.2 mm",
        "26.2 mm",
        "35.5 mm",
        JOIN,
    )
    rwin(
        d,
        180,
        -6,
        6,
        "z4_t + 17 mm",
        "z4_t + r_fore - 2.2 mm",
        "32.5 mm",
        "35.5 mm",
        JOIN,
    )
    rwin(d, 180, -6, 6, "z4_t + 17 mm", "z4_t + 19.7 mm", "32.5 mm", "60 mm", JOIN)
    rwin(d, 180, -2.6, 2.6, "z4_t - 23.8 mm", "z4_t - 22.5 mm", "24 mm", "34 mm", JOIN)
    rwin(
        d, 180, -2.6, 2.6, "z4_t - 23.8 mm", "z4_t - 18.7 mm", "32.7 mm", "34 mm", JOIN
    )
    rwin(d, 180, -2.6, 2.6, "z4_t - 20 mm", "z4_t - 18.7 mm", "32.7 mm", "60 mm", JOIN)


def w5(d):
    arc_(d, 5, ANG[5]["A0"] + 0.2, 141)
    sec(d, 23.1, 25.5, 118.5, 141.5, "z5_f - 9.5 mm", "z5_ch")
    sec(d, 23.1, 25.0, 118.5, 141.5, "z5_ch - 0.5 mm", "z5_rib + 1 mm")
    r0, r1 = v_("r4_col") + 0.4, v_("r4_col") + 3.4
    A_ = lins(beta(4) - 25, beta(4) + 25, 10)
    zj = v_("z5_j")
    pt = [
        (r * math.cos(math.radians(a)), zj + r * math.sin(math.radians(a)))
        for r, S in ((r1, A_), (r0, A_[::-1]))
        for a in S
    ]
    poly(d, 2, pt, "r5_o - 5.8 mm", "r5_o + 0.4 mm")


def w6(d):
    arc_(d, 6, 285, ANG[6]["A0"] - 0.2)
    sec(d, 23.1, 25.5, 284.5, 301.5, "z6_f - 9.5 mm", "z6_ch")
    sec(d, 23.1, 25.0, 284.5, 301.5, "z6_ch - 0.5 mm", "z6_rib + 1 mm")
    r0, r1 = v_("r5_col") + 0.4, v_("r5_col") + 4.2
    A_ = lins(beta(5) - 25, beta(5) + 47, 12)
    zj = v_("z6_j")
    pt = [
        (r * math.sin(math.radians(a)), zj + r * math.cos(math.radians(a)))
        for r, S in ((r1, A_), (r0, A_[::-1]))
        for a in S
    ]
    poly(d, 2, pt, "-1 ul * r6_o - 0.4 mm", "-1 ul * r6_o + 3.4 mm")


def w1_foot(d):
    """the fixed end: from the column through the foot and the bridge into the box"""
    sec(
        d,
        v_("r1_col") + 0.5,
        v_("r1_col") + 4.4,
        beta(1) - 18,
        beta(1) + 18,
        "L1",
        "z1_x + h_foot + 12 mm",
    )


def w3_elbow(d):
    """from the slot of the elbow up beside the column, over into the forearm tube; the four motor wires of J4 run along the other side"""
    sec(
        d,
        v_("r3_col") + 0.5,
        v_("r3_col") + 3.4,
        beta(3) - 27,
        beta(3) + 27,
        "z3_x - 1 mm",
        "z3_e + 6 mm",
    )
    box(d, 3, "0 mm", "5 mm", "-6 mm", "18.2 mm", "z3_e + 3.4 mm", "z3_e + 6 mm")
    box(d, 3, "2.4 mm", "5 mm", "-6 mm", "6 mm", "z3_e + 3.4 mm", "z3_e + 19.7 mm")
    box(d, 3, "2.4 mm", "41 mm", "-6 mm", "6 mm", "z3_e + 17 mm", "z3_e + 19.7 mm")
    box(d, 3, "3 mm", "10 mm", "15.6 mm", "18.2 mm", "z3_e - 20 mm", "z3_e - 18.7 mm")
    box(
        d,
        3,
        "8.7 mm",
        "11.3 mm",
        "-2.6 mm",
        "18.2 mm",
        "z3_e - 20 mm",
        "z3_e - 18.7 mm",
    )
    box(d, 3, "10 mm", "41 mm", "-2.6 mm", "2.6 mm", "z3_e - 20 mm", "z3_e - 18.7 mm")


def w6_tool(d):
    """five wires of the gripper servo out of the flange"""
    # over the inner edge of the WireCover, then out through the window of the gripper, which opens from r = 11.2 mm, 298 to 331 deg
    sec(d, 8.9, 10.3, 313, 343, "L6 - 1 mm", "z6_x + 1.4 mm")
    sec(d, 8.9, 12.6, 300, 343, "z6_x + 1.4 mm", "z6_x + 2.8 mm")
    sec(d, 11.4, 12.6, 299.5, 329, "z6_x + 2.7 mm", "z6_x + 5.8 mm")
    sec(d, 11.4, 18, 300, 312, "z6_x + 4.4 mm", "z6_x + 5.8 mm")


WX = {
    1: ("WiresFoot", w1_foot),
    3: ("WiresElbow", w3_elbow),
    6: ("WiresTool", w6_tool),
}  # turn with the output
WP = {1: w1, 2: w2, 3: w3, 4: w4, 5: w5, 6: w6}
J1L = [("Foot", l_foot), ("Bridge", l_bridge), ("ScrewsFoot", l_footscr)]
J3L = [
    ("Elbow", e_body),
    ("ElbowCap", e_cap),
    ("ScrewsElbow", e_scr),
    ("BandUp", band("x_ju - l_sp / 2 ul - L_up", "z3_t", "r_up")),
    ("BandFore", band("x_jf + l_sf / 2 ul", "z3_e", "r_fore")),
]
