# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""Stand-ins for the bought parts, the box assembly and its pictures. Run after parts.py."""


def d_psu(d):
    B(d, "psu_xb", "psu_xf", "psu_y0", "psu_y1", "psu_z0", "psu_zt")


def d_inlet(d):
    box(
        d,
        2,
        "inlet_x - 23.15 mm",
        "inlet_x + 23.15 mm",
        "inlet_z - 13.3 mm",
        "inlet_z + 13.3 mm",
        "box_hw - 50 mm",
        "box_hw",
    )
    box(
        d,
        2,
        "inlet_x - 34 mm",
        "inlet_x + 34 mm",
        "inlet_z - 15 mm",
        "inlet_z + 15 mm",
        "box_hw",
        "box_hw + 5 mm",
    )


def d_unoA(d):
    """on edge, drivers to the front wall; the plug leaves to the right"""
    B(d, "uA_x0", "uA_x0 + pcb_t", "uA_y0", "uA_y0 + uno_l", "uA_z0", "uA_z0 + uno_w")
    B(
        d,
        "uA_x0 + pcb_t",
        "uA_x0 + uno_h",
        "uA_y0 + 14 mm",
        "uA_y0 + uno_l - 2 mm",
        "uA_z0 + 1.6 mm",
        "uA_z0 + uno_w - 1.6 mm",
    )
    B(
        d,
        "uA_x0 + 2 mm",
        "uA_x0 + 13 mm",
        "uA_y0 - plg_l",
        "uA_y0 + 14.5 mm",
        "uA_z0 + 31 mm",
        "uA_z0 + 44 mm",
    )


def d_unoB(d):
    B(
        d,
        "uB_x0",
        "uB_x0 + uno_l",
        "uB_y0",
        "uB_y0 + uno_w",
        "floor_t + so_h",
        "floor_t + so_h + uno_h",
    )
    B(
        d,
        "uB_x0 - plg_l",
        "uB_x0",
        "uB_y0 + 31 mm",
        "uB_y0 + 44 mm",
        "floor_t + so_h + 2 mm",
        "floor_t + so_h + 13 mm",
    )


def d_pi(d):
    p = lambda a, b, c, e, f, g: B(
        d,
        f"pi_x0 + {a} mm",
        f"pi_x0 + {b} mm",
        f"pi_y0 + {c} mm",
        f"pi_y0 + {e} mm",
        f"z_pi + {f} mm",
        f"z_pi + {g} mm",
    )
    p(0, 85, 0, 56, 0, 1.5)
    p(5, 68, 8, 48, 1.5, 8)
    p(67, 88, 2, 54, 1.5, 17.5)
    p(88, 126, 20, 54, 2, 17)  # USB-A plugs, assumed
    p(-2.5, 13, 22.5, 33.5, -1.4, 0)  # SD card
    for x, w, h in ((11.2, "usbc_w", "usbc_h"), (26, "hdmi_w", "hdmi_h")):
        B(
            d,
            f"pi_x0 + {x} mm - {w} / 2 ul",
            f"pi_x0 + {x} mm + {w} / 2 ul",
            "-1 ul * box_hw - plg_out",
            "pi_y0 - 1.2 mm",
            f"z_plg - {h} / 2 ul",
            f"z_plg + {h} / 2 ul",
        )
        B(
            d,
            f"pi_x0 + {x - 4.5} mm",
            f"pi_x0 + {x + 4.5} mm",
            "pi_y0 - 1.2 mm",
            "pi_y0 + 8.5 mm",
            "z_pi + 1.4 mm",
            "z_pi + 4.7 mm",
        )


def d_small(d):
    """XL4015 on edge and two fuse holders, one on the other"""
    B(
        d,
        "xl_x0",
        "xl_x0 + xl_h",
        "rib_y + rib_t + 0.4 mm",
        "rib_y + rib_t + 0.4 mm + xl_l",
        "floor_t",
        "floor_t + xl_w",
    )
    for z in ("floor_t", "floor_t + fh_w + 1 mm"):
        B(d, "85 mm", "85 mm + fh_l", "53.7 mm", "53.7 mm + fh_w", z, f"{z} + fh_w")


def d_fan(d):
    for x, y in (("lf_x", "lf_y"), ("lg_x", "lg_y")):
        B(
            d,
            f"{x} - 20 mm",
            f"{x} + 20 mm",
            f"{y} - 20 mm",
            f"{y} + 20 mm",
            "z_t - fan_t",
            "z_t",
        )


