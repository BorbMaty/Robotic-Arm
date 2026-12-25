# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""All sizes of the flat base box, BU_Params.ipt. Layout: hardware/arm/ur_study/shapes.py; measured sizes: docs/measurements.md, docs/psu.md.

Run after base.py and sd.py of hardware/arm/ur/cad. Frame: origin in the middle of the box on the table, X forward (electronics), Y left, Z up.
The J1 axis stands at x = arm_fwd.
"""

BU = R.replace(r"\arm", r"\base_ur")
BUM = BU + r"\BU_Params.ipt"
BUP = [
    (
        "box_hw",
        "142.5 mm",
        "half of the outside, FIXED: collision model and software use it",
    ),
    ("box_h", "78 mm", "outside height, FIXED"),
    ("arm_fwd", "30 mm", "J1 axis in front of the box centre"),
    ("wall_t", "3 mm", ""),
    ("floor_t", "3 mm", ""),
    ("lid_t", "3 mm", ""),
    ("br_t", "10 mm", "bridge"),
    ("bx_i", "box_hw - wall_t", "inside of the walls"),
    ("z_t", "box_h - lid_t", "underside of the lids"),
    ("z_b", "box_h - br_t", "underside of the bridge"),
    # fits
    ("c_part", "0.2 mm", "FIT: gap between lids, bridge and walls"),
    ("d_m3", "3.4 mm", "M3 clearance hole"),
    ("d_m4", "4.5 mm", "M4 clearance hole"),
    ("pilot_d", "2.5 mm", "FIT: M3 cuts its own thread"),
    ("pilot_pi", "2.1 mm", "FIT: M2.5 cuts its own thread"),
    ("ins_d", "4 mm", "FIT: M3 heat-set insert"),
    ("ins_l", "5.7 mm", ""),
    # power supply
    ("psu_l", "214.3 mm", "MEASURED"),
    ("psu_w", "113.7 mm", "MEASURED"),
    ("psu_h", "50.3 mm", "MEASURED"),
    ("psu_gap", "7 mm", "to the back wall: M4x12 then reach 2 mm into the PSU"),
    ("psu_z0", "11 mm", "8 mm of air under it, it blows downwards"),
    ("psu_xb", "-1 ul * bx_i + psu_gap", ""),
    ("psu_xf", "psu_xb + psu_w", ""),
    ("psu_y0", "-1 ul * bx_i + 1 mm", ""),
    ("psu_y1", "psu_y0 + psu_l", "terminal end"),
    ("psu_zt", "psu_z0 + psu_h", "top"),
    ("fan_px", "psu_xf - 36.7 mm", "MEASURED: PSU fan"),
    ("fan_py", "psu_y0 + 45.9 mm", "MEASURED: PSU fan"),
    ("m4_l", "12 mm", "PSU screws"),
    # mains barrier: wall across the box, and a line across the PSU
    ("mw_t", "4 mm", "mains wall"),
    ("mw_x0", "psu_xf + psu_gap", ""),
    (
        "x_s",
        "mw_x0 + mw_t",
        "seam between rear and front trays, on the electronics side of the mains wall",
    ),
    ("fl_t", "3 mm", "second wall on the front trays, bolted to the mains wall"),
    ("x_f", "x_s + fl_t", "inside of the electronics bay"),
    ("y_bar", "46.8 mm", "line across the PSU: in front of it (+Y) lies the mains bay"),
    ("bar_t", "3 mm", ""),
    ("y_sr", "12 mm", "seam of the rear trays, outside the mains bay"),
    ("y_sf", "-48 mm", "seam of the front trays, clear of the columns"),
    ("inlet_x", "-1 ul * box_hw + 67 mm", ""),
    ("inlet_z", "40 mm", ""),
    ("inlet_w", "46.7 mm", "fit-tested window"),
    ("inlet_hh", "27 mm", ""),
    ("inlet_ear", "54.4 mm", "MEASURED: inlet screws"),
    ("lead_y0", "99 mm", "24 V gate"),
    ("lead_w", "10 mm", ""),
    ("lead_z", "44 mm", ""),
    # arm support
    ("br_r", "73 mm", "bridge under the foot"),
    ("br_w", "50 mm", "half width over the PSU"),
    ("br_x1", "68 mm", "front end of the wide part, on the ribs"),
    ("br_ho", "48 mm", "radius of the cable opening"),
    ("foot_r", "58 mm", "foot screws, interface to the arm"),
    ("r_foot", "72 mm", "foot of the arm"),
    ("rib_y", "75 mm", "ribs that carry the bridge"),
    ("rib_t", "3 mm", ""),
    ("col_r", "7 mm", "columns, they only take pressure"),
    ("bs_x1", "2 mm", "bridge screws on the ribs, outside the foot"),
    ("bs_x2", "62 mm", ""),
    ("bs_y", "71 mm", ""),
    # boards
    ("uno_l", "68.6 mm", ""),
    ("uno_w", "53.4 mm", ""),
    ("uno_h", "34.4 mm", "MEASURED: Uno, shield, drivers, heatsinks"),
    ("pcb_t", "1.6 mm", ""),
    ("plg_l", "39 mm", "USB-B: 7 mm socket + 32 mm plug, MEASURED"),
    ("so_h", "6 mm", ""),
    ("uA_x0", "bx_i - 1 mm - uno_h", "Uno A on edge, drivers to the front wall"),
    ("uA_y0", "-22 mm", "its USB edge"),
    ("uA_z0", "floor_t + 2 mm", ""),
    ("uB_x0", "48 mm", "Uno B, flat"),
    ("uB_y0", "80 mm", ""),
    ("pi_x0", "0 mm", ""),
    ("pi_y0", "-135 mm", "HDMI and USB-C edge"),
    ("z_pi", "floor_t + 5 mm", ""),
    ("z_plg", "z_pi + 3.1 mm", "middle of the plugs"),
    ("hdmi_w", "12.7 mm", "MEASURED"),
    ("hdmi_h", "9.6 mm", "MEASURED"),
    ("usbc_w", "11.2 mm", "MEASURED"),
    ("usbc_h", "7.1 mm", "MEASURED"),
    ("usba_w", "16 mm", "ASSUMED: plug of the touch cable"),
    ("usba_h", "8 mm", "ASSUMED"),
    (
        "plg_out",
        "16 mm",
        "ASSUMED: plugs stick out of the wall, USB-C 28.6 long MEASURED",
    ),
    ("xl_x0", "118.7 mm", "XL4015 on edge"),
    ("xl_l", "60.1 mm", "MEASURED"),
    ("xl_w", "36.8 mm", "MEASURED"),
    ("xl_h", "13 mm", "MEASURED"),
    ("fh_l", "46 mm", "ASSUMED: inline fuse holder"),
    ("fh_w", "18 mm", "ASSUMED"),
    ("lf_x", "118.1 mm", "driver fan 1 in the front lid"),
    ("lf_y", "54.8 mm", ""),
    ("lg_x", "84 mm", "place for a second fan over Uno B"),
    ("lg_y", "108 mm", ""),
    ("fan_t", "10 mm", "MEASURED"),
    # checks, all must be 0 or more
    ("chk_top", "z_b - psu_zt - 6 mm", "6 mm air between PSU and bridge"),
    ("chk_eng", "m4_l - wall_t - psu_gap - 1.9 mm", "M4 at least 1.9 mm into the PSU"),
    ("chk_deep", "3 mm - ( m4_l - wall_t - psu_gap )", "M4 at most 3 mm into the PSU"),
    (
        "chk_head",
        "sqrt( ( bs_x2 - arm_fwd ) * ( bs_x2 - arm_fwd ) + bs_y * bs_y ) - r_foot - 3.2 mm",
        "front bridge screws reachable beside the foot",
    ),
    (
        "chk_head2",
        "sqrt( ( bs_x1 - arm_fwd ) * ( bs_x1 - arm_fwd ) + bs_y * bs_y ) - r_foot - 3.2 mm",
        "rear bridge screws reachable beside the foot",
    ),
    (
        "chk_unoA",
        "uA_x0 - arm_fwd - br_r - 0.5 mm",
        "Uno A lifts out in front of the bridge",
    ),
    (
        "chk_bendA",
        "uA_y0 - plg_l + rib_y - 13 mm",
        "13 mm behind the USB plug of Uno A",
    ),
    ("chk_bendB", "uB_x0 - plg_l - x_f - 13 mm", "13 mm behind the USB plug of Uno B"),
    (
        "chk_bendP",
        "bx_i - pi_x0 - 85 mm - 41 mm - 13 mm",
        "13 mm behind the USB plugs of the Pi",
    ),
    ("chk_xl", "xl_x0 - uB_x0 - uno_l - 2 mm", "XL4015 holder beside Uno B"),
    ("chk_fan", "z_t - fan_t - uA_z0 - uno_w - 5 mm", "air between fan 1 and Uno A"),
    (
        "chk_fan2",
        "z_t - fan_t - floor_t - so_h - uno_h - 10 mm",
        "air under a second fan",
    ),
    (
        "chk_term",
        "psu_y1 - 20 mm - br_w - 1 mm",
        "PSU terminals (20 mm, ESTIMATED) beside the bridge",
    ),
    (
        "chk_ins",
        "mw_t + 4 mm - ins_l - 2 mm",
        "2 mm of plastic left behind the inserts in the mains wall",
    ),
    (
        "chk_seamF",
        "abs( y_sf + 34 mm ) - col_r",
        "front seam clear of the front column",
    ),
    (
        "chk_seamF2",
        "abs( y_sf + 66 mm ) - col_r",
        "front seam clear of the rear column",
    ),
    ("chk_seamR", "y_bar - y_sr - 20 mm", "rear seam outside the mains bay"),
    ("chk_bed1", "250 mm - ( box_hw - y_sf )", "front left tray on the A1"),
    (
        "chk_plug",
        "z_plg - hdmi_h / 2 ul - floor_t - 1 mm",
        "HDMI opening above the floor",
    ),
]


def bu_setup():
    """write BU_Params.ipt with the live alarm, then prove that the alarm works"""
    global VB, SPR
    VB = params(BUP, BUM)
    keep, SPR = SPR, BUM
    try:
        IL, n = alarm()
        d = app.Documents.Open(BUM, True)
        U = d.ComponentDefinition.Parameters.UserParameters
        out = [n]
        for e in ("60 mm", "50.3 mm"):  # control: a PSU that is too high must fail
            U.Item("psu_h").Expression = e
            d.Update()
            IL.RunRule(d, "DesignChecks")
            out.append(U.Item("chk_fail").Value)
        d.Save2(False)
        d.Close(True)
    finally:
        SPR = keep
    print(
        "alarm now / control / back:",
        out,
        {k: v for k, v in VB.items() if k[:4] == "chk_"},
    )
