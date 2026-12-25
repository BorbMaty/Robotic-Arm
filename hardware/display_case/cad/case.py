# ruff: noqa - build script that shares one Inventor session namespace, not an importable module
"""Desk case for the Waveshare 7HP-CAPQLED. Run after base.py and sd.py of hardware/arm/slim/cad and master.py, parts.py and asm.py of hardware/base_slim/cad.

Case frame: seen from the front X is right, Y up along the screen, Z out of the screen; origin as in the maker's STEP file
(turned 180 deg about Y). b and h below are the distance to the rear and the height, measured along the table.
"""

DX_ = R.replace(r"\arm", r"\display_case")
DCP = DX_ + r"\DC_Params.ipt"
SQ, CQ = "sin( q_lean )", "cos( q_lean )"
YH = lambda b, h: f"( {b} ) * {CQ} + ( {h} ) * {SQ}"  # table b,h -> case Y
ZH = lambda b, h: f"( {h} ) * {CQ} - ( {b} ) * {SQ}"  # table b,h -> case Z
DCQ = [
    # measured in the maker's STEP file
    ("win_x", "-2 mm", "STEP: picture centre, right of the board centre"),
    ("win_y", "3.6 mm", "STEP: picture centre, above the board centre"),
    ("win_w", "155 mm", "STEP: picture"),
    ("win_h", "86.8 mm", "STEP: picture"),
    ("z_gl", "5.6 mm", "STEP: front of the glass"),
    ("z_pb", "-1.9 mm", "STEP: front of the board"),
    ("ear_x", "78.4 mm", "STEP: hole, half distance"),
    ("ear_y", "57.6 mm", "STEP: hole, half distance"),
    ("hd_x", "82.9 mm", "STEP: mouth of the HDMI and micro USB sockets"),
    ("hd_y", "36.4 mm", "STEP: HDMI"),
    ("hd_z", "-6.75 mm", "STEP: HDMI"),
    ("tu_y", "17.15 mm", "STEP: micro USB marked Touch"),
    ("pw_y", "2.65 mm", "STEP: micro USB marked Power Only"),
    ("us_z", "-4.75 mm", "STEP: micro USB"),
    ("bt_x", "-83.5 mm", "STEP: end of the button actuators"),
    ("bt_y", "-0.1 mm", "STEP: middle button"),
    ("bt_p", "13 mm", "STEP: button pitch"),
    ("bt_z", "-5.35 mm", "STEP: buttons"),
    ("gl_over", "1.5 mm", "maker's photo: glass past the board on the HDMI side"),
    ("d_big", "0 mm", "flex case: display larger than the STEP file"),
    # plugs and cable
    ("hp_w", "20.6 mm", "MEASURED 2026-12-24: HDMI plug body"),
    ("hp_h", "13.1 mm", "MEASURED 2026-12-24: HDMI plug body, height"),
    ("up_w", "10.4 mm", "MEASURED 2026-12-24: micro USB plug body"),
    (
        "plg_l",
        "37.2 mm",
        "MEASURED 2026-12-24: rigid length of the longer plug, HDMI (micro USB 28)",
    ),
    ("cab_d", "4.5 mm", "MEASURED 2026-12-24: HDMI cable"),
    ("r_bnd", "25 mm", "ASSUMED: bend radius, middle of the cable"),
    # case
    ("q_lean", "60 deg", "screen to table"),
    ("cs_w", "190 mm", ""),
    ("cs_h", "139.2 mm", ""),
    ("t_w", "3 mm", "side walls"),
    ("t_f", "2.4 mm", "face"),
    ("t_b", "2.4 mm", "back"),
    ("t_h", "2.4 mm", "hood"),
    ("g_gl", "0.6 mm", "air between glass and face"),
    ("op_g", "0.5 mm", "opening past the picture, each side"),
    ("z_in", "z_gl + g_gl", "inside of the face"),
    ("z_ff", "z_in + t_f", "front"),
    ("z_sp", "-14 mm", "joint of front and back"),
    ("z_bk", "z_sp - t_b", "rear face"),
    ("x_l", "win_x - cs_w / 2 ul", "the case is centred on the picture"),
    ("x_r", "win_x + cs_w / 2 ul", ""),
    ("y_b", "win_y - cs_h / 2 ul", ""),
    ("y_t", "win_y + cs_h / 2 ul", ""),
    ("d_scr", "3.4 mm", "M3 clearance"),
    ("d_pil", "2.5 mm", "M3 thread-forming"),
    ("d_pin", "5 mm", "push pin"),
    ("d_col", "8 mm", "push pin, inner part"),
    ("g_pin", "0.3 mm", "pin to actuator"),
    ("sk_y0", "-6 mm", "socket opening"),
    ("sk_y1", "52 mm", ""),
    ("ho_y0", "-18 mm", "hood"),
    ("ho_y1", "64 mm", ""),
    ("ho_x", "160 mm", "hood, outer end"),
    ("ho_z0", "3 mm", "hood front, set back from the face"),
    ("ho_z1", "-40 mm", "hood rear, open"),
    (
        "lg_x",
        "74 mm",
        "legs from the middle of the case; room for the screwdriver at the corner screws",
    ),
    ("lg_t", "10 mm", ""),
    ("lg_y", "38 mm", "upper end of the legs"),
    ("lg_b", "115 mm", "rear end of the legs"),
    ("lg_f", "-36 mm", "front end of the legs"),
    ("h_gap", "6 mm", "case over the table"),
    ("h_t", f"y_b * {SQ} + z_bk * {CQ} - h_gap", "table, feet not counted"),
    ("tr_b0", "25 mm", "ballast tray"),
    ("tr_b1", "100 mm", ""),
    ("tr_h", "20 mm", ""),
    # place on the desk, box frame (J1 axis = origin), screen facing +X
    ("pos_x", "-200 mm", ""),
    ("pos_y", "-540 mm", "outside the reach of the arm"),
    # checks
    ("chk_glass", "g_gl - 0.3 mm", "CHECK >=0: face 0.3 off the glass"),
    ("chk_open", "op_g - d_big / 2 ul", "CHECK >=0: whole picture visible"),
    ("chk_right", "x_r - t_w - 82.5 mm - gl_over - d_big / 2 ul - 1 mm", "CHECK >=0"),
    ("chk_top", "y_t - t_w - 62.2 mm - d_big / 2 ul - 0.5 mm", "CHECK >=0: ears"),
    ("chk_bot", "-1 ul * y_b - t_w - 62.2 mm - d_big / 2 ul - 0.5 mm", "CHECK >=0"),
    ("chk_pin", "g_pin - d_big / 2 ul", "CHECK >=0: pins never hold a button down"),
    ("chk_rear", "hd_z - hp_h / 2 ul - z_sp", "CHECK >=0: HDMI plug before the back"),
    (
        "chk_hood",
        "ho_z0 - t_h - hd_z - hp_h / 2 ul - 0.5 mm",
        "CHECK >=0: 0.5 mm between HDMI plug and hood front",
    ),
    ("chk_hdmi", "sk_y1 - hd_y - hp_w / 2 ul - 1 mm", "CHECK >=0: plug in the opening"),
    (
        "chk_plugs",
        "hd_y - tu_y - ( hp_w + up_w ) / 2 ul",
        "CHECK >=0: plugs side by side",
    ),
    (
        "chk_bend",
        "ho_x - t_h - hd_x - plg_l - r_bnd - cab_d / 2 ul",
        "CHECK >=0: plug and bend inside the hood",
    ),
    ("chk_exit", "hd_z - r_bnd - ho_z1", "CHECK >=0: cable straight at the hood end"),
    ("chk_table", "h_gap - 3 mm", "CHECK >=0"),
    (
        "chk_driver",
        "win_x - lg_x - lg_t / 2 ul - x_l - 7 mm - 4 mm",
        "CHECK >=0: 8 mm screwdriver beside the leg",
    ),
]


