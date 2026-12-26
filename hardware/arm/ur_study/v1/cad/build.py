# ruff: noqa - build script for the Inventor MCP session, not an importable module
"""UR3-type layout study: makes US_Params, US_Pose, the link and box parts, US_Arm.iam and the pictures from ../shapes.py.

Run inside the Inventor MCP session after base.py and sd.py of hardware/arm/slim/cad (they give cyl, box, params, pwp ...), then call build_all().
"""

import importlib, sys

UD = R + r"\ur_study"
UPR, UPO = UD + r"\US_Params.ipt", UD + r"\US_Pose.ipt"
sys.path.insert(0, UD) if UD not in sys.path else None
import shapes

importlib.reload(shapes)
RGB.update(
    {
        "white": (232, 232, 228),
        "purple": (112, 60, 160),
        "grey": (150, 155, 165),
        "orange": (240, 110, 25),
    }
)
BLACK = {"black": (22, 22, 24), "blue": (50, 60, 200)}
RGB.update(BLACK)


def appear(d, key):
    """plain colour as an appearance asset of document d"""
    a = next((x for x in d.AppearanceAssets if x.DisplayName == "us_" + key), None)
    if a is None:
        base = next(
            (x for x in d.AppearanceAssets if x.DisplayName == "Smooth - White"), None
        )
        if base is None:
            lib = [
                l
                for l in app.AssetLibraries
                if l.DisplayName.startswith("Autodesk Appearance")
            ][0]
            base = next(
                x for x in lib.AppearanceAssets if x.DisplayName == "Smooth - White"
            ).CopyTo(d)
        a = base.Duplicate("us_" + key)
        for i in range(1, a.Count + 1):
            if a.Item(i).Name == "plasticvinyl_color":
                a.Item(i).Value = app.TransientObjects.CreateColor(*RGB[key])
    return a


def cone_(d, ra, rb, z0, z1):
    """foot: full revolve of a dimensioned half section"""
    c = d.ComponentDefinition
    sk = c.Sketches.Add(c.WorkPlanes.Item(2))
    o = sk.AddByProjectingEntity(c.WorkPoints.Item(1))
    M = lambda x, z: (lambda q: tg.CreatePoint2d(q.X, q.Y))(
        sk.ModelToSketchSpace(tg.CreatePoint(val(d, x), 0, val(d, z)))
    )
    pts = [("0 mm", z0), (ra, z0), (rb, z1), ("0 mm", z1)]
    sp = [sk.SketchPoints.Add(M(*p), False) for p in pts]
    ls = [sk.SketchLines.AddByTwoPoints(sp[i], sp[(i + 1) % 4]) for i in range(4)]
    for p, (x, z) in zip(sp, pts):
        pin(d, sk, p, o, None, 2, x, z, None)
    d.Update()
    f = c.Features.RevolveFeatures.AddFull(sk.Profiles.AddForSolid(), ls[3], JOIN)
    sk.Visible = False
    return f


def round_end(d, f, ax, s, r):
    """fillet the outer circle edge of cylinder feature f that lies at height s on axis ax"""
    x = val(d, s)
    ec = app.TransientObjects.CreateEdgeCollection()
    for fc in f.Faces:
        for e in fc.Edges:
            if e.GeometryType == 5124:  # circle
                g = e.Geometry
                if abs((g.Center.X, g.Center.Y, g.Center.Z)[ax - 1] - x) < 1e-5:
                    ec.Add(e)
                    break
        if ec.Count:
            break
    return d.ComponentDefinition.Features.FilletFeatures.AddSimple(ec, r)


