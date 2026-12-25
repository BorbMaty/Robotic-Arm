# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""Printed parts of the flat base box, all drawn in the box frame and linked to BU_Params.ipt. Run after params.py."""

N = lambda e: f"-1 ul * ( {e} )"
COLB = [
    ("31 mm", "66 mm"),
    ("31 mm", "-66 mm"),
    ("90 mm", "34 mm"),
    ("90 mm", "-34 mm"),
]
BSC = [
    (x, f"{s} ul * bs_y") for x in ("bs_x1", "bs_x2") for s in (1, -1)
]  # bridge screws on the ribs
REAR = [("-136.5 mm", "42 mm"), ("-136.5 mm", "-42 mm")]  # bridge screws behind the PSU
UNOH = [(13.97, 2.54), (15.24, 50.8), (66.04, 7.62), (66.04, 35.56)]
# screws of the lids: name -> (x, y, radius of the post)
LSC = {
    "LidRight": [
        ("-3.2 mm", "-136.6 mm", 2.9),
        ("135.3 mm", "-135.3 mm", 4),
        ("-3.2 mm", "-80.9 mm", 2.9),
        ("135.3 mm", "-82.2 mm", 4),
    ],
    "LidLeft": [
        ("-0.6 mm", "135.3 mm", 4),
        ("135.7 mm", "135.7 mm", 3.6),
        ("-0.6 mm", "82.2 mm", 4),
        ("135.7 mm", "82.2 mm", 3.6),
    ],
    "LidFront": [
        ("78 mm", "71 mm", 4),
        ("78 mm", "-71 mm", 4),
        ("135.3 mm", "-71 mm", 4),
    ],
    "LidPSU": [
        ("-136.1 mm", "-136.1 mm", 3.4),
        ("-15.2 mm", "-136.1 mm", 3.4),
        ("-136.1 mm", "-55 mm", 3.4),
        ("-15.2 mm", "-64 mm", 3.4),
    ],
    "LidMains": [
        ("-135.3 mm", "135.3 mm", 4),
        ("-16 mm", "135.3 mm", 4),
        ("-136.1 mm", "56 mm", 3.4),
        ("-15.2 mm", "64 mm", 3.4),
    ],
}
XSC = [
    -128,
    -100,
    -58,
    -25,
    30,
    58,
    90,
    118,
]  # y of the seam screws between mains wall and front trays
XSZ = (16, 58)


def B(d, x0, x1, y0, y1, z0, z1, op=JOIN):
    return box(d, 3, x0, x1, y0, y1, z0, z1, op)


def bupart(name, fn):
    """build or rebuild BU_<name>.ipt"""
    p = BU + rf"\BU_{name}.ipt"
    if os.path.exists(p):
        d = app.Documents.Open(p, True)
        c = d.ComponentDefinition
        while c.Features.Count:
            c.Features.Item(c.Features.Count).Delete(False, False, False)
        while c.Sketches.Count:
            c.Sketches.Item(1).Delete()
        for i in range(c.WorkPlanes.Count, 3, -1):
            c.WorkPlanes.Item(i).Delete()
        while c.Parameters.DerivedParameterTables.Count:
            c.Parameters.DerivedParameterTables.Item(1).Delete()
    else:
        d = _new(12290)
        d.SaveAs(p, False)
    d.ComponentDefinition.Parameters.DerivedParameterTables.Add(BUM)
    d.Update()
    fn(d)
    d.Update()
    c = d.ComponentDefinition
    bad = [f.Name for f in c.Features if f.HealthStatus != 11778]
    r = c.RangeBox
    v = sum(b.Volume(0.001) for b in c.SurfaceBodies)
    print(
        f"{name:10} {v * 1.27:6.0f} g bodies {c.SurfaceBodies.Count}",
        [
            round((getattr(r.MaxPoint, a) - getattr(r.MinPoint, a)) * 10, 1)
            for a in "XYZ"
        ],
        bad or "",
    )
    d.Save2(False)
    d.Close(True)


def slots(d, ax, u0, n, pitch, w, v0, v1, s0, s1):
    """n parallel air slots, repeated along the first in-plane axis; one pattern, so that a tray stays light to rebuild"""
    f = box(d, ax, f"{u0} mm", f"{u0 + w} mm", f"{v0} mm", f"{v1} mm", s0, s1, CUT)
    oc = app.TransientObjects.CreateObjectCollection()
    oc.Add(f)
    c = d.ComponentDefinition
    q = c.Features.RectangularPatternFeatures.Add(
        oc, c.WorkAxes.Item(2 if ax == 1 else 1), True, f"{n} ul", f"{pitch} mm"
    )
    if q.HealthStatus != 11778:
        print("HEALTH slots", q.HealthStatus)


