# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""J3 elbow, 42:1: planetary 12/30/72 module 0.85 and 12/24/60 module 1, the gears of the slim arm. The can is the upper half of the upper arm, the column carries the forearm."""


def j3_house(d):
    Z(d, "r3_o", f"{CAPZ[3]} mm", "L3")
    x0, x1 = "x_ju - L_up", "-20 mm"
    cyl(d, 1, "0 mm", "z3_t", "r_up", x0, x1)
    cyl(d, 1, "0 mm", "z3_t", "r_up - t_tube - c_slide", f"{x0} - l_sp", f"{x0} + 5 mm")
    seat_end(d, 3)
    rear_cuts(d, 3)
    for a in RNG[3]:
        if a != 180:
            rcsk(d, a, "z3_c + t3_c / 2 ul", "r3_o", "33 mm")
    cyl(
        d,
        1,
        "0 mm",
        "z3_t",
        "r_up - t_tube - c_slide - 3.5 mm",
        f"{x0} - l_sp",
        "-34.5 mm",
        CUT,
    )
    # ribbon wires: from the chamber through the wall outside the bearings into the tube
    q = math.degrees(8.2 / 32)
    sec(d, 30.3, 33.5, 180 - q, 180 + q, "z3_t + 15 mm", "z3_ch + 0.1 mm", CUT)
    rwin(d, 180, -8, 8, "z3_t + 15 mm", "z3_t + 20 mm", "31 mm", "38 mm")
    rwin(d, 180, -8, 8, "z3_ch", "z3_ch + 12 mm", "30.5 mm", "34.5 mm")
    # motor wires
    rwin(d, 180, -5, 5, "z3_f - 7.5 mm", "z3_f - 1 mm", "30 mm", "38 mm")
    tube_screws(d, f"{x0} - l_sp / 2 ul", "z3_t", "r_up - t_tube - c_slide", "thread")


def j3_scr_fix(d):
    scr_common(d, 3)
    for a in RNG[3]:
        cskr(d, a, "z3_c + t3_c / 2 ul", "r3_o", 10)
    tube_screws(d, "x_ju - L_up - l_sp / 2 ul", "z3_t", "r_up", "screw")


J3P = (
    common_parts(3)
    + planet_parts(3)
    + [
        ("Housing", j3_house),
        ("Cap", u_cap(3)),
        ("ScrewsFixed", j3_scr_fix),
        ("ScrewsOut", lambda d: scr_out(d, 3, 35, 4.0)),
    ]
)
