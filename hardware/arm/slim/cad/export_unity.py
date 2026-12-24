# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""Export the slim arm, the base box and the display case for the Unity simulation: one OBJ per part file and one JSON per model.
Reads the CAD, never saves it.

Run in the Inventor MCP session (it provides app), after any CAD change. Needs none of the other scripts here:
    exec(open(r"...\\hardware\\arm\\slim\\cad\\export_unity.py", encoding="utf-8").read())
    export_parts("arm", 0, 30)   # then 30, 60 ... until "all parts done"; short calls, the MCP times out on long ones
    export_json("arm")           # structure, transforms and joint axes at the zero pose; needs the OBJ files
    check_export("arm")          # files, bounding box, volume, centres against masses.json
    # the same with "box" and "display"

If an arm part is new or changed its weight, run masses() of the joint script first: masses.json says which link carries a part.
Opening DC_Scene.iam marks it as changed. Answer "No" if Inventor offers to save it.
"""

import contextlib
import json
import os
import time

UR = globals().get("UR") or r"C:\Work\Personal_Projects\Robotic-Arm"
# shortcut: this machine's path, set UR first on another one
U_SLIM = UR + r"\hardware\arm\slim"
U_SCENE = UR + r"\hardware\display_case\DC_Scene.iam"
U_MODELS = UR + r"\simulation\Assets\Models"

# model: occurrence in DC_Scene.iam (it places all three, its frame is the software's base frame), folder,
# parts left out with the reason, parts hidden in the closed model
MODELS = {
    "arm": ("Arm", "Arm", {}, ()),
    "box": (
        "Box",
        "Box",
        {"D_Display": "old placeholder of the display, the real one is in Models/Display"},
        ("LeadGate", "SeamBar", "FanCollar", "PiShelf", "ClampDeck", "D_PSU", "D_Pi", "D_Unos")
        + ("D_Fan", "D_Small", "D_Wires", "D_Leads", "D_Screws"),
    ),
    "display": (
        "Case",
        "Display",
        {"D_Box": "simple copy of D_Display for clash checks, lies in the same place"},
        (),
    ),
}

OBJ_ADDIN = "{F539FB09-FC01-4260-A429-1818B14D6BAC}"  # "Translator: OBJ Export"
OBJ_MM = 5  # ExportUnits; measured: 4 writes cm, 5 writes mm, 0 follows the document
# Measured chord error on S1_Foot, S2_Link and others: level 1 up to 0.035 mm, level 2 up to 0.085 mm, both sampled.
# The custom level (4) ignored the tolerances given to it.
OBJ_MEDIUM = 1
FILE_BROWSE_IO = 13059  # kFileBrowseIOMechanism
DISPATCH_PROPERTYPUT = 4

# Arm parts that turn against the link they are listed with, because the motor drives them. Pins of the last planet
# stage sit in the output hub and the J5 magnet in the cradle, so those move with their link and are not here.
TURNS = ("Sun", "Pulley18", "Belt", "Carrier", "Eccentric", "Disc", "BrgDisc", "EncPinion")
TURNS += ("Planet0", "Planet1", "Planet2", "PlanetPin1_", "P1_", "P2_", "P_")


def turns_inside(joint, name):
    """True if part `name` of joint assembly `joint` (1-6) turns inside its drive and is not animated at first."""
    if name == "SunPin":  # J5: pressed into the cradle, only its name starts like the sun
        return False
    if name.startswith("PlanetPin") and joint == 2:  # sits in the carrier of the first stage
        return True
    if name == "Magnet":  # on the encoder pinion, except in J5
        return joint != 5
    return name.startswith(TURNS)


def open_doc(path, visible):
    """the assembly at path. Silent while loading, so no iLogic message box can block the call."""
    old, app.SilentOperation = app.SilentOperation, True
    try:
        return app.Documents.Open(path, visible)
    finally:
        app.SilentOperation = old


def model(name):
    """(scene document, top occurrence, output folder, skip dict, hidden parts) of a MODELS entry; keeps S_Arm in front"""
    top, folder, skip, hidden = MODELS[name]
    s = open_doc(U_SCENE, False)
    open_doc(U_SLIM + r"\S_Arm.iam", True).Activate()
    o = next(x for x in s.ComponentDefinition.Occurrences if x.Name == top)
    return s, o, U_MODELS + "\\" + folder, skip, hidden


def leaves(top, skip):
    """([(path, part occurrence)] of the visible parts below top, [{path, reason}] of all others)"""
    good, out = [], []

    def walk(occs, path):
        for o in occs:
            p = "/".join(path + [o.Name])
            if p in skip:
                out.append({"path": p, "reason": skip[p]})
            elif o.Suppressed:  # its definition cannot be read
                out.append({"path": p, "reason": "suppressed"})
            elif not o.Visible:
                out.append({"path": p, "reason": "invisible"})
            elif o.DefinitionDocumentType == 12291:  # assembly
                walk(o.SubOccurrences, path + [o.Name])
            else:
                good.append((p, o))

    walk(top.SubOccurrences, [])
    if len({p for p, _ in good}) != len(good):
        raise ValueError("occurrence paths are not unique")
    return good, out


def stem(o):
    """file name of the part of occurrence o, without extension"""
    return os.path.splitext(os.path.basename(o.Definition.Document.FullFileName))[0]


def part_docs(good):
    """{file name without extension: part document}, sorted"""
    out = {}
    for _, o in good:
        q = o.Definition.Document
        if out.setdefault(stem(o), q).FullFileName != q.FullFileName:
            raise ValueError(f"two part files are called {stem(o)}, their OBJ files would collide")
    return dict(sorted(out.items()))


def export_parts(name, start=0, stop=30):
    """write the OBJ (and its .mtl colours) of parts start...stop-1, in the part's own coordinates, mm"""
    _, top, out, skip, _ = model(name)
    P_ = part_docs(leaves(top, skip)[0])
    os.makedirs(out, exist_ok=True)
    tr = app.ApplicationAddIns.ItemById(OBJ_ADDIN)
    tr.Activate()
    to = app.TransientObjects
    for i, (k, q) in list(enumerate(P_.items()))[start:stop]:
        t = time.time()
        cx = to.CreateTranslationContext()
        cx.Type = FILE_BROWSE_IO
        op = to.CreateNameValueMap()
        tr.HasSaveCopyAsOptions(q, cx, op)
        ob = op._oleobj_  # Value takes an argument, Python cannot assign to that directly
        for n, v in (("ExportUnits", OBJ_MM), ("Resolution", OBJ_MEDIUM)):
            ob.Invoke(ob.GetIDsOfNames("Value"), 0, DISPATCH_PROPERTYPUT, 0, n, v)
        dm = to.CreateDataMedium()
        dm.FileName = out + f"\\{k}.obj"
        if os.path.exists(dm.FileName):  # so a failed export cannot pass as the old file
            os.remove(dm.FileName)
        tr.SaveCopyAs(q, cx, op, dm)
        ok = os.path.exists(dm.FileName)
        print(f"{i + 1}/{len(P_)} {k} {'ok' if ok else 'FAILED'} {time.time() - t:.1f} s")
    if stop >= len(P_):
        print("all parts done")


