# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""BS_Master.ipt: lower storey of the slim-arm base box. A copy of hardware/base/Base_Master.ipt, so PSU mounting, inlet window, seam and rails carry over.

Run after base.py and sd.py of hardware/arm/slim/cad. Frame: origin on the J1 axis at floor level, X towards the arm, Y left, Z up.
"""

BX = R.replace(r"\arm", r"\base_slim")
BSM = BX + r"\BS_Master.ipt"
OLDB = R.replace(r"\arm", r"\base")
BSP = [
    # carried over from the old box, new values
    ("box_x0", "-235 mm", ""),
    ("box_x1", "-85 mm", "front wall, 10 mm behind the J1 foot"),
    ("box_h", "68.5 mm", "rim of the lower storey = underside of the deck"),
    ("lead_w", "10 mm", ""),
    ("lead_y0", "104 mm", "24 V notch, 28 mm past the end of the PSU terminals"),
    ("tile_t", "6 mm", ""),
    ("inlet_x", "box_x0 + 67 mm", "as in the old box"),
    ("seam_bx1", "box_x0 + 25 mm", ""),
    ("seam_bx2", "box_x0 + 75 mm", ""),
    ("seam_bx3", "box_x0 + 115 mm", ""),
    # upper storey
    ("up_h", "54 mm", "inside height above the deck"),
    (
        "uno_stack",
        "34.4 mm",
        "MEASURED 2026-12-24: Uno + shield + drivers with heatsinks",
    ),
    ("z_dk", "box_h + lid_t", "top of the deck"),
    ("z_up", "z_dk + up_h", "rim of the upper storey"),
    ("z_top", "z_up + lid_t", "top of the box"),
    ("seam_u", "32 mm", "seam of deck and lid, on the low-voltage side of mw_y0"),
    ("z_sh", "z_dk + 24 mm", "underside of the Pi shelf = roof of the PSU air duct"),
    ("y_du", "-62 mm", "duct wall"),
    ("ub_x0", "-177.6 mm", "Uno boards, USB edge (to the rear)"),
    ("uA_y0", "-55 mm", "Uno A"),
    ("uB_y0", "4.3 mm", "Uno B"),
    ("pb_x0", "box_x0 + wall_t + 3 mm", "Pi, SD card edge (to the rear)"),
    ("pb_y0", "-135 mm", "Pi, HDMI and USB-C edge (to the arm's right)"),
    ("z_pi", "z_sh + 3 mm + 5 mm", "underside of the Pi board"),
    ("z_plg", "z_pi + 1.5 mm + 1.6 mm", "middle of the HDMI and USB-C plugs"),
    ("fan_t", "10 mm", "MEASURED 2026-12-24: driver fan thickness"),
    ("fan_y", "3.3 mm", "driver fan"),
    ("z_fan", "z_dk + 26.5 mm", "driver fan"),
    # sizes of plugs and small boards
    ("hdmi_w", "12.7 mm", "MEASURED 2026-12-24: micro-HDMI plug body"),
    ("hdmi_h", "9.6 mm", "MEASURED 2026-12-24"),
    (
        "usbc_w",
        "11.2 mm",
        "MEASURED 2026-12-24: USB-C plug body, larger of two measurements",
    ),
    ("usbc_h", "7.1 mm", "MEASURED 2026-12-24, larger of two measurements"),
    ("tch_d", "5 mm", "ASSUMED: touch USB cable"),
    ("xl_l", "60.1 mm", "MEASURED 2026-12-24: XL4015 board"),
    ("xl_w", "36.8 mm", "MEASURED 2026-12-24"),
    ("fh_l", "46 mm", "ASSUMED: inline fuse holder"),
    ("fh_w", "18 mm", "ASSUMED"),
    ("grl_n", "28 ul", "slots of the PSU air intake"),
    ("grl_h", "21 mm", ""),
    # checks
    (
        "chk_bar",
        "box_h - psu_z0 - psu_h - 6.5 mm",
        "CHECK >=0: seam bar at least 6.5 thick",
    ),
    (
        "chk_stack",
        "up_h - so_h - uno_stack - 2.5 mm",
        "CHECK >=0: lid 2.5 over the Uno stack and its 2 mm lip",
    ),
    ("chk_usb", "z_up - z_pi - 17.5 mm", "CHECK >=0: Pi USB sockets under the lid"),
    (
        "chk_plug",
        "box_x1 - wall_t - pb_x0 - pi_l - 3 mm - 45 mm",
        "CHECK >=0: 45 mm for the plugs in the Pi's USB sockets",
    ),
    (
        "chk_ub",
        "ub_x0 - 7 mm - box_x0 - wall_t - 8 mm - 32 mm",
        "CHECK >=0: 32 mm for straight USB-B plugs between Uno and seam rib, plug length MEASURED 2026-12-24; no cable bend included",
    ),
    (
        "chk_hdmi",
        "14.8 mm - ( hdmi_w + usbc_w ) / 2 ul",
        "CHECK >=0: plug bodies beside each other",
    ),
    (
        "chk_air_in",
        "( grl_n / 1 ul ) * 3 mm * grl_h / 1 mm - 1555.2 mm",
        "CHECK >=0: intake area over the old lid grille, mm2",
    ),
    (
        "chk_arm",
        "180.4 mm - 37 mm - z_top - 10 mm",
        "CHECK >=0: 10 mm under the level arm turned to the rear",
    ),
    (
        "chk_fan",
        "box_x1 - wall_t - fan_t - ( ub_x0 + uno_l ) - 5 mm",
        "CHECK >=0: 5 mm between driver fan and Unos",
    ),
    (
        "chk_lobby",
        "box_x1 - wall_t - mw_x0 - mw_t - 11 mm",
        "CHECK >=0: 11 mm channel for the arm's wires",
    ),
]


def master_copy():
    if not os.path.exists(BSM):
        m = app.Documents.Open(OLDB + r"\Base_Master.ipt", False)
        m.SaveAs(BSM, True)
    d = app.Documents.Open(BSM, True)
    c = d.ComponentDefinition
    U = c.Parameters.UserParameters
    d.Update()
    have = {p.Name for p in U}
    for n, e, cm in BSP:
        if n in have:
            U.Item(n).Expression = e
            p = U.Item(n)
        else:
            p = U.AddByExpression(n, e, "ul" if n.endswith("_n") else "mm")
        if cm:
            p.Comment = cm
    F = {f.Name: f for f in c.Features}
    for n in (
        "J1Countersinks",
        "J1MotorOpening",
        "J1Holes",
        "TileTabHoles",
        "TileTabs",
        "TilePlate",
        "LidCuts",
        "Baffle",
        "LidPlate",
        "PiUsbC",
        "FrontWallCuts",
        "StandoffPilots",
        "Standoffs",
    ):
        if not F[n].Suppressed:
            F[n].Suppressed = True
    d.Update()
    for i in range(1, U.Count + 1):
        U.Item(i).ExposedAsProperty = True
    return d


def master_new(d):
    """features the lower storey needs on top of the old ones"""
    have = {f.Name for f in d.ComponentDefinition.Features}
    if "MainsWallLong" in have:
        return
    F = d.ComponentDefinition.Features
    box(
        d,
        3,
        "mw_x0",
        "mw_x0 + mw_t",
        "-1 ul * box_hw + wall_t",
        "mw_y0",
        "floor_t",
        "box_h",
    ).Name = "MainsWallLong"
    box(
        d, 1, "-11 mm", "11 mm", "14 mm", "32 mm", "box_x1 - wall_t", "box_x1", CUT
    ).Name = "RibbonOpening"
    for i, y in enumerate((60, -45, -100)):
        cyl(
            d,
            1,
            f"{y} mm",
            "tile_bolt_z",
            "d_m3 / 2 ul",
            "box_x1 - wall_t",
            "box_x1",
            CUT,
        ).Name = f"TileBolt{i}"
    for i in range(19):
        box(
            d,
            1,
            f"exb_y0 + {i} ul * slot_p",
            f"exb_y0 + {i} ul * slot_p + slot_w",
            "54 mm",
            "64 mm",
            "box_x0",
            "box_x0 + wall_t",
            CUT,
        ).Name = f"GapVent{i}"