def lidpost(d, x, y, r):
    """post under a lid, hanging on the wall: 45 deg below, so that it prints without support; blind hole for M3x8"""
    Z(d, f"{r} mm", "z_t - 13 mm", "z_t", x=x, y=y)
    cone(d, x, y, f"{r} mm", "z_t - 13 mm", f"z_t - 13 mm - {r - 0.6:.1f} mm", JOIN)
    ZC(d, "pilot_d / 2 ul", "z_t - 10 mm", "z_t", x, y)


# ---- trays: the whole tray is drawn, then cut to a quarter
def tray(d, rear, left):
    W0, W1 = N("box_hw"), "box_hw"
    I0, I1 = N("bx_i"), "bx_i"
    B(d, W0, W1, W0, W1, "0 mm", "z_t")
    B(d, I0, I1, I0, I1, "floor_t", "z_t + 1 mm", CUT)
    if rear:
        rear_(d, W0, W1, I0, I1, left)
        B(
            d,
            "x_s",
            "box_hw + 5 mm",
            "-1 ul * box_hw - 5 mm",
            "box_hw + 5 mm",
            "-1 mm",
            "box_h + 5 mm",
            CUT,
        )
        ys = "y_sr"
    else:
        front_(d, W0, W1, I0, I1, left)
        B(
            d,
            "-1 ul * box_hw - 5 mm",
            "x_s",
            "-1 ul * box_hw - 5 mm",
            "box_hw + 5 mm",
            "-1 mm",
            "box_h + 5 mm",
            CUT,
        )
        ys = "y_sf"
    a, b = ("-1 ul * box_hw - 5 mm", ys) if left else (ys, "box_hw + 5 mm")
    B(d, "-1 ul * box_hw - 5 mm", "box_hw + 5 mm", a, b, "-1 mm", "box_h + 5 mm", CUT)


def seam_flange(d, ys, x0, x1, bolts, h="7.4 mm"):
    """two ribs on the floor along a seam in y, M3x12 with nuts through them"""
    B(d, x0, x1, f"{ys} - 3 mm", f"{ys} + 3 mm", "floor_t", f"floor_t + {h}")
    for x in bolts:
        cyl(
            d,
            2,
            f"{x} mm",
            "floor_t + 3.7 mm",
            "d_m3 / 2 ul",
            f"{ys} - 4 mm",
            f"{ys} + 4 mm",
            CUT,
        )