@contextlib.contextmanager
def zero_pose(s):
    """q1...q6 = 0 inside the with block. Another pose is changed in memory only and put back; nothing is saved."""
    d = next(x for x in s.AllReferencedDocuments if x.FullFileName.endswith("S_Pose.ipt"))
    ps = [d.ComponentDefinition.Parameters.UserParameters.Item(f"q{i}") for i in range(1, 7)]
    old = [(p, p.Expression) for p in ps if abs(p.Value) > 1e-9]
    if not old:
        yield
        return
    print("pose was not zero, changed in memory:", [(p.Name, e) for p, e in old])
    silent, app.SilentOperation = app.SilentOperation, True
    try:
        for p, _ in old:
            p.Expression = "0 deg"
        s.Update()
        yield
    finally:
        for p, e in old:
            p.Expression = e
        s.Update()
        app.SilentOperation = silent


def matrix_mm(o, origin=(0, 0, 0)):
    """16 numbers, row-major: part frame -> scene axes with the zero point at origin (mm). The API gives cm."""
    m = o.Transformation
    v = [[m.Cell(r, c) for c in range(1, 5)] for r in range(1, 5)]
    for r in range(3):
        v[r][3] = v[r][3] * 10 - origin[r]
    return [round(x, 9) + 0.0 for row in v for x in row]  # + 0.0 turns -0.0 into 0.0