def d_leads(d):
    """the two 24 V wires in the gate, 2.6 mm over the insulation (assumed)"""
    for s in (-1, 1):
        cyl(
            d,
            1,
            f"lead_y0 + lead_w / 2 ul + {s} ul * 2.4 mm",
            "lead_z + 1.4 mm",
            "1.3 mm",
            "mw_x0 - 12 mm",
            "x_f + 8 mm",
        )


def d_wires(d):
    """33 wires from the arm (3 layers), tied on the bridge in the tray"""
    B(d, "38 mm", "48 mm", "-7.2 mm", "7.2 mm", "floor_t + 7 mm", "floor_t + 11 mm")
    B(d, "44 mm", "48 mm", "-7.2 mm", "7.2 mm", "floor_t + 11 mm", "box_h + 5 mm")


def d_screws(d):
    """every screw that could reach the mains bay or the PSU, with its real length"""
    head = lambda x, y, z: Z(d, "2.75 mm", z, f"{z} + 2.4 mm", x=x, y=y)
    for n, L in LSC.items():
        for x, y, r in L:  # M3x8 countersunk
            Z(d, "1.25 mm", "box_h - 8 mm", "box_h - 0.5 mm", x=x, y=y)
            cone(d, x, y, "2.9 mm", "box_h", "box_h - 1.6 mm", JOIN)
    for x, y in BSC + REAR:  # M3x12
        Z(d, "1.25 mm", "box_h - 4 mm - 12 mm", "box_h - 4 mm", x=x, y=y)
        head(x, y, "box_h - 4 mm")
    for y in XSC:
        for z in XSZ:  # M3x8 from the electronics side
            cyl(d, 1, f"{y} mm", f"{z} mm", "1.25 mm", "x_f - 8 mm", "x_f")
            cyl(d, 1, f"{y} mm", f"{z} mm", "2.75 mm", "x_f", "x_f + 2.4 mm")
    for y in (
        "psu_y1 - 32.6 mm",
        "psu_y0 + 32.6 mm",
    ):  # M4x12 from behind, only up to the PSU
        for z in ("psu_z0 + 11.3 mm", "psu_z0 + 36.4 mm"):
            cyl(d, 1, y, z, "1.9 mm", "-1 ul * box_hw", "psu_xb")
            cyl(d, 1, y, z, "3.5 mm", "-1 ul * box_hw - 3 mm", "-1 ul * box_hw")
    for x in ("-128 mm", "-23 mm"):  # terminal cover, M3x8
        Z(d, "1.25 mm", "56.5 mm", "64.5 mm", x=x, y="83 mm")
        head(x, "83 mm", "64.5 mm")
    for ys, X, W in (
        ("y_sr", (-118, -76, -34), "-136.2 mm"),
        ("y_sf", (12, 60, 108, 124), "bx_i - 5 mm"),
    ):  # M3x12 with nuts along the seams
        for x, z in [(f"{x} mm", "floor_t + 3.7 mm") for x in X] + [
            (W, "30 mm"),
            (W, "56 mm"),
        ]:
            cyl(d, 2, x, z, "1.25 mm", f"{ys} - 3 mm", f"{ys} + 9 mm")
            cyl(d, 2, x, z, "2.75 mm", f"{ys} - 5.4 mm", f"{ys} - 3 mm")
            cyl(d, 2, x, z, "3 mm", f"{ys} + 3 mm", f"{ys} + 5.4 mm")


BUDUM = [
    ("D_PSU", d_psu),
    ("D_Inlet", d_inlet),
    ("D_UnoA", d_unoA),
    ("D_UnoB", d_unoB),
    ("D_Pi", d_pi),
    ("D_Small", d_small),
    ("D_Fan", d_fan),
    ("D_Leads", d_leads),
    ("D_Wires", d_wires),
    ("D_Screws", d_screws),
]
BUN = [n for n, _ in BUPARTS + BUDUM]


def box_asm():
    """every part sits on the frame of the first tray by three flush constraints; the sizes come from BU_Params.ipt"""
    fn = BU + r"\BU_Box.iam"
    D = _new(12291)
    D.ComponentDefinition.Parameters.DerivedParameterTables.Add(BUM)
    D.SaveAs(fn, False)
    bind(D)
    for i, n in enumerate(BUN):
        place(n, BU + rf"\BU_{n}.ipt", grounded=i == 0)
        if i:
            rigid(n, BUN[0])
    D.Update2(True)
    D.Save2(False)
    return D


def box_hits(tol=0.05):
    return [h for h in clash() if h[2] > tol]