def polyx(d, ax, pts, s0, s1, op=JOIN):
    """extruded polygon, every corner dimensioned by expressions"""
    w, s, sk, o = _sk(d, ax, s0)
    pv = val(d, s0)
    P = []
    for u, v in pts:
        q = sk.ModelToSketchSpace(tg.CreatePoint(*coords(ax, pv, val(d, u), val(d, v))))
        P.append(tg.CreatePoint2d(q.X, q.Y))
    S = [sk.SketchPoints.Add(p, False) for p in P]
    for i in range(len(S)):
        sk.SketchLines.AddByTwoPoints(S[i], S[(i + 1) % len(S)])
    for p, (u, v) in zip(S, pts):
        pin(d, sk, p, o, None, ax, u, v, pv)
    return _ext(d, sk, ax, s, s0, s1, op)


def edges(d, test):
    """edge collection of all straight edges whose two end points (mm) pass test(p, q)"""
    ec = app.TransientObjects.CreateEdgeCollection()
    for b in d.ComponentDefinition.SurfaceBodies:
        for e in b.Edges:
            if e.StartVertex is None or e.StopVertex is None:
                continue
            p, q = (
                [getattr(v.Point, a) * 10 for a in "XYZ"]
                for v in (e.StartVertex, e.StopVertex)
            )
            if test(p, q):
                ec.Add(e)
    return ec