def rear_(d, W0, W1, I0, I1, left):
    """PSU half: mains wall, rails, barrier under and beside the PSU, posts, exhaust"""
    B(d, "mw_x0", "x_s", I0, I1, "floor_t", "z_t")
    # the back wall is full height beside the bridge, there is no lid
    B(d, W0, f"{I0} - c_part", N("br_w"), "br_w", "z_t", "box_h")
    # rails: the PSU stands on ribs. The one at y_bar is the barrier under the PSU and beside it
    for y0, y1 in (
        ("psu_y0 + 1 mm", "psu_y0 + 4 mm"),
        ("psu_y0 + 26 mm", "psu_y0 + 29 mm"),
        ("psu_y1 - 6 mm", "psu_y1 - 3 mm"),
    ):
        B(d, "psu_xb", "psu_xf", y0, y1, "floor_t", "psu_z0")
    B(d, I0, "mw_x0", "y_bar", "y_bar + bar_t", "floor_t", "psu_z0")
    B(d, "psu_xf + 0.3 mm", "mw_x0", "y_bar - 3 mm", "y_bar + bar_t", "floor_t", "z_b")
    B(d, I0, "psu_xb - 0.3 mm", "36 mm", "y_bar + bar_t", "floor_t", "z_b")
    B(d, I0, "psu_xb - 0.3 mm", "-48 mm", "-36 mm", "floor_t", "z_b")
    for x, y in REAR:
        ZC(d, "pilot_d / 2 ul", "z_b - 10 mm", "z_b", x, y)
    # PSU screws: M4x12 from behind through wall and pad
    for y in ("psu_y1 - 32.6 mm", "psu_y0 + 32.6 mm"):
        for z in ("psu_z0 + 11.3 mm", "psu_z0 + 36.4 mm"):
            cyl(d, 1, y, z, "5.5 mm", I0, "psu_xb - 0.2 mm")
            cyl(d, 1, y, z, "d_m4 / 2 ul", W0, "psu_xb + 1 mm", CUT)
    # exhaust, only on the fan side of the barrier
    slots(d, 1, -96.5, 7, 7, 3, 4, 60, W0, I0)
    slots(d, 1, -31, 5, 7, 3, 4, 60, W0, I0)
    slots(d, 1, 18, 3, 6, 3, 4, 60, W0, I0)
    # seam between the two rear trays: floor and back wall
    seam_flange(d, "y_sr", I0, "mw_x0", (-118, -76, -34))
    B(d, I0, "psu_xb - 0.5 mm", "y_sr - 3 mm", "y_sr + 3 mm", "floor_t", "z_b - 1 mm")
    for z in (30, 56):
        cyl(
            d,
            2,
            "-136.2 mm",
            f"{z} mm",
            "d_m3 / 2 ul",
            "y_sr - 4 mm",
            "y_sr + 4 mm",
            CUT,
        )
    # inserts for the seam screws: put in from the electronics side, closed towards the PSU
    for y in XSC:
        for z in XSZ:
            cyl(d, 1, f"{y} mm", f"{z} mm", "5 mm", "mw_x0 - 4 mm", "mw_x0")
            cyl(d, 1, f"{y} mm", f"{z} mm", "ins_d / 2 ul", "x_s - ins_l", "x_s", CUT)
    # mains inlet in the left wall; inserts in closed bosses
    box(
        d,
        2,
        "inlet_x - inlet_w / 2 ul",
        "inlet_x + inlet_w / 2 ul",
        "inlet_z - inlet_hh / 2 ul",
        "inlet_z + inlet_hh / 2 ul",
        I1,
        W1,
        CUT,
    )
    for s in (-1, 1):
        x = f"inlet_x + {s} ul * inlet_ear / 2 ul"
        cyl(d, 2, x, "inlet_z", "3.8 mm", "bx_i - 6 mm", I1)
        cyl(d, 2, x, "inlet_z", "ins_d / 2 ul", "box_hw - 7.5 mm", W1, CUT)
    # tie bridges for the mains wires, posts of the terminal cover
    for x in (-112, -38):
        B(
            d,
            f"{x - 7} mm",
            f"{x + 7} mm",
            "96 mm",
            "100 mm",
            "floor_t",
            "floor_t + 7 mm",
        )
        B(
            d,
            f"{x - 2} mm",
            f"{x + 2} mm",
            "95 mm",
            "101 mm",
            "floor_t + 2 mm",
            "floor_t + 4 mm",
            CUT,
        )
    for x in ("-128 mm", "-23 mm"):
        Z(d, "4 mm", "floor_t", "62.5 mm", x=x, y="83 mm")
        ZC(d, "pilot_d / 2 ul", "52.5 mm", "62.5 mm", x, "83 mm")
    B(
        d,
        "mw_x0 - 1 mm",
        "x_s + 1 mm",
        "lead_y0",
        "lead_y0 + lead_w",
        "lead_z",
        "z_t + 1 mm",
        CUT,
    )
    for n in ("LidPSU", "LidMains"):
        for x, y, r in LSC[n]:
            lidpost(d, x, y, r)
    # under the bridge the mains wall is lower
    B(
        d,
        "mw_x0 - 0.5 mm",
        "x_s + 1 mm",
        "-1 ul * br_w - c_part",
        "br_w + c_part",
        "z_b",
        "z_t + 1 mm",
        CUT,
    )
    ZC(d, "br_r + c_part", "z_b", "z_t + 1 mm", "arm_fwd")


