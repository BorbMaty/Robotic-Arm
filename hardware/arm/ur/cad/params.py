# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""All sizes of the UR3-type arm in one place, U_Params.ipt.

Frame of every joint: z along the joint axis, 0 on the outside of the cap, growing towards the output. The housing (can) stands still in it.
Seen from the arm at the zero pose: J1 z down, x forward. J2, J3, J4 z to the right (-Y), x forward, y up. J5 z up, x forward. J6 z forward, x left.
"""

Q = "0.7 mm"
PG = [
    # fits, the same values as the slim arm; the test prints there decide them
    ("c_press", "0.05 mm", "FIT: steel dowel seats, undersize on diameter"),
    ("c_brg", "0 mm", "FIT: bearing seats, added to the radius"),
    ("c_slide", "0.1 mm", "FIT: parts that slide into each other, on radius"),
    ("c_pin", "0.1 mm", "FIT: planet on its pin, on radius"),
    ("c_tooth", "0.1 mm", "FIT: tooth thinning; rebuild the gears after a change"),
    (
        "c_mesh",
        "0.15 mm",
        "FIT: cycloid disc clearance; rebuild the discs after a change",
    ),
    ("c_fit", "0.2 mm", "FIT: cycloid output holes, on diameter"),
    ("c_pre", "0.3 mm", "clamp gap at the bearing pair"),
    ("c_ax", "0.4 mm", "axial gap between turning parts of the cycloids"),
    # bought parts
    ("L_c3", "39.1 mm", "C003, measured"),
    ("L_c4", "33.1 mm", "C004, measured"),
    ("L_c5", "22.2 mm", "C005, measured"),
    ("L_n14", "26 mm", "14HS10-0404S, shop data, not bought"),
    ("sh_c3", "19.5 mm", "shaft, measured"),
    ("sh_c4", "20.1 mm", "shaft, measured"),
    ("sh_c5", "22.3 mm", "shaft, measured"),
    ("sh_n14", "24 mm", "longest shaft that must fit"),
    (
        "sh_4",
        "18.3 mm",
        "C005 shaft CUT 4 mm shorter: the second sun would be too thin round it",
    ),
    ("sh_5", "16 mm", "J5 motor shaft, CUT"),
    ("mux_l", "31 mm", "PCA9548 board, ASSUMED: measure it, docs/measurements.md B3"),
    ("mux_w", "21 mm", "ASSUMED"),
    ("mux_h", "4 mm", "board, chip and flat soldered wires, ASSUMED; no pin headers"),
    ("d_ring", "5 mm", "ring and output pins"),
    ("d_b0", "10 mm", "6800"),
    ("D_b0", "19 mm", ""),
    ("B_b0", "5 mm", ""),
    ("d_b1", "12 mm", "6801"),
    ("D_b1", "21 mm", ""),
    ("B_b1", "5 mm", ""),
    ("d_b3", "17 mm", "6803"),
    ("D_b3", "26 mm", ""),
    ("B_b3", "5 mm", ""),
    # encoder and joint gap, the same everywhere
    ("m_enc", "0.7 mm", "encoder gears"),
    ("b_eg", "2.5 mm", "encoder gear width"),
    ("gap_r", "2 mm", "gap between two links, closed by the black ring"),
    ("t_ring", "1.4 mm", "black ring: also the lid of the cable chamber"),
    ("w_cap", "2.5 mm", "cap wall"),
    ("w_tg", "2.4 mm", "tongue of the encoder mount"),
    ("e_sh", "0.4 mm", "nominal shim under the tongue: 0.2 / 0.4 / 0.6 sets the mesh"),
    # arm
    ("L_up", "110 mm", "J2 to J3 axis"),
    ("L_fore", "100 mm", "J3 to J4 axis"),
    ("h_foot", "35 mm", ""),
    ("r_foot", "72 mm", ""),
    ("h_sh", "118 mm", "J2 axis above the box"),
    ("r_up", "31 mm", "upper arm tube"),
    ("r_fore", "27 mm", "forearm tube"),
    ("t_tube", "3 mm", "tube wall"),
]
# joint: outside radius, chamber radius, column radius, bearing d D B, encoder teeth, half range of the stop, z of the output bearing pair etc.
PJ = {
    1: [
        ("r1_o", "50 mm", "can"),
        ("L1", "125 mm", "can length"),
        ("r1_ch", "47 mm", "cable chamber"),
        ("r1_col", "20 mm", "column"),
        ("d1_b", "50 mm", "two 6810"),
        ("D1_b", "65 mm", ""),
        ("B1_b", "7 mm", ""),
        ("t1_spc", "4 mm", "between the bearings"),
        ("n_1g", "50 ul", "column gear"),
        ("n_1p", "44 ul", "encoder pinion"),
        ("q_1s", "153 deg", "hard stop each way"),
        ("z1_m", "9 mm", "motor back; the extra room is for the multiplexer wires"),
        ("z1_f", "z1_m + L_c3", "motor face"),
        ("t1_mp", "4.7 mm", "motor plate"),
        ("E1", "1.9 mm", "eccentricity"),
        ("R1_ring", "38 mm", "ring pin circle"),
        ("R1_out", "20.5 mm", "output pin circle"),
        ("b1_d", "6 mm", "disc"),
        ("z1_d1", "z1_f + 9.2 mm", ""),
        ("z1_d2", "z1_d1 + b1_d + 0.5 mm", ""),
        ("z1_h", "z1_d2 + b1_d + c_ax", "hub"),
        ("z1_a", "z1_h + 2.7 mm", "bearing A"),
        ("r1_c", "44 mm", "motor plate radius"),
        (
            "z1_rib",
            "z1_ch + 11.4 mm",
            "ribbon above the encoder: 33 wires, 3 layers, 14.3 wide",
        ),
    ],
    2: [
        ("r2_o", "42.5 mm", "can"),
        ("L2", "126 mm", "can length"),
        ("r2_ch", "40 mm", "cable chamber"),
        ("r2_col", "18 mm", "column, 2 thinner than the slim arm: three ribbon layers"),
        ("d2_b", "55 mm", "two 6811"),
        ("D2_b", "72 mm", ""),
        ("B2_b", "9 mm", ""),
        ("t2_spc", "0.5 mm", ""),
        ("n_2g", "53 ul", ""),
        ("n_2p", "34 ul", ""),
        ("q_2s", "112 deg", "hard stop each way"),
        ("z2_m", "5 mm", ""),
        ("z2_f", "z2_m + L_c3", ""),
        ("t2_mp", "4.5 mm", ""),
        ("z2_wr", "z2_f + t2_mp", "rear of the web ring"),
        ("b2_p", "6 mm", "stage 1: 15/15/45 module 1"),
        ("z2_1", "z2_wr + 0.8 mm", "planets"),
        ("z2_c", "z2_1 + b2_p + c_ax", "carrier"),
        ("t2_c", "4 mm", ""),
        ("z2_w", "z2_c + t2_c + c_ax", "web"),
        ("t2_w", "6.2 mm", ""),
        ("E2", "1.4 mm", "eccentricity"),
        ("R2_ring", "36 mm", "19 ring pins"),
        ("R2_out", "22.5 mm", "8 output pins"),
        ("b2_d", "7 mm", "disc; 6 would exceed the contact limit at 72:1"),
        ("z2_d1", "z2_w + t2_w + 0.6 mm", ""),
        ("z2_d2", "z2_d1 + b2_d + 0.5 mm", ""),
        ("z2_h", "z2_d2 + b2_d + c_ax", ""),
        ("z2_a", "z2_h + 2.7 mm", ""),
        ("r2_c", "36.4 mm", "cartridge radius"),
        ("r2_p", "15 mm", "planet circle"),
        ("L2_ring", "20 mm", "ring dowel"),
        ("L2_out", "28 mm", "output dowel"),
        ("L2_seat", "L2_out - z2_h + z2_d1 - 0.1 mm", "output pin seat"),
        ("z2_rib", "z2_ch + 0.7 mm", "35 wires, 3 layers, 15.6 wide"),
    ],
    3: [
        ("r3_o", "36 mm", "can"),
        ("L3", "109 mm", ""),
        ("r3_ch", "34 mm", ""),
        ("r3_col", "15 mm", ""),
        ("d3_b", "45 mm", "two 6809"),
        ("D3_b", "58 mm", ""),
        ("B3_b", "7 mm", ""),
        ("t3_spc", "0.5 mm", ""),
        ("n_3g", "45 ul", ""),
        ("n_3p", "33 ul", ""),
        ("q_3s", "117 deg", ""),
        ("z3_m", "4.4 mm", ""),
        ("z3_f", "z3_m + L_c4", ""),
        ("t3_mp", "4.5 mm", ""),
        ("r3_c", "33.7 mm", "cartridge radius"),
        ("z3_1", "z3_f + t3_mp + 1 mm", "12/30/72 module 0.85"),
        ("b3_1", "6.5 mm", ""),
        ("z3_c", "z3_1 + b3_1 + 0.5 mm", "carrier 1"),
        ("t3_c", "4 mm", ""),
        ("z3_2", "z3_c + t3_c + 0.5 mm", "12/24/60 module 1"),
        ("b3_2", "15 mm", ""),
        ("z3_h", "z3_2 + b3_2 + 0.5 mm", "hub"),
        ("z3_a", "z3_h + 1.5 mm", ""),
        ("r3_1", "17.85 mm", ""),
        ("r3_2", "18 mm", ""),
        ("L3_pin", "30 mm", "stage 2 dowel, 5 mm"),
        ("z3_rib", "z3_ch + 0.7 mm", "23 wires, 2 layers, 15.6 wide"),
    ],
    4: [
        ("r4_o", "30 mm", "can"),
        ("L4", "z4_ch + 13.2 mm", ""),
        ("r4_ch", "28.2 mm", ""),
        ("r4_col", "9.2 mm", ""),
        ("d4_b", "40 mm", "two 6808"),
        ("D4_b", "52 mm", ""),
        ("B4_b", "7 mm", ""),
        ("t4_spc", "0.5 mm", ""),
        ("n_4g", "34 ul", ""),
        ("n_4p", "28 ul", ""),
        ("q_4s", "115 deg", ""),
        ("z4_m", "4.7 mm", ""),
        ("z4_f", "z4_m + L_c5", ""),
        ("t4_mp", "4.5 mm", ""),
        ("r4_c", "26.3 mm", ""),
        ("z4_1", "z4_f + t4_mp + 0.5 mm", "12/24/60 module 0.75"),
        ("b4_1", "6 mm", ""),
        ("z4_c", "z4_1 + b4_1 + 0.5 mm", ""),
        ("t4_c", "3.5 mm", ""),
        ("z4_2", "z4_c + t4_c + 0.5 mm", "12/24/60 module 0.75"),
        ("b4_2", "10 mm", ""),
        ("z4_h", "z4_2 + b4_2 + 0.5 mm", ""),
        ("z4_a", "z4_h + 1.5 mm", ""),
        ("r4_1", "13.5 mm", ""),
        ("r4_2", "13.5 mm", ""),
        ("L4_pin", "24 mm", "stage 2 dowel, 5 mm"),
        ("z4_rib", "z4_ch + 0.7 mm", "17 wires, 2 layers, 11.7 wide"),
    ],
    5: [
        ("r5_o", "27 mm", "can"),
        ("L5", "z5_ch + 11.4 mm", ""),
        ("r5_ch", "25.2 mm", ""),
        ("r5_col", "6.3 mm", ""),
        ("d5_b", "30 mm", "two 6806"),
        ("D5_b", "42 mm", ""),
        ("B5_b", "7 mm", ""),
        ("t5_spc", "0.5 mm", ""),
        ("n_5g", "30 ul", ""),
        ("n_5p", "24 ul", ""),
        ("q_5s", "110 deg", ""),
        ("z5_m", "4.7 mm", ""),
        ("z5_f", "z5_m + L_n14", ""),
        ("t5_mp", "4.5 mm", ""),
        ("r5_c", "21.6 mm", ""),
        ("z5_1", "z5_f + t5_mp + 0.5 mm", "12/18/48 module 0.75"),
        ("b5_1", "6 mm", ""),
        ("z5_c", "z5_1 + b5_1 + 0.5 mm", ""),
        ("t5_c", "3.5 mm", ""),
        ("z5_2", "z5_c + t5_c + 0.5 mm", "12/18/48 module 0.75"),
        ("b5_2", "8 mm", ""),
        ("z5_h", "z5_2 + b5_2 + 0.5 mm", ""),
        ("z5_a", "z5_h + 1.5 mm", ""),
        ("r5_1", "11.25 mm", ""),
        ("r5_2", "11.25 mm", ""),
        ("L5_pin", "20 mm", "stage 2 dowel, 4 mm"),
        ("z5_rib", "z5_ch + 0.7 mm", "13 wires, 2 layers, 9.1 wide"),
    ],
    6: [
        ("r6_o", "27 mm", "can"),
        ("L6", "z6_ch + 11.4 mm", ""),
        ("r6_ch", "25.2 mm", ""),
        ("r6_col", "8.5 mm", ""),
        ("d6_b", "20 mm", "two 6804"),
        ("D6_b", "32 mm", ""),
        ("B6_b", "7 mm", ""),
        ("t6_spc", "0.5 mm", ""),
        ("n_6g", "33 ul", ""),
        ("n_6p", "26 ul", ""),
        ("q_6s", "112 deg", ""),
        ("z6_m", "4.7 mm", ""),
        ("z6_f", "z6_m + L_n14", ""),
        ("t6_mp", "4.5 mm", ""),
        ("r6_c", "21.6 mm", ""),
        ("z6_1", "z6_f + t6_mp + 0.5 mm", "12/18/48 module 0.75"),
        ("b6_1", "6 mm", ""),
        ("z6_h", "z6_1 + b6_1 + 0.5 mm", ""),
        ("z6_a", "z6_h + 4.2 mm", ""),
        ("r6_1", "11.25 mm", ""),
        ("z6_rib", "z6_ch + 0.7 mm", "5 wires, 1 layer, 6.5 wide"),
    ],
}
LAY = {
    1: (3, 14.3),
    2: (3, 15.6),
    3: (2, 15.6),
    4: (2, 11.7),
    5: (2, 9.1),
    6: (1, 6.5),
}  # ribbon layers, width in mm
WIRES = {1: 33, 2: 35, 3: 23, 4: 17, 5: 13, 6: 5}


def rows():
    """parameter rows in an order in which every expression finds its names"""
    out = list(PG)
    for j, p in PJ.items():
        late = [r for r in p if f"z{j}_ch" in r[1]]
        out += [r for r in p if r not in late]
        out += [
            (f"z{j}_b", f"z{j}_a + B{j}_b + t{j}_spc", "bearing B"),
            (f"z{j}_p", f"z{j}_b + B{j}_b", "plate plane"),
            (f"z{j}_g", f"z{j}_p + 2.7 mm", "encoder gear"),
            (
                f"z{j}_ch",
                f"z{j}_p + {8.6 if j == 4 else 6} mm",
                "floor of the cable chamber"
                + (
                    "; 2.6 deeper, so that the wires reach the forearm tube in front of the bearing"
                    if j == 4
                    else ""
                ),
            ),
            (
                f"a{j}_e",
                f"m_enc * ( n_{j}g + n_{j}p ) / 2 ul",
                "encoder centre distance",
            ),
        ]
        out += late
        n, w = LAY[j]
        out += [
            (
                f"z{j}_x",
                f"L{j} + gap_r" if j < 6 else "L6 + 0.5 mm",
                "face of the next link = end of the column",
            ),
            (
                f"chk_{j}bend",
                f"( r{j}_ch - r{j}_col - 0.6 mm - {2 * n * 1.3:.1f} mm ) / 2 ul - 6.5 mm",
                "ribbon bend radius, at least 6.5",
            ),
            (
                f"chk_{j}rib",
                f"L{j} - z{j}_rib - {w} mm - 0.5 mm",
                "ribbon width in the chamber",
            ),
            (
                f"chk_{j}brd",
                f"a{j}_e - 11.65 mm - r{j}_col - 0.5 mm",
                "encoder board to the column",
            ),
            (
                f"chk_{j}enc",
                f"360 deg - 2 ul * q_{j}s * n_{j}g / n_{j}p - 5 deg",
                "encoder pinion turns less than once: reading stays absolute",
            ),
            (
                f"chk_{j}seat",
                f"r{j}_o - D{j}_b / 2 ul - 4 mm",
                "wall outside the bearing seat, at least 4",
            ),
        ]
    out += [
        ("y2_i", "r1_o + 3 mm + gap_r", "inner end of the J2 can from the arm plane"),
        ("y3_i", "36 mm", "inner end of the J3 can"),
        ("y_up", "y3_i + L3 / 2 ul", "upper arm tube sideways"),
        ("z2_t", "y2_i + L2 - y_up", "tube axis in the J2 can"),
        ("z3_t", "y3_i + L3 - y_up", "tube axis in the J3 can"),
        ("x_ju", "66 mm", "joint of the upper arm tube, from the J2 axis"),
        ("l_sp", "14 mm", "spigot in the tube"),
        ("z1_j2", "L1 + gap_r + h_foot - h_sh", "J2 axis in the J1 can"),
        ("L1_ring", "22 mm", "ring dowel"),
        ("L1_out", "26 mm", "output dowel"),
        ("x_jf", "50 mm", "joint of the forearm tube, from the J3 axis"),
        ("l_sf", "12 mm", "spigot in the forearm"),
        ("x6_a", "-35 mm", "rear end of the J6 can from the J5 axis"),
        (
            "h4b",
            "r_fore + x6_a + L6 + 2 mm - gap_r - r5_o",
            "forearm axis to the J4 face: the J6 front passes the forearm tube with 2 mm",
        ),
        ("h5b", "r4_o + 1.5 mm", "J5 face above the J4 axis"),
        ("z4_t", "L4 - h4b", "forearm tube in the J4 can"),
        ("z5_j", "L5 - h5b", "J4 axis in the J5 can"),
        ("z6_j", "-1 ul * x6_a", "J5 axis in the J6 can"),
        ("y5_4", "r5_o + gap_r", "J4 face from the J5 axis"),
        ("z3_e", "z3_x + y3_i - gap_r", "forearm plane in the frame of J3"),
        ("r_el", "34 mm", "elbow"),
        (
            "chk_5mux",
            "z5_1 - 0.9 mm - w_cap - 0.5 mm - mux_l",
            "multiplexer 2 beside the J5 motor, length",
        ),
        (
            "chk_5muxr",
            "24.6 mm - sqrt( ( 17.7 mm + mux_h ) * ( 17.7 mm + mux_h ) + ( mux_w / 2 ul ) * ( mux_w / 2 ul ) ) - 0.2 mm",
            "its corners in the pocket of the wall",
        ),
        ("chk_j6j4", "h5b + gap_r - r4_o - 3 mm", "J6 can 3 above the J4 can"),
        ("chk_1mux", "z1_f - z1_m - mux_l - 3.4 mm", "multiplexer beside the motor"),
        ("chk_1tip", "z1_h - z1_f - sh_c3 - 1 mm", "shaft tip to the hub bearing"),
        ("chk_1wall", "r1_o - 47.6 mm - 1.2 mm", "wall outside the cable duct"),
        ("chk_2tip", "z2_d1 - z2_f - sh_c3 - 1 mm", "shaft tip to disc 1"),
        ("chk_2rim", "r2_c - 1 mm * ( 22.5 + 1.25 ) - 2 mm", "ring 1 rim"),
        (
            "chk_2wall",
            "r2_o - R2_ring - d_ring / 2 ul - 3.5 mm",
            "wall behind the ring pins",
        ),
        ("chk_2seat", "L2_seat - 13 mm", "output pin seat, at least 13: 32 of 33 MPa"),
        (
            "chk_2web",
            "R2_out - D_b3 / 2 ul - d_ring / 2 ul - E2 - c_fit / 2 ul - 3 mm",
            "disc web to the bearing",
        ),
        (
            "chk_2pin",
            "z2_a - z2_w - t2_w + 2.2 mm - L2_ring",
            "ring pins end in front of the bearing",
        ),
        ("chk_3rim", "r3_c - 0.85 mm * ( 36 + 1.1 ) - 2 mm", "ring rim"),
        ("chk_3tip", "z3_h - z3_f - sh_c4 - 1 mm", "shaft tip to the hub"),
        ("chk_3wall", "r3_o - r3_c - c_slide - 2 mm", "shell around the cartridge"),
        ("chk_4rim", "r4_c - 0.75 mm * ( 30 + 1.1 ) - 2 mm", "ring rim"),
        (
            "chk_4tip",
            "z4_2 + b4_2 - z4_f - sh_4 - 6 mm",
            "second sun solid over at least 5",
        ),
        ("chk_4mot", "r4_o - 27 mm - 0.5 mm - 2 mm", "C005 corner, 0.5 air and 2 wall"),
        ("chk_5rim", "r5_c - 0.75 mm * ( 24 + 1.1 ) - 2 mm", "ring rim"),
        (
            "chk_5tip",
            "z5_2 + b5_2 - z5_f - sh_5 - 7 mm",
            "second sun solid over at least 6",
        ),
        ("chk_5mot", "r5_o - 23 mm - 0.5 mm - 2 mm", "NEMA 14 corner"),
        (
            "chk_5duct",
            "r5_o - r5_c - c_slide - 2.8 mm - 2.4 mm",
            "wire duct in the wall: 1.2 wall on both sides",
        ),
        ("chk_6rim", "r6_c - 0.75 mm * ( 24 + 1.1 ) - 2 mm", "ring rim"),
        ("chk_6tip", "z6_p - z6_f - sh_n14 - 1 mm", "shaft tip inside the hub"),
    ]
    return out


def setup():
    """write U_Params.ipt with a live chk_min and the DesignChecks alarm"""
    global VP
    r = rows()
    VP = params(r)
    chk = [n for n, *_ in r if n.startswith("chk_")]
    # min() of lengths and angles together does not work, so both are made unitless first
    e = [f"( {n} / 1 {'deg' if n.endswith('enc') else 'mm'} )" for n in chk]
    while len(e) > 1:  # min() takes two values only
        e = [
            f"min( {e[i]};{e[i + 1]} )" if i + 1 < len(e) else e[i]
            for i in range(0, len(e), 2)
        ]
    d = app.Documents.Open(SPR, True)
    U = d.ComponentDefinition.Parameters.UserParameters
    if "n_chkmin" in {p.Name for p in U}:
        U.Item("n_chkmin").Expression = e[0]
    else:
        U.AddByExpression(
            "n_chkmin", e[0], "ul"
        ).Comment = "smallest of all margins, live; below 0 = design broken"
    d.Update()
    d.Save2(False)
    VP["n_chkmin"] = U.Item("n_chkmin").Value
    _, n = alarm()
    print(
        {k: v for k, v in VP.items() if k[:4] == "chk_" and v < 0.3},
        "min",
        round(VP["n_chkmin"], 3),
        "fails",
        n,
    )


setup()
