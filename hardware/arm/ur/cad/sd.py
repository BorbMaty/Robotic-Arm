# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""Build library for hardware/arm/ur. Runs inside the Inventor MCP session (needs its sketch helpers cyl, box, poly, patt, place).

Joint frame: z = joint axis. All lengths are Inventor expressions on U_Params.ipt; tooth and disc outlines are calculated points,
so after changing c_tooth or c_mesh run the joint script again (it rebuilds the parts).
"""

import os, sys, json, time, math
import cmath

lins = lambda a, b, n: [a + (b - a) * i / (n - 1) for i in range(n)]
SD = R + r"\ur"
SPR = SD + r"\U_Params.ipt"
OK_ = 11778


def jd(j):
    return SD + rf"\j{j}"


def _new(t):
    d = app.Documents.Add(t, app.FileManager.GetTemplateFile(t, 8962), True)
    d.UnitsOfMeasure.LengthUnits = 11269
    return d


app.SilentOperation = (
    True  # no dialogs while building; the alarm rule still writes chk_fail
)


def params(rows, fn=SPR):
    """add or change user parameters in the shared parameter part; returns {name: mm|deg|ul}"""
    if os.path.exists(fn):
        d = app.Documents.Open(fn, False)
    else:
        d = _new(12290)
        d.SaveAs(fn, False)
    U = d.ComponentDefinition.Parameters.UserParameters
    have = {p.Name for p in U}
    for n, e, c in rows:
        un = (
            "deg"
            if n.startswith("q_") or " deg" in e
            else "ul"
            if n.startswith("n_") or n.startswith("i_")
            else "mm"
        )
        try:
            if n in have:
                U.Item(n).Expression = e
                p = U.Item(n)
            else:
                p = U.AddByExpression(n, e, un)
        except Exception:
            print("BAD PARAM", n, e)
            raise
        if c:
            p.Comment = c
        p.ExposedAsProperty = True
    d.Update()
    d.Save2(False)
    out = {
        p.Name: round(
            math.degrees(p.Value)
            if p.Units == "deg"
            else p.Value * (1 if p.Units == "ul" else 10),
            3,
        )
        for p in [U.Item(i) for i in range(1, U.Count + 1)]
    }
    assert not [r[0] for r in rows if r[0] not in out], (
        "parameters missing in the read-back"
    )
    FIT.update({k: v for k, v in out.items() if k in FIT})
    d.Close(True)
    return out


def part(j, name, fn, quiet=False):
    """build or rebuild hardware/arm/ur/j<j>/U<j>_<name>.ipt"""
    p = jd(j) + rf"\U{j}_{name}.ipt"
    os.makedirs(jd(j), exist_ok=True)
    if os.path.exists(p):
        d = app.Documents.Open(p, True)
        c = d.ComponentDefinition
        while c.Features.Count:
            c.Features.Item(c.Features.Count).Delete(False, False, False)
        while c.Sketches.Count:
            c.Sketches.Item(1).Delete()
        for i in range(c.WorkPlanes.Count, 3, -1):
            c.WorkPlanes.Item(i).Delete()
        D = c.Parameters.DerivedParameterTables
        while D.Count:
            D.Item(1).Delete()
    else:
        d = _new(12290)
        d.SaveAs(p, False)
    d.ComponentDefinition.Parameters.DerivedParameterTables.Add(SPR)
    d.Update()
    try:
        fn(d)
        d.Update()
    except Exception as e:
        print("FAIL", name, repr(e)[:200])
        raise
    bad = [f.Name for f in d.ComponentDefinition.Features if f.HealthStatus != OK_]
    d.Save2(False)
    b = d.ComponentDefinition
    rb = b.RangeBox
    v = sum(x.Volume(0.001) for x in b.SurfaceBodies)
    if not quiet or bad:
        print(
            f"{name:12} {v * 1.27:6.1f} g bodies {b.SurfaceBodies.Count}",
            [
                round(q * 10, 1)
                for q in (
                    rb.MinPoint.X,
                    rb.MinPoint.Y,
                    rb.MinPoint.Z,
                    rb.MaxPoint.X,
                    rb.MaxPoint.Y,
                    rb.MaxPoint.Z,
                )
            ],
            bad or "",
        )
    d.Close(True)


def Z(d, r, s0, s1, op=JOIN, x="0 mm", y="0 mm"):
    return cyl(d, 3, x, y, r, s0, s1, op)


def ZC(d, r, s0, s1, x="0 mm", y="0 mm"):
    return cyl(d, 3, x, y, r, s0, s1, CUT)


def at(r, a):
    return f"( {r} ) * cos( {a} )", f"( {r} ) * sin( {a} )"


def P(d, r, a, rad, s0, s1, n=1, op=CUT):
    """axial cylinder(s) at polar r,a, n equally spaced"""
    x, y = at(r, a)
    f = cyl(d, 3, x, y, rad, s0, s1, op)
    return patt(d, f, n) if n > 1 else f


def cone(d, x, y, rb, s0, s1, op=CUT):
    """45 deg cone, radius rb at s0, shrinking towards s1"""
    w, s, sk, o = _sk(d, 3, s0)
    q = sk.ModelToSketchSpace(tg.CreatePoint(val(d, x), val(d, y), val(d, s0)))
    sk.SketchCircles.AddByCenterRadius(tg.CreatePoint2d(q.X, q.Y), val(d, rb))
    return _tap(d, sk, s, s0, s1, op)


def _tap(d, sk, s, s0, s1, op):
    d.Update()
    E = d.ComponentDefinition.Features.ExtrudeFeatures
    df = E.CreateExtrudeDefinition(sk.Profiles.AddForSolid(), op)
    l = val(d, s1) - val(d, s0)
    df.SetDistanceExtent(abs(l), 20993 if (l > 0) == (s > 0) else 20994)
    df.TaperAngle = -math.pi / 4
    f = E.Add(df)
    sk.Visible = False
    if f.HealthStatus != OK_:
        print("HEALTH cone", f.HealthStatus)
    return f


def sec(d, r0, r1, a0, a1, s0, s1, op=JOIN):
    """annular sector, degrees and mm as plain numbers, z as expressions"""
    n = max(4, int(abs(a1 - a0) / 3))
    A = [math.radians(x) for x in lins(a0, a1, n + 1)]
    k = 1 / math.cos((A[1] - A[0]) / 2) if op == CUT else 1
    p = [(r1 * k * math.cos(a), r1 * k * math.sin(a)) for a in A] + [
        (r0 * math.cos(a), r0 * math.sin(a)) for a in A[::-1]
    ]
    return poly(d, 3, p, s0, s1, op)


def _rad(d, a, r0):
    c = d.ComponentDefinition
    w = c.WorkPlanes.AddByLinePlaneAndAngle(
        c.WorkAxes.Item(3), c.WorkPlanes.Item(1), f"{a} deg"
    )
    w.Visible = False
    d.Update()
    n = w.Plane.Normal
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    t = n.X * ca + n.Y * sa
    if abs(abs(t) - 1) > 1e-6:
        w.Delete()
        w = c.WorkPlanes.AddByLinePlaneAndAngle(
            c.WorkAxes.Item(3), c.WorkPlanes.Item(1), f"{-a} deg"
        )
        w.Visible = False
        d.Update()
        n = w.Plane.Normal
        t = n.X * ca + n.Y * sa
        if abs(abs(t) - 1) > 1e-6:
            print("RADIAL PLANE WRONG", a, t)
    w2 = c.WorkPlanes.AddByPlaneAndOffset(
        w, ("" if t > 0 else "-1 ul * ") + f"( {r0} )"
    )
    w2.Visible = False
    return w2, t, ca, sa


def _dim(d, sk, o, pt, vec, e):
    """tie a sketch point to the projected origin along the model direction vec, by expression"""
    q0 = sk.ModelToSketchSpace(tg.CreatePoint(0, 0, 0))
    q1 = sk.ModelToSketchSpace(tg.CreatePoint(*vec))
    hor = abs(q1.X - q0.X) > abs(q1.Y - q0.Y)
    x = val(d, e)
    if abs(x) < 1e-6:
        (
            sk.GeometricConstraints.AddVerticalAlign
            if hor
            else sk.GeometricConstraints.AddHorizontalAlign
        )(pt, o)
        return
    m = sk.DimensionConstraints.AddTwoPointDistance(
        o,
        pt,
        19201 if hor else 19202,
        tg.CreatePoint2d(pt.Geometry.X + 1, pt.Geometry.Y + 1),
    )
    m.Parameter.Expression = ("" if x > 0 else "-1 ul * ") + f"( {e} )"


def _rext(d, sk, s, r0, r1, op, tag):
    d.Update()
    E = d.ComponentDefinition.Features.ExtrudeFeatures
    df = E.CreateExtrudeDefinition(sk.Profiles.AddForSolid(), op)
    l = val(d, r1) - val(d, r0)
    df.SetDistanceExtent(
        ("" if l > 0 else "-1 ul * ") + f"( ( {r1} ) - ( {r0} ) )",
        20993 if (l > 0) == (s > 0) else 20994,
    )
    f = E.Add(df)
    sk.Visible = False
    if f.HealthStatus != OK_:
        print("HEALTH", tag, f.HealthStatus)
    if sk.ConstraintStatus != 51713:
        print("underconstrained", tag)
    return f


def rad(d, a, z, rr, r0, r1, op=CUT, t=0.0, taper=False):
    """radial cylinder at angle a (deg), height z, tangential offset t mm, from radius r0 to r1"""
    w, s, ca, sa = _rad(d, a, r0)
    c = d.ComponentDefinition
    sk = c.Sketches.Add(w)
    o = sk.AddByProjectingEntity(c.WorkPoints.Item(1))
    R0 = val(d, r0)
    q = sk.ModelToSketchSpace(
        tg.CreatePoint(R0 * ca - t / 10 * sa, R0 * sa + t / 10 * ca, val(d, z))
    )
    ci = sk.SketchCircles.AddByCenterRadius(tg.CreatePoint2d(q.X, q.Y), val(d, rr))
    _dim(d, sk, o, ci.CenterSketchPoint, (0, 0, 1), z)
    _dim(d, sk, o, ci.CenterSketchPoint, (-sa, ca, 0), f"{t:.4f} mm")
    sk.DimensionConstraints.AddDiameter(
        ci, tg.CreatePoint2d(q.X + 3, q.Y + 3)
    ).Parameter.Expression = f"2 ul * ( {rr} )"
    if taper:
        return _tap(d, sk, s, r0, r1, op)
    return _rext(d, sk, s, r0, r1, op, f"rad {a} {z}")


def rcsk(d, a, z, rout, rin, t=0.0):
    """countersunk M3 clearance hole from outside radius rout to rin"""
    rad(d, a, z, "1.7 mm", rin, rout, CUT, t)
    rad(d, a, z, "3.2 mm", rout, f"{rout} - 1.7 mm", CUT, t, True)


def rwin(d, a, t0, t1, z0, z1, r0, r1, op=CUT):
    """rectangular radial block/window, tangential t0..t1 mm"""
    w, s, ca, sa = _rad(d, a, r0)
    c = d.ComponentDefinition
    sk = c.Sketches.Add(w)
    o = sk.AddByProjectingEntity(c.WorkPoints.Item(1))
    R0 = val(d, r0)
    M = lambda t, z: (lambda q: tg.CreatePoint2d(q.X, q.Y))(
        sk.ModelToSketchSpace(
            tg.CreatePoint(R0 * ca - t / 10 * sa, R0 * sa + t / 10 * ca, val(d, z))
        )
    )
    L = sk.SketchLines.AddAsTwoPointRectangle(M(t0, z0), M(t1, z1))
    ep = lambda l, n: (
        lambda ob: W.Dispatch(
            ob.Invoke(ob.GetIDsOfNames(n), 0, DISPATCH_PROPERTYGET, 1)
        )
    )(l._oleobj_)
    for t, z in ((t0, z0), (t1, z1)):
        p = min(
            (
                ep(L.Item(i), n)
                for i in range(1, 5)
                for n in ("StartSketchPoint", "EndSketchPoint")
            ),
            key=lambda x: x.Geometry.DistanceTo(M(t, z)),
        )
        _dim(d, sk, o, p, (0, 0, 1), z)
        _dim(d, sk, o, p, (-sa, ca, 0), f"{t:.4f} mm")
    return _rext(d, sk, s, r0, r1, op, f"rwin {a}")


AL25 = math.radians(25)


def tooth_(z, m, x=0.0, c=0.1, ha=0.9, hd=1.25, n=9):
    """involute tooth outline on angle 0 (25 deg); ring space: c<0, ha=1.25, hd=1.2 (as j3_gears.py)"""
    c = c - 2 * x * m * math.tan(AL25)
    rb = z * m / 2 * math.cos(AL25)
    rr, rt = z * m / 2 - (hd - x) * m, z * m / 2 + (ha + x) * m
    u = []
    for r in [rr - 0.3] + lins(max(rr, rb), rt, n):
        a = math.acos(min(rb / max(r, rb), 1))
        h = (math.pi / 2 * m - c) / (z * m) + math.tan(AL25) - AL25 - (math.tan(a) - a)
        u.append((r * math.cos(h), r * math.sin(h)))
    return [(x, -y) for x, y in u] + u[::-1]


FIT = {"c_tooth": 0.1, "c_mesh": 0.15}


def ext(d, z, m, s0, s1, x=0.0, c=None):
    """external gear"""
    c = FIT["c_tooth"] * (1 if m > 0.7 else 0.5) if c is None else c
    Z(d, f"{z * m / 2 - (1.25 - x) * m} mm", s0, s1)
    patt(d, poly(d, 3, tooth_(z, m, x, c), s0, s1), z)


def int_(d, z, m, s0, s1, x=0.0, c=None, tooth0=True):
    """cut a ring gear into existing material; a tooth (tooth0) or a space sits on angle 0"""
    c = FIT["c_tooth"] if c is None else c
    ZC(d, f"{(z / 2 - 0.9 + x) * m} mm", s0, s1)
    h = math.pi / z * tooth0
    q = tooth_(z, m, x, -c, 1.25, 1.2)
    q = [
        (x * math.cos(h) - y * math.sin(h), x * math.sin(h) + y * math.cos(h))
        for x, y in q
    ]
    patt(d, poly(d, 3, q, s0, s1, CUT), z)


def cyc_pts(Rr, E, Np, rp, c, per=16):
    """disc outline, eccentric towards +x at zero turn, frame on the disc centre; lobe valley/peak by formula"""
    out = []
    for i in range((Np - 1) * per):
        t = 2 * math.pi * i / ((Np - 1) * per)
        e = cmath.exp(1j * t)
        g = cmath.exp(1j * Np * t)
        dv = 1j * Rr * e - 1j * Np * E * g
        q = Rr * e - E * g + 1j * dv / abs(dv) * (rp + c)
        out.append((q.real, q.imag))
    return out


def spl(d, pts, s0, s1, op=JOIN):
    """closed smooth profile through points, as one interpolation spline"""
    w, s, sk, o = _sk(d, 3, s0)
    pv = val(d, s0)
    oc = app.TransientObjects.CreateObjectCollection()
    for u, v in pts:
        q = sk.ModelToSketchSpace(tg.CreatePoint(u / 10, v / 10, pv))
        oc.Add(tg.CreatePoint2d(q.X, q.Y))
    sp = sk.SketchSplines.Add(oc)
    sp.Closed = True
    d.Update()
    E = d.ComponentDefinition.Features.ExtrudeFeatures
    df = E.CreateExtrudeDefinition(sk.Profiles.AddForSolid(), op)
    df.SetDistanceExtent("( " + s1 + " ) - ( " + s0 + " )", 20993 if s > 0 else 20994)
    f = E.Add(df)
    sk.Visible = False
    return f


# ---- hardware bodies (all solid, joint frame)
def sock(d, x, y, z, L, up, k=1.5):
    """M3 socket head, head seat at z, shank towards -up"""
    s = "+" if up > 0 else "-"
    m = "-" if up > 0 else "+"
    a, b = (z, f"{z} {s} 3 mm")
    cyl(d, 3, x, y, "2.75 mm", *((a, b) if up > 0 else (b, a)))
    a, b = (f"{z} {m} {L} mm", z)
    cyl(d, 3, x, y, f"{k} mm", *((a, b) if up > 0 else (b, a)))


def cskz(d, x, y, z, L, up):
    """M3 countersunk, flat top at z"""
    m = "-" if up > 0 else "+"
    cone(d, x, y, "2.9 mm", z, f"{z} {m} 1.6 mm", JOIN)
    a, b = (f"{z} {m} {L} mm", f"{z} {m} 0.5 mm")
    cyl(d, 3, x, y, "1.45 mm", *((a, b) if up > 0 else (b, a)))


def cskr(d, a, z, rout, L, t=0.0):
    rad(d, a, z, "2.9 mm", rout, f"{rout} - 1.6 mm", JOIN, t, True)
    rad(d, a, z, "1.45 mm", f"{rout} - 0.5 mm", f"{rout} - {L} mm", JOIN, t)


def insz(d, x, y, z0, z1):
    cyl(d, 3, x, y, "2 mm", z0, z1)
    cyl(d, 3, x, y, "1.5 mm", z0, z1, CUT)


def motor_(d, zf, L, shaft, boss, w="42.3 mm", flat=None):
    """stepper, face at zf, body behind; D-flat on +x side, starting flat above the face (default: at the boss)"""
    h = f"0.5 ul * {w}"
    q = "-1 ul * " + h
    box(d, 3, q, h, q, h, f"{zf} - {L}", zf)
    Z(d, "27 mm" if w == "42.3 mm" else "23 mm", f"{zf} - {L}", zf, INT)
    Z(d, "11 mm", zf, f"{zf} + {boss}")
    Z(d, "2.5 mm", zf, f"{zf} + {shaft}")
    box(
        d,
        3,
        "1.9 mm",
        "4 mm",
        "-4 mm",
        "4 mm",
        f"{zf} + {flat or boss}",
        f"{zf} + {shaft}",
        CUT,
    )


def dbore(d, s0, s1):
    """bore for the 5 mm D-shaft, +0.05 mm radius"""
    ZC(d, "2.55 mm", s0, s1)
    box(
        d, 3, "1.95 mm", "3 mm", "-1.8 mm", "1.8 mm", s0, s1
    )  # stays inside the root circle of the smallest sun


# ---- assembly
def asm(j, name=None, dirn=None):
    fn = (dirn or jd(j)) + "\\" + (name or f"U{j}") + ".iam"
    for x in list(app.Documents):
        if x.FullFileName.lower() == fn.lower():
            x.Close(True)  # an older build of the same assembly
            break
    d = _new(12291)
    d.ComponentDefinition.Parameters.DerivedParameterTables.Add(SPR)
    d.SaveAs(fn, False)
    bind(d)
    return d


IDENT = ((1, 0, 0), (0, 1, 0), (0, 0, 1))


def fixp(k, path, lead=None, ex=False):
    place(k, path, IDENT, grounded=lead is None)
    if lead:
        [C.AddFlushConstraint(pwp(occ[lead], i), pwp(occ[k], i), 0) for i in (1, 2, 3)]


def turnp(k, path, lead, expr, x=None, y=None, z="0 mm"):
    spin(k, path, lead, expr, x, y, z)


def bad_(D, ign, tol=0.03):
    return [
        x
        for x in clash(D)
        if x[2] > tol
        and not any(
            (a in x[0] and b in x[1]) or (a in x[1] and b in x[0]) for a, b in ign
        )
    ]


def run(D, par, vals, ign):
    U_ = D.ComponentDefinition.Parameters.UserParameters
    out = []
    e0 = U_.Item(par).Expression
    for v in vals:
        U_.Item(par).Expression = f"{v} deg"
        D.Update()
        h = bad_(D, ign)
        if h:
            out.append((round(v, 1), h[:4]))
    U_.Item(par).Expression = e0
    D.Update()
    return out


def ctrl(D, k, add, ign):
    bind(D)
    x = angc(k)
    e = x.Angle.Expression
    x.Angle.Expression = f"( {e} ) + {add}"
    D.Update()
    h = bad_(D, ign)[:3]
    x.Angle.Expression = e
    D.Update()
    return h


def progress(t):
    p = SD + r"\PROGRESS.md"
    new = not os.path.exists(p)
    with open(p, "a", encoding="utf8") as f:
        if new:
            f.write("# Progress, UR3-type arm detail design\n\n")
        f.write(f"- {time.strftime('%Y-%m-%d %H:%M')} {t}\n")


os.makedirs(SD + r"\img", exist_ok=True)


def flipy(k, path, lead, z):
    """second copy of a part, turned half round about the y axis; z = twice its middle height"""
    cols = ((-1, 0, 0), (0, 1, 0), (0, 0, -1))
    place(k, path, cols, (0, 0, val(A, z) * 10))
    rigid(k, lead, cols, ("0 mm", "0 mm", z))


def finish(D, view=True):
    D.Update()
    s = sick()
    if s:
        print("SICK", s[:6])
    if view:
        D.Activate()
        app.ActiveView.DisplayMode = 8708
        app.ActiveView.Fit()


RULE = """' Every chk_* is a margin and must be 0 or more. Runs whenever a parameter here changes.
Dim bad As String = ""
Dim n As Integer = 0
For Each p In ThisDoc.Document.ComponentDefinition.Parameters.UserParameters
    If p.Name.StartsWith("chk_") AndAlso p.Name <> "chk_fail" AndAlso p.Value < -0.00001 Then
        n = n + 1
        bad = bad & vbCrLf & p.Name & ": " & p.Comment
    End If