def shape_part(name, rows, cuts=None):
    """build or rebuild US_<name>.ipt from a shape list; every primitive is one feature with its own colour"""
    p = UD + rf"\US_{name}.ipt"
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
    d.ComponentDefinition.Parameters.DerivedParameterTables.Add(UPR)
    d.Update()
    for r in rows:
        fs = []
        if r[0] == "cyl":
            _, col, ax, u, v, rad_, s0, s1, end, f = r
            fs.append(cyl(d, ax, u, v, rad_, s0, s1))
            if end:
                fs.append(round_end(d, fs[0], ax, s0 if end == "s0" else s1, f))
        elif r[0] == "box":
            col = r[1]
            fs.append(box(d, 3, *r[2:]))
        else:
            col = r[1]
            fs.append(cone_(d, *r[2:]))
        for f in fs:
            f.Appearance = appear(d, col)
    if cuts:
        cuts(d)
    d.Update()
    c = d.ComponentDefinition
    bad = [f.Name for f in c.Features if f.HealthStatus != OK_]
    rb = c.RangeBox
    print(
        f"{name:12} bodies {c.SurfaceBodies.Count}",
        [
            round(getattr(q, a) * 10, 1)
            for q in (rb.MinPoint, rb.MaxPoint)
            for a in "XYZ"
        ],
        bad or "",
    )
    d.Save2(False)
    d.Close(True)


def cut_tray(d):
    """openings as in base_slim: inlet, PSU exhaust, plugs, SD card, air slots, 24 V gate and cable ways in the ribs"""
    hw, bi = "box_hw", "bx_i"
    box(
        d,
        2,
        "inlet_x - 23.35 mm",
        "inlet_x + 23.35 mm",
        "inlet_z - 13.5 mm",
        "inlet_z + 13.5 mm",
        bi,
        hw,
        CUT,
    )
    for i in range(
        19
    ):  # exhaust of the PSU, at the back only; two slots fall away behind the rear post
        y = -95.7 + 7 * i
        if not -60.5 < y < -44:
            box(
                d,
                1,
                f"{y} mm",
                f"{y + 3} mm",
                "floor_t",
                "48 mm",
                f"-1 ul * {hw}",
                f"-1 ul * {bi}",
                CUT,
            )
    for i in range(6):  # air out for the electronics, front and left
        box(
            d,
            1,
            f"{-18 + 7 * i} mm",
            f"{-15 + 7 * i} mm",
            "20 mm",
            "60 mm",
            bi,
            hw,
            CUT,
        )
        box(d, 2, f"{60 + 7 * i} mm", f"{63 + 7 * i} mm", "20 mm", "60 mm", bi, hw, CUT)
    for x, w, h in (
        (11.2, 11.8, 7.7),
        (26, 13.3, 10.2),
    ):  # USB-C and HDMI at the arm's right
        box(
            d,
            2,
            f"pi_x0 + {x - w / 2} mm",
            f"pi_x0 + {x + w / 2} mm",
            f"z_pi + {3.1 - h / 2} mm",
            f"z_pi + {3.1 + h / 2} mm",
            f"-1 ul * {hw}",
            f"-1 ul * {bi}",
            CUT,
        )
    box(
        d, 1, "100 mm", "110 mm", "53.5 mm", "68 mm", "mw_x0", "mw_x0 + mw_t", CUT
    )  # 24 V, closed by a gate as in base_slim
    for y0 in ("rib_y", "-1 ul * rib_y - rib_t"):  # cables between the three bays
        box(d, 2, "15 mm", "40 mm", "40 mm", "60 mm", y0, f"{y0} + rib_t", CUT)


def cut_lid(name):
    """lids leave out the bridge plate; the PSU lid has the fan grille, the front lid the driver fan"""

    def f(d):
        cyl(d, 3, "0 mm", "0 mm", "br_r + 0.5 mm", "box_h - lid_t", "box_h", CUT)
        if name == "B_LidPSU":
            for i in range(-4, 5):
                h = math.sqrt(28.8**2 - (i * 6) ** 2)
                box(
                    d,
                    3,
                    f"fan_px + {i * 6 - 1.5} mm",
                    f"fan_px + {i * 6 + 1.5} mm",
                    f"fan_py - {h:.2f} mm",
                    f"fan_py + {h:.2f} mm",
                    "box_h - lid_t",
                    "box_h",
                    CUT,
                )
        if name == "B_LidFront":
            for i in range(-3, 4):
                h = math.sqrt(18.5**2 - (abs(i) * 5 + 1.75) ** 2)
                box(
                    d,
                    3,
                    f"{102 + i * 5 - 1.75} mm",
                    f"{102 + i * 5 + 1.75} mm",
                    f"{45 - h:.2f} mm",
                    f"{45 + h:.2f} mm",
                    "box_h - lid_t",
                    "box_h",
                    CUT,
                )

    return f