def along(k, *spots):
    """edges parallel to axis k through one of the spots (the two other coordinates, expressions in d)"""

    def pick(d):
        S = [[val(d, x) * 10 for x in s] for s in spots]
        o = [i for i in range(3) if i != k]
        return edges(
            d,
            lambda p, q: (
                all(abs(p[i] - q[i]) < 1e-3 for i in o)
                and any(all(abs(p[i] - t) < 1e-3 for i, t in zip(o, s)) for s in S)
            ),
        )

    return pick


def rnd(d, pick, r):
    ec = pick(d)
    if not ec.Count:
        print("NO EDGE for a fillet", r)
        return
    f = d.ComponentDefinition.Features.FilletFeatures.AddSimple(ec, r)
    if f.HealthStatus != 11778:
        print("HEALTH fillet", f.HealthStatus)


def rim(d, z, c):
    """chamfer the outline at height z: one outer edge is enough, the rest follows by tangency"""
    ez = val(d, z) * 10
    x = val(d, "x_l") * 10
    ec = edges(d, lambda p, q: abs(p[2] - ez) < 1e-3 and abs(q[2] - ez) < 1e-3)
    d.ComponentDefinition.Features.ChamferFeatures.AddUsingDistance(ec, c)


CORN = [(x, y) for x in ("x_l", "x_r") for y in ("y_b", "y_t")]
BSCR = [
    (x, y) for x in ("x_l + 7 mm", "x_r - 6 mm") for y in ("y_b + 6 mm", "y_t - 6 mm")
]
NAMES5 = [("Power",), ("Menu",), ("Up/", "Left"), ("Down/", "Right"), ("Exit",)]


def label(d, lines, y):
    """engraved text on the face, left of the picture, beside its button"""
    w, s = plane(d, 3, "z_ff")
    sk = d.ComponentDefinition.Sketches.Add(w)
    x = (val(d, "x_l") + val(d, "win_x - win_w / 2 ul - op_g - 1 mm")) / 2
    n = len(lines)
    for i, t in enumerate(lines):
        c = val(d, y) + ((n - 1) / 2 - i) * 0.47
        q = sk.ModelToSketchSpace(tg.CreatePoint(x, c, val(d, "z_ff")))
        tb = sk.TextBoxes.AddFitted(tg.CreatePoint2d(q.X, q.Y), t)
        for size in (
            "0,3",
            "0.3",
        ):  # cm, capital height; the decimal sign follows the Windows language
            try:
                tb.FormattedText = f"<StyleOverride Font='Arial' FontSize='{size}' Bold='True'>{t}</StyleOverride>"
                break
            except Exception:
                continue
        else:
            raise RuntimeError("text size not accepted")
        tb.Origin = tg.CreatePoint2d(q.X - tb.Width / 2, q.Y + tb.Height / 2)
    E = d.ComponentDefinition.Features.ExtrudeFeatures
    df = E.CreateExtrudeDefinition(sk.Profiles.AddForSolid(), CUT)
    df.SetDistanceExtent("0.6 mm", 20994 if s > 0 else 20993)
    f = E.Add(df)
    sk.Visible = False
    if f.HealthStatus != 11778:
        print("HEALTH text", t)


