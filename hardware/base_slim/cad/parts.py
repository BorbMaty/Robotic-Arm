# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""Printed parts of the slim-arm base box. Run after master.py. Every part is modelled in the box frame and linked to BS_Master.ipt."""

XI0, XI1 = "box_x0 + wall_t", "box_x1 - wall_t"  # inside faces
YI = "box_hw - wall_t"
DX = ("box_x0 + boss_in", "box_x1 - boss_in")  # deck and lid screw columns, x
LB = ("-66 mm", "122 mm")  # lid screw columns, y
SHX = ("-215 mm", "-105 mm")  # shelf screws at the duct wall


def bpart(name, fn, stem=BX + r"\BS_", master=BSM):
    """build or rebuild <stem><name>.ipt, linked to the master"""
    p = stem + name + ".ipt"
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
    d.ComponentDefinition.Parameters.DerivedParameterTables.Add(master)
    d.Update()
    fn(d)
    d.Update()
    c = d.ComponentDefinition
    bad = [f.Name for f in c.Features if f.HealthStatus != 11778]
    r = c.RangeBox
    v = sum(b.Volume(0.001) for b in c.SurfaceBodies)
    print(
        f"{name:10} {v:7.1f} cm3 {v * 1.27:6.0f} g bodies {c.SurfaceBodies.Count}",
        [
            round((getattr(r.MaxPoint, a) - getattr(r.MinPoint, a)) * 10, 1)
            for a in "XYZ"
        ],
        bad or "",
    )
    d.Save2(False)
    d.Close(True)


def B(d, x0, x1, y0, y1, z0, z1, op=JOIN):
    return box(d, 3, x0, x1, y0, y1, z0, z1, op)