def read_obj(p):
    """(vertices, triangles as index triples) of an OBJ file"""
    vs, tri = [], []
    with open(p) as fh:
        for l in fh:
            if l.startswith("v "):
                vs.append(tuple(map(float, l.split()[1:4])))
            elif l.startswith("f "):
                q = [int(x.split("/")[0]) - 1 for x in l.split()[1:]]
                tri += [(q[0], q[i], q[i + 1]) for i in range(1, len(q) - 1)]
    return vs, tri


def move(m, p):
    """point p through the 16-number matrix m"""
    return [m[r] * p[0] + m[r + 1] * p[1] + m[r + 2] * p[2] + m[r + 3] for r in (0, 4, 8)]


def mesh_box(parts, out):
    """[xmin, ymin, zmin, xmax, ymax, zmax] of all placed OBJ vertices, mm"""
    V = {k: read_obj(out + "\\" + k)[0] for k in {p["obj"] for p in parts}}
    pts = [[move(p["matrix"], v) for v in V[p["obj"]]] for p in parts]
    return [f(f(v[i] for v in q) for q in pts) for f in (min, max) for i in range(3)]


def arm_axes(top, origin):
    """joints and grip point of the arm at the zero pose, from the joint assemblies: S3 sits on the elbow axis, S5 on the wrist centre"""
    at = {o.Name: matrix_mm(o, origin)[3:12:4] for o in top.SubOccurrences}
    refs = top.Definition.Document.AllReferencedDocuments
    U_ = next(x for x in refs if x.FullFileName.endswith("S_Params.ipt")).ComponentDefinition
    grip = U_.Parameters.UserParameters.Item("L_grip").Value * 10
    # directions: right-hand turn = +q of src/robotic_arm/kinematics.py (a lift turns +X towards +Z, so about -Y)
    up, lift, roll = [0, 0, 1], [0, -1, 0], [1, 0, 0]
    ax = [("S1", up), ("S2", lift), ("S3", lift), ("S5", roll), ("S5", lift), ("S5", roll)]
    J_ = [{"name": f"J{i}", "point_mm": at[k], "axis": v} for i, (k, v) in enumerate(ax, 1)]
    return J_, [at["S5"][0] + grip, *at["S5"][1:]]