def dc_front(d):
    """face, side walls, posts for the four ears; printed on its face"""
    B(d, "x_l", "x_r", "y_b", "y_t", "z_sp", "z_ff")
    rnd(d, along(2, *CORN), "10 mm")
    rim(d, "z_ff", "1.2 mm")
    I = ("x_l + t_w", "x_r - t_w", "y_b + t_w", "y_t - t_w")
    B(d, *I, "z_sp", "z_in", CUT)
    rnd(d, along(2, *[(x, y) for x in I[:2] for y in I[2:]]), "7 mm")
    O = lambda g: [
        (
            f"win_x + {i} ul * ( win_w / 2 ul + op_g + {g} )",
            f"win_y + {j} ul * ( win_h / 2 ul + op_g + {g} )",
        )
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))
    ]
    polyx(d, 3, O("0 mm"), "z_in", "z_ff", CUT)
    # 45 deg chamfer round the picture, so that a finger reaches its edge
    zf = val(d, "z_ff") * 10
    a, b = (
        val(d, "win_x - win_w / 2 ul - op_g") * 10,
        val(d, "win_x + win_w / 2 ul + op_g") * 10,
    )
    ec = edges(
        d,
        lambda p, q: (
            abs(p[2] - zf) + abs(q[2] - zf) < 1e-3
            and all(a - 0.01 < v[0] < b + 0.01 for v in (p, q))
            and all(abs(v[1] - val(d, "win_y") * 10) < 45 for v in (p, q))
        ),
    )
    d.ComponentDefinition.Features.ChamferFeatures.AddUsingDistance(ec, "1.6 mm")
    for i in (-1, 1):
        for j in (-1, 1):
            x, y = f"{i} ul * ear_x", f"{j} ul * ear_y"
            Z(d, "3.9 mm", "z_pb", "z_in", x=x, y=y)
            ZC(d, "d_pil / 2 ul", "z_pb", "z_in - 0.4 mm", x, y)
    for x, y in BSCR:
        Z(d, "3.7 mm", "z_sp", "z_in", x=x, y=y)
        ZC(d, "d_pil / 2 ul", "z_sp", "z_sp + 12 mm", x, y)
    for i in range(-2, 3):
        cyl(
            d,
            1,
            f"bt_y + {i} ul * bt_p",
            "bt_z",
            "d_pin / 2 ul + 0.25 mm",
            "x_l",
            "x_l + t_w",
            CUT,
        )
    B(d, "x_r - t_w", "x_r", "sk_y0", "sk_y1", "z_sp", "hd_z + hp_h / 2 ul + 1 mm", CUT)
    for y in ("ho_y0 + 6 mm", "ho_y1 - 6 mm"):
        cyl(d, 1, y, "-7 mm", "d_scr / 2 ul", "x_r - t_w", "x_r", CUT)
    for i, t in enumerate(NAMES5):
        label(d, t, f"bt_y + {2 - i} ul * bt_p")