def deck(d):
    """whole upper storey; the seam is cut afterwards"""
    B(d, "box_x0", "box_x1", "-1 ul * box_hw", "box_hw", "box_h", "z_up")
    B(d, XI0, XI1, f"-1 ul * ( {YI} )", YI, "z_dk", "z_up + 1 mm", CUT)
    for x0, x1 in ((XI0, f"{XI0} + 8 mm"), (f"{XI1} - 8 mm", XI1)):
        B(d, x0, x1, "seam_u - 8 mm", "seam_u + 8 mm", "z_dk", "z_up")
    for x in DX:
        for y in LB:
            Z(d, "4 mm", "z_dk", "z_up", x=x, y=y)
            ZC(d, "pilot_d / 2 ul", "z_up - pilot_l", "z_up", x, y)
        for y in ("seam_u - 4 mm", "seam_u + 4 mm"):
            ZC(d, "pilot_d / 2 ul", "z_up - pilot_l", "z_up", x, y)
        for y in (
            "-1 ul * box_hw + boss_in",
            "box_hw - boss_in",
            "seam_y - seam_w / 4 ul",
            "seam_y + seam_w / 4 ul",
        ):
            ZC(d, "d_m3 / 2 ul", "box_h", "z_dk", x, y)
    for x in (f"{XI0} + 4 mm", f"{XI1} - 4 mm"):  # bolts through the seam ribs
        for z in ("z_dk + 12 mm", "z_dk + 34 mm"):
            cyl(d, 2, x, z, "d_m3 / 2 ul", "seam_u", "seam_u + 9 mm", CUT)
            cyl(
                d, 2, x, z, "pilot_d / 2 ul", "seam_u - 7.5 mm", "seam_u", CUT
            )  # no room for a nut beside the fan
    for x in (-222, -195, -165, -135, -112):  # screws into the seam bar
        for y in ("seam_u - 4 mm", "seam_u + 4 mm"):
            ZC(d, "1.7 mm", "box_h", "z_dk", f"{x} mm", y)
            cone(d, f"{x} mm", y, "3.2 mm", "z_dk", "z_dk - 1.7 mm")
    # PSU air: opening over the fan, duct wall, intake slots in the wall
    ZC(d, "31 mm", "box_h", "z_dk", "fan_psu_x", "fan_psu_y")
    B(d, XI0, XI1, "y_du", "y_du + 2.5 mm", "z_dk", "z_sh")
    B(
        d,
        "box_x0 + 9 mm",
        "box_x0 + 12 mm",
        "-1 ul * box_hw",
        f"-1 ul * ( {YI} )",
        "z_dk + 0.5 mm",
        "z_dk + 0.5 mm + grl_h",
        CUT,
    )
    rpat(d, "grl_n", "4.8 mm")
    for x in SHX:
        Z(d, "4 mm", "z_dk", "z_sh", x=x, y="-66 mm")
        ZC(d, "pilot_d / 2 ul", "z_sh - 10 mm", "z_sh", x, "-66 mm")
    for x in DX:
        Z(d, "4 mm", "z_dk", "z_sh", x=x, y="-126 mm")
        ZC(d, "pilot_d / 2 ul", "z_sh - 10 mm", "z_sh", x, "-126 mm")
    # wires from the arm and 24 V leads come up from the channel behind the front wall
    B(d, "-98 mm", XI1, "-50 mm", "-26 mm", "box_h", "z_dk", CUT)
    B(d, "-98 mm", XI1, "98 mm", "112 mm", "box_h", "z_dk", CUT)
    for y in (-54, -22):
        B(d, "-94 mm", XI1, f"{y - 3.5} mm", f"{y + 3.5} mm", "z_dk", "z_dk + 18.5 mm")
        cyl(d, 1, f"{y} mm", "z_dk + 12.5 mm", "2 mm", "-94 mm", "-88.4 mm", CUT)
    # driver fan: blows in from the front, out at the back
    for i in range(-3, 4):
        h = math.sqrt(18.5**2 - (abs(i) * 5 + 1.75) ** 2)
        box(
            d,
            1,
            f"fan_y + {i * 5 - 1.75} mm",
            f"fan_y + {i * 5 + 1.75} mm",
            f"z_fan - {h:.2f} mm",
            f"z_fan + {h:.2f} mm",
            XI1,
            "box_x1",
            CUT,
        )
    for a in (-16, 16):
        for b in (-16, 16):
            cyl(
                d,
                1,
                f"fan_y + {a} mm",
                f"z_fan + {b} mm",
                "d_m3 / 2 ul",
                XI1,
                "box_x1",
                CUT,
            )
    for i in range(10):
        box(
            d,
            1,
            f"{-50 + 7 * i} mm",
            f"{-47 + 7 * i} mm",
            "z_dk + 8 mm",
            "z_dk + 44 mm",
            "box_x0",
            XI0,
            CUT,
        )
    for i in range(8):
        box(
            d,
            1,
            f"{46 + 7 * i} mm",
            f"{49 + 7 * i} mm",
            "z_dk + 8 mm",
            "z_dk + 44 mm",
            "box_x0",
            XI0,
            CUT,
        )
    # SD card window, display cable opening (open at the top, the lid closes it)
    box(
        d,
        1,
        "pb_y0 + 28 mm - 12 mm",
        "pb_y0 + 28 mm + 12 mm",
        "z_sh + 3.5 mm",
        "z_sh + 17 mm",
        "box_x0",
        XI0,
        CUT,
    )
    B(
        d,
        "-227 mm",
        "-91 mm",
        "-1 ul * box_hw",
        f"-1 ul * ( {YI} )",
        "z_sh + 2 mm",
        "z_up + 1 mm",
        CUT,
    )
    # Uno boards; all pilots in the deck are blind
    for y0 in ("uA_y0", "uB_y0"):
        for hx, hy in ((13.97, 2.54), (15.24, 50.8), (66.04, 7.62), (66.04, 35.56)):
            x, y = f"ub_x0 + {hx} mm", f"{y0} + {hy} mm"
            Z(d, "so_d / 2 ul", "z_dk", "z_dk + so_h", x=x, y=y)
            ZC(d, "pilot_d / 2 ul", "z_dk - 1.2 mm", "z_dk + so_h", x, y)
    cradle(d, "-222 mm", "66 mm", "xl_l", "xl_w")
    cradle(d, "-145 mm", "72 mm", "mx_l", "mx_w")
    cradle(d, "-220 mm", "113 mm", "fh_l", "fh_w")
    cradle(d, "-160 mm", "113 mm", "fh_l", "fh_w")