def front_(d, W0, W1, I0, I1, left):
    """electronics half: second wall, ribs, columns, board mounts, openings"""
    B(d, "x_s", "x_f", I0, I1, "floor_t", "z_t")
    for s in (1, -1):
        a, b = ("rib_y", "rib_y + rib_t") if s > 0 else (N("rib_y + rib_t"), N("rib_y"))
        B(d, "x_f", I1, a, b, "floor_t", "z_t")
        B(
            d,
            "x_s - 1 mm",
            "br_x1 + c_part",
            N("rib_y + rib_t + c_part") if s < 0 else "rib_y - 1 mm",
            N("rib_y - 1 mm") if s < 0 else "rib_y + rib_t + c_part",
            "z_b",
            "z_t + 1 mm",
            CUT,
        )
        # passages for USB and motor cables, low and clear of the bridge posts
        a, b = (
            ("rib_y - 1 mm", "rib_y + rib_t + 1 mm")
            if s > 0
            else (N("rib_y + rib_t + 1 mm"), N("rib_y - 1 mm"))
        )
        B(d, "12 mm", "24 mm", a, b, "8 mm", "32 mm", CUT)
        B(d, "84 mm", "128 mm", a, b, "10 mm", "40 mm", CUT)
    B(
        d,
        "x_s - 1 mm",
        "x_f + 0.1 mm",
        N("rib_y + rib_t + c_part"),
        "rib_y + rib_t + c_part",
        "z_b",
        "z_t + 1 mm",
        CUT,
    )
    for x, y in COLB:
        Z(d, "col_r", "floor_t", "z_b", x=x, y=y)
    for y0, y1 in (
        ("66 mm", "rib_y"),
        (N("rib_y"), "-66 mm"),
    ):  # the rear columns are one piece with the ribs
        B(d, "28 mm", "34 mm", y0, y1, "floor_t", "z_b")
    for x, y in BSC:
        Z(d, "5.5 mm", "floor_t", "z_b", x=x, y=y)
        ZC(d, "ins_d / 2 ul", "z_b - 8 mm", "z_b", x, y)
    for y in XSC:
        for z in XSZ:
            cyl(
                d,
                1,
                f"{y} mm",
                f"{z} mm",
                "d_m3 / 2 ul",
                "x_s - 1 mm",
                "x_f + 1 mm",
                CUT,
            )
    B(
        d,
        "x_s - 1 mm",
        "x_f + 1 mm",
        "lead_y0",
        "lead_y0 + lead_w",
        "lead_z",
        "z_t + 1 mm",
        CUT,
    )
    # seam of the front trays: floor and front wall
    seam_flange(d, "y_sf", "x_f", I1, (12, 60, 108, 124))
    B(d, "bx_i - 9 mm", I1, "y_sf - 3 mm", "y_sf + 3 mm", "floor_t", "z_t - 10 mm")
    for z in (30, 56):
        cyl(
            d,
            2,
            "bx_i - 5 mm",
            f"{z} mm",
            "d_m3 / 2 ul",
            "y_sf - 4 mm",
            "y_sf + 4 mm",
            CUT,
        )
    for n in ("LidRight", "LidLeft", "LidFront"):
        for x, y, r in LSC[n]:
            lidpost(d, x, y, r)
    if left:
        unoA(d)
        for hx, hy in UNOH:
            x, y = f"uB_x0 + {hx} mm", f"uB_y0 + {hy} mm"
            Z(d, "3 mm", "floor_t", "floor_t + so_h", x=x, y=y)
            ZC(d, "pilot_d / 2 ul", "1 mm", "floor_t + so_h", x, y)
        # XL4015 stands on its long edge between two pairs of guides
        for y0, y1 in (("rib_y + rib_t", "rib_y + rib_t + 6 mm"), ("bx_i - 6 mm", I1)):
            for x0, x1 in (
                ("xl_x0 - 0.3 mm - 1.6 mm", "xl_x0 - 0.3 mm"),
                ("xl_x0 + xl_h + 0.3 mm", "xl_x0 + xl_h + 1.9 mm"),
            ):
                B(d, x0, x1, y0, y1, "floor_t", "24 mm")
        # rack for the two fuse holders, one above the other, open towards the front lid
        for x in ("86 mm", "126 mm"):
            for y0, y1 in (("51.8 mm", "53.5 mm"), ("72 mm", "rib_y")):
                B(d, x, f"{x} + 4 mm", y0, y1, "floor_t", "44 mm")
        # air: Uno A blows out through the front wall, Uno B through the left one
        slots(d, 1, -16, 9, 6.5, 3, 10, 56, I1, W1)
        slots(d, 2, 52, 9, 7, 3, 12, 52, I1, W1)
        # tie bridge for the arm cable
        B(d, "40 mm", "46 mm", "-18 mm", "18 mm", "floor_t", "floor_t + 7 mm")
        for y in ("-11 mm", "0 mm", "11 mm"):
            B(
                d,
                "39 mm",
                "47 mm",
                f"{y} - 2 mm",
                f"{y} + 2 mm",
                "floor_t + 2 mm",
                "floor_t + 4 mm",
                CUT,
            )
    else:
        for hx, hy in ((3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)):
            x, y = f"pi_x0 + {hx} mm", f"pi_y0 + {hy} mm"
            Z(d, "3 mm", "floor_t", "z_pi", x=x, y=y)
            ZC(d, "pilot_pi / 2 ul", "1 mm", "z_pi", x, y)
        for x, w, h in ((11.2, "usbc_w", "usbc_h"), (26, "hdmi_w", "hdmi_h")):
            box(
                d,
                2,
                f"pi_x0 + {x} mm - {w} / 2 ul - 0.4 mm",
                f"pi_x0 + {x} mm + {w} / 2 ul + 0.4 mm",
                f"z_plg - {h} / 2 ul - 0.4 mm",
                f"z_plg + {h} / 2 ul + 0.4 mm",
                W0,
                I0,
                CUT,
            )
        # touch cable: its plug goes in from outside, the cable is tied to the wall lug
        box(
            d,
            2,
            "104 mm - usba_w / 2 ul - 0.5 mm",
            "104 mm + usba_w / 2 ul + 0.5 mm",
            "44 mm",
            "44 mm + usba_h + 1 mm",
            W0,
            I0,
            CUT,
        )
        B(d, "97 mm", "111 mm", I0, f"{I0} + 5 mm", "34 mm", "39 mm")
        B(
            d,
            "102 mm",
            "106 mm",
            f"{I0} + 1.6 mm",
            f"{I0} + 3.6 mm",
            "33 mm",
            "40 mm",
            CUT,
        )
        slots(d, 2, 48, 6, 7, 3, 26, 60, W0, I0)
        for x in ("44 mm", "56 mm"):  # bosses of the cable rest
            cyl(d, 2, x, "12 mm", "3.5 mm", I0, f"{I0} + 3.2 mm")
            cyl(d, 2, x, "12 mm", "pilot_d / 2 ul", W0, f"{I0} + 2.4 mm", CUT)