def dc_back(d):
    B(d, "x_l", "x_r", "y_b", "y_t", "z_bk", "z_sp")
    rnd(d, along(2, *CORN), "10 mm")
    rim(d, "z_bk", "1 mm")
    for x, y in BSCR:
        ZC(d, "d_scr / 2 ul", "z_bk", "z_sp", x, y)
        cone(d, x, y, "3.2 mm", "z_bk", "z_bk + 1.7 mm")
    for i in (-1, 1):
        for y in ("-40 mm", "8 mm"):
            ZC(d, "d_scr / 2 ul", "z_bk", "z_sp", f"win_x + {i} ul * lg_x", y)
    for y0, y1 in (("-50 mm", "-22 mm"), ("26 mm", "54 mm")):
        for i in range(-7, 8):
            B(
                d,
                f"win_x + {i * 7} mm - 1.5 mm",
                f"win_x + {i * 7} mm + 1.5 mm",
                y0,
                y1,
                "z_bk",
                "z_sp",
                CUT,
            )


def dc_hood(d):
    """covers the plugs, open to the rear; printed on its front face"""
    B(d, "x_r", "ho_x", "ho_y0", "ho_y1", "ho_z1", "ho_z0")
    rnd(d, along(2, ("ho_x", "ho_y0"), ("ho_x", "ho_y1")), "8 mm")
    ez, xr = val(d, "ho_z0") * 10, val(d, "x_r") * 10
    ec = edges(
        d,
        lambda p, q: (
            abs(p[2] - ez) + abs(q[2] - ez) < 1e-3
            and not abs(p[0] - xr) + abs(q[0] - xr) < 1e-3
        ),
    )
    d.ComponentDefinition.Features.ChamferFeatures.AddUsingDistance(ec, "1.2 mm")
    I = ("ho_x - t_h", "ho_y0 + t_h", "ho_y1 - t_h")
    B(d, "x_r", I[0], I[1], I[2], "ho_z1", "ho_z0 - t_h", CUT)
    rnd(d, along(2, (I[0], I[1]), (I[0], I[2])), "5.6 mm")
    for y0, y1, y in (
        ("ho_y0 + 1 mm", "ho_y0 + 10 mm", "ho_y0 + 6 mm"),
        ("ho_y1 - 10 mm", "ho_y1 - 1 mm", "ho_y1 - 6 mm"),
    ):
        B(d, "x_r", "x_r + 9 mm", y0, y1, "-12 mm", "ho_z0 - 1 mm")
        cyl(d, 1, y, "-7 mm", "d_pil / 2 ul", "x_r", "x_r + 8 mm", CUT)
    for y, r in (("hd_y", "cab_d / 2 ul"), ("tu_y", "2.5 mm"), ("pw_y", "2.5 mm")):
        for s in (-1, 1):  # cable tie slots
            c = f"{y} + {s} ul * ( {r} + 1.5 mm )"
            box(
                d,
                1,
                f"{c} - 1 mm",
                f"{c} + 1 mm",
                "ho_z1 + 5 mm",
                "ho_z1 + 9.5 mm",
                "ho_x - t_h",
                "ho_x",
                CUT,
            )


def dc_leg(d):
    """flat leg about X = 0; the same part left and right"""
    X = ("lg_t / -2 ul", "lg_t / 2 ul")
    P = lambda b, h: (YH(b, h), ZH(b, h))
    polyx(
        d,
        1,
        [
            ("lg_y", "z_bk"),
            ("y_b - 0.5 mm", "z_bk"),
            ("y_b - 0.5 mm", "0 mm"),
            P("lg_f", "h_t"),
            P("lg_b", "h_t"),
            P("lg_b", "h_t + 12 mm"),
        ],
        *X,
    )
    polyx(
        d,
        1,
        [
            ("lg_y - 18 mm", "z_bk - 12 mm"),
            P(f"( ( h_t + 14 mm ) * {CQ} - z_bk + 12 mm ) / {SQ}", "h_t + 14 mm"),
            P("lg_b - 20 mm", "h_t + 14 mm"),
        ],
        *X,
        CUT,
    )
    rnd(d, along(0, P("lg_b", "h_t + 12 mm")), "8 mm")
    rnd(d, along(0, ("lg_y", "z_bk")), "4 mm")
    for y in ("-40 mm", "8 mm"):
        cyl(d, 3, "0 mm", y, "d_scr / 2 ul", "z_bk - 12 mm", "z_bk", CUT)
    for b in ("tr_b0 + 15 mm", "tr_b1 - 15 mm"):
        cyl(d, 1, *P(b, "h_t + 7 mm"), "d_scr / 2 ul", *X, CUT)