def cradle(d, x, y, l, w):
    """open tray for a board of assumed size: 1.6 rim, 4 corner pads, one cable tie across, ends open for wires"""
    c = "0.5 mm"
    X1, Y1 = f"{x} + {l} + 2 ul * {c}", f"{y} + {w} + 2 ul * {c}"
    B(
        d,
        f"{x} - 1.6 mm",
        f"{X1} + 1.6 mm",
        f"{y} - 1.6 mm",
        f"{Y1} + 1.6 mm",
        "z_dk",
        "z_dk + 7 mm",
    )
    B(d, x, X1, y, Y1, "z_dk", "z_dk + 7 mm", CUT)
    for a, b in ((x, f"{x} + 4 mm"), (f"{X1} - 4 mm", X1)):
        for e, f in ((y, f"{y} + 4 mm"), (f"{Y1} - 4 mm", Y1)):
            B(d, a, b, e, f, "z_dk", "z_dk + 3 mm")
    m = f"{x} + {l} / 2 ul"
    B(
        d,
        f"{m} - 2.5 mm",
        f"{m} + 2.5 mm",
        f"{y} - 1.6 mm",
        f"{Y1} + 1.6 mm",
        "z_dk + 0.4 mm",
        "z_dk + 2.6 mm",
        CUT,
    )
    B(
        d,
        f"{x} - 1.6 mm",
        f"{X1} + 1.6 mm",
        f"{y} + 6 mm",
        f"{Y1} - 6 mm",
        "z_dk + 3 mm",
        "z_dk + 7 mm",
        CUT,
    )


def rpat(d, n, pitch):
    """repeat the last feature n times along +x"""
    c = d.ComponentDefinition
    oc = app.TransientObjects.CreateObjectCollection()
    oc.Add(c.Features.Item(c.Features.Count))
    RP = c.Features.RectangularPatternFeatures
    f = RP.Add(oc, c.WorkAxes.Item(1), True, n, pitch)
    if f.HealthStatus != 11778:
        print("HEALTH rpat", f.HealthStatus)


def far(d, plus):
    """cut away everything on one side of the upper seam (plus = the +Y side goes)"""
    a, b = ("seam_u", "box_hw + 5 mm") if plus else ("-1 ul * box_hw - 5 mm", "seam_u")
    B(d, "box_x0 - 5 mm", "box_x1 + 5 mm", a, b, "box_h - 20 mm", "z_top + 5 mm", CUT)


def p_seambar(d):
    """lies on the PSU under the deck: closes the deck seam and is the mains barrier over the PSU at mw_y0"""
    B(
        d,
        f"{XI0} + 0.3 mm",
        "mw_x0 - 0.3 mm",
        "seam_u - 8.5 mm",
        "mw_y0 + 12 mm",
        "psu_z0 + psu_h + 0.3 mm",
        "box_h",
    )
    for x in (-222, -195, -165, -135, -112):
        for y in ("seam_u - 4 mm", "seam_u + 4 mm"):
            ZC(d, "pilot_d / 2 ul", "box_h - 5.5 mm", "box_h", f"{x} mm", y)


