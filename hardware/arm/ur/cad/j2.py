# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""J2 shoulder, 72:1: planetary 15/15/45 module 1, then a two-disc cycloid with 18 lobes. The can is the lower half of the upper arm; the column stands on L1.

The arm turns the can by +q2, so the output turns by -q2 in the frame of the can.
"""

A_WEB = [
    9.4737 + 18.94737 * k for k in (4, 7, 10, 13)
]  # radial screws between two ring pins, clear of the tube


def j2_house(d):
    Z(d, "r2_o", f"{CAPZ[2]} mm", "L2")
    cyl(d, 1, "0 mm", "z2_t", "r_up", "20 mm", "x_ju")
    seat_end(d, 2)
    rear_cuts(d, 2)
    ZC(d, "r2_c + c_slide + 0.1 mm", "z2_d1 - 0.1 mm", "z2_h + 0.2 mm")
    P(
        d,
        "R2_ring",
        "0 deg",
        "d_ring / 2 ul - c_press / 2 ul",
        "z2_w + t2_w - 2.3 mm",
        "z2_w + t2_w - 2.2 mm + L2_ring + 0.1 mm",
        19,
    )
    for a in A_WEB:
        rcsk(d, a, "z2_w + t2_w / 2 ul", "r2_o", "35 mm")
    # tube: hollow, open into the chamber for the ribbon wires; a flat groove leads 4 wires back to the motor
    cyl(d, 1, "0 mm", "z2_t", "r_up - t_tube", "41 mm", "x_ju", CUT)
    cyl(
        d,
        1,
        "0 mm",
        "z2_t",
        "r_up - t_tube + 0.05 mm",
        "x_ju - l_sp - 0.3 mm",
        "x_ju",
        CUT,
    )
    rwin(
        d, 0, -8, 8, "z2_ch + 0.5 mm", "z2_t + r_up - t_tube - 1.5 mm", "38 mm", "44 mm"
    )
    rwin(d, 0, -4, 4, "z2_f - 8 mm", "z2_t - 20 mm", "38.4 mm", "40.4 mm")
    rwin(d, 0, -4, 4, "z2_f - 8 mm", "z2_f - 1 mm", "35 mm", "40.4 mm")
    rwin(d, 0, -4, 4, "z2_t - 25 mm", "z2_t - 20 mm", "38.4 mm", "46 mm")
    tube_screws(d, "x_ju - l_sp / 2 ul", "z2_t", "r_up", "hole")


def j2_mplate(d):
    u_mplate(2)(d)
    for i in range(4):
        x, y = at("32.5 mm", f"{45 + 90 * i} deg")
        ZC(d, "1.7 mm", "z2_f", "z2_wr", x, y)


def j2_webring(d):
    e = "z2_w + t2_w"
    Z(d, "r2_c", "z2_wr", e)
    int_(d, 45, 1.0, "z2_wr", "z2_w", tooth0=False)
    ZC(d, "9 mm", "z2_w", e)
    ZC(d, "D_b1 / 2 ul + c_brg", f"{e} - B_b1 - 0.2 mm", e)
    P(d, "R2_ring", "0 deg", "d_ring / 2 ul + 0.05 mm", f"{e} - 2.3 mm", e, 19)
    for i in range(4):
        P(d, "32.5 mm", f"{45 + 90 * i} deg", "2 mm", "z2_wr", "z2_wr + 5.5 mm")
    for a in A_WEB:
        rad(d, a, "z2_w + t2_w / 2 ul", "2 mm", "30.9 mm", "37 mm")


def j2_sun(d):
    Z(d, "6 mm", "z2_f + 2.4 mm", "z2_1")
    ext(d, 15, 1.0, "z2_1", "z2_1 + b2_p")
    dbore(d, "z2_f + 2.4 mm", "z2_1 + b2_p")


def j2_planet(d):
    ext(d, 15, 1.0, "z2_1", "z2_1 + b2_p")
    ZC(d, "2 mm + c_pin", "z2_1", "z2_1 + b2_p")


def j2_carrier(d):
    Z(d, "19.5 mm", "z2_c", "z2_c + t2_c")
    hexcut(d, 10.1, "z2_c", "z2_c + t2_c", CUT)
    P(d, "r2_p", "0 deg", "2 mm - c_press / 2 ul", "z2_c", "z2_c + t2_c", 3)


def j2_ecc(d):
    f1 = "z2_d1 + b2_d + 0.25 mm - 0.5 mm"
    f2 = "z2_d1 + b2_d + 0.25 mm + 0.5 mm"
    hexcut(d, 10.0, "z2_c + 0.1 mm", "z2_w - 0.1 mm", JOIN)
    Z(d, "d_b1 / 2 ul", "z2_w - 0.1 mm", "z2_h + B_b1 - 0.1 mm")
    Z(d, "d_b3 / 2 ul", "z2_d1 - 0.5 mm", f1, x="E2")
    Z(d, "9.4 mm", f1, f2)
    Z(d, "d_b3 / 2 ul", f2, "z2_h - 0.3 mm", x="-1 ul * E2")
    ZC(d, "3 mm", "z2_c", "z2_f + sh_c3 + 1 mm")


def j2_disc(d):
    b0, b1 = "z2_d1", "z2_d1 + b2_d"
    spl(d, cyc_pts(36.0, 1.4, 19, 2.5, FIT["c_mesh"]), b0, b1)
    ZC(d, "11.5 mm", b0, b1)
    ZC(d, "D_b3 / 2 ul + c_brg", "z2_d1 + 0.75 mm", b1)
    P(d, "R2_out", "0 deg", "d_ring / 2 ul + E2 + c_fit / 2 ul", b0, b1, 8)


def j2_hub(d):
    Z(d, "29 mm", "z2_h", "z2_a")
    Z(d, "d2_b / 2 ul", "z2_a", "z2_p - c_pre")
    ZC(d, "9 mm", "z2_h", "z2_p")
    ZC(d, "D_b1 / 2 ul + c_brg", "z2_h", "z2_h + B_b1")
    P(
        d,
        "R2_out",
        "0 deg",
        "d_ring / 2 ul - c_press / 2 ul",
        "z2_h",
        "z2_h + L2_seat + 0.1 mm",
        8,
    )
    hub_front(d, 2)


def j2_scr_fix(d):
    scr_common(d, 2)
    for i in range(4):
        x, y = at("32.5 mm", f"{45 + 90 * i} deg")
        sock(d, x, y, "z2_f", 8, -1)
    for a in A_WEB:
        cskr(d, a, "z2_w + t2_w / 2 ul", "r2_o", 10)


J2P = common_parts(2)
J2P = [(n, {"MotorPlate": j2_mplate}.get(n, f)) for n, f in J2P] + [
    ("Housing", j2_house),
    ("Cap", u_cap(2)),
    ("WebRing", j2_webring),
    ("Sun", j2_sun),
    ("Planet", j2_planet),
    ("Carrier", j2_carrier),
    ("Eccentric", j2_ecc),
    ("Disc", j2_disc),
    ("Hub", j2_hub),
    ("Brg6801", brg("d_b1", "D_b1", "B_b1")),
    ("Brg6803", brg("d_b3", "D_b3", "B_b3")),
    (
        "RingPins",
        lambda d: P(
            d,
            "R2_ring",
            "0 deg",
            "d_ring / 2 ul",
            "z2_w + t2_w - 2.2 mm",
            "z2_w + t2_w - 2.2 mm + L2_ring",
            19,
            JOIN,
        ),
    ),
    (
        "OutPins",
        lambda d: P(
            d,
            "R2_out",
            "0 deg",
            "d_ring / 2 ul",
            "z2_h + L2_seat - L2_out",
            "z2_h + L2_seat",
            8,
            JOIN,
        ),
    ),
    ("PlanetPin", lambda d: Z(d, "2 mm", "z2_c + t2_c - 10 mm", "z2_c + t2_c")),
    ("ScrewsFixed", j2_scr_fix),
    ("ScrewsOut", lambda d: scr_out(d, 2, 35, 4.8)),
]


def j2_asm():
    D = asm(2)
    U = AC.Parameters.UserParameters
    for n, e, c in (
        ("q_in", "0 deg", "motor angle"),
        ("q_c", "q_in / 4", "carrier and eccentric"),
        ("q_o", "-1 ul * q_c / 18", "output in the frame of the can = -q2"),
    ):
        U.AddByExpression(n, e, "deg").Comment = c
    common_asm(2, "q_o")
    H = "Housing"
    for n in ("WebRing", "RingPins"):
        fixp(n, FNU(2, n), H)
    zw = "z2_w + t2_w - B_b1 - 0.2 mm"
    place("BrgWeb", FNU(2, "Brg6801"), IDENT, (0, 0, val(A, zw) * 10))
    rigid("BrgWeb", H, IDENT, ("0 mm", "0 mm", zw))
    fixp("OutPins", FNU(2, "OutPins"), "Hub")
    place("BrgHub", FNU(2, "Brg6801"), IDENT, (0, 0, val(A, "z2_h") * 10))
    rigid("BrgHub", "Hub", IDENT, ("0 mm", "0 mm", "z2_h"))
    turnp("Sun", FNU(2, "Sun"), H, "q_in")
    turnp("Carrier", FNU(2, "Carrier"), H, "q_c")
    turnp("Eccentric", FNU(2, "Eccentric"), H, "q_c")
    for i in range(3):
        x, y = f"r2_p * cos( {120 * i} deg )", f"r2_p * sin( {120 * i} deg )"
        turnp(f"Planet{i}", FNU(2, "Planet"), "Carrier", "-1 ul * q_c * 45 / 15", x, y)
        turnp(f"PlanetPin{i}", FNU(2, "PlanetPin"), "Carrier", "0 deg", x, y)
    for k, s, z, o in (
        ("1", "", "0 mm", "0 deg"),
        ("2", "-1 ul * ", "z2_d2 - z2_d1", "90 deg"),
    ):
        x, y = s + "E2 * cos( q_c )", s + "E2 * sin( q_c )"
        turnp("Disc" + k, FNU(2, "Disc"), H, f"q_o + {o}", x, y, z)
        turnp("BrgDisc" + k, FNU(2, "Brg6803"), H, "q_c", x, y, f"z2_d{k} + 0.75 mm")
    finish(D)
    return D


def build(j, rows):
    """all parts of joint j"""
    for n, f in rows:
        part(j, n, f)