def dc_tray(d):
    """crossbar between the legs and box for the ballast"""
    X = ["win_x - lg_x + lg_t / 2 ul", "win_x + lg_x - lg_t / 2 ul"]
    P = lambda b, h: (YH(b, h), ZH(b, h))
    q = lambda b0, b1, h0, h1: [P(b0, h0), P(b1, h0), P(b1, h1), P(b0, h1)]
    polyx(d, 1, q("tr_b0", "tr_b1", "h_t + 1 mm", "h_t + 1 mm + tr_h"), *X)
    polyx(
        d,
        1,
        q("tr_b0 + 2 mm", "tr_b1 - 2 mm", "h_t + 3 mm", "h_t + 2 mm + tr_h"),
        X[0] + " + 2 mm",
        X[1] + " - 2 mm",
        CUT,
    )
    for b in ("tr_b0 + 15 mm", "tr_b1 - 15 mm"):
        for x0, x1 in ((X[0], X[0] + " + 9 mm"), (X[1] + " - 9 mm", X[1])):
            polyx(
                d,
                1,
                q(b + " - 4.5 mm", b + " + 4.5 mm", "h_t + 2 mm", "h_t + 12 mm"),
                x0,
                x1,
            )
            cyl(d, 1, *P(b, "h_t + 7 mm"), "d_pil / 2 ul", x0, x1, CUT)


def dc_pin(d):
    """push pin of the middle button; the inner end is on the print bed"""
    cyl(d, 1, "bt_y", "bt_z", "d_col / 2 ul", "x_l + t_w + 0.2 mm", "bt_x - g_pin")
    cyl(d, 1, "bt_y", "bt_z", "d_pin / 2 ul", "x_l - 1.5 mm", "x_l + t_w + 0.2 mm")


def dc_dbox(d):
    """simple display that can grow by d_big; the maker's model is DC_D_Display"""
    g = "d_big / 2 ul"
    B(
        d,
        f"-82.5 mm - {g}",
        f"82.5 mm + gl_over + {g}",
        f"-48.1 mm - {g}",
        f"51 mm + {g}",
        "z_pb",
        "z_gl",
    )
    B(
        d,
        f"-82.5 mm - {g}",
        f"82.5 mm + {g}",
        f"-53.5 mm - {g}",
        f"53.5 mm + {g}",
        "z_pb - 1.6 mm",
        "z_pb",
    )
    for i in (-1, 1):
        a, b = sorted((i * 70.4, i * 82.5))
        B(
            d,
            f"{a} mm - {g}",
            f"{b} mm + {g}",
            f"-62.2 mm - {g}",
            f"62.2 mm + {g}",
            "z_pb - 1.6 mm",
            "z_pb",
        )
    for i in range(-2, 3):
        c = f"bt_y + {i} ul * bt_p"
        B(
            d,
            f"bt_x - {g}",
            "-78.5 mm",
            f"{c} - 1.5 mm",
            f"{c} + 1.5 mm",
            "-6.05 mm",
            "z_pb - 1 mm",
        )