def p_collar(d):
    """leads the air from the duct into the PSU fan; the bars stop a dropped screw"""
    Z(d, "35 mm", "z_dk", "z_dk + 2 mm", x="fan_psu_x", y="fan_psu_y")
    Z(d, "30.7 mm", "psu_z0 + psu_h + 0.5 mm", "z_dk", x="fan_psu_x", y="fan_psu_y")
    ZC(d, "29.3 mm", "psu_z0 + psu_h + 0.5 mm", "z_dk + 2 mm", "fan_psu_x", "fan_psu_y")
    B(
        d,
        "fan_psu_x - 40 mm",
        "fan_psu_x + 40 mm",
        "y_du - 0.3 mm",
        "fan_psu_y + 40 mm",
        "z_dk",
        "z_dk + 2 mm",
        CUT,
    )
    for i in range(-5, 6):
        h = math.sqrt(30**2 - (i * 5.0) ** 2)
        B(
            d,
            f"fan_psu_x + {i * 5.0 - 0.6} mm",
            f"fan_psu_x + {i * 5.0 + 0.6} mm",
            f"fan_psu_y - {h:.2f} mm",
            f"fan_psu_y + {h:.2f} mm",
            "z_dk",
            "z_dk + 2 mm",
        )


def p_shelf(d):
    """roof of the PSU air duct and floor of the Pi"""
    B(
        d,
        f"{XI0} + 0.3 mm",
        f"{XI1} - 0.3 mm",
        f"-1 ul * ( {YI} ) + 0.3 mm",
        "y_du + 2.5 mm",
        "z_sh",
        "z_sh + 3 mm",
    )
    for x in DX:
        ZC(d, "4.3 mm", "z_sh", "z_sh + 3 mm", x, LB[0])
        ZC(d, "d_m3 / 2 ul", "z_sh", "z_sh + 3 mm", x, "-126 mm")
        cone(d, x, "-126 mm", "3.2 mm", "z_sh + 3 mm", "z_sh + 1.3 mm")
    for x in SHX:
        ZC(d, "d_m3 / 2 ul", "z_sh", "z_sh + 3 mm", x, "-66 mm")
        cone(d, x, "-66 mm", "3.2 mm", "z_sh + 3 mm", "z_sh + 1.3 mm")
    for hx, hy in ((3.5, 3.5), (61.5, 3.5), (3.5, 52.5), (61.5, 52.5)):
        x, y = f"pb_x0 + {hx} mm", f"pb_y0 + {hy} mm"
        Z(d, "so_d / 2 ul", "z_sh + 3 mm", "z_pi", x=x, y=y)
        ZC(d, "pilot_pi / 2 ul", "z_sh + 1 mm", "z_pi", x, y)


HX, UX, TX = "pb_x0 + 26 mm", "pb_x0 + 11.2 mm", "-105 mm"  # HDMI 0, USB-C, touch cable