def cut_bridge(d):
    """hole for the arm's wires, foot to box"""
    cyl(d, 3, "32 mm", "0 mm", "13 mm", "box_h - br_t", "box_h", CUT)


def revolve_joint(ch, par, ax, sense, org, expr):
    """child turns about its own axis ax; its origin sits at org (parent frame, expressions) and the angle comes from expr"""
    i, j = {1: (2, 3), 2: (3, 1), 3: (1, 2)}[ax]
    pa, cb = occ[par], occ[ch]
    # flush for all three origin planes would fix the turn, so the two along the axis are point-on-plane ties
    C.AddFlushConstraint(pwp(pa, ax), pwp(cb, ax), org[ax - 1])
    for k in (i, j):
        C.AddMateConstraint(
            pwp(pa, k), px(cb, cb.Definition.WorkAxes.Item(ax)), org[k - 1]
        )
    a = C.AddAngleConstraint(
        pwp(pa, i),
        pwp(cb, i),
        f"{sense} ul * ( {expr} )",
        78595,
        px(pa, pa.Definition.WorkAxes.Item(ax)),
    )
    a.Name = "Angle_" + expr


def pose(q):
    """set q1..q6 in deg in US_Pose.ipt and update the open assembly"""
    d = app.Documents.Open(UPO, False)
    U = d.ComponentDefinition.Parameters.UserParameters
    for i, a in enumerate(q, 1):
        U.Item(f"q{i}").Expression = f"{a} deg"
    d.Update()
    d.Save2(False)


def arm_asm():
    """US_Arm.iam: box fixed, links on joints; every offset is a parameter"""
    fn = UD + r"\US_Arm.iam"
    if os.path.exists(fn):
        d = app.Documents.Open(fn, True)
        c = d.ComponentDefinition
        for x in list(c.Occurrences):
            x.Delete()
        T = c.Parameters.DerivedParameterTables
        while T.Count:
            T.Item(1).Delete()
    else:
        d = _new(12291)
        d.SaveAs(fn, False)
    for t in (UPR, UPO):
        d.ComponentDefinition.Parameters.DerivedParameterTables.Add(t)
    bind(d)
    V = shapes.values()
    f = lambda n: UD + rf"\US_{n}.ipt"
    names = list(shapes.BOXPARTS) + list(shapes.LIDS)
    place("L0_Foot", f("L0_Foot"), grounded=True)
    for n in names:
        fixp(n, f(n), "L0_Foot")
    at_ = {"L0_Foot": (0, 0, 0)}
    for i, (n, (par, ax, sense, org)) in enumerate(shapes.JOINTS.items(), 1):
        at_[n] = tuple(a + shapes.num(e, V) for a, e in zip(at_[par], org))
        place(n, f(n), IDM, at_[n])
        revolve_joint(n, par, ax, sense, org, f"q{i}")
    finish(d)
    d.Save2(False)
    return d


def build_all():
    params(shapes.PARAMS, UPR)
    if not os.path.exists(UPO):
        params(
            [
                (f"q{i}", "0 deg", f"J{i} angle, zero = arm level along +X")
                for i in range(1, 7)
            ],
            UPO,
        )
    for n, r in shapes.LINKS.items():
        shape_part(n, r)
    for n, r in shapes.BOXPARTS.items():
        shape_part(n, r, {"B_Tray": cut_tray, "B_Bridge": cut_bridge}.get(n))
    for n, (r, _) in shapes.LIDS.items():
        shape_part(n, [r], cut_lid(n))


