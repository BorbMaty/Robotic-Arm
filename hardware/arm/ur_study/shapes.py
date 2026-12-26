"""UR3-type layout study: the one table of sizes and shapes. cad/build.py makes the Inventor model from it, study.py calculates with it.

Lengths are Inventor expressions in mm. Every link has its own frame: origin on its joint, axes parallel to the world at the zero pose
(arm level along +X, Y to the left, Z up). J2, J3, J4 turn about -Y (positive lifts), J1 and J5 about +Z, J6 about +X.
"""

import re

# name, expression, comment. CAD = read from the present joint assemblies, EST = a guess to be settled in the detail design.
PARAMS = [
    ("L_up", "110 mm", "J2 to J3 axis, agreed"),
    ("L_fore", "100 mm", "J3 to J4 axis, agreed"),
    ("gap_r", "2 mm", "EST: joint gap, filled by the black ring"),
    ("dome", "8 mm", "EST: height of the domed caps, now inside the can length"),
    (
        "dome_w",
        "6 mm",
        "EST: the same at the wrist, smaller so that the motor corners fit",
    ),
    ("box_h", "78 mm", "box top above the table"),
    ("box_hw", "142.5 mm", "half of the square box"),
    (
        "arm_fwd",
        "30 mm",
        "J1 axis in front of the box centre; front = +X = side of the electronics, away from the PSU",
    ),
    (
        "h_sh",
        "118 mm",
        "J2 axis above the box: J1 head ends near the top of the J2 can",
    ),
    ("z_sh", "box_h + h_sh", "shoulder height above the table"),
    ("r1", "50 mm", "CAD: J1 drive"),
    (
        "L1c",
        "125 mm",
        "CAD: J1 drive upside down, turret face to motor back 121 + 4 for the cap",
    ),
    ("h_foot", "35 mm", "EST: conical foot"),
    (
        "r_foot",
        "72 mm",
        "EST: present foot is 75; 72 leaves room to lift Uno A out in front of it",
    ),
    ("z1a", "h_foot + gap_r - h_sh", "lower end of the J1 can"),
    ("r2", "42.5 mm", "CAD: J2 drive"),
    ("L2c", "126 mm", "CAD"),
    ("y2i", "r1 + 3 mm + gap_r", "inner end of the J2 can"),
    ("r3", "36 mm", "CAD: J3 drive"),
    ("L3c", "109 mm", "CAD"),
    ("r_el", "34 mm", "EST: bend from J3 into the forearm"),
    ("r_up", "31 mm", "EST: upper arm tube"),
    ("r_fore", "27 mm", "EST: forearm tube"),
    ("y_fore", "0 mm", "forearm sideways from the J1 axis: middle plane"),
    ("y3i", "y_fore + r_el + gap_r", "inner end of the J3 can"),
    ("y_up", "y3i + L3c / 2 ul", "upper arm sideways from the J1 axis"),
    # wrist: every can length is the sum of its parts, s = distance from the outside of the cap along the joint axis
    ("w_cap", "2.5 mm", "wall of the cap"),
    ("w_air", "2.2 mm", "behind the motor: 0.7 needed, 1.5 reserve"),
    ("w_mp", "4.5 mm", "motor wall, as in the present J4 and J6"),
    ("w_ax", "0.5 mm", "axial gap between turning parts, as today"),
    ("w_enc", "6 mm", "encoder gear under the chamber floor, as today"),
    ("w_wall", "1.8 mm", "wall of the cable chamber (present J4: 2.5 with collar)"),
    (
        "w_bend",
        "18.2 mm",
        "two ribbon layers, U-turn 6.5 mm inside radius: 2 x 6.5 + 4 x 1.3",
    ),
    ("L_c5", "22.2 mm", "MEASURED: C005"),
    ("L_n14", "26 mm", "shop data 14HS10-0404S, not bought"),
    ("r_c5", "27 mm", "MEASURED: C005 corner"),
    ("r_n14", "23 mm", "NEMA 14 corner"),
    ("r4", "30 mm", "J4 can: C005 corner + wall"),
    ("s4_m", "w_cap + w_air", "J4 motor back"),
    ("s4_f", "s4_m + L_c5", "motor face"),
    ("s4_1", "s4_f + w_mp + w_ax", "planets 1, 12/24/60 module 0.75, 6 wide"),
    ("s4_c", "s4_1 + 6 mm + w_ax", "carrier"),
    ("s4_2", "s4_c + 3.5 mm + w_ax", "planets 2, 12/24/60 module 0.75, 10 wide"),
    ("s4_h", "s4_2 + 10 mm + w_ax", "hub"),
    ("s4_a", "s4_h + 1.5 mm", "two 6808 with 0.5 mm between"),
    ("s4_p", "s4_a + 14.5 mm", "encoder layer"),
    ("s4_ch", "s4_p + w_enc", "chamber floor"),
    ("L4c", "s4_ch + 15.8 mm", "19 wires in two layers, ribbon 14.3 + 1.5, as today"),
    ("r4_col", "9.5 mm", "output column"),
    ("r5", "27 mm", "J5 can: cable chamber decides, not the motor"),
    ("s5_m", "w_cap + w_air", "J5 motor back"),
    ("s5_f", "s5_m + L_n14", "motor face"),
    ("s5_1", "s5_f + w_mp + w_ax", "planets 1, 12/18/48 module 0.75, 6 wide"),
    ("s5_c", "s5_1 + 6 mm + w_ax", "carrier"),
    ("s5_2", "s5_c + 3.5 mm + w_ax", "planets 2, 12/18/48 module 0.75, 8 wide"),
    ("s5_h", "s5_2 + 8 mm + w_ax", "hub"),
    ("s5_a", "s5_h + 1.5 mm", "two 6806 with 0.5 mm between"),
    ("s5_p", "s5_a + 14.5 mm", "encoder layer"),
    ("s5_ch", "s5_p + w_enc", "chamber floor"),
    (
        "L5c",
        "s5_ch + 11.4 mm",
        "sensor board height decides (present J6); 13 wires in two layers need 10.1",
    ),
    ("r5_col", "6.5 mm", "output column"),
    (
        "h5b",
        "r4 + 1.5 mm",
        "J5 output face above the J4 axis: J6 turns free above the J4 can",
    ),
    ("r6", "27 mm", "J6 can, same as J5"),
    ("s6_m", "w_cap + w_air", "J6 motor back"),
    ("s6_f", "s6_m + L_n14", "motor face"),
    ("s6_1", "s6_f + w_mp + w_ax", "planets, 12/18/48 module 0.75, 6 wide"),
    ("s6_h", "s6_1 + 6 mm + w_ax", "hub"),
    ("s6_a", "s6_h + 4.2 mm", "two 6804 with 0.5 mm between"),
    ("s6_p", "s6_a + 14.5 mm", "encoder layer"),
    ("s6_ch", "s6_p + w_enc", "chamber floor"),
    ("L6c", "s6_ch + 11.4 mm", "sensor board height, as today"),
    ("r6_col", "8.5 mm", "output column"),
    ("x6a", "-35 mm", "rear end of the J6 can; keeps the reach of round 1"),
    ("x6b", "x6a + L6c", "front end of the J6 can"),
    (
        "h4b",
        "r_fore + x6b + 2 mm - gap_r - r5",
        "forearm axis to the J4 output face: the front of the J6 can swings past the forearm tube with 2 mm",
    ),
    (
        "y5",
        "-1 ul * ( h4b + gap_r + r5 )",
        "J5 axis sideways from the J1 axis; negative: away from the upper arm",
    ),
    ("x6f", "x6b + 4.5 mm", "tool face: gap and 4 mm flange, as today"),
    ("sh6", "61.3 mm - x6f", "tool face moved back against the present J6"),
    ("off_d5", "h5b + gap_r + r6", "J4 axis to J6 axis along J5"),
    ("tool", "100 mm - sh6", "J5 axis to the grip point"),
    ("b_enc", "11.65 mm", "half of the AS5600 board, 23.3 mm"),
    ("pk", "2 mm", "wall of the sensor pocket"),
    # box, frame on the box centre at floor level, the J1 axis stands at x = arm_fwd; positions follow base_slim/BS_Master.ipt where the part is the same
    ("wall_t", "3 mm", "as BS_Master"),
    ("floor_t", "3 mm", "as BS_Master"),
    ("lid_t", "3 mm", "as BS_Master"),
    ("bx_i", "box_hw - wall_t", "inside of the walls"),
    ("psu_l", "214.3 mm", "MEASURED"),
    ("psu_w", "113.7 mm", "MEASURED"),
    ("psu_h", "50.3 mm", "MEASURED"),
    ("psu_gap", "7 mm", "as BS_Master"),
    ("psu_z0", "11 mm", "on 8 mm rails, exhaust goes down"),
    ("psu_xb", "-1 ul * bx_i + psu_gap", ""),
    ("psu_xf", "psu_xb + psu_w", ""),
    ("psu_y0", "-1 ul * bx_i + 1 mm", ""),
    ("psu_y1", "psu_y0 + psu_l", ""),
    ("fan_px", "psu_xf - 36.7 mm", "MEASURED: PSU fan"),
    ("fan_py", "psu_y0 + 45.9 mm", "MEASURED: PSU fan"),
    ("mw_t", "4 mm", "as BS_Master"),
    ("mw_x0", "psu_xf + psu_gap", "wall between mains and electronics"),
    ("mw_y0", "37 mm", "as BS_Master: border of the mains bay across the PSU"),
    ("inlet_x", "-1 ul * box_hw + 67 mm", "as BS_Master"),
    ("inlet_z", "40 mm", "as BS_Master"),
    ("br_t", "10 mm", "EST: bridge that carries the foot"),
    ("br_r", "r_foot + 1 mm", "bridge plate under the foot"),
    (
        "br_w",
        "50 mm",
        "half width of the bridge over the PSU; the terminals lie beyond it",
    ),
    ("col_r", "7 mm", "EST: columns"),
    ("rib_y", "75 mm", "inner edge of the two full-height ribs"),
    ("rib_t", "3 mm", "EST"),
    ("uno_l", "68.6 mm", ""),
    ("uno_w", "53.4 mm", ""),
    ("uno_h", "34.4 mm", "MEASURED: Uno, shield, drivers, heatsinks"),
    ("so_h", "6 mm", "as BS_Master"),
    ("plg_l", "39 mm", "USB-B: 7 mm socket + 32 mm plug, MEASURED"),
    (
        "uA_x0",
        "bx_i - 1 mm - uno_h",
        "Uno A stands on edge at the front wall, long side along Y",
    ),
    ("uA_y0", "-22 mm", "its USB edge"),
    ("uA_z0", "floor_t + 1 mm", "slides up out of a bracket"),
    ("lf_x", "bx_i - 1.4 mm - 20 mm", "driver fan in the lid, centre, 40 mm"),
    ("lf_y", "rib_y - 0.2 mm - 20 mm", ""),
    ("col_x1", "arm_fwd + 1 mm", "columns under the foot, rear pair"),
    ("col_x2", "arm_fwd + 58 mm", "front pair"),
    (
        "term_y",
        "psu_y1 - 20 mm",
        "EST: PSU terminals take the last 20 mm at the inlet end",
    ),
    ("uB_x0", "47 mm", "Uno B, long side along X, its USB edge"),
    ("uB_y0", "80 mm", ""),
    ("pi_x0", "0 mm", "Pi, SD card edge"),
    ("pi_y0", "-135 mm", "Pi, HDMI and USB-C edge"),
    ("z_pi", "floor_t + 5 mm", ""),
    # checks, all must be 0 or more
    (
        "chk_psu_top",
        "box_h - br_t - psu_z0 - psu_h - 6 mm",
        "CHECK >=0: 6 mm air between PSU and bridge",
    ),
    (
        "chk_psu_fan",
        "sqrt( ( fan_px - arm_fwd ) * ( fan_px - arm_fwd ) + fan_py * fan_py ) - 28.8 mm - br_r",
        "CHECK >=0: bridge clear of the PSU fan opening",
    ),
    (
        "chk_bendA",
        "uA_y0 - plg_l + rib_y - 13 mm",
        "CHECK >=0: 13 mm behind the USB plug of Uno A",
    ),
    (
        "chk_bendB",
        "uB_x0 - plg_l - mw_x0 - mw_t - 13 mm",
        "CHECK >=0: 13 mm behind the USB plug of Uno B",
    ),
    (
        "chk_bendP",
        "bx_i - pi_x0 - 85 mm - 41 mm - 13 mm",
        "CHECK >=0: 13 mm behind the USB plugs of the Pi",
    ),
    (
        "chk_unoA",
        "uA_x0 - arm_fwd - br_r - 0.5 mm",
        "CHECK >=0: Uno A lifts out in front of bridge and foot",
    ),
    (
        "chk_lidfan",
        "sqrt( ( lf_x - 20 mm - arm_fwd ) * ( lf_x - 20 mm - arm_fwd ) + ( lf_y - 20 mm ) * ( lf_y - 20 mm ) ) - br_r - 1 mm",
        "CHECK >=0: lid fan clear of the bridge",
    ),
    ("chk_term", "term_y - br_w - 1 mm", "CHECK >=0: PSU terminals beside the bridge"),
    (
        "chk_termfoot",
        "sqrt( ( psu_xf - arm_fwd ) * ( psu_xf - arm_fwd ) + term_y * term_y ) - r_foot",
        "CHECK >=0: PSU terminals not under the foot",
    ),
    ("chk_foot", "z1a - gap_r + h_sh - 20 mm", "CHECK >=0: foot at least 20 high"),
    ("chk_J2foot", "h_sh - r2 - h_foot - 5 mm", "CHECK >=0: J2 can 5 mm over the foot"),
    ("chk_J2J3", "L_up - r2 - r3 - 5 mm", "CHECK >=0: 5 mm between the J2 and J3 cans"),
    (
        "chk_J3J4",
        "L_fore - r_el - r4 - 5 mm",
        "CHECK >=0: 5 mm of forearm between the bend and J4",
    ),
    (
        "chk_J1side",
        "y_up - r_up - r1 - 3 mm - 2 mm",
        "CHECK >=0: upper arm passes the J1 head with 2 mm",
    ),
    # wrist, slack inside the cans; the lengths need no check because they are sums
    ("chk_4bend", "r4 - w_wall - r4_col - w_bend", "CHECK >=0: J4 ribbon U-turn"),
    ("chk_5bend", "r5 - w_wall - r5_col - w_bend", "CHECK >=0: J5 ribbon U-turn"),
    ("chk_6bend", "r6 - w_wall - r6_col - 15.6 mm", "CHECK >=0: J6 ribbon, one layer"),
    (
        "chk_4mot",
        "r4 - r_c5 - 0.5 mm - 2 mm",
        "CHECK >=0: C005 corner, 0.5 air and 2 wall",
    ),
    (
        "chk_5mot",
        "r5 - r_n14 - 0.5 mm - 2 mm",
        "CHECK >=0: NEMA 14 corner, the same in J5",
    ),
    (
        "chk_6mot",
        "r6 - r_n14 - 0.5 mm - 2 mm",
        "CHECK >=0: NEMA 14 corner, the same in J6",
    ),
    (
        "chk_4rim",
        "r4 - 0.75 mm * ( 30 + 1.25 - 0.15 ) - 2.5 mm",
        "CHECK >=0: J4 ring gear, 2.5 rim",
    ),
    ("chk_4brg", "r4 - 26 mm - 3 mm", "CHECK >=0: 6808 seat, 3 wall"),
    ("chk_5brg", "r5 - 21 mm - 3 mm", "CHECK >=0: 6806 seat, 3 wall"),
    (
        "chk_4tip",
        "s4_h - s4_f - 22.3 mm - 1 mm",
        "CHECK >=0: C005 shaft tip to the hub",
    ),
    (
        "chk_5tip",
        "s5_h - s5_f - 20.5 mm - 1 mm",
        "CHECK >=0: NEMA 14 shaft tip to the hub",
    ),
    (
        "chk_6tip",
        "s6_p - s6_f - 20.5 mm - 1 mm",
        "CHECK >=0: shaft tip inside the hub bore",
    ),
    (
        "chk_4dome",
        "r4 + 0.6 mm - dome_w + sqrt( dome_w * dome_w - ( dome_w - s4_m ) * ( dome_w - s4_m ) ) - w_cap - r_c5",
        "CHECK >=0: motor corner under the rounded cap",
    ),
    (
        "chk_J6J4",
        "off_d5 - r6 - r4 - 0.6 mm - 0.6 mm - 2 mm",
        "CHECK >=0: J6 can turns 2 mm above the J4 can",
    ),
    (
        "chk_J4arm",
        "y_up - r_up - L4c + h4b - 0 mm + 5 mm",
        "CHECK >=0: J4 cap at most 5 mm under the upper arm",
    ),
]