def insert_(d, low):
    """one half of the insert in the display cable opening; grips the wall like a groove"""
    z0, z1 = ("z_sh + 2 mm + 0.2 mm", "z_plg") if low else ("z_plg", "z_up - 0.2 mm")
    o, i = "-1 ul * box_hw", f"-1 ul * ( {YI} )"
    B(d, "-226.8 mm", "-91.2 mm", o, i, z0, z1)
    if low:
        B(d, "-229 mm", "-89 mm", f"{o} - 2 mm", o, "z_sh", z1)
        B(d, "-226 mm", "-92 mm", i, f"{i} + 1.2 mm", "z_sh + 3.4 mm", z1)
        B(d, "-229 mm", "-89 mm", f"{o} - 16 mm", f"{o} - 2 mm", "z_sh", "z_sh + 3 mm")
        for x, r in (
            (UX, "1.9 mm"),
            (HX, "2.8 mm"),
            (TX, "tch_d / 2 ul"),
        ):  # cable rest and tie slots
            B(
                d,
                f"{x} - 5 mm",
                f"{x} + 5 mm",
                f"{o} - 15 mm",
                f"{o} - 9 mm",
                "z_sh + 3 mm",
                f"z_plg - {r}",
            )
            for s in (-1, 1):
                B(
                    d,
                    f"{x} + {s} ul * 6.8 mm - 1.3 mm",
                    f"{x} + {s} ul * 6.8 mm + 1.3 mm",
                    f"{o} - 14 mm",
                    f"{o} - 10 mm",
                    "z_sh",
                    "z_sh + 3 mm",
                    CUT,
                )
    else:
        B(d, "-229 mm", "-89 mm", f"{o} - 2 mm", o, z0, z1)
        B(d, "-226 mm", "-92 mm", i, f"{i} + 1.2 mm", z0, z1)
    c = "0.3 mm"
    for x, w, h in ((UX, "usbc_w", "usbc_h"), (HX, "hdmi_w", "hdmi_h")):
        B(
            d,
            f"{x} - {w} / 2 ul - {c}",
            f"{x} + {w} / 2 ul + {c}",
            f"{o} - 3 mm",
            f"{i} + 2 mm",
            f"z_plg - {h} / 2 ul - {c}",
            f"z_plg + {h} / 2 ul + {c}",
            CUT,
        )
    # no sliver between the two plugs
    B(
        d,
        UX,
        HX,
        f"{o} - 3 mm",
        f"{i} + 2 mm",
        f"z_plg - usbc_h / 2 ul - {c}",
        f"z_plg + usbc_h / 2 ul + {c}",
        CUT,
    )
    cyl(d, 2, TX, "z_plg", "tch_d / 2 ul", f"{o} - 3 mm", f"{i} + 2 mm", CUT)
    cyl(
        d, 2, TX, "z_plg", "tch_d / 2 ul + 1 mm", f"{o} - 2 mm", f"{o} - 1 mm", CUT
    )  # no sharp edge at the cable


def lid(d, left):
    B(d, "box_x0", "box_x1", "-1 ul * box_hw", "box_hw", "z_up", "z_top")
    for x in DX:
        for y in (LB[0], "seam_u - 4 mm", "seam_u + 4 mm", LB[1]):
            ZC(d, "d_m3 / 2 ul", "z_up", "z_top", x, y)
    if left:
        for i in range(12):
            B(
                d,
                f"{-222 + 7 * i} mm",
                f"{-219 + 7 * i} mm",
                "-128 mm",
                "-86 mm",
                "z_up",
                "z_top",
                CUT,
            )
    far(d, left)
    if left:  # lip under the other half
        B(
            d,
            "box_x0 + 13 mm",
            "box_x1 - 13 mm",
            "seam_u - 8 mm",
            "seam_u + 4 mm",
            "z_up - 2 mm",
            "z_up",
        )


def p_tile(d):
    """carries J1: the foot stands on it with 8 M3 into heat-set inserts"""
    B(d, "box_x1", "tile_x1", "-1 ul * tile_hw", "tile_hw", "0 mm", "tile_t")
    for y in (60, -45, -100):
        B(
            d,
            "box_x1",
            "box_x1 + tab_t",
            f"{y} mm - tab_w / 2 ul",
            f"{y} mm + tab_w / 2 ul",
            "tile_t",
            "28 mm",
        )
        cyl(
            d,
            1,
            f"{y} mm",
            "tile_bolt_z",
            "d_m3 / 2 ul",
            "box_x1",
            "box_x1 + tab_t",
            CUT,
        )
    for i in range(8):
        x, y = at("67 mm", f"{22.5 + 45 * i} deg")
        ZC(d, "2 mm", "0.6 mm", "tile_t", x, y)
    B(
        d, "box_x1 + 0.5 mm", "-76 mm", "-20 mm", "20 mm", "tile_t", "15 mm"
    )  # wire clamp block
    for y in ("-16 mm", "16 mm"):
        ZC(d, "2 mm", "15 mm - 8 mm", "15 mm", "-80 mm", y)


def p_clamptile(d):
    """bar over the arm's wires at the box front; 3 layers under it"""
    B(d, "-84 mm", "-76 mm", "-20 mm", "20 mm", "15 mm", "24 mm")
    B(d, "-84 mm", "-76 mm", "-11 mm", "11 mm", "15 mm", "18.6 mm", CUT)
    for y in ("-16 mm", "16 mm"):
        ZC(d, "d_m3 / 2 ul", "15 mm", "24 mm", "-80 mm", y)


