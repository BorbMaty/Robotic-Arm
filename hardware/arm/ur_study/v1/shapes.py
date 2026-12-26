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
    ("dome", "8 mm", "EST: height of the domed caps"),
    ("box_h", "78 mm", "box top above the table"),
    ("box_hw", "142.5 mm", "half of the square box"),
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
    ("r_foot", "75 mm", "CAD: present foot"),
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
    ("r4", "33 mm", "EST: J4 drive 42:1 with module 0.75 and 0.85, C005"),
    ("L4c", "94 mm", "EST: present J4 is 90 with 25:1"),
    ("r5", "r4", "EST: J5 drive, housing and gearbox of J4 with a NEMA 14"),
    ("L5c", "94 mm", "EST"),
    ("y5", "y_fore + L4c / 2 ul + gap_r + r5", "J5 axis sideways from the J1 axis"),
    ("r6", "29 mm", "EST: NEMA 14 is 23 mm from its axis at the corners"),
    (
        "sh6",
        "13.6 mm",
        "J6 drive moved back against today: motor back 30 mm behind the J5 axis",
    ),
    ("x6a", "-33 mm", "rear end of the J6 can without the dome"),
    ("x6b", "54.6 mm - sh6", "front end of the J6 can, CAD: sensor board"),
    ("x6f", "61.3 mm - sh6", "CAD: tool face"),
    ("off_d5", "L5c / 2 ul + gap_r + r6", "J4 axis to J6 axis along J5"),
    (
        "tool",
        "100 mm - sh6",
        "J5 axis to the grip point; 100 mm from the wrist centre today",
    ),
    # box, frame on the J1 axis at floor level; positions follow base_slim/BS_Master.ipt where the part is the same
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
    ("br_r", "78 mm", "bridge plate under the foot"),
    ("br_w", "62 mm", "half width of the bridge over the PSU"),
    ("col_r", "7 mm", "EST: columns"),
    ("rib_y", "75 mm", "inner edge of the two full-height ribs"),
    ("rib_t", "3 mm", "EST"),
    ("uno_l", "68.6 mm", ""),
    ("uno_w", "53.4 mm", ""),
    ("uno_h", "34.4 mm", "MEASURED: Uno, shield, drivers, heatsinks"),
    ("so_h", "6 mm", "as BS_Master"),
    ("plg_l", "39 mm", "USB-B: 7 mm socket + 32 mm plug, MEASURED"),
    ("uA_x0", "75.5 mm", "Uno A, long side along Y"),
    ("uA_y0", "-22 mm", "its USB edge"),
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
        "sqrt( fan_px * fan_px + fan_py * fan_py ) - 28.8 mm - br_r",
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
    # axial room: motor + gears + carriers + bearings + output + wall, see README
    (
        "chk_len4",
        "L4c - 22.2 mm - 67.8 mm",
        "CHECK >=0: J4, C005 + the 67.8 mm the present J4 needs besides its motor; the rest is for 42:1",
    ),
    (
        "chk_len5",
        "L5c - 26 mm - 67.8 mm",
        "CHECK >=0: J5, the same with a NEMA 14, 26 mm",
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
        cyl(W, 3, Z0, Z0, "r1", "z1a", "z1a + L1c - 12 mm"),
        cyl(P, 3, Z0, Z0, "r1 + 0.6 mm", "z1a + L1c - 12 mm", "z1a + L1c + dome", "s1"),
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
        cyl(P, 2, Z0, Z0, "r2 + 0.6 mm", "y2i + L2c - 14 mm", "y2i + L2c + dome", "s1"),
        cyl(W, 1, "y_up", Z0, "r_up", Z0, "L_up"),
        ring(1, "y_up", Z0, "r_up", "r2 + 1 mm", "r2 + 5 mm"),
        ring(1, "y_up", Z0, "r_up", "L_up - r3 - 5 mm", "L_up - r3 - 1 mm"),
        cyl(W, 2, "L_up", Z0, "r3", "y3i", "y3i + L3c - 12 mm"),
        cyl(
            P,
            2,
            "L_up",
            Z0,
            "r3 + 0.6 mm",
            "y3i + L3c - 12 mm",
            "y3i + L3c + dome",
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
        cyl(
            W,
            2,
            "L_fore",
            Z0,
            "r4",
            "y_fore - L4c / 2 ul + 10 mm",
            "y_fore + L4c / 2 ul",
        ),
        cyl(
            P,
            2,
            "L_fore",
            Z0,
            "r4 + 0.6 mm",
            "y_fore - L4c / 2 ul - dome",
            "y_fore - L4c / 2 ul + 10 mm",
            "s0",
        ),
        box(
            W,
            "L_fore - r4 - 5 mm",
            "L_fore - r4 + 8 mm",
            "y_fore + L4c / 2 ul - 20 mm",
            "y_fore + L4c / 2 ul - 5 mm",
            "-14 mm",
            "14 mm",
        ),
    ],
    # frame of L4 on the J4 axis in the plane y = 0; L5 on the J5 axis at the height of the J4 axis; L6 on the J6 axis
    "L4_Wrist1": [
        ring(2, Z0, Z0, "r4", "y_fore + L4c / 2 ul", "y_fore + L4c / 2 ul + gap_r"),
        cyl(W, 2, Z0, Z0, "r5 - 0.5 mm", "y_fore + L4c / 2 ul + gap_r", "y5"),
        cyl(W, 3, Z0, "y5", "r5", "-1 ul * L5c / 2 ul + 10 mm", "L5c / 2 ul"),
        cyl(
            P,
            3,
            Z0,
            "y5",
            "r5 + 0.6 mm",
            "-1 ul * L5c / 2 ul - dome",
            "-1 ul * L5c / 2 ul + 10 mm",
            "s0",
        ),
        box(
            W,
            "-1 ul * r5 - 5 mm",
            "-1 ul * r5 + 8 mm",
            "y5 - 14 mm",
            "y5 + 14 mm",
            "L5c / 2 ul - 20 mm",
            "L5c / 2 ul - 5 mm",
        ),
    ],
    "L5_Wrist2": [
        ring(3, Z0, Z0, "r5", "L5c / 2 ul", "L5c / 2 ul + gap_r"),
        cyl(W, 3, Z0, Z0, "r6 - 0.5 mm", "L5c / 2 ul + gap_r", "off_d5"),
        cyl(W, 1, Z0, "off_d5", "r6", "x6a + 8 mm", "x6b"),
        cyl(
            P,
            1,
            Z0,
            "off_d5",
            "r6 + 0.6 mm",
            "x6a - dome",
            "x6a + 8 mm",
            "s0",
            "dome - 1 mm",
        ),
        box(
            W,
            "x6b - 14 mm",
            "x6b",
            "r6 - 8 mm",
            "36 mm",
            "off_d5 - 13 mm",
            "off_d5 + 13 mm",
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
COLS = [("1 mm", "66 mm"), ("1 mm", "-66 mm"), ("61 mm", "28 mm"), ("61 mm", "-28 mm")]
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
            for a, b in (("-57 mm", "-45 mm"), ("45 mm", "57 mm"))
        ],
        *[
            box(W, "psu_xb", "psu_xf", a, b, "floor_t", "psu_z0")
            for a, b in (("psu_y0", "psu_y0 + 31 mm"), ("psu_y1 - 29 mm", "psu_y1"))
        ],
    ],
    "B_Bridge": [
        box(W, neg("bx_i"), Z0, neg("br_w"), "br_w", ZB, "box_h"),
        cyl(W, 3, Z0, Z0, "br_r", ZB, "box_h"),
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
    "E_UnoA": [
        box(
            B,
            "uA_x0",
            "uA_x0 + uno_w",
            "uA_y0",
            "uA_y0 + uno_l",
            "floor_t + so_h",
            "floor_t + so_h + uno_h",
        ),
        box(
            K,
            "uA_x0 + uno_w - 44 mm",
            "uA_x0 + uno_w - 31 mm",
            "uA_y0 - plg_l",
            "uA_y0",
            "floor_t + so_h + 2 mm",
            "floor_t + so_h + 13 mm",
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
            "82 mm",
            "122 mm",
            "25 mm",
            "65 mm",
            "box_h - lid_t - 10 mm",
            "box_h - lid_t",
        )
    ],
    # room for 33 wires, their plugs and slack under the foot
    "E_ArmWires": [
        box(O, "14 mm", "50 mm", "-30 mm", "30 mm", "floor_t + 2 mm", f"{ZB} - 3 mm")
    ],
}
# five lids; the foot and the bridge stay in place when any of them comes off
LIDS = {
    "B_LidFront": (
        box(
            W,
            "mw_x0 + mw_t",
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