def dc_cables(d):
    """HDMI and touch plug with a quarter bend to the rear; plugs measured, bend radius ASSUMED"""
    for y, w, h, c, z in (
        ("hd_y", "hp_w", "hp_h", "cab_d", "hd_z"),
        ("tu_y", "up_w", "7.2 mm", "4.5 mm", "us_z"),
    ):
        B(
            d,
            "hd_x + 0.3 mm",
            "hd_x + plg_l",
            f"{y} - {w} / 2 ul",
            f"{y} + {w} / 2 ul",
            f"{z} - {h} / 2 ul",
            f"{z} + {h} / 2 ul",
        )
        arc = lambda r: [
            (
                f"hd_x + plg_l + ( {r} ) * sin( {a} deg )",
                f"{z} - r_bnd + ( {r} ) * cos( {a} deg )",
            )
            for a in (0, 15, 30, 45, 60, 75, 90)
        ]
        o, i = arc(f"r_bnd + {c} / 2 ul"), arc(f"r_bnd - {c} / 2 ul")
        polyx(
            d,
            2,
            [(o[0][0], o[0][1])]
            + o[1:]
            + [(o[-1][0], "ho_z1 - 25 mm"), (i[-1][0], "ho_z1 - 25 mm")]
            + i[::-1],
            f"{y} - {c} / 2 ul",
            f"{y} + {c} / 2 ul",
        )


def dc_screws(d):
    for i in (-1, 1):
        for j in (-1, 1):
            x, y = f"{i} ul * ear_x", f"{j} ul * ear_y"
            Z(d, "d_pil / 2 ul", "z_pb - 1.6 mm", "z_pb + 6.4 mm", x=x, y=y)
            Z(d, "2.75 mm", "z_pb - 4.6 mm", "z_pb - 1.6 mm", x=x, y=y)
        for y in ("-40 mm", "8 mm"):
            x = f"win_x + {i} ul * lg_x"
            Z(d, "1.5 mm", "z_sp - 20 mm", "z_sp", x=x, y=y)
            Z(d, "2.75 mm", "z_sp", "z_sp + 3 mm", x=x, y=y)
            Z(d, "3.2 mm", "z_bk - 14.4 mm", "z_bk - 12 mm", x=x, y=y)
    for y in ("ho_y0 + 6 mm", "ho_y1 - 6 mm"):
        cyl(d, 1, y, "-7 mm", "d_pil / 2 ul", "x_r - t_w", "x_r + 7 mm")
        cyl(d, 1, y, "-7 mm", "2.75 mm", "x_r - t_w - 3 mm", "x_r - t_w")


DCPARTS = [
    ("Front", dc_front),
    ("Back", dc_back),
    ("Hood", dc_hood),
    ("Leg", dc_leg),
    ("Tray", dc_tray),
    ("PushPin", dc_pin),
    ("D_Box", dc_dbox),
    ("D_Cables", dc_cables),
    ("D_Screws", dc_screws),
]
dcp = lambda n: DX_ + rf"\DC_{n}.ipt"


def dc_build(*names):
    for n, f in DCPARTS:
        if not names or n in names:
            bpart(n, f, DX_ + r"\DC_", DCP)


def dc_asm():
    """case frame = frame of the front; legs and pins are the same part several times"""
    D = _new(12291)
    D.ComponentDefinition.Parameters.DerivedParameterTables.Add(DCP)
    D.SaveAs(DX_ + r"\DC_Case.iam", False)
    bind(D)
    place("Front", dcp("Front"), grounded=True)
    for n in ("Back", "Hood", "Tray", "D_Screws", "D_Cables", "D_Box"):
        place(n, dcp(n))
        rigid(n, "Front")
    for k, e in (("Leg_L", "win_x - lg_x"), ("Leg_R", "win_x + lg_x")):
        place(k, dcp("Leg"))
        rigid(k, "Front", off=(e, "0 mm", "0 mm"))
    for i in range(-2, 3):
        place(f"Pin_{i + 2}", dcp("PushPin"))
        rigid(f"Pin_{i + 2}", "Front", off=("0 mm", f"{i} ul * bt_p", "0 mm"))
    turn = ((-1, 0, 0), (0, 1, 0), (0, 0, -1))  # the STEP file looks the other way
    place("D_Display", dcp("D_Display"), turn)
    rigid("D_Display", "Front", turn)
    D.Update2(True)
    D.Save2(False)
    return D