# caps and rings are 0.6 mm proud, so that their faces stay separate and keep their colour
W, P, K, G, B, O = "white", "purple", "black", "grey", "blue", "orange"


def cyl(col, ax, u, v, r, s0, s1, end=None, f="dome"):
    """cylinder along axis ax (1 X, 2 Y, 3 Z) at the other two coordinates u, v; end 's0' or 's1' gets a rounded edge of radius f"""
    return ("cyl", col, ax, u, v, r, s0, s1, end, f)


def box(col, *e):
    """block x0, x1, y0, y1, z0, z1"""
    return ("box", col, *e)


Z0 = "0 mm"


def neg(e):
    return f"-1 ul * ( {e} )"


def ring(ax, u, v, r, s0, s1):
    """black ring, 0.6 mm proud so that its face stays separate"""
    return cyl(K, ax, u, v, f"{r} + 0.6 mm", s0, s1)


LINKS = {
    # fixed: foot on the box; its frame is the box frame (floor level)
    "L0_Foot": [
        ("cone", W, "r_foot", "r1", "box_h", "box_h + h_foot"),
        ring(3, Z0, Z0, "r1", "box_h + h_foot", "box_h + h_foot + gap_r"),
    ],
    "L1_Shoulder": [
        cyl(W, 3, Z0, Z0, "r1", "z1a", "z1a + L1c - 14 mm"),
        cyl(P, 3, Z0, Z0, "r1 + 0.6 mm", "z1a + L1c - 14 mm", "z1a + L1c", "s1"),
        cyl(W, 2, Z0, Z0, "r2", Z0, "y2i - gap_r"),
        ring(2, Z0, Z0, "r2", "y2i - gap_r", "y2i"),
        box(
            W,
            "-14 mm",
            "14 mm",
            "-1 ul * r1 - 5 mm",
            "-1 ul * r1 + 10 mm",
            "z1a + 22 mm",
            "z1a + 38 mm",
        ),
    ],
    "L2_UpperArm": [
        cyl(W, 2, Z0, Z0, "r2", "y2i", "y2i + L2c - 14 mm"),
        cyl(P, 2, Z0, Z0, "r2 + 0.6 mm", "y2i + L2c - 14 mm", "y2i + L2c", "s1"),
        cyl(W, 1, "y_up", Z0, "r_up", Z0, "L_up"),
        ring(1, "y_up", Z0, "r_up", "r2 + 1 mm", "r2 + 5 mm"),
        ring(1, "y_up", Z0, "r_up", "L_up - r3 - 5 mm", "L_up - r3 - 1 mm"),
        cyl(W, 2, "L_up", Z0, "r3", "y3i", "y3i + L3c - 14 mm"),
        cyl(
            P,
            2,
            "L_up",
            Z0,
            "r3 + 0.6 mm",
            "y3i + L3c - 14 mm",
            "y3i + L3c",
            "s1",
        ),
        box(
            W,
            "L_up - r3 - 5.5 mm",
            "L_up - r3 + 8 mm",
            "y3i + 5 mm",
            "y3i + 21 mm",
            "-14 mm",
            "14 mm",
        ),
    ],
    "L3_Forearm": [
        ring(2, Z0, Z0, "r3", "y3i - gap_r", "y3i"),
        cyl(
            W, 2, Z0, Z0, "r_el", "y_fore - r_el", "y3i - gap_r", "s0", "r_el - 0.1 mm"
        ),
        cyl(W, 1, "y_fore", Z0, "r_fore", Z0, "L_fore"),
        ring(1, "y_fore", Z0, "r_fore", "r_el + 1 mm", "r_el + 5 mm"),
        ring(1, "y_fore", Z0, "r_fore", "L_fore - r4 - 5 mm", "L_fore - r4 - 1 mm"),
        cyl(W, 2, "L_fore", Z0, "r4", "-1 ul * h4b", "L4c - h4b - 10 mm"),
        cyl(
            P,
            2,
            "L_fore",
            Z0,
            "r4 + 0.6 mm",
            "L4c - h4b - 10 mm",
            "L4c - h4b",
            "s1",
            "dome_w",
        ),
        # sensor pocket underneath: J6 passes in front of and above the can, only near J4 = 180 deg does it come round here
        box(
            W,
            "L_fore - b_enc - pk",
            "L_fore + b_enc + pk",
            "1 mm - h4b",
            "14 mm - h4b",
            neg("r4_col + 0.5 mm + 2 ul * b_enc + pk"),
            "8 mm - r4",
        ),
    ],
    # frame of L4 on the J4 axis in the plane y = 0; L5 on the J5 axis at the height of the J4 axis; L6 on the J6 axis
    "L4_Wrist1": [
        ring(2, Z0, Z0, "r4", "-1 ul * h4b - gap_r", "-1 ul * h4b"),
        cyl(W, 2, Z0, Z0, "r5 - 0.5 mm", "y5", "-1 ul * h4b - gap_r"),
        cyl(W, 3, Z0, "y5", "r5", "h5b - L5c + 10 mm", "h5b"),
        cyl(
            P,
            3,
            Z0,
            "y5",
            "r5 + 0.6 mm",
            "h5b - L5c",
            "h5b - L5c + 10 mm",
            "s0",
            "dome_w",
        ),
        box(
            W,
            neg("r5_col + 0.5 mm + 2 ul * b_enc + pk"),
            "8 mm - r5",
            "y5 - b_enc - pk",
            "y5 + b_enc + pk",
            "h5b - 14 mm",
            "h5b - 1 mm",
        ),
    ],
    "L5_Wrist2": [
        ring(3, Z0, Z0, "r5", "h5b", "h5b + gap_r"),
        cyl(W, 3, Z0, Z0, "r6 - 0.5 mm", "h5b + gap_r", "off_d5"),
        cyl(W, 1, Z0, "off_d5", "r6", "x6a + 10 mm", "x6b"),
        cyl(P, 1, Z0, "off_d5", "r6 + 0.6 mm", "x6a", "x6a + 10 mm", "s0", "dome_w"),
        box(
            W,
            "x6b - 14 mm",
            "x6b",
            neg("r6_col + 0.5 mm + 2 ul * b_enc + pk"),
            "8 mm - r6",
            "off_d5 - b_enc - pk",
            "off_d5 + b_enc + pk",
        ),
    ],
    # tool flange and the parallel gripper, open 83 mm: block envelopes of SG_Gripper.iam (CAD range boxes)
    "L6_Tool": [
        ring(1, Z0, Z0, "24 mm", "x6b", "x6b + gap_r"),
        cyl(G, 1, Z0, Z0, "21 mm", "x6b + gap_r", "x6f"),
        box(G, "x6f", "85.3 mm - sh6", "-47 mm", "47 mm", "-28.3 mm", "28.3 mm"),
        box(
            K,
            "64.6 mm - sh6",
            "84.3 mm - sh6",
            "-27.4 mm",
            "27.1 mm",
            "28.3 mm",
            "37.5 mm",
        ),
        box(P, "63 mm - sh6", "110.9 mm - sh6", "43 mm", "69 mm", "-12.9 mm", "8 mm"),
        box(P, "63 mm - sh6", "110.9 mm - sh6", "-69 mm", "-43 mm", "-12.9 mm", "8 mm"),
    ],
}
# child: (parent, joint axis 1 X 2 Y 3 Z, sense, origin in the parent frame)
JOINTS = {
    "L1_Shoulder": ("L0_Foot", 3, 1, (Z0, Z0, "z_sh")),
    "L2_UpperArm": ("L1_Shoulder", 2, -1, (Z0, Z0, Z0)),
    "L3_Forearm": ("L2_UpperArm", 2, -1, ("L_up", Z0, Z0)),
    "L4_Wrist1": ("L3_Forearm", 2, -1, ("L_fore", Z0, Z0)),
    "L5_Wrist2": ("L4_Wrist1", 3, 1, (Z0, "y5", Z0)),
    "L6_Tool": ("L5_Wrist2", 1, 1, (Z0, Z0, "off_d5")),
}