# ---- checks in CAD
CHECK = [  # pose in deg, must it collide?
    ((0, 0, 0, 0, 0, 0), False),
    ((0, 90, 0, -90, 90, 0), False),
    ((0, 60, -100, -50, 0, 0), False),
    ((130, 45, -80, -55, 0, 90), False),
    ((-70, 120, 60, -100, 60, 30), False),
    ((45, 0, -40, -50, 0, 0), False),
    ((20, 150, 80, -30, 100, 0), None),  # just touches the box
    ((0, 90, 170, 0, 0, 0), True),
    ((0, -60, 0, 0, 0, 0), None),  # table only: the table is not in the assembly
    ((0, 90, 0, 90, -90, 0), True),
    ((0, 150, 110, 10, 0, 0), True),
    ((0, 0, 0, 60, 0, 0), True),
]


def check_cad(D):
    """put every pose of CHECK into the CAD and write link positions and clashes to cad_check.json; `study.py` compares them (no numpy here)"""
    out = []
    for q, must in CHECK:
        pose(q)
        D.Update2(True)
        T = {
            n: [
                [
                    occ[n].Transformation.Cell(i, j) * (10 if j == 4 else 1)
                    for j in (1, 2, 3, 4)
                ]
                for i in (1, 2, 3)
            ]
            for n in shapes.LINKS
        }
        h = [x for x in clash(D) if x[2] > 0.5]
        out.append({"q": q, "must": must, "T": T, "clash": h, "sick": len(sick())})
        print(q, must, h[:4])
    pose((0, 0, 0, 0, 0, 0))
    D.Update2(True)
    json.dump(out, open(UD + r"\cad_check.json", "w"), indent=0)


# ---- pictures
def shot(D, name, eye, tgt, ext, w=1400, h=1050, up=(0, 0, 1)):
    """parallel view; eye is the viewing direction from the target, mm"""
    app.ActiveView.DisplayMode = 8708
    snap(
        D,
        tuple(a + b * 5 for a, b in zip(tgt, eye)),
        tgt,
        UD + rf"\img\{name}.png",
        ext,
        up=up,
        w=w,
        h=h,
    )


def compare_scene():
    """US_Compare.iam: this study beside the present slim arm on its box, both level. The slim files are only referenced, never saved."""
    fn = UD + r"\US_Compare.iam"
    d = app.Documents.Open(fn, True) if os.path.exists(fn) else _new(12291)
    c = d.ComponentDefinition
    while c.Occurrences.Count:
        c.Occurrences.Item(1).Delete()
    bind(d)
    place("UR", UD + r"\US_Arm.iam", grounded=True)
    place(
        "Slim", SD + r"\S_Arm.iam", IDM, (0, 480, 180.4), True
    )  # its origin is the shoulder, 180.4 mm above the table
    place(
        "SlimBox",
        R.replace(r"\arm", r"\base_slim") + r"\BS_Box.iam",
        IDM,
        (0, 480, 0),
        True,
    )
    for o in occ[
        "SlimBox"
    ].SubOccurrences:  # only the box itself, not the stand-ins for display and cables
        if "D_Display" in o.Name:
            o.Visible = False
    d.Update()
    if d.FullFileName:
        d.Save2(False)
    else:
        d.SaveAs(fn, False)
    return d


def pictures(D):
    """all pictures of img/; D is the open US_Arm.iam, which ends at the zero pose"""
    D.Activate()
    bind(D)
    pose((0, 90, 0, -90, 90, 0))
    D.Update2(True)
    shot(D, "upright", (-1000, 650, 330), (0, 60, 215), 560, 1000, 1300)
    for n in shapes.LIDS:
        occ[n].Visible = False
    shot(D, "box_open", (520, -420, 900), (0, 20, 170), 700)
    for n in list(shapes.LINKS)[1:]:
        occ[n].Visible = False
    shot(D, "box_open_top", (0, -1, 1000), (0, 0, 40), 330, 1300, 1200, (0, 1, 0))
    for o in occ.values():
        o.Visible = True
    pose((0, 60, -100, -50, 0, 0))
    D.Update2(True)
    shot(D, "arm_bent", (900, 900, 500), (60, 30, 140), 520)
    pose((0, 0, 0, 0, 0, 0))
    D.Update2(True)
    shot(D, "arm_level", (700, -1000, 600), (70, 30, 120), 540)
    D.Save2(True)
    E = compare_scene()
    shot(E, "compare", (1000, -250, 520), (20, 250, 150), 960, 1600, 1000)