def unoA(d):
    """holder of Uno A: groove for its lower edge, a stop behind the USB end, a rail for the slide UnoClip at the other end"""
    b0, b1 = "uA_x0", "uA_x0 + pcb_t"
    for y0, y1 in (
        ("uA_y0 + 14 mm", "uA_y0 + 28 mm"),
        ("uA_y0 + 48 mm", "uA_y0 + 62 mm"),
    ):
        B(d, f"{b0} - 2.5 mm", f"{b1} + 2.5 mm", y0, y1, "floor_t", "uA_z0 + 1.2 mm")
        B(
            d,
            f"{b0} - 0.2 mm",
            f"{b1} + 0.2 mm",
            y0,
            y1,
            "uA_z0 - 0.1 mm",
            "uA_z0 + 2 mm",
            CUT,
        )
    B(
        d,
        f"{b0} - 4 mm",
        f"{b0} - 0.2 mm",
        "uA_y0 - 4 mm",
        "uA_y0 + 1.6 mm",
        "floor_t",
        "50 mm",
    )
    # rail: a slot 2.3 wide, open at the top
    B(d, "uA_x0 - 6.7 mm", "uA_x0 - 0.5 mm", "47.6 mm", "51.8 mm", "floor_t", "52 mm")
    B(
        d,
        "uA_x0 - 4.7 mm",
        "uA_x0 - 2.4 mm",
        "46 mm",
        "50 mm",
        "floor_t + 1 mm",
        "53 mm",
        CUT,
    )


def p_clip(d):
    """slide with two standoffs for Uno A: screw it on before the shield goes on, then board and slide drop in together"""
    B(d, "uA_x0 - 4.6 mm", "uA_x0 - 2.5 mm", "32 mm", "49.8 mm", "uA_z0", "54 mm")
    for _, hy in UNOH[2:]:
        y, z = "uA_y0 + 66.04 mm", f"uA_z0 + {hy} mm"
        cyl(d, 1, y, z, "3.2 mm", "uA_x0 - 2.5 mm", "uA_x0")
        cyl(d, 1, y, z, "pilot_d / 2 ul", "uA_x0 - 4.6 mm", "uA_x0", CUT)