XI, YI = "bx_i", "bx_i"
COLS = [
    ("col_x1", "66 mm"),
    ("col_x1", "-66 mm"),
    ("col_x2", "28 mm"),
    ("col_x2", "-28 mm"),
]
ZB = "box_h - br_t"  # underside of the bridge
BOXPARTS = {
    "B_Tray": [
        box(W, neg("box_hw"), "box_hw", neg("box_hw"), "box_hw", Z0, "floor_t"),
        box(
            W,
            neg("box_hw"),
            neg("bx_i"),
            neg("box_hw"),
            "box_hw",
            "floor_t",
            "box_h - lid_t",
        ),
        box(W, "bx_i", "box_hw", neg("box_hw"), "box_hw", "floor_t", "box_h - lid_t"),
        box(
            W,
            neg("bx_i"),
            "bx_i",
            neg("box_hw"),
            neg("bx_i"),
            "floor_t",
            "box_h - lid_t",
        ),
        box(W, neg("bx_i"), "bx_i", "bx_i", "box_hw", "floor_t", "box_h - lid_t"),
        # mains wall over the whole width, then the two ribs that take the arm's moment to the front wall
        box(P, "mw_x0", "mw_x0 + mw_t", neg("bx_i"), "bx_i", "floor_t", ZB),
        box(P, "mw_x0 + mw_t", "bx_i", "rib_y", "rib_y + rib_t", "floor_t", ZB),
        box(
            P,
            "mw_x0 + mw_t",
            "bx_i",
            "-1 ul * rib_y - rib_t",
            "-1 ul * rib_y",
            "floor_t",
            ZB,
        ),
        *[cyl(P, 3, x, y, "col_r", "floor_t", ZB) for x, y in COLS],
        # rear posts in the 7 mm gap behind the PSU, and the two rails it stands on
        *[
            box(P, neg("bx_i"), "psu_xb - 0.8 mm", a, b, "floor_t", ZB)
            for a, b in (("-48 mm", "-36 mm"), ("36 mm", "48 mm"))
        ],
        *[
            box(W, "psu_xb", "psu_xf", a, b, "floor_t", "psu_z0")
            for a, b in (("psu_y0", "psu_y0 + 31 mm"), ("psu_y1 - 29 mm", "psu_y1"))
        ],
    ],
    "B_Bridge": [
        box(W, neg("bx_i"), "arm_fwd", neg("br_w"), "br_w", ZB, "box_h"),
        # between the mains wall and the foot it spans both ribs, so that no thin lid corners are left over
        box(
            W,
            "mw_x0 + mw_t",
            "arm_fwd",
            "-1 ul * rib_y - rib_t",
            "rib_y + rib_t",
            ZB,
            "box_h",
        ),
        cyl(W, 3, "arm_fwd", Z0, "br_r", ZB, "box_h"),
    ],
    "E_PSU": [
        box(G, "psu_xb", "psu_xf", "psu_y0", "psu_y1", "psu_z0", "psu_z0 + psu_h")
    ],
    "E_Inlet": [
        box(
            K,
            "inlet_x - 23.15 mm",
            "inlet_x + 23.15 mm",
            "box_hw - 50 mm",
            "bx_i",
            "inlet_z - 13.3 mm",
            "inlet_z + 13.3 mm",
        ),
        box(
            K,
            "inlet_x - 34 mm",
            "inlet_x + 34 mm",
            "box_hw",
            "box_hw + 5 mm",
            "inlet_z - 15 mm",
            "inlet_z + 15 mm",
        ),
    ],
    "E_UnoA": [  # drivers face the front wall and its air slots
        box(
            B,
            "uA_x0",
            "uA_x0 + uno_h",
            "uA_y0",
            "uA_y0 + uno_l",
            "uA_z0",
            "uA_z0 + uno_w",
        ),
        box(
            K,
            "uA_x0 + 2 mm",
            "uA_x0 + 13 mm",
            "uA_y0 - plg_l",
            "uA_y0",
            "uA_z0 + 31 mm",
            "uA_z0 + 44 mm",
        ),
    ],
    "E_UnoB": [
        box(
            B,
            "uB_x0",
            "uB_x0 + uno_l",
            "uB_y0",
            "uB_y0 + uno_w",
            "floor_t + so_h",
            "floor_t + so_h + uno_h",
        ),
        box(
            K,
            "uB_x0 - plg_l",
            "uB_x0",
            "uB_y0 + 31 mm",
            "uB_y0 + 44 mm",
            "floor_t + so_h + 2 mm",
            "floor_t + so_h + 13 mm",
        ),
    ],
    "E_Pi": [
        box(
            B, "pi_x0", "pi_x0 + 85 mm", "pi_y0", "pi_y0 + 56 mm", "z_pi", "z_pi + 8 mm"
        ),
        box(
            G,
            "pi_x0 + 67 mm",
            "pi_x0 + 88 mm",
            "pi_y0 + 2 mm",
            "pi_y0 + 54 mm",
            "z_pi + 1.5 mm",
            "z_pi + 17.5 mm",
        ),
        box(
            K,
            "pi_x0 + 88 mm",
            "pi_x0 + 126 mm",
            "pi_y0 + 20 mm",
            "pi_y0 + 54 mm",
            "z_pi + 2 mm",
            "z_pi + 17 mm",
        ),
    ],
    # stands on its long edge in a slot, 13 mm thick (MEASURED 60.1 x 36.8 x 13)
    "E_XL4015": [
        box(
            B,
            "119 mm",
            "132 mm",
            "78.5 mm",
            "138.6 mm",
            "floor_t + 1 mm",
            "floor_t + 37.8 mm",
        )
    ],
    "E_Fuses": [
        box(O, "85 mm", "131 mm", "52 mm", "70 mm", z, f"{z} + 18 mm")
        for z in ("floor_t + 1 mm", "floor_t + 21 mm")
    ],
    "E_Fan": [
        box(
            K,
            "lf_x - 20 mm",
            "lf_x + 20 mm",
            "lf_y - 20 mm",
            "lf_y + 20 mm",
            "box_h - lid_t - 10 mm",
            "box_h - lid_t",
        )
    ],
    # room for 33 wires, their plugs and slack under the foot
    "E_ArmWires": [
        box(
            O,
            "arm_fwd + 14 mm",
            "arm_fwd + 50 mm",
            "-30 mm",
            "30 mm",
            "floor_t + 2 mm",
            f"{ZB} - 3 mm",
        )
    ],
}
# five lids; the foot and the bridge stay in place when any of them comes off
LIDS = {
    "B_LidFront": (
        box(
            W,
            "arm_fwd",
            "box_hw",
            "-1 ul * rib_y - rib_t",
            "rib_y + rib_t",
            "box_h - lid_t",
            "box_h",
        ),
        True,
    ),
    "B_LidRight": (
        box(
            W,
            "mw_x0 + mw_t",
            "box_hw",
            neg("box_hw"),
            "-1 ul * rib_y - rib_t",
            "box_h - lid_t",
            "box_h",
        ),
        True,
    ),
    "B_LidLeft": (
        box(
            W,
            "mw_x0 + mw_t",
            "box_hw",
            "rib_y + rib_t",
            "box_hw",
            "box_h - lid_t",
            "box_h",
        ),
        True,
    ),
    "B_LidPSU": (
        box(
            W,
            neg("box_hw"),
            "mw_x0 + mw_t",
            neg("box_hw"),
            "-1 ul * br_w",
            "box_h - lid_t",
            "box_h",
        ),
        True,
    ),
    "B_LidMains": (
        box(
            G, neg("box_hw"), "mw_x0 + mw_t", "br_w", "box_hw", "box_h - lid_t", "box_h"
        ),
        True,
    ),
}


def values(change=None):
    """{name: mm} of PARAMS, with changed expressions if given"""
    from math import sqrt

    env = {"sqrt": sqrt}
    for n, e, _ in PARAMS:
        env[n] = num((change or {}).get(n, e), env)
    del env["sqrt"]
    return env


def num(e, env):
    """value of an Inventor expression in mm"""
    return float(eval(re.sub(r"\b(mm|ul)\b", "", e), {}, env))


if __name__ == "__main__":
    v = values()
    for n, x in v.items():
        print(
            f"{n:12}{x:8.1f}"
            + ("   FAILS" if n.startswith("chk_") and x < -1e-9 else "")
        )
