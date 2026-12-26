# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""Upper link between J2 and J3. Frame of J2: x to the elbow, y down, z along both joint axes. At q3 = 0 the J3 output looks back, so its pattern is turned 180 deg."""

PL = [
    ("t_lf", "3.5 mm", "link floor"),
    ("h_link", "24 mm", "link thickness"),
    ("t_lw", "3 mm", "link walls"),
    ("h_boss", "6 mm", "floor at the joint screws"),
    ("z_lt", "y_link + h_link", "front face of the link"),
]
VL = params(PL)
SC = [(-33, 0), (20, -28), (20, 28), (68, -28), (68, 28), (118, 0)]


def link_out(d, dr, s0, s1, op=JOIN):
    Z(d, f"r2_o - {dr} mm", s0, s1, op)
    cyl(d, 3, "l_arm", "0 mm", f"r3_o - {dr} mm", s0, s1, op)
    box(
        d,
        3,
        "0 mm",
        "l_arm",
        f"-1 ul * ( r3_o - 2 mm - {dr} mm )",
        f"r3_o - 2 mm - {dr} mm",
        s0,
        s1,
        op,
    )


def l_body(d):
    link_out(d, 0, "z2_col", "z_lt")
    link_out(d, 3, "z2_col + t_lf", "z_lt", CUT)
    Z(d, "r2_col", "z2_col", "z2_col + h_boss")
    cyl(d, 3, "l_arm", "0 mm", "r3_col", "z2_col", "z2_col + h_boss")
    ZC(d, "9 mm", "z2_col", "z2_col + h_boss")
    ZC(d, "5.5 mm", "z2_col", "z2_col + h_boss", x="l_arm")
    P(d, "15 mm", "30 deg", "1.7 mm", "z2_col", "z2_col + h_boss", 6)
    P(d, "15 mm", "60 deg", "2.52 mm", "z2_col", "z2_col + h_boss", 3)
    ZC(d, "1.9 mm", "z2_col", "z2_col + h_boss", "17 mm")
    for i in range(3):
        for a, r in ((120 * i, "1.7 mm"), (60 + 120 * i, "2.52 mm")):
            x, y = at("10.5 mm", f"{a} deg")
            ZC(d, r, "z2_col", "z2_col + h_boss", "l_arm + " + x, y)
    x, y = at("12.4 mm", "210 deg")
    ZC(d, "1.6 mm", "z2_col", "z2_col + h_boss", "l_arm + " + x, y)
    sec(d, 20.6, 31, 10, 62, "z2_col", "z2_col + h_boss", CUT)
    A = [math.radians(a) for a in lins(222, 280, 16)]
    poly(
        d,
        3,
        [(90 + 26 * math.cos(a), 26 * math.sin(a)) for a in A]
        + [(90 + 15.6 * math.cos(a), 15.6 * math.sin(a)) for a in A[::-1]],
        "z2_col",
        "z2_col + h_boss",
        CUT,
    )
    for x, y in SC:
        Z(
            d,
            "3.8 mm",
            "z2_col + t_lf - 0.5 mm",
            "z_lt - 2.5 mm",
            x=f"{x} mm",
            y=f"{y} mm",
        )
        ZC(d, "1.25 mm", "z_lt - 11 mm", "z_lt", f"{x} mm", f"{y} mm")
    # cable: two bridges for ties
    for x in ("38 mm", "58 mm"):
        box(
            d,
            3,
            x,
            f"{x} + 8 mm",
            "-1.5 mm",
            "1.5 mm",
            "z2_col + 2 mm",
            "z2_col + 7 mm",
        )
        box(
            d,
            3,
            f"{x} + 2 mm",
            f"{x} + 6 mm",
            "-2 mm",
            "2 mm",
            "z2_col + t_lf",
            "z2_col + t_lf + 1.6 mm",
            CUT,
        )


def l_cover(d):
    link_out(d, 3.2, "z_lt - 2.5 mm", "z_lt")
    for x, y in SC:
        ZC(d, "1.7 mm", "z_lt - 2.5 mm", "z_lt", f"{x} mm", f"{y} mm")
        cone(d, f"{x} mm", f"{y} mm", "3.2 mm", "z_lt", "z_lt - 1.7 mm")


def l_scr(d):
    for x, y in SC:
        cskz(d, f"{x} mm", f"{y} mm", "z_lt", 8, 1)


def l_plug(d):
    box(
        d,
        3,
        "36 mm",
        "68 mm",
        "6 mm",
        "18 mm",
        "z2_col + t_lf + 1 mm",
        "z2_col + t_lf + 13 mm",
    )


JL = [
    ("Link", l_body),
    ("LinkCover", l_cover),
    ("ScrewsLink", l_scr),
    ("PlugLink", l_plug),
]