# ---- bridge, lids, small parts
def p_bridge(d):
    """carries the arm. Its screws lie outside the foot, so arm, foot and bridge go on and off as one piece"""
    B(d, f"{N('bx_i')} + c_part", "arm_fwd", N("br_w"), "br_w", "z_b", "box_h")
    B(d, "x_s", "br_x1", N("rib_y + rib_t"), "rib_y + rib_t", "z_b", "box_h")
    Z(d, "br_r", "z_b", "box_h", x="arm_fwd")
    ZC(d, "br_ho", "z_b", "box_h", "arm_fwd")
    for i in range(8):
        x, y = at("foot_r", f"{45 * i} deg")
        x = f"arm_fwd + {x}"
        ZC(d, "d_m3 / 2 ul", "z_b", "box_h", x, y)
        ZC(d, "3.1 mm", "z_b", "z_b + 5 mm", x, y)
    for x, y in BSC + REAR:
        ZC(d, "d_m3 / 2 ul", "z_b", "box_h", x, y)
        ZC(d, "3.2 mm", "box_h - 4 mm", "box_h", x, y)
    # barrier over the PSU, continues the line y_bar
    B(
        d,
        "psu_xb - 0.1 mm",
        "psu_xf + 0.1 mm",
        "y_bar - 0.8 mm",
        "br_w",
        "psu_zt + 0.4 mm",
        "z_b",
    )


def lid(name, x0, x1, y0, y1, more=None):
    def f(d):
        B(d, x0, x1, y0, y1, "z_t", "box_h")
        for x, y, r in LSC[name]:
            ZC(d, "d_m3 / 2 ul", "z_t", "box_h", x, y)
            cone(
                d, x, y, "3.2 mm", "box_h", "box_h - 1.5 mm"
            )  # countersunk: nothing may stand above the fixed 78 mm
        if more:
            more(d)

    return f


def fan_grille(d, x, y):
    """openings of a 40 mm fan under the lid, narrow enough for a finger, and its four screws"""
    for i in range(-3, 4):
        h = math.sqrt(18.5**2 - (abs(i) * 5 + 1.75) ** 2)
        B(
            d,
            f"{x} + {i * 5 - 1.75} mm",
            f"{x} + {i * 5 + 1.75} mm",
            f"{y} - {h:.2f} mm",
            f"{y} + {h:.2f} mm",
            "z_t",
            "box_h",
            CUT,
        )
    for a in (-16, 16):
        for b in (-16, 16):
            ZC(d, "d_m3 / 2 ul", "z_t", "box_h", f"{x} + {a} mm", f"{y} + {b} mm")


def m_front(d):
    fan_grille(d, "lf_x", "lf_y")
    # holds the upper edge of Uno A
    B(
        d,
        "uA_x0 - 2.2 mm",
        "uA_x0 + pcb_t + 2.2 mm",
        "-21 mm",
        "-11 mm",
        "uA_z0 + uno_w - 1.4 mm",
        "z_t",
    )
    B(
        d,
        "uA_x0 - 0.3 mm",
        "uA_x0 + pcb_t + 0.3 mm",
        "-22 mm",
        "-10 mm",
        "uA_z0 + uno_w - 2 mm",
        "uA_z0 + uno_w + 0.4 mm",
        CUT,
    )
    ZC(d, "br_r + c_part", "45 mm", "box_h", "arm_fwd")


def round_(d):
    """room for the round part of the bridge under the foot"""
    ZC(d, "br_r + c_part", "z_t", "box_h", "arm_fwd")


def m_psu(d):
    """intake of the PSU: collar from the grille down to the fan, so that it does not suck its own hot air"""
    Z(d, "31.2 mm", "psu_zt + 0.5 mm", "z_t", x="fan_px", y="fan_py")
    ZC(d, "29.4 mm", "psu_zt + 0.4 mm", "z_t", "fan_px", "fan_py")
    for i in range(-5, 6):
        h = math.sqrt(28.6**2 - (abs(i) * 5 + 1.75) ** 2) if abs(i) < 6 else 0
        B(
            d,
            f"fan_px + {i * 5 - 1.75} mm",
            f"fan_px + {i * 5 + 1.75} mm",
            f"fan_py - {h:.2f} mm",
            f"fan_py + {h:.2f} mm",
            "z_t",
            "box_h",
            CUT,
        )
    round_(d)


