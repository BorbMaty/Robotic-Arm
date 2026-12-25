# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""Parallel-jaw gripper (draft), hardware/arm/slim/gripper_parallel/SG_*. Same frame as j6.py: z = J6 axis from the wrist centre, x = down, y = J5 axis.

One MG996R turns a pinion; pinion - idler - and two sector gears turn the two sides in opposite directions. Each jaw hangs on two equal,
parallel links (sector gear + follower), so it moves on an arc without turning.
Run after base.py and sd.py. S_Params.ipt is only read; all own sizes are in SG_Params.ipt. Do not run j6.py for this: it saves S_Params.ipt.
Tooth outlines are calculated points: after changing teeth, module or the mesh run this script again.
"""

GD = SD + r"\gripper_parallel"
GPR = GD + r"\SG_Params.ipt"
_jd0 = globals().get("_jd0") or jd
jd = lambda j: (
    GD if j == "G" else _jd0(j)
)  # part("G", n, f) and asm("G", n) of sd.py then write SG_*

PG = [
    ("g_open", "83 mm", "opening between the rubber faces, at least 78 + 4"),
    ("g_rub", "1.5 mm", "rubber on each jaw"),
    ("g_L", "31 mm", "link length, pin to pin"),
    ("g_d", "11 mm", "distance of the two links of a jaw"),
    ("g_m", "1 mm", "module"),
    ("n_gi", "20 ul", "teeth of pinion and idler"),
    ("n_go", "24 ul", "teeth of the sector gears"),
    ("g_b", "5 mm", "thickness of gears and links"),
    ("g_w", "7.5 mm", "link width"),
    ("g_cf", "0.2 mm", "side gap of gears and links, each side"),
    ("sv_b1", "10.2 mm", "MG996R, typical, NOT measured: shaft to the near body end"),
    ("sv_b2", "30.5 mm", "shaft to the far body end"),
    ("sv_w", "19.7 mm", "body width"),
    ("sv_h", "37 mm", "body height without the shaft"),
    ("sv_e1", "17.1 mm", "shaft to the near ear end"),
    ("sv_e2", "37.4 mm", "shaft to the far ear end"),
    ("sv_et", "2.5 mm", "ear thickness"),
    ("sv_s1", "14.8 mm", "shaft to the near ear screws"),
    ("sv_s2", "34.7 mm", "shaft to the far ear screws"),
    ("sv_sz", "5 mm", "half distance of the ear screws"),
    ("sv_top", "6.1 mm", "ear front to body top"),
    ("sv_hb", "9.9 mm", "ear front to horn rear"),
    ("sv_ht", "2.2 mm", "horn thickness"),
    ("sv_hr", "9.5 mm", "horn radius"),
    ("gx_e", "-6.6 mm", "front of the servo ears"),
    ("gx_t", "gx_e + sv_top", "body top"),
    ("gx_p", "gx_e + sv_hb + sv_ht", "front of the frame plate"),
    ("gx_g", "gx_p + g_cf", "gear and link layer"),
    ("gx_s", "gx_g + g_b + g_cf", "strap"),
    ("g_ts", "2 mm", "strap thickness"),
    ("gz_p", "z6_t + 3 mm + sv_w / 2 ul + 0.3 mm", "all base pivots"),
    ("g_yi", "n_gi * g_m / 2 ul", "pinion and idler axis"),
    ("g_yo", "g_yi + ( n_gi + n_go ) * g_m / 2 ul", "sector gear axis"),
    ("q_gm", "asin( g_open / 4 ul / g_L )", "half swing"),
    ("q_gtot", "2 ul * q_gm", "swing from closed to open"),
    ("q_gsv", "q_gtot * n_go / n_gi", "servo angle for the whole stroke"),
    ("g_a", "g_yo - g_open / 4 ul", "rubber face to the drive joint"),
    ("g_arc", "g_L * ( 1 ul - cos( q_gm ) )", "jaw moves back by this at both ends"),
    ("gz_j", "gz_p + g_L", "joints at half stroke"),
    ("g_ra", "g_yi + 0.9 ul * g_m", "tip radius of the pinion"),
    ("g_rear", "gz_j - g_arc - gz_p - g_ra - 0.4 mm", "jaw length behind the joints"),
    ("g_nose", "5.5 mm", "jaw length in front of the joints"),
    ("chk_g_open", "g_open - 82 mm", "opening at least 82"),
    (
        "chk_g_tip",
        "L_grip - ( gz_j - g_rear ) - 4 mm",
        "at least 4 of pad behind the grip point",
    ),
    (
        "chk_g_front",
        "gz_j + g_nose - L_grip - 4 mm",
        "at least 4 of pad in front of the grip point",
    ),
    (
        "chk_g_links",
        "g_d * cos( q_gm ) - g_w - 0.4 mm",
        "gap between the two links of a jaw",
    ),
    (
        "chk_g_servo",
        "gz_j - g_arc - g_rear - ( gz_p + sv_w / 2 ul ) - 0.4 mm",
        "jaw rear to the servo",
    ),
    ("chk_g_seat", "gx_p - gx_t - 0.3 mm - 5 mm", "idler pin seat, at least 5"),
    (
        "chk_g_flange",
        "gz_p - ( n_go / 2 ul + 0.9 ul ) * g_m - z6_t",
        "sector gear to the flange face",
    ),
    ("chk_g_swing", "160 deg - q_gsv", "servo angle at most 160"),
    (
        "chk_g_pad",
        "g_a - g_rub - g_w / 2 ul - 0.3 mm - 4 mm",
        "pad thickness, at least 4",
    ),
]


def g_params():
    """own parameter part, linked to the shared one; rule DesignChecks counts failed chk_g_* into chk_gfail (chk_fail is linked in, read-only)"""
    os.makedirs(GD, exist_ok=True)
    if not os.path.exists(GPR):
        d = _new(12290)
        d.ComponentDefinition.Parameters.DerivedParameterTables.Add(SPR)
        d.SaveAs(GPR, False)
        d.Close(True)
    out = params(
        PG + [("chk_gfail", "-1 mm", "number of failed checks, -1 = rule did not run")],
        GPR,
    )
    IL = app.ApplicationAddIns.ItemById("{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}")
    IL.Activate()
    IL = IL.Automation
    d = app.Documents.Open(GPR, True)
    try:
        IL.DeleteRule(d, "DesignChecks")
    except Exception:
        pass
    r = (
        RULE.replace("chk_fail", "chk_gfail")
        .replace('"chk_"', '"chk_g"')
        .replace("Slim arm", "Parallel gripper")
    )
    # an error window would block the MCP server, so an error leaves the counter at -1 instead
    IL.AddRule(d, "DesignChecks", "Try\n" + r + "Catch ex As Exception\nEnd Try\n")
    IL.RunRule(d, "DesignChecks")
    U = d.ComponentDefinition.Parameters.UserParameters
    print(
        "failed checks",
        U.Item("chk_gfail").Value * 10,
        [p.Name for p in U if p.Name[:5] == "chk_g" and p.Value < -1e-5],
    )
    d.Save2(False)
    d.Close(True)
    return out


def g(f):
    """part function that also sees SG_Params.ipt"""

    def h(d):
        d.ComponentDefinition.Parameters.DerivedParameterTables.Add(GPR)
        d.Update()
        f(d)

    return h


def fixed(f):
    """fix every point of a calculated outline, so its sketch is fully constrained"""
    sk = f.Profile.Parent
    for i in range(1, sk.SketchPoints.Count + 1):
        try:
            sk.GeometricConstraints.AddGround(sk.SketchPoints.Item(i))
        except Exception:
            pass  # the projected origin is already fixed
    if sk.ConstraintStatus != 51713:
        print("underconstrained outline", sk.ConstraintStatus)
    return f


def fpoly(d, pts, s0, s1, op=JOIN):
    """calculated outline in the y-z plane"""
    return fixed(poly(d, 1, pts, s0, s1, op))


def gcone(d, *arg):
    """cone() of sd.py with its circle fixed, so the sketch is fully constrained"""
    f = cone(d, *arg)
    sk = f.Profile.Parent
    ci = sk.SketchCircles.Item(1)
    sk.GeometricConstraints.AddGround(ci.CenterSketchPoint)
    sk.DimensionConstraints.AddRadius(
        ci,
        tg.CreatePoint2d(
            ci.CenterSketchPoint.Geometry.X + 1, ci.CenterSketchPoint.Geometry.Y + 1
        ),
    )
    d.Update()
    if sk.ConstraintStatus != 51713:
        print("underconstrained cone", sk.ConstraintStatus)
    return f


def outline(z, first, n):
    """n teeth of a z-tooth gear, module 1, first tooth at angle first (deg); 0.15 mm thinner per tooth for a 0.4 mm nozzle"""
    p = []
    for i in range(n):
        a = math.radians(first + 360 / z * i)
        p += [
            (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))
            for x, y in tooth_(z, 1.0, 0.0, 0.15)
        ]
    return p


GL = ("gx_g", "gx_g + g_b")
CZ = "gz_p"
sy = lambda s, e: e if s > 0 else f"-1 ul * ( {e} )"


def xaxis(d, name, y, z):
    """named work axis parallel to x at y, z"""
    c = d.ComponentDefinition
    a = c.WorkAxes.AddByTwoPlanes(plane(d, 2, y)[0], plane(d, 3, z)[0])
    a.Name = name
    a.Visible = False


def bore(d, y, z, r="2 mm + c_pin"):
    cyl(d, 1, y, z, r, "gx_g - 1 mm", "gx_g + g_b + 1 mm", CUT)


def bar(d):
    """link body from its pivot (origin) to its joint at z = g_L"""
    box(d, 1, "-0.5 ul * g_w", "0.5 ul * g_w", "0 mm", "g_L", *GL)
    for z in ("0 mm", "g_L"):
        cyl(d, 1, "0 mm", z, "0.5 ul * g_w", *GL)


def g_drive(s):
    """sector gear with its link; the teeth point at the middle of the tool"""

    def f(d):
        t = outline(24, 180 - 60, 9) if s > 0 else outline(24, -67.5, 10)
        fpoly(d, t + [(0, 0)], *GL)
        bar(d)
        for z in ("0 mm", "g_L"):
            bore(d, "0 mm", z)
        xaxis(d, "joint", "0 mm", "g_L")

    return f


def g_follow(d):
    bar(d)
    for z in ("0 mm", "g_L"):
        bore(d, "0 mm", z)
    xaxis(d, "joint", "0 mm", "g_L")


def g_pinion(d):
    """bolted to the horn from behind; middle hole for the horn screw"""
    fpoly(d, outline(20, 9, 20), *GL)
    bore(d, "0 mm", "0 mm", "3.2 mm")
    for y, z in (
        ("7 mm", "0 mm"),
        ("-7 mm", "0 mm"),
        ("0 mm", "7 mm"),
        ("0 mm", "-7 mm"),
    ):
        bore(d, y, z, "0.8 mm")


def g_idler(d):
    fpoly(d, outline(20, 0, 20), *GL)
    bore(d, "0 mm", "0 mm", "2.5 mm + c_pin")
    for y, z in (
        ("4 mm", "4 mm"),
        ("-4 mm", "4 mm"),
        ("4 mm", "-4 mm"),
        ("-4 mm", "-4 mm"),
    ):
        bore(d, y, z, "1.4 mm")


def g_base(d):
    """rim and disc on the tool flange, frame plate with servo seat and pivot pins"""
    Z(d, "r6_c", "z6_t - 1.5 mm", "z6_t + 3 mm")
    ZC(d, "26.1 mm", "z6_t - 1.5 mm", "z6_t")
    r = "gx_t + 0.3 mm"
    top = f"{CZ} + 5 mm"
    for y0, y1 in (("-47 mm", "-0.2 mm"), ("sv_b1 + g_yi", "47 mm")):
        box(d, 1, y0, y1, "z6_t + 1 mm", top, r, "gx_p")
    for a, b in (
        ("g_yi + sv_b1 + 0.3 mm", "g_yi + sv_b1 + 8.6 mm"),
        ("g_yi - sv_b2 - 8.4 mm", "g_yi - sv_b2 - 0.3 mm"),
    ):
        box(d, 1, a, b, "z6_t + 1 mm", f"{CZ} + sv_sz + 3 mm", "gx_e", "gx_p")
    for s in (1, -1):
        for y in ("g_yo", "g_yo + g_d"):
            cyl(d, 1, sy(s, y), CZ, "4 mm", "-3 mm", "gx_p")
            cyl(d, 1, sy(s, y), CZ, "2 mm - c_press / 2 ul", "-3 mm", "gx_p", CUT)
        cyl(d, 1, sy(s, "39.5 mm"), f"{CZ} - 6.95 mm", "3 mm", "gx_p - 1 mm", "gx_s")
        cyl(d, 1, sy(s, "39.5 mm"), f"{CZ} - 6.95 mm", "1.25 mm", r, "gx_s", CUT)
        # sector gears sweep past the edge of the disc
        box(
            d,
            1,
            sy(s, "23 mm"),
            sy(s, "30 mm"),
            "z6_t - 2 mm",
            f"{CZ} - 7 mm",
            "gx_p",
            "gx_s + 0.2 mm",
            CUT,
        )
    cyl(d, 1, "-1 ul * g_yi", CZ, "2.5 mm - c_press / 2 ul", r, "gx_p", CUT)
    box(
        d,
        1,
        "-24 mm",
        "24 mm",
        f"{CZ} - g_ra - 0.5 mm",
        f"{CZ} - 7 mm",
        "gx_p",
        "gx_s + 0.2 mm",
        CUT,
    )
    for y in ("g_yi + sv_s1", "g_yi - sv_s2"):
        for z in ("sv_sz", "-1 ul * sv_sz"):
            cyl(d, 1, y, f"{CZ} + {z}", "1.25 mm", "gx_e", "gx_p", CUT)
    fixed(
        sec(d, 11, 24, 44 - 16, 44 + 16, "z6_t", "z6_t + 3 mm", CUT)
    )  # servo plug, same window as the flange
    for a in (130, 200, 320):
        x, y = at("21 mm", f"{a} deg")
        ZC(d, "1.7 mm", "z6_t", "z6_t + 3 mm", x, y)
        gcone(d, x, y, "3.2 mm", "z6_t + 3 mm", "z6_t + 1.3 mm")
    for x, y, q in LIGHT:
        ZC(d, f"{q} mm", "z6_t", "z6_t + 3 mm", f"{x} mm", f"{y} mm")


LIGHT = [
    (-10.5, 0, 6.5),
    (-10.5, -15, 6),
    (-18.5, 6.5, 3.5),
    (14.5, 0, 4),
]  # weight holes in the disc: x, y, radius


def g_strap(d):
    """second bearing for the pivot pins, keeps gears and links in place"""
    x = ("gx_s", "gx_s + g_ts")
    box(d, 1, "-46.5 mm", "46.5 mm", f"{CZ} - 3.5 mm", f"{CZ} + 3.5 mm", *x)
    cyl(d, 1, "g_yi", CZ, "5.5 mm", *x)
    for s in (1, -1):
        box(
            d,
            1,
            sy(s, "36.5 mm"),
            sy(s, "42.5 mm"),
            f"{CZ} - 10 mm",
            f"{CZ} - 3 mm",
            *x,
        )
        cyl(d, 1, sy(s, "39.5 mm"), f"{CZ} - 6.95 mm", "1.7 mm", *x, CUT)
        for y in ("g_yo", "g_yo + g_d"):
            cyl(d, 1, sy(s, y), CZ, "2 mm + c_pin / 2 ul", *x, CUT)
    cyl(d, 1, "g_yi", CZ, "3.3 mm", *x, CUT)
    cyl(d, 1, "-1 ul * g_yi", CZ, "2.5 mm + c_pin / 2 ul", *x, CUT)


def g_jaw(s):
    """jaw, origin on its drive joint; pad towards the middle, the links run in a slot between two cheeks"""

    def f(d):
        Y = lambda a, b: (sy(s, a), sy(s, b))
        pad, out = "g_rub - g_a", "g_d + 3.75 mm"
        box(
            d,
            1,
            *Y(pad, f"{pad} + 4 mm"),
            "-1 ul * g_rear",
            "g_nose",
            "-8 mm",
            "gx_p - 0.1 mm",
        )
        box(d, 1, *Y(pad, out), "-3.75 mm", "g_nose", "-3.4 mm", "gx_p")
        box(
            d,
            1,
            *Y(pad, out),
            "g_w / 2 ul + 0.3 mm",
            "g_nose",
            "-3.4 mm",
            "gx_s + g_ts",
        )
        box(d, 1, *Y(pad, out), "-3.75 mm", "g_nose", "gx_s", "gx_s + g_ts")
        for y in ("0 mm", "g_d"):
            cyl(
                d,
                1,
                sy(s, y),
                "0 mm",
                "2 mm - c_press / 2 ul",
                "-3.4 mm",
                "gx_s + g_ts",
                CUT,
            )

    return f


def g_pad(s):
    """rubber, glued on"""
    return lambda d: box(
        d,
        1,
        sy(s, "-1 ul * g_a"),
        sy(s, "g_rub - g_a"),
        "-1 ul * g_rear",
        "g_nose",
        "-8 mm",
        "gx_p - 0.1 mm",
    )


def g_servo(d):
    """MG996R, typical size, not measured; round horn"""
    z = (f"{CZ} - sv_w / 2 ul", f"{CZ} + sv_w / 2 ul")
    box(d, 1, "g_yi - sv_b2", "g_yi + sv_b1", *z, "gx_t - sv_h", "gx_t")
    box(d, 1, "g_yi - sv_e2", "g_yi + sv_e1", *z, "gx_e - sv_et", "gx_e")
    for y in ("g_yi + sv_s1", "g_yi - sv_s2"):
        for q in ("sv_sz", "-1 ul * sv_sz"):
            cyl(d, 1, y, f"{CZ} + {q}", "2.2 mm", "gx_e - sv_et", "gx_e", CUT)
    cyl(d, 1, "g_yi", CZ, "3 mm", "gx_t", "gx_p - 0.5 mm")
    cyl(d, 1, "g_yi", CZ, "sv_hr", "gx_p - sv_ht", "gx_p")


def g_screws(d):
    """3 M3x8 countersunk in the flange, 4 M3x8 for the servo, 2 M3x8 for the strap"""
    for a in (130, 200, 320):
        x, y = at("21 mm", f"{a} deg")
        cskz(d, x, y, "z6_t + 3 mm", 8, 1)
    for y in ("g_yi + sv_s1", "g_yi - sv_s2"):
        for z in ("sv_sz", "-1 ul * sv_sz"):
            cyl(
                d, 1, y, f"{CZ} + {z}", "2.75 mm", "gx_e - sv_et - 3 mm", "gx_e - sv_et"
            )
            cyl(d, 1, y, f"{CZ} + {z}", "1.5 mm", "gx_e - sv_et", "gx_e - sv_et + 8 mm")
    for s in (1, -1):
        e = "gx_s + g_ts"
        cyl(d, 1, sy(s, "39.5 mm"), f"{CZ} - 6.95 mm", "2.75 mm", e, f"{e} + 3 mm")
        cyl(d, 1, sy(s, "39.5 mm"), f"{CZ} - 6.95 mm", "1.5 mm", f"{e} - 8 mm", e)


JGP = [
    ("Base", g(g_base)),
    ("Strap", g(g_strap)),
    ("Pinion", g(g_pinion)),
    ("Idler", g(g_idler)),
    ("DriveA", g(g_drive(1))),
    ("DriveB", g(g_drive(-1))),
    ("Follower", g(g_follow)),
    ("JawA", g(g_jaw(1))),
    ("JawB", g(g_jaw(-1))),
]
JGB = [
    ("PadA", g(g_pad(1))),
    ("PadB", g(g_pad(-1))),
    ("Servo", g(g_servo)),
    ("Screws", g(g_screws)),
    ("Pin4x16", g(lambda d: cyl(d, 1, "0 mm", "0 mm", "2 mm", "0 mm", "16 mm"))),
    ("Pin5x12", g(lambda d: cyl(d, 1, "0 mm", "0 mm", "2.5 mm", "0 mm", "12 mm"))),
]
FNG = lambda n: GD + f"\\SG_{n}.ipt"


def turnx(k, path, lead, expr, y, z):
    """turning about an axis parallel to x at y, z of the lead (as in j6.py)"""
    place(k, path, IDENT, (0, val(A, y) * 10, val(A, z) * 10))
    L, o = occ[lead], occ[k]
    C.AddFlushConstraint(pwp(L, 1), pwp(o, 1), 0)
    C.AddMateConstraint(wA(o, 1), pwp(L, 2), y)
    C.AddMateConstraint(wA(o, 1), pwp(L, 3), z)
    C.AddAngleConstraint(pwp(L, 2), pwp(o, 2), expr, 78593)


def joint_ax(o):
    return px(o, next(a for a in o.Definition.WorkAxes if a.Name == "joint"))


def g_asm():
    """q_grip = turn of the links from the closed position; the jaws are held by the two links only, so the mechanism itself sets their angle"""
    D = asm("G", "SG_Gripper")
    AC.Parameters.DerivedParameterTables.Add(GPR)
    U = AC.Parameters.UserParameters
    for n, e, c in (
        ("q_grip", "0 deg", "links, 0 = closed, q_gtot = open"),
        ("q_link", "q_grip - q_gm", "link angle to the tool axis"),
        ("q_servo", "q_grip * n_go / n_gi", "servo angle from closed"),
    ):
        U.AddByExpression(n, e, "deg").Comment = c
    fixp("Base", FNG("Base"))
    for n in ("Strap", "Servo", "Screws"):
        fixp(n, FNG(n), "Base")
    t = "q_link * n_go / n_gi"
    turnx("Pinion", FNG("Pinion"), "Base", t, "g_yi", CZ)
    turnx("Idler", FNG("Idler"), "Base", f"-1 ul * {t}", "-1 ul * g_yi", CZ)
    place("PinI", FNG("Pin5x12"), IDENT, (0, -val(A, "g_yi") * 10, val(A, CZ) * 10))
    rigid("PinI", "Base", IDENT, ("gx_t + 0.3 mm", "-1 ul * g_yi", CZ))
    for s, k in ((1, "A"), (-1, "B")):
        q = "-1 ul * q_link" if s > 0 else "q_link"
        turnx(f"Drive{k}", FNG(f"Drive{k}"), "Base", q, sy(s, "g_yo"), CZ)
        turnx(f"Follower{k}", FNG("Follower"), "Base", q, sy(s, "g_yo + g_d"), CZ)
        y = val(A, "g_yo") * 10 + val(A, "g_L") * 10 * math.sin(val(A, "q_link"))
        z = val(A, CZ) * 10 + val(A, "g_L") * 10 * math.cos(val(A, "q_link"))
        J = place(f"Jaw{k}", FNG(f"Jaw{k}"), IDENT, (0, s * y, z))
        C.AddFlushConstraint(pwp(occ["Base"], 1), pwp(J, 1), 0)
        C.AddMateConstraint(wA(J, 1), joint_ax(occ[f"Drive{k}"]), 0)
        C.AddMateConstraint(joint_ax(occ[f"Follower{k}"]), pwp(J, 3), 0)
        fixp(f"Pad{k}", FNG(f"Pad{k}"), f"Jaw{k}")
        for i, e in enumerate(("0 mm", "g_d")):
            for n, lead, a in (
                (f"PinJ{k}{i}", f"Jaw{k}", ("-3.2 mm", sy(s, e), "0 mm")),
                (f"PinB{k}{i}", "Base", ("-3 mm", sy(s, f"g_yo + {e}"), CZ)),
            ):
                place(n, FNG("Pin4x16"), IDENT)
                rigid(n, lead, IDENT, a)
    finish(D)
    return D


IGG = [  # press fits and screws cutting their thread
    ("PinB", "Base"),
    ("PinI", "Base"),
    ("PinJ", "Jaw"),
    ("Screws", "Base"),
]


def g_state(D):
    """measured: opening between the rubber faces, joint z, largest jaw turn in deg"""
    o = {x.Name.split(":")[0]: x for x in D.ComponentDefinition.Occurrences}
    T = {k: o[k].Transformation for k in ("JawA", "JawB")}
    a = o["PadA"].RangeBox.MinPoint.Y - o["PadB"].RangeBox.MaxPoint.Y
    turn = max(
        math.degrees(abs(math.asin(max(-1, min(1, m.Cell(3, 2)))))) for m in T.values()
    )
    return a * 10, T["JawA"].Cell(3, 4) * 10, T["JawB"].Cell(3, 4) * 10, turn


def g_mass(D):
    """grams per occurrence, printed parts solid"""
    out = {}
    for x in D.ComponentDefinition.Occurrences:
        k = x.Name.split(":")[0]
        V = sum(b.Volume(0.001) for b in x.Definition.SurfaceBodies)
        out[k] = round(
            55
            if k == "Servo"
            else V
            * (
                7.85
                if k[:3] == "Pin" and k != "Pinion" or k == "Screws"
                else 1.2
                if k[:3] == "Pad"
                else 1.27
            ),
            2,
        )
    return out


def g_stl():
    """one STL per printed part in stl/, mm, turned into its print position (z up). Followers are printed twice. Returns {part: size in mm}"""
    import struct

    os.makedirs(GD + "\\stl", exist_ok=True)
    turn = {
        "Base": lambda x, y, z: (x, y, z),
        "JawA": lambda x, y, z: (z, x, y),
        "JawB": lambda x, y, z: (x, z, -y),
    }  # everything else lies flat on its gear face
    TO = app.TransientObjects
    T = app.ApplicationAddIns.ItemById("{533E9A98-FC3B-11D4-8E7E-0010B541CD80}")
    T.Activate()
    size = {}

    def setitem(op, k, v):
        """NameValueMap.Value(k) = v, a property with an argument"""
        o = op._oleobj_
        o.Invoke(o.GetIDsOfNames("Value"), 0, 4, 0, k, v)

    for n, _ in JGP:
        fn = GD + "\\stl\\SG_" + n + ".stl"
        d = app.Documents.Open(FNG(n), True)
        cx, op, md = (
            TO.CreateTranslationContext(),
            TO.CreateNameValueMap(),
            TO.CreateDataMedium(),
        )
        cx.Type = 13059  # file
        T.HasSaveCopyAsOptions(d, cx, op)
        for k, v in (
            ("ExportUnits", 5),
            ("Resolution", 0),
            ("OutputFileType", 0),
        ):  # mm, high, binary
            setitem(op, k, v)
        md.FileName = fn
        T.SaveCopyAs(d, cx, op, md)
        d.Close(True)
        f = turn.get(n, lambda x, y, z: (y, z, x))
        b = bytearray(open(fn, "rb").read())
        m = struct.unpack_from("<I", b, 80)[0]
        assert len(b) == 84 + 50 * m, f"{n}: not a binary STL"
        P = []
        for t in range(m):
            q = [
                f(*struct.unpack_from("<3f", b, 84 + 50 * t + 12 * i)) for i in range(4)
            ]
            P += q[1:]
            struct.pack_into("<12f", b, 84 + 50 * t, *[c for v in q for c in v])
        lo = [min(v[i] for v in P) for i in range(3)]
        for t in range(m):  # onto the bed, corner at 0
            for i in range(1, 4):
                o = 84 + 50 * t + 12 * i
                struct.pack_into(
                    "<3f",
                    b,
                    o,
                    *[c - l for c, l in zip(struct.unpack_from("<3f", b, o), lo)],
                )
        open(fn, "wb").write(b)
        size[n] = [round(max(v[i] for v in P) - lo[i], 2) for i in range(3)]
    return size


OLD6 = {
    "GripBase",
    "Servo",
    "FingerPin",
    "FingerA",
    "FingerB",
}  # the present gripper in S6.iam
WRIST = [
    ((90, 0, 0), (0, -1, 0)),
    ((290.2, 0, 0), (1, 0, 0)),
    ((290.2, 0, 0), (0, -1, 0)),
    ((290.2, 0, 0), (1, 0, 0)),
]  # J3 to J6, zero pose


def g_fit():
    """SG_Fit.iam: the arm's parts at the zero pose (referenced, S_Arm.iam is only read) with this gripper on the tool flange.
    Returns the assembly and {joint after which the parts move: occurrences}. The arm parts are grounded copies of that pose, not linked to it."""
    grp = {(r[0], r[1]): r[2] for r in json.load(open(SD + r"\masses.json"))}
    S = app.Documents.Open(SD + r"\S_Arm.iam", False)
    fn = GD + r"\SG_Fit.iam"
    if os.path.exists(fn):
        os.remove(fn)
    D = _new(12291)
    D.SaveAs(fn, False)
    bind(D)
    sets = {}
    for s in S.ComponentDefinition.Occurrences:
        j = int(s.Name[1])
        for x in s.SubOccurrences:
            k = x.Name.split(":")[0]
            if x.Suppressed or (j == 6 and k in OLD6) or k.startswith("Ribbon"):
                continue
            o = AC.Occurrences.Add(x.Definition.Document.FullFileName, x.Transformation)
            o.Name = f"S{j}_{k}"
            o.Grounded = True
            occ[o.Name] = o
            sets.setdefault(grp[j, k], []).append(o)
    gr = AC.Occurrences.Add(
        GD + r"\SG_Gripper.iam", occ["S6_ToolFlange"].Transformation
    )
    gr.Name = "Gripper"
    occ["Gripper"] = gr
    S.Close(True)
    for i in (1, 2, 3):
        C.AddFlushConstraint(pwp(occ["S6_ToolFlange"], i), pwp(gr, i), 0)
    finish(D)
    D.Save2(False)
    return D, sets


def g_sweep(D, sets, poses):
    """hits of the gripper with the arm; poses = (q3, q4, q5, q6) in deg. Not the gripper but its pose relative to each group is moved.
    Leaves the assembly unsaved; close it without saving."""
    gr = occ["Gripper"]
    m0 = occ["S6_ToolFlange"].Transformation
    for c in list(cons()):
        c.Suppressed = True
    out = []
    for q in poses:
        for grp in range(2, 6):
            m = m0.Copy()
            for jn in range(6, grp, -1):
                p, a = WRIST[jn - 3]
                r = tg.CreateMatrix()
                r.SetToRotation(
                    math.radians(q[jn - 3]),
                    tg.CreateVector(*a),
                    tg.CreatePoint(*[v / 10 for v in p]),
                )
                m.TransformBy(r)
            gr.Transformation = m
            a, b = (app.TransientObjects.CreateObjectCollection() for _ in range(2))
            a.Add(gr)
            for x in sets[grp]:
                b.Add(x)
            n = D.ComponentDefinition.AnalyzeInterference(a, b).Count
            if n:
                out.append((q, grp, n))
    return out
