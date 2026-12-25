# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""J1 base turn, 11:1 cycloid of the slim arm, upside down: the can with the motor turns, the column stands on the foot. The can carries J2 on its side.

Frame: z down, x forward, y to the right. The arm turns the can by q1 about "up", so the output turns by +q1 in the frame of the can.
"""

BOSS = 53  # mm, face of J2 from the J1 axis
MUXA = 0  # deg: the multiplexer sits in front of the motor


def j1_house(d):
    c = f"{CAPZ[1]} mm"
    Z(d, "r1_o", c, "L1")
    cyl(d, 2, "0 mm", "z1_j2", "r2_o", "-1 ul * y2_i + gap_r", "-20 mm")
    seat_end(d, 1)
    rear_cuts1(d)
    r = "R1_ring - d_ring / 2 ul + 2 ul * E1 + 0.3 mm"
    ZC(d, r, "z1_f + t1_mp - 0.1 mm", "z1_h + 0.1 mm")
    P(
        d,
        "R1_ring",
        "0 deg",
        "d_ring / 2 ul - c_press / 2 ul",
        "z1_f + t1_mp",
        "z1_f + t1_mp - 2.2 mm + L1_ring + 0.1 mm",
        12,
    )
    # wires: chamber -> duct in the wall -> room round the motor
    a = ANG[1]["DU"]
    rwin(d, a, -8.5, 8.5, "z1_f - 14 mm", "z1_rib + 14.5 mm", "43 mm", "47.6 mm")
    # J2 stands on this side: six screws and three dowels from inside, wire slot beside them
    r_, n, a0, dd = COLP[2]
    for i in range(n):
        x, z = j2xz(r_, a0 + 60 * i)
        cyl(d, 2, x, z, "1.7 mm", f"-{BOSS + 1} mm", "-36 mm", CUT)
        cyl(d, 2, x, z, "3.1 mm", f"-{BOSS} mm + 4.8 mm", "-30 mm", CUT)
    for b in dow(2):
        x, z = j2xz(r_, b)
        cyl(d, 2, x, z, "2.52 mm", f"-{BOSS} mm", f"-{BOSS} mm + 4.2 mm", CUT)
    slot(d, 2, 2, f"-{BOSS + 0.5} mm", "-34 mm", "0 mm", "z1_j2", -1, beta(2))


def j2xz(r, a):
    """point of the J2 frame (x forward, y up) in the J1 frame, where up is -z"""
    return (
        f"{r * math.cos(math.radians(a)):.4f} mm",
        f"z1_j2 - {r * math.sin(math.radians(a)):.4f} mm",
    )


def slot(d, j, ax, s0, s1, cu, cv, flip, b, half=None, r1=None):
    """opening in the next link for the wires that leave joint j beside its column: ring sector round (cu, cv), b = middle angle in the frame of the hub"""
    n, w = LAY[j]
    r0 = v_(f"r{j}_col") + 0.2
    r1 = r1 or r0 + n * 1.3 + 1.6
    h = half or math.degrees(w / 2 / ((r0 + r1) / 2)) + 4
    A_ = lins(b - h, b + h, 14)
    U, V = val(d, cu) * 10, val(d, cv) * 10
    pt = [
        (r1 * math.cos(math.radians(a)), r1 * math.sin(math.radians(a))) for a in A_
    ] + [
        (r0 * math.cos(math.radians(a)), r0 * math.sin(math.radians(a)))
        for a in A_[::-1]
    ]
    poly(d, ax, [(U + x, V + flip * y) for x, y in pt], s0, s1, CUT)


def rear_cuts1(d):
    ZC(d, "r1_c + c_slide", "-1 mm", "z1_f + t1_mp")
    for a in CAPS[1]:
        rcsk(d, a, f"{CAPZ[1] + 4} mm", "r1_o", "42 mm")
    for a in MPL[1]:
        rcsk(d, a, "z1_f + t1_mp / 2 ul", "r1_o", "42 mm")


def j1_mplate(d):
    """motor plate: carries the rear eccentric bearing and the rear ends of the ring pins"""
    u_mplate(1)(d)
    e = "z1_f + t1_mp"
    Z(d, "13.5 mm", "z1_f + 2.2 mm", "z1_f + 8.5 mm")
    ZC(d, "9 mm", "z1_f + 2 mm", "z1_f + 9 mm")
    ZC(d, "D_b1 / 2 ul + c_brg", "z1_f + 3.4 mm", "z1_f + 9 mm")
    P(d, "R1_ring", "0 deg", "d_ring / 2 ul + 0.05 mm", f"{e} - 2.3 mm", e, 12)
    rwin(d, ANG[1]["DU"], -9, 9, "z1_f", e, "42.8 mm", "46 mm")


def j1_ecc(d):
    f1 = "z1_d1 + b1_d + 0.25 mm - 0.5 mm"
    f2 = "z1_d1 + b1_d + 0.25 mm + 0.5 mm"
    Z(d, "d_b1 / 2 ul", "z1_f + 2.6 mm", "z1_h + B_b1 - 0.1 mm")
    Z(d, "d_b3 / 2 ul", "z1_f + 8.7 mm", f1, x="E1")
    Z(d, "9.4 mm", f1, f2)
    Z(d, "d_b3 / 2 ul", f2, "z1_h - 0.3 mm", x="-1 ul * E1")
    dbore(d, "z1_f + 2.6 mm", "z1_f + sh_c3 + 0.8 mm")


def j1_disc(d):
    spl(d, cyc_pts(38.0, 1.9, 12, 2.5, FIT["c_mesh"]), "z1_d1", "z1_d1 + b1_d")
    ZC(d, "11.5 mm", "z1_d1", "z1_d1 + b1_d")
    ZC(d, "D_b3 / 2 ul + c_brg", "z1_d1 + 0.75 mm", "z1_d1 + b1_d")
    P(
        d,
        "R1_out",
        "0 deg",
        "d_ring / 2 ul + E1 + c_fit / 2 ul",
        "z1_d1",
        "z1_d1 + b1_d",
        6,
    )


def j1_hub(d):
    Z(d, "27 mm", "z1_h", "z1_a")
    Z(d, "d1_b / 2 ul", "z1_a", "z1_p - c_pre")
    ZC(d, "9 mm", "z1_h", "z1_p")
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
    hub_front(d, 1)


def j1_cap(d):
    """cap with an opening for the J2 can, which is as high as the J1 head"""
    u_cap(1)(d)
    cyl(d, 2, "0 mm", "z1_j2", "r2_o + 0.2 mm", f"-{BOSS + 2} mm", "-25 mm", CUT)


def j1_mux(d):
    """PCA9548 no. 1, address 0x70, standing in front of the motor: board as a plain block, size assumed"""
    box(
        d,
        3,
        "28.4 mm",
        "28.4 mm + mux_h",
        "-0.5 ul * mux_w",
        "0.5 ul * mux_w",
        "z1_m + 3 mm",
        "z1_m + 3 mm + mux_l",
    )


def j1_muxtray(d):
    """clip-in frame for the board, screwed to the motor plate; open to the cap, so the solder side is free after four cap screws"""
    z0, z1 = "z1_m + 1.4 mm", "z1_f - 0.1 mm"
    box(
        d,
        3,
        "26.4 mm",
        "28.2 mm",
        "-0.5 ul * mux_w - 2 mm",
        "0.5 ul * mux_w + 2 mm",
        z0,
        z1,
    )
    for s in (1, -1):
        a, b = (
            ("0.5 ul * mux_w + 0.2 mm", "0.5 ul * mux_w + 2 mm")
            if s > 0
            else ("-0.5 ul * mux_w - 2 mm", "-0.5 ul * mux_w - 0.2 mm")
        )
        box(d, 3, "28.2 mm", "28.4 mm + mux_h", a, b, z0, z1)
    box(
        d,
        3,
        "26.4 mm",
        "28.4 mm + mux_h",
        "-0.5 ul * mux_w - 2 mm",
        "0.5 ul * mux_w + 2 mm",
        "z1_m + 3.4 mm + mux_l",
        z1,
    )
    # ties: one round the board, two for the cables that leave it
    for y in ("-6 mm", "6 mm"):
        box(
            d,
            3,
            "26 mm",
            "28.5 mm",
            f"{y} - 1.6 mm",
            f"{y} + 1.6 mm",
            "z1_m + 16 mm",
            "z1_m + 18 mm",
            CUT,
        )
    for y in ("-6 mm", "6 mm"):
        ZC(d, "1.25 mm", "z1_f - 4.6 mm", z1, "30.5 mm", y)


def j1_plate2(d):
    j1_mplate(d)
    for y in ("-6 mm", "6 mm"):
        ZC(d, "1.7 mm", "z1_f", "z1_f + t1_mp", "30.5 mm", y)
        cone(d, "30.5 mm", y, "3.2 mm", "z1_f + t1_mp", "z1_f + t1_mp - 1.7 mm")


def j1_scr_fix(d):
    scr_common(d, 1)
    for y in ("-6 mm", "6 mm"):
        cskz(d, "30.5 mm", y, "z1_f + t1_mp", 8, 1)


J1P = [(n, {"MotorPlate": j1_plate2}.get(n, f)) for n, f in common_parts(1)] + [
    ("Housing", j1_house),
    ("Cap", j1_cap),
    ("Eccentric", j1_ecc),
    ("Disc", j1_disc),
    ("Hub", j1_hub),
    ("Mux1", j1_mux),
    ("MuxTray", j1_muxtray),
    (
        "RingPins",
        lambda d: P(
            d,
            "R1_ring",
            "0 deg",
            "d_ring / 2 ul",
            "z1_f + t1_mp - 2.2 mm",
            "z1_f + t1_mp - 2.2 mm + L1_ring",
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
            "z1_h + 13 mm - L1_out",
            "z1_h + 13 mm",
            6,
            JOIN,
        ),
    ),
    ("ScrewsFixed", j1_scr_fix),
    ("ScrewsOut", lambda d: scr_out(d, 1, 45, 4.0)),
]


def j1_asm():
    D = asm(1)
    U = AC.Parameters.UserParameters
    for n, e, c in (
        ("q_in", "0 deg", "motor and eccentric angle"),
        ("q_o", "-1 ul * q_in / 11", "output in the frame of the can = +q1"),
    ):
        U.AddByExpression(n, e, "deg").Comment = c
    common_asm(1, "q_o")
    H = "Housing"
    for n in ("RingPins", "Mux1", "MuxTray"):
        fixp(n, FNU(1, n), H)
    zb = "z1_f + 3.4 mm"
    place("BrgPlate", FNU(2, "Brg6801"), IDENT, (0, 0, val(A, zb) * 10))
    rigid("BrgPlate", H, IDENT, ("0 mm", "0 mm", zb))
    fixp("OutPins", FNU(1, "OutPins"), "Hub")
    place("BrgHub", FNU(2, "Brg6801"), IDENT, (0, 0, val(A, "z1_h") * 10))
    rigid("BrgHub", "Hub", IDENT, ("0 mm", "0 mm", "z1_h"))
    turnp("Eccentric", FNU(1, "Eccentric"), H, "q_in")
    for k, s, z, o in (
        ("1", "", "0 mm", "0 deg"),
        ("2", "-1 ul * ", "z1_d2 - z1_d1", "180 deg"),
    ):
        x, y = s + "E1 * cos( q_in )", s + "E1 * sin( q_in )"
        turnp("Disc" + k, FNU(1, "Disc"), H, f"q_o + {o}", x, y, z)
        turnp("BrgDisc" + k, FNU(2, "Brg6803"), H, "q_in", x, y, f"z1_d{k} + 0.75 mm")
    finish(D)
    return D