def p_term(d):
    """second cover over the PSU terminals: stays on when the mains lid is off"""
    B(d, "-131.5 mm", "-19 mm", "br_w + 1 mm", "88 mm", "62.5 mm", "64.5 mm")
    B(
        d,
        "-131.5 mm",
        "-19 mm",
        "psu_y1 + 0.8 mm",
        "psu_y1 + 2.4 mm",
        "38 mm",
        "62.5 mm",
    )
    for x in ("-128 mm", "-23 mm"):
        ZC(d, "d_m3 / 2 ul", "62.5 mm", "64.5 mm", x, "83 mm")


def p_gate(d):
    """closes the 24 V opening round two wires; the lids hold it down"""
    m = "lead_y0 + lead_w / 2 ul"
    B(
        d,
        "mw_x0 - 0.1 mm",
        "x_f + 0.1 mm",
        "lead_y0 + 0.2 mm",
        "lead_y0 + lead_w - 0.2 mm",
        "lead_z + 0.1 mm",
        "z_t - 0.2 mm",
    )
    for a, b in (
        ("mw_x0 - 1.7 mm", "mw_x0 - 0.1 mm"),
        ("x_f + 0.1 mm", "x_f + 1.7 mm"),
    ):
        B(
            d,
            a,
            b,
            "lead_y0 - 2 mm",
            "lead_y0 + lead_w + 2 mm",
            "lead_z + 0.1 mm",
            "z_t - 0.2 mm",
        )
    for s in (-1, 1):
        B(
            d,
            "mw_x0 - 2 mm",
            "x_f + 2 mm",
            f"{m} + {s} ul * 2.4 mm - 1.4 mm",
            f"{m} + {s} ul * 2.4 mm + 1.4 mm",
            "lead_z",
            "lead_z + 3 mm",
            CUT,
        )


def p_rest(d):
    """strain relief of HDMI and USB-C outside, on the table behind the plugs"""
    o = N("box_hw")
    B(d, "2 mm", "62 mm", f"{o} - plg_out - 14 mm", f"{o}", "0 mm", "3 mm")
    B(d, "38 mm", "62 mm", f"{o} - 3 mm", o, "0 mm", "17 mm")
    for x in ("44 mm", "56 mm"):
        cyl(d, 2, x, "12 mm", "d_m3 / 2 ul", f"{o} - 3 mm", o, CUT)
    for x, r in ((11.2, 1.9), (26, 2.8)):
        B(
            d,
            f"{x - 5} mm",
            f"{x + 5} mm",
            f"{o} - plg_out - 12 mm",
            f"{o} - plg_out - 4 mm",
            "3 mm",
            f"z_plg - {r} mm",
        )
        for s in (-1, 1):
            B(
                d,
                f"{x + s * 6.8 - 1.3} mm",
                f"{x + s * 6.8 + 1.3} mm",
                f"{o} - plg_out - 10 mm",
                f"{o} - plg_out - 6 mm",
                "0 mm",
                "3 mm",
                CUT,
            )


BUPARTS = [
    ("Tray_RL", lambda d: tray(d, True, True)),
    ("Tray_RR", lambda d: tray(d, True, False)),
    ("Tray_FL", lambda d: tray(d, False, True)),
    ("Tray_FR", lambda d: tray(d, False, False)),
    ("Bridge", p_bridge),
    (
        "LidFront",
        lid(
            "LidFront",
            "br_x1 + c_part",
            "box_hw",
            N("rib_y + rib_t"),
            "rib_y + rib_t",
            m_front,
        ),
    ),
    (
        "LidRight",
        lid("LidRight", "x_s", "box_hw", N("box_hw"), N("rib_y + rib_t + c_part")),
    ),
    (
        "LidLeft",
        lid(
            "LidLeft",
            "x_s",
            "box_hw",
            "rib_y + rib_t + c_part",
            "box_hw",
            lambda d: fan_grille(d, "lg_x", "lg_y"),
        ),
    ),
    (
        "LidPSU",
        lid(
            "LidPSU",
            N("box_hw"),
            "x_s - c_part",
            N("box_hw"),
            N("br_w + c_part"),
            m_psu,
        ),
    ),
    (
        "LidMains",
        lid("LidMains", N("box_hw"), "x_s - c_part", "br_w + c_part", "box_hw", round_),
    ),
    ("TermCover", p_term),
    ("LeadGate", p_gate),
    ("UnoClip", p_clip),
    ("CableRest", p_rest),
]