Next
Parameter("chk_fail") = n
If n > 0 AndAlso Not ThisApplication.SilentOperation Then MessageBox.Show("Design check failed:" & bad, "UR arm")
"""


def alarm():
    """put the rule into U_Params.ipt, run it on every change of a design value"""
    IL = app.ApplicationAddIns.ItemById("{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}")
    IL.Activate()
    IL = IL.Automation
    d = app.Documents.Open(SPR, True)
    U = d.ComponentDefinition.Parameters.UserParameters
    if "chk_fail" not in {p.Name for p in U}:
        U.AddByExpression("chk_fail", "0 ul", "ul").ExposedAsProperty = True
    try:
        IL.DeleteRule(d, "DesignChecks")
    except Exception:
        pass
    IL.AddRule(d, "DesignChecks", RULE)
    IL.RunRule(d, "DesignChecks")
    r = U.Item("chk_fail").Value
    d.Save2(False)
    return IL, r


def flex(changes, D=None, ign=()):
    """try values, read chk_fail and the clashes, put the old values back"""
    IL = app.ApplicationAddIns.ItemById(
        "{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}"
    ).Automation
    d = app.Documents.Open(SPR, True)
    U = d.ComponentDefinition.Parameters.UserParameters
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
        n = U.Item("chk_fail").Value
        h = None
        if D:
            D.Update2(True)
            h = (sick()[:3], bad_(D, ign)[:4])
    finally:
        for k, e in old.items():
            U.Item(k).Expression = e
        d.Update()
        IL.RunRule(d, "DesignChecks")
        if D:
            D.Update2(True)
    return n, bad, h


COLS = (
    ("Motor_", "dark"),
    ("Ribbon", "orange"),
    ("Brg", "steel"),
    ("Screws", "black"),
    ("Pins", "steel"),
    ("PlanetPin", "steel"),
    ("Dowels", "steel"),
    ("AS5600", "blue"),
    ("Magnet", "blue"),
    ("Mux", "blue"),
)
RGB = {
    "dark": (45, 45, 48),
    "orange": (240, 110, 25),
    "steel": (150, 155, 165),
    "black": (20, 20, 20),
    "blue": (50, 60, 220),
    "a": (225, 225, 220),
    "b": (120, 165, 205),
    "c": (235, 200, 110),
    "d": (150, 195, 140),
    "e": (205, 140, 130),
}


def _paint(D, o, key):
    """plain colour, made from a library appearance"""
    a = next((x for x in D.AppearanceAssets if x.DisplayName == "sd_" + key), None)
    if a is None:
        look(D, o, "Smooth - White")
        a = next(
            x for x in D.AppearanceAssets if x.DisplayName == "Smooth - White"
        ).Duplicate("sd_" + key)
        for i in range(1, a.Count + 1):
            v = a.Item(i)
            if v.Name == "plasticvinyl_color":
                try:
                    v.Value = app.TransientObjects.CreateColor(*RGB[key])
                except Exception:
                    pass
    o.Appearance = a


def render(
    D,
    name,
    j,
    step=26,
    order=None,
    tint=None,
    ext=None,
    eye=(260, -200, 150),
    up=(0, -1, 0),
):
    """assembled, half section and exploded pictures from a temporary copy that is never saved"""
    kf = {
        o.Name.split(":")[0]: (o.Definition.Document.FullFileName, o.Transformation)
        for o in D.ComponentDefinition.Occurrences
        if o.Visible
    }
    T_ = app.Documents.Add(12291, app.FileManager.GetTemplateFile(12291, 8962), True)
    TC = T_.ComponentDefinition
    oc = {}
    UI = app.UserInterfaceManager
    UI.UserInteractionDisabled = True
    try:
        for k, (f, m) in kf.items():
            oc[k] = TC.Occurrences.Add(f, m)
            oc[k].Grounded = True
        for k, o in oc.items():
            key = (
                next((c for s, c in COLS if s in k), None)
                or (tint or {}).get(k)
                or "abcde"[sum(map(ord, k.rstrip("0123456789"))) % 5]
            )
            _paint(T_, o, key)
        app.ActiveView.DisplayMode = 8708
        im = jd(j) + r"\img"
        os.makedirs(im, exist_ok=True)
        rb = TC.RangeBox
        c = [(getattr(rb.MinPoint, x) + getattr(rb.MaxPoint, x)) * 5 for x in "XYZ"]
        size = ext or 1.35 * max(
            (getattr(rb.MaxPoint, x) - getattr(rb.MinPoint, x)) * 10 for x in "XYZ"
        )
        e = [c[i] + v for i, v in enumerate(eye)]
        snap(T_, e, c, im + f"\\{name}_assembled.png", size, up=up, w=1200, h=900)
        w = TC.WorkPlanes.Item(1)
        s = TC.Sketches.Add(w)
        q0 = s.ModelToSketchSpace(tg.CreatePoint(0, -20, -20))
        q1 = s.ModelToSketchSpace(tg.CreatePoint(0, 20, 20))
        s.SketchLines.AddAsTwoPointRectangle(
            tg.CreatePoint2d(q0.X, q0.Y), tg.CreatePoint2d(q1.X, q1.Y)
        )
        E = TC.Features.ExtrudeFeatures
        df = E.CreateExtrudeDefinition(s.Profiles.AddForSolid(), CUT)
        df.SetThroughAllExtent(20993 if w.Plane.Normal.X > 0 else 20994)
        cut = E.Add(df)
        w.Visible = False
        snap(
            T_,
            (c[0] + 300, c[1], c[2]),
            c,
            im + f"\\{name}_section.png",
            size,
            up=(0, 0, 1) if up[0] else up,
            w=1200,
            h=900,
        )
        cut.Delete()
        while TC.Sketches.Count:
            TC.Sketches.Item(1).Delete()
        if order:
            z = 0
            for i, grp in enumerate(order):
                for k in grp:
                    if k in oc:
                        o = oc[k]
                        o.Grounded = False
                        m = o.Transformation
                        v = m.Translation
                        v.Z = v.Z + i * step / 10
                        m.SetTranslation(v)
                        o.SetTransformWithoutConstraints(m)
                        o.Grounded = True
            left = [k for k in oc if not any(k in g for g in order)]
            if left:
                print("not in the exploded order", left)
            T_.Update()
            rb = TC.RangeBox
            c = [(getattr(rb.MinPoint, x) + getattr(rb.MaxPoint, x)) * 5 for x in "XYZ"]
            L_ = (rb.MaxPoint.Z - rb.MinPoint.Z) * 10
            snap(
                T_,
                (c[0] + 300, c[1] - 170, c[2] + 120),
                c,
                im + f"\\{name}_exploded.png",
                L_ * 1.25,
                up=(0, 1, 0),
                w=1800,
                h=700,
            )
    finally:
        UI.UserInteractionDisabled = False
        T_.Close(True)
    D.Activate()


BUY = {
    "Motor_C003": 280,
    "Motor_C004": 218,
    "Motor_C005": 129,
    "Motor_N14": 140,
    "Brg6800": 5,
    "Brg6801": 6,
    "Brg6803": 11,
    "Brg6804": 18,
    "Brg6806": 26,
    "Brg6808": 33,
    "Brg6809": 40,
    "Brg6810": 52,
    "Brg6811": 83,
    "AS5600": 3,
    "Magnet": 0.2,
    "Servo": 55,
    "Mux": 3,
    "PlugLink": 8,
    "Belt": 3,
}  # g; motors as in slim_loads.py, bearings catalogue values
ELB = lambda x, y, z: (x, z, -y)  # joint frame of J2 and J3 -> arm axes
BASE = lambda x, y, z: (x, y, z)  # J1
ROLL = lambda x, y, z: (z, y, -x)  # J4: z along the forearm, x down


def masses(D, j, off, turning, own, nxt, axes=ELB):
    """append [joint, name, group, x,y,z in arm axes at the zero pose, grams] to masses.json; group = joint after which the part moves"""
    p = SD + r"\masses.json"
    T_ = json.load(open(p)) if os.path.exists(p) else []
    T_ = [r for r in T_ if r[0] != j]
    for o in D.ComponentDefinition.Occurrences:
        f = o.Definition.Document.FullFileName.split("\\")[-1][:-4].split("_", 1)[1]
        k = o.Name.split(":")[0]
        V = sum(b.Volume(0.001) for b in o.Definition.SurfaceBodies)
        g = o.MassProperties.CenterOfMass
        m = BUY.get(f) or V * (
            7.85
            if any(s in f for s in ("Pin", "Dowel", "Screws")) and "Pinion" not in f
            else 2.5
            if "Ribbon" in f
            else 1.27
        )
        T_.append(
            [
                j,
                k,
                nxt if k in turning else own,
                *(round(v * 10 + w, 1) for v, w in zip(axes(g.X, g.Y, g.Z), off)),
                round(m, 1),
            ]
        )
    json.dump(T_, open(p, "w"), indent=0)
    return sum(r[6] for r in T_ if r[0] == j)