def export_json(name):
    """write <name>.json: placement, joint axes and one entry per part at the zero pose. No nested arrays: Unity's JsonUtility cannot read them."""
    s, top, out, skip, hidden = model(name)
    rows = json.load(open(U_SLIM + r"\masses.json", encoding="utf-8"))
    after = {f"S{r[0]}/{r[1]}": r[2] for r in rows}
    with zero_pose(s):
        good, skipped = leaves(top, skip)
        origin = matrix_mm(top)[3:12:4]
        if name == "arm" and (new := [p for p, _ in good if p not in after]):
            raise ValueError(f"not in masses.json, run masses() of the joint first: {new}")
        parts = [
            {
                "path": p,
                "file": stem(o) + ".ipt",
                "obj": stem(o) + ".obj",
                "after_joint": after[p] if name == "arm" else 0,
                "internal": turns_inside(int(p[1]), p.split("/")[1])
                if name == "arm"
                else p in hidden,
                "matrix": matrix_mm(o, origin),
            }
            for p, o in good
        ]
        joints, grip = arm_axes(top, origin) if name == "arm" else ([], [])
    data = {
        "obj_unit_mm": 1.0,
        "origin_m": [round(v / 1000, 9) for v in origin],
        "bbox_mm": [round(v, 4) for v in mesh_box(parts, out)],
        "joints": joints,
        "grip_mm": grip,
        "source": os.path.relpath(top.Definition.Document.FullFileName, UR).replace("\\", "/"),
        "generated_by": "hardware/arm/slim/cad/export_unity.py",
        "frame": "Right-handed, Z up, X forward, Y left, at q1...q6 = 0. origin_m: this frame's zero point in the software's base frame"
        " (J1 axis at floor level); for the arm it is the shoulder axis on the J1 axis, as in masses.json."
        " The importer converts to Unity's left-handed Y up.",
        "parts": parts,
        "skipped": skipped,
    }
    # newline: LF on Windows too, like the rest of the repo
    with open(out + f"\\{name}.json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, indent=1)
    print(len(parts), "parts,", sum(p["internal"] for p in parts), "internal; skipped:", skipped)
    print("origin_m", data["origin_m"], "bbox_mm", data["bbox_mm"], "grip_mm", grip)


def mesh_volume(vs, tri):
    """(volume in mm3, centroid in mm) of a closed mesh, summed over tetrahedra to the origin (divergence theorem)"""
    v, m = 0.0, [0.0] * 3
    for t in tri:
        a, b, c = (vs[i] for i in t)
        w = (
            a[0] * (b[1] * c[2] - b[2] * c[1])
            - a[1] * (b[0] * c[2] - b[2] * c[0])
            + a[2] * (b[0] * c[1] - b[1] * c[0])
        ) / 6
        v += w
        for i in range(3):
            m[i] += w * (a[i] + b[i] + c[i]) / 4
    return v, [x / v for x in m]


def check_export(name):
    """compare the written files with the open CAD and, for the arm, masses.json; prints the numbers, returns the failures"""
    s, top, out, skip, _ = model(name)
    data = json.load(open(out + f"\\{name}.json", encoding="utf-8"))
    parts, bad = data["parts"], []
    with zero_pose(s):
        good, _ = leaves(top, skip)
        P_ = part_docs(good)
        origin = matrix_mm(top)[3:12:4]
        boxes = [o.PreciseRangeBox for _, o in good]
        cad = [
            f(getattr(getattr(b, e), x) * 10 for b in boxes) - origin[i]
            for f, e in ((min, "MinPoint"), (max, "MaxPoint"))
            for i, x in enumerate("XYZ")
        ]
    if [p for p, _ in good] != [p["path"] for p in parts]:
        bad.append("the JSON lists other occurrences than the CAD, run export_json()")
    objs = {f[:-4] for f in os.listdir(out) if f.endswith(".obj")}
    if set(P_) != objs:
        bad.append(f"no OBJ: {sorted(set(P_) - objs)}, OBJ without a part: {sorted(objs - set(P_))}")
    M_ = {k: read_obj(out + f"\\{k}.obj") for k in P_ if k in objs}
    stat = {k: mesh_volume(*m) for k, m in M_.items()}
    for k, (v, _) in stat.items():
        # 1e-4: relative accuracy asked from Inventor, far below the 1 % limit
        V = sum(b.Volume(1e-4) for b in P_[k].ComponentDefinition.SurfaceBodies) * 1000
        print(f"{k}: {len(M_[k][1])} tri, {v / 1000:.3f} cm3, {(v / V - 1) * 100:+.2f} %")
        # 1 % for printed parts. Thin round steel gets 1.5 %: a 24-sided polygon is 1.1 % smaller than its circle,
        # which is only 0.01 mm on an M3 screw.
        if abs(v / V - 1) > (0.015 if any(x in k for x in ("Screws", "Pins", "Dowels")) else 0.01):
            bad.append(f"{k}: mesh volume {(v / V - 1) * 100:+.2f} % off")
    box = max(abs(x - y) for x, y in zip(data["bbox_mm"], cad))
    print("box mesh:", data["bbox_mm"], "\nbox CAD: ", [round(x, 4) for x in cad])
    if box > 0.2:
        bad.append(f"bounding box off by {box:.3f} mm")
    if name == "arm":
        rows = json.load(open(U_SLIM + r"\masses.json", encoding="utf-8"))
        want = {f"S{r[0]}/{r[1]}": r[3:6] for r in rows}
        far = {}
        for p in parts:  # finds a wrong transform here or a wrong position in masses.json
            # parts inside a drive are left out: their position depends on the motor angle, not only on the pose
            if p["obj"][:-4] in stat and not p["internal"]:
                g = move(p["matrix"], stat[p["obj"][:-4]][1])
                far[p["path"]] = round(max(abs(x - y) for x, y in zip(g, want[p["path"]])), 2)
        off = {k: e for k, e in far.items() if e > 0.3}  # masses.json is rounded to 0.1 mm
        print(f"{len(far) - len(off)} of {len(far)} part centres agree with masses.json within 0.3 mm")
        if off:  # not a failure of the export: only after_joint is taken from masses.json
            print("NOTE, masses.json has another position (mm apart):", off)
    n = sum(len(M_[p["obj"][:-4]][1]) for p in parts if p["obj"][:-4] in M_)
    print(
        f"{len(parts)} parts, {len(M_)} OBJ, {sum(len(m[1]) for m in M_.values())} triangles in the files,"
        f" {n} placed; box error {box:.3f} mm"
    )
    print("FAILED:" if bad else "all checks passed", *bad, sep="\n")
    return bad