def dc_flex(changes, skip):
    """try parameter values: (chk_fail, failing checks, bad constraints, clashes), then put the old values back"""
    IL = app.ApplicationAddIns.ItemById(
        "{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}"
    ).Automation
    d = app.Documents.Open(DCP, True)
    U = d.ComponentDefinition.Parameters.UserParameters
    if "chk_fail" not in {p.Name for p in U}:
        U.AddByExpression("chk_fail", "0 ul", "ul").ExposedAsProperty = True
        IL.AddRule(d, "DesignChecks", RULE.replace("Slim arm", "Display case"))
    old = {k: U.Item(k).Expression for k in changes}
    try:
        for k, e in changes.items():
            U.Item(k).Expression = e
        d.Update()
        IL.RunRule(d, "DesignChecks")
        bad = [
            p.Name
            for p in U
            if p.Name[:4] == "chk_" and p.Name != "chk_fail" and p.Value < -1e-5
        ]
        GD.Update2(True)
        bind(GD)
        return U.Item("chk_fail").Value, bad, sick(), [x[:3] for x in dhit(skip)]
    finally:
        for k, e in old.items():
            U.Item(k).Expression = e
        d.Update()
        IL.RunRule(d, "DesignChecks")
        GD.Update2(True)


def dhit(skip=("D_Box",), D=None):
    """clashes in the case; one of the two display models is left out, because they overlap"""
    out = []
    oc = app.TransientObjects.CreateObjectCollection()
    for o in GD.ComponentDefinition.Occurrences:
        if o.Name.split(":")[0] not in skip:
            oc.Add(o)
    r = GD.ComponentDefinition.AnalyzeInterference(oc)
    known = [
        ("D_Screws", "Front"),
        ("D_Screws", "Hood"),
        ("D_Screws", "D_Box"),
        ("D_Cables", "D_"),
    ]
    for i in range(1, r.Count + 1):
        x = r.Item(i)
        a, b = x.OccurrenceOne.Name, x.OccurrenceTwo.Name
        if x.Volume < 1e-4 or any(
            (p in a and q in b) or (q in a and p in b) for p, q in known
        ):
            continue
        out.append((a, b, round(x.Volume * 1000, 2)))
    return out


def dc_scene():
    """copy of the overview: base box, slim arm and the case on the arm's right; the old block in BS_Box.iam is hidden"""
    D = _new(12291)
    D.ComponentDefinition.Parameters.DerivedParameterTables.Add(DCP)
    D.SaveAs(DX_ + r"\DC_Scene.iam", False)
    bind(D)
    place("Box", BX + r"\BS_Box.iam", grounded=True)
    place("Arm", SD + r"\S_Arm.iam", IDENT, (0, 0, 180.4))
    rigid("Arm", "Box", off=("0 mm", "0 mm", "180.4 mm"))
    q = val(D, "q_lean")
    X = ((0, 1, 0), (-math.cos(q), 0, math.sin(q)), (math.sin(q), 0, math.cos(q)))
    o = [val(D, e) * 10 for e in ("pos_x", "pos_y", "-1 ul * h_t")]
    c = place("Case", DX_ + r"\DC_Case.iam", X, o)
    K = AC.Constraints
    K.AddFlushConstraint(wp(occ["Box"], 2), wp(c, 1), "pos_y")
    K.AddAngleConstraint(wp(occ["Box"], 3), wp(c, 3), "q_lean", 78593)
    pt = px(c, c.Definition.WorkPoints.Item(1))
    K.AddMateConstraint(wp(occ["Box"], 1), pt, "pos_x")
    K.AddMateConstraint(wp(occ["Box"], 3), pt, "-1 ul * h_t")
    D.Update2(True)
    m = c.Transformation
    print(
        "case at", [round(m.Cell(i, 4) * 10, 1) for i in (1, 2, 3)], "wanted", o, sick()
    )
    for x in occ["Box"].SubOccurrences:
        if "D_Display" in x.Name or "D_Screws" in x.Name:
            x.Visible = False
    D.Save2(False)
    return D
