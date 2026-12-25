# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""Basic sketch, constraint and picture helpers for the scripts in this folder. Lengths are Inventor expressions, API units are cm.

Run order inside the Inventor MCP session (it provides app and tg): this file, sd.py, j2.py, link.py, j3.py, j1.py, j4.py, j5.py, j6.py, arm.py.
"""

import math
import os
import win32com.client as W

JOIN, CUT, INT = 20481, 20482, 20483
DISPATCH_PROPERTYGET = 2
occ = {}
IDM = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
R = (
    globals().get("R") or r"C:\Work\Personal_Projects\Robotic-Arm\hardware\arm"
)  # shortcut: this machine's path, set R first on another one


def val(d, e):
    try:
        return d.UnitsOfMeasure.GetValueFromExpression(e, "cm")
    except Exception:
        return d.UnitsOfMeasure.GetValueFromExpression(e, "rad")


def coords(ax, p, u, v):
    return {1: (p, u, v), 2: (u, p, v), 3: (u, v, p)}[ax]


def plane(d, ax, e):
    c = d.ComponentDefinition
    base = c.WorkPlanes.Item(ax)
    n = base.Plane.Normal
    s = [n.X, n.Y, n.Z][ax - 1]
    w = c.WorkPlanes.AddByPlaneAndOffset(
        base, ("" if s > 0 else "-1 ul * ") + "( " + e + " )"
    )
    w.Visible = False
    return w, s


def pin(d, sk, pt, o, m, ax, ue, ve, p):
    """dimension point pt to projected origin; ue along first in-plane model axis, ve second"""
    g = sk.GeometricConstraints
    D_ = sk.DimensionConstraints
    for k, e in ((0, ue), (1, ve)):
        x = val(d, e)
        a = coords(ax, 0, 1, 0) if k == 0 else coords(ax, 0, 0, 1)
        q0 = sk.ModelToSketchSpace(tg.CreatePoint(0, 0, 0))
        q1 = sk.ModelToSketchSpace(tg.CreatePoint(*a))
        horiz = abs(q1.X - q0.X) > abs(q1.Y - q0.Y)
        if abs(x) < 1e-6:
            (g.AddVerticalAlign if horiz else g.AddHorizontalAlign)(pt, o)
        else:
            t = tg.CreatePoint2d(pt.Geometry.X + 1, pt.Geometry.Y + 1)
            dm = D_.AddTwoPointDistance(o, pt, 19201 if horiz else 19202, t)
            dm.Parameter.Expression = ("" if x > 0 else "-1 ul * ") + "( " + e + " )"


def _ext(d, sk, ax, sgn, s0, s1, op):
    d.Update()
    c = d.ComponentDefinition
    pr = sk.Profiles.AddForSolid()
    E = c.Features.ExtrudeFeatures
    df = E.CreateExtrudeDefinition(pr, op)
    l = val(d, s1) - val(d, s0)
    df.SetDistanceExtent(
        ("" if l > 0 else "-1 ul * ") + "( ( " + s1 + " ) - ( " + s0 + " ) )",
        20993 if (l > 0) == (sgn > 0) else 20994,
    )
    f = E.Add(df)
    sk.Visible = False
    if f.HealthStatus != 11778:
        print("HEALTH", f.Name, f.HealthStatus)
    if sk.ConstraintStatus != 51713:
        print("underconstrained", f.Name, sk.ConstraintStatus)
    return f


def _sk(d, ax, s0):
    w, s = plane(d, ax, s0)
    c = d.ComponentDefinition
    sk = c.Sketches.Add(w)
    o = sk.AddByProjectingEntity(c.WorkPoints.Item(1))
    return w, s, sk, o


def cyl(d, ax, u, v, r, s0, s1, op=JOIN):
    w, s, sk, o = _sk(d, ax, s0)
    pv = val(d, s0)
    q = sk.ModelToSketchSpace(tg.CreatePoint(*coords(ax, pv, val(d, u), val(d, v))))
    ci = sk.SketchCircles.AddByCenterRadius(tg.CreatePoint2d(q.X, q.Y), val(d, r))
    pin(d, sk, ci.CenterSketchPoint, o, None, ax, u, v, pv)
    dm = sk.DimensionConstraints.AddDiameter(ci, tg.CreatePoint2d(q.X + 3, q.Y + 3))
    dm.Parameter.Expression = "2 ul * ( " + r + " )"
    return _ext(d, sk, ax, s, s0, s1, op)


def box(d, ax, u0, u1, v0, v1, s0, s1, op=JOIN):
    w, s, sk, o = _sk(d, ax, s0)
    pv = val(d, s0)
    P = lambda a, b: (lambda q: tg.CreatePoint2d(q.X, q.Y))(
        sk.ModelToSketchSpace(tg.CreatePoint(*coords(ax, pv, val(d, a), val(d, b))))
    )
    L = sk.SketchLines.AddAsTwoPointRectangle(P(u0, v0), P(u1, v1))

    def near(p):
        b = None
        for i in range(1, 5):
            for n in ("StartSketchPoint", "EndSketchPoint"):
                l = L.Item(i)
                ob = l._oleobj_
                q = W.Dispatch(
                    ob.Invoke(ob.GetIDsOfNames(n), 0, DISPATCH_PROPERTYGET, 1)
                )
                if q.Geometry.DistanceTo(p) < 1e-5:
                    b = q
        return b

    pin(d, sk, near(P(u0, v0)), o, None, ax, u0, v0, pv)
    pin(d, sk, near(P(u1, v1)), o, None, ax, u1, v1, pv)
    return _ext(d, sk, ax, s, s0, s1, op)


def poly(d, ax, pts, s0, s1, op=JOIN):
    w, s, sk, o = _sk(d, ax, s0)
    pv = val(d, s0)
    P = []
    for u, v in pts:
        q = sk.ModelToSketchSpace(tg.CreatePoint(*coords(ax, pv, u / 10, v / 10)))
        P.append(tg.CreatePoint2d(q.X, q.Y))
    L = sk.SketchLines
    first = L.AddByTwoPoints(P[0], P[1])
    prev = first
    ep = lambda l, n: (
        lambda ob: W.Dispatch(
            ob.Invoke(ob.GetIDsOfNames(n), 0, DISPATCH_PROPERTYGET, 1)
        )
    )(l._oleobj_)
    for p in P[2:]:
        prev = L.AddByTwoPoints(ep(prev, "EndSketchPoint"), p)
    L.AddByTwoPoints(ep(prev, "EndSketchPoint"), ep(first, "StartSketchPoint"))
    d.Update()
    c = d.ComponentDefinition
    E = c.Features.ExtrudeFeatures
    df = E.CreateExtrudeDefinition(sk.Profiles.AddForSolid(), op)
    df.SetDistanceExtent("( " + s1 + " ) - ( " + s0 + " )", 20993 if s > 0 else 20994)
    f = E.Add(df)
    sk.Visible = False
    if f.HealthStatus != 11778:
        print("HEALTH poly", f.HealthStatus)
    return f


def patt(d, f, n):
    c = d.ComponentDefinition
    oc = app.TransientObjects.CreateObjectCollection()
    for x in f if isinstance(f, list) else [f]:
        oc.Add(x)
    P_ = c.Features.CircularPatternFeatures
    df = P_.CreateDefinition(oc, c.WorkAxes.Item(3), True, n, "360 deg", True)
    df.ComputeType = 47361
    q = P_.AddByDefinition(df)
    if q.HealthStatus != 11778:
        print("HEALTH pattern", q.HealthStatus)
    return q


def px(o, obj):
    r = o.CreateGeometryProxy(obj)
    return r[1] if isinstance(r, tuple) else r


def pwp(o, i):
    return px(o, o.Definition.WorkPlanes.Item(i))


def wp(oc, i):
    r = oc.CreateGeometryProxy(oc.Definition.WorkPlanes.Item(i))
    return r[1] if isinstance(r, tuple) else r


def wA(oc, i):
    r = oc.CreateGeometryProxy(oc.Definition.WorkAxes.Item(i))
    return r[1] if isinstance(r, tuple) else r


def cons():
    return [AC.Constraints.Item(i) for i in range(1, AC.Constraints.Count + 1)]


def sick():
    return [(x.Name, x.HealthStatus) for x in cons() if x.HealthStatus != 11778]


def angc(k):
    for x in cons():
        if "Angle" in x.Name and k in (
            x.OccurrenceOne.Name.split(":")[0],
            x.OccurrenceTwo.Name.split(":")[0],
        ):
            return x


def place(key, path, cols=IDM, o=(0, 0, 0), grounded=False):
    m = tg.CreateMatrix()
    m.SetCoordinateSystem(
        tg.CreatePoint(*[v / 10 for v in o]), *[tg.CreateVector(*c) for c in cols]
    )
    oc = AC.Occurrences.Add(path, m)
    oc.Name = key
    oc.Grounded = grounded
    occ[key] = oc
    return oc


def rigid(b, a, cols=IDM, off=("0 mm", "0 mm", "0 mm")):
    """tie b to a: b's plane j lies on a's plane k (cols[j] = b axis j in a's frame), off[k] = b origin along a axis k"""
    for j in range(3):
        k = max(range(3), key=lambda i: abs(cols[j][i]))
        s = cols[j][k]
        e = off[k]
        pa, pb = wp(occ[a], k + 1), wp(occ[b], j + 1)
        if s > 0:
            AC.Constraints.AddFlushConstraint(pa, pb, e)
        else:
            AC.Constraints.AddMateConstraint(pa, pb, e)


def axpl(k, lead, i, e):
    """k's Z axis at signed distance e from the lead's origin plane i"""
    c = C.AddMateConstraint(pwp(occ[lead], i), wA(occ[k], 3), e)
    return c


def spin(k, path, lead, expr, x=None, y=None, z="0 mm"):
    """part with a Z axis parallel to the lead's Z at x,y (lead frame), turned by expr about it"""
    o = (val(A, x) * 10 if x else 0, val(A, y) * 10 if y else 0, val(A, z) * 10)
    m0 = occ[lead].Transformation if lead in occ else None
    place(k, path)
    m = tg.CreateMatrix()
    m.SetTranslation(tg.CreateVector(*[v / 10 for v in o]))
    a = tg.CreateMatrix()
    a.SetToRotation(val(A, expr), tg.CreateVector(0, 0, 1), tg.CreatePoint(0, 0, 0))
    a.TransformBy(m)
    a.TransformBy(m0)
    occ[k].Transformation = a
    if x is None:
        C.AddMateConstraint(wA(occ[lead], 3), wA(occ[k], 3), 0)
    else:
        C.AddMateConstraint(wA(occ[k], 3), pwp(occ[lead], 1), x) if False else (
            axpl(k, lead, 1, x),
            axpl(k, lead, 2, y),
        )
    C.AddFlushConstraint(pwp(occ[lead], 3), pwp(occ[k], 3), z)
    return C.AddAngleConstraint(pwp(occ[lead], 1), pwp(occ[k], 1), expr, 78593)


def bind(D):
    global A, AC, occ, C
    A = D
    AC = D.ComponentDefinition
    C = AC.Constraints
    occ = {o.Name: o for o in AC.Occurrences}


def clash(A_=None):
    D = (A_ or A).ComponentDefinition
    oc = app.TransientObjects.CreateObjectCollection()
    for o in D.Occurrences:
        oc.Add(o)
    r = D.AnalyzeInterference(oc)
    out = []
    for i in range(1, r.Count + 1):
        x = r.Item(i)
        out.append(
            (
                x.OccurrenceOne.Name.split(":")[0],
                x.OccurrenceTwo.Name.split(":")[0],
                round(x.Volume * 1000, 2),
            )
        )
    return sorted(out, key=lambda t: -t[2])


def look(D, oc, name):
    lib = [
        l for l in app.AssetLibraries if l.DisplayName.startswith("Autodesk Appearance")
    ][0]
    a = None
    for x in D.AppearanceAssets:
        if x.DisplayName == name:
            a = x
    if a is None:
        for x in lib.AppearanceAssets:
            if x.DisplayName == name:
                a = x.CopyTo(D)
                break
    oc.Appearance = a


def snap(D, eye, tgt, fn, ext, up=(0, 0, 1), w=1400, h=1000):
    D.Activate()
    v = app.ActiveView
    cm = v.Camera
    cm.Perspective = False
    cm.Eye = tg.CreatePoint(*[x / 10 for x in eye])
    cm.Target = tg.CreatePoint(*[x / 10 for x in tgt])
    cm.UpVector = tg.CreateUnitVector(*up)
    cm.SetExtents(ext / 10, ext / 10 * h / w)
    cm.ApplyWithoutTransition()
    v.Update()
    v.SaveAsBitmap(fn, w, h)


def hull(r1, x1, r2, x2=0.0):
    """outline (x,z) around two circles, small one at x1<0"""
    D = x2 - x1
    b = math.degrees(math.asin((r2 - r1) / D))
    P = []
    for a in [90 + b + i * (180 - 2 * b) / 16 for i in range(17)]:
        P.append((x1 + r1 * math.cos(math.radians(a)), r1 * math.sin(math.radians(a))))
    for a in [-90 - b + i * (180 + 2 * b) / 24 for i in range(25)]:
        P.append((x2 + r2 * math.cos(math.radians(a)), r2 * math.sin(math.radians(a))))
    return P


def src(name):
    """run another script of this folder in the same namespace"""
    exec(
        compile(
            open(os.path.join(R, "slim", "cad", name), encoding="utf8").read(),
            name,
            "exec",
        ),
        globals(),
    )


def tryp(j, rows):
    """build or rebuild the listed (name, function) parts of joint j"""
    for n, f in rows:
        part(j, n, f)