def p_clampdeck(d):
    """bar inside: presses the same wires against the front wall above the deck"""
    box(
        d,
        1,
        "-58 mm",
        "-18.6 mm",
        "z_dk + 8.5 mm",
        "z_dk + 16.5 mm",
        "-98 mm",
        "-94 mm",
    )
    box(
        d,
        1,
        "-49.5 mm",
        "-26.5 mm",
        "z_dk + 8.5 mm",
        "z_dk + 16.5 mm",
        "-94 mm",
        "-91.6 mm",
    )
    for y in (-54, -22):
        cyl(d, 1, f"{y} mm", "z_dk + 12.5 mm", "d_m3 / 2 ul", "-98 mm", "-94 mm", CUT)


def p_leadgate(d):
    """drops over the two 24 V wires in the mains wall and closes the rest of the notch; the deck holds it down"""
    m = "lead_y0 + lead_w / 2 ul"
    B(
        d,
        "mw_x0 - 0.1 mm",
        "mw_x0 + mw_t + 0.1 mm",
        "lead_y0 + 0.2 mm",
        "lead_y0 + lead_w - 0.2 mm",
        "lead_z + 0.1 mm",
        "box_h - 0.2 mm",
    )
    for a, b in (
        ("mw_x0 - 1.7 mm", "mw_x0 - 0.1 mm"),
        ("mw_x0 + mw_t + 0.1 mm", "mw_x0 + mw_t + 1.7 mm"),
    ):
        B(
            d,
            a,
            b,
            "lead_y0 - 2 mm",
            "lead_y0 + lead_w + 2 mm",
            "lead_z + 0.1 mm",
            "box_h - 0.2 mm",
        )
    for s in (-1, 1):
        B(
            d,
            "mw_x0 - 2 mm",
            "mw_x0 + mw_t + 2 mm",
            f"{m} + {s} ul * 2.4 mm - 1.4 mm",
            f"{m} + {s} ul * 2.4 mm + 1.4 mm",
            "lead_z",
            "lead_z + 3 mm",
            CUT,
        )


BPARTS = [
    ("LeadGate", p_leadgate),
    ("Deck_L", lambda d: (deck(d), far(d, True))),
    ("Deck_R", lambda d: (deck(d), far(d, False))),
    ("SeamBar", p_seambar),
    ("FanCollar", p_collar),
    ("PiShelf", p_shelf),
    ("Insert_Low", lambda d: insert_(d, True)),
    ("Insert_Up", lambda d: insert_(d, False)),
    ("Lid_L", lambda d: lid(d, True)),
    ("Lid_R", lambda d: lid(d, False)),
    ("J1_Tile", p_tile),
    ("ClampTile", p_clamptile),
    ("ClampDeck", p_clampdeck),
]


def tray_halves():
    """the old halves, pointed at BS_Master"""
    for s in "LR":
        p = BX + rf"\BS_Tray_{s}.ipt"
        if not os.path.exists(p):
            t = app.Documents.Open(OLDB + rf"\Base_Tray_{s}.ipt", False)
            t.SaveAs(p, True)
        d = app.Documents.Open(p, True)
        for x in d.File.ReferencedFileDescriptors:
            if x.FullFileName.lower() != BSM.lower():
                x.ReplaceReference(BSM)
        d.Update2(True)
        c = d.ComponentDefinition
        r = c.RangeBox
        print(
            "Tray",
            s,
            [round(b.Volume(0.001), 1) for b in c.SurfaceBodies],
            [
                round((getattr(r.MaxPoint, a) - getattr(r.MinPoint, a)) * 10, 1)
                for a in "XYZ"
            ],
            [x.FullFileName for x in d.File.ReferencedFileDescriptors],
            [f.Name for f in c.Features if f.HealthStatus != 11778],
        )
        d.Save2(False)
        d.Close(True)
