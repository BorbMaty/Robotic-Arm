# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""Meshes of the UR3-type arm for Unity and the web page: Assets/Models_UR/Arm/arm.json and one OBJ per part, format of slim/cad/export_unity.py.

Its helper functions are loaded from there; only what differs is written here. Reads the CAD, saves nothing. Run after arm.py in the Inventor session:
    exec(open(R + r"\\ur\\cad\\export_unity.py", encoding="utf-8").read())
    ur_objs(0, 40)   # then 40, 80 ... until "all parts done"
    ur_json(); ur_check()
"""

exec(
    compile(
        open(R + r"\slim\cad\export_unity.py", encoding="utf-8").read(),
        "slim_export",
        "exec",
    ),
    globals(),
)
U_OUT = UR + r"\simulation\Assets\Models_UR\Arm"
SKIP_UR = {
    "Bridge": "interface to the box only, the real one belongs to the box model",
    "Gripper": "one-piece copy, the parallel gripper is exported part by part (paths SG/...)",
}
SH = lambda m: [
    round(x, 9) + 0.0
    for x in times([1, 0, 0, 0, 0, -1, 0, 0, 0, 0, -1, v_("z1_j2"), 0, 0, 0, 1], m)
]  # frame of the bridge -> shoulder, Z up


def ur_colour(path):
    """colour group of a part; the names here do not fit the name rules of the readers"""
    n = path.split("/")[-1]
    if (
        any(
            k in n
            for k in ("Wires", "Ribbon", "Ring", "Band", "Flange", "PodLid", "Pad")
        )
        and n != "RingGear"
        and "Pins" not in n
        and n != "WebRing"
    ):
        return "black"
    if n in ("Cap", "ElbowCap", "WireCover"):
        return "purple"
    if any(
        k in n
        for k in (
            "Brg",
            "Dowel",
            "Pins",
            "Pin4x",
            "Pin5x",
            "PlanetPin",
            "Screw",
            "Motor",
            "Magnet",
            "AS5600",
            "Servo",
            "Mux",
            "PinJ",
            "PinB",
        )
    ) and n not in ("MotorPlate", "MuxTray"):
        return "metal"
    return "white"


def ur_inside(path):
    """True for parts that turn inside a drive with the motor, not with a joint"""
    if path[0] != "U":
        return False
    j, n = int(path[1]), path.split("/")[1]
    if n.startswith(
        f"PlanetPin{1 if j == 6 else 2}_"
    ):  # last stage: sits in the output hub
        return False
    return n.startswith(
        (
            "Sun",
            "Carrier",
            "Eccentric",
            "Disc",
            "BrgDisc",
            "EncPinion",
            "Magnet",
            "Planet",
            "P1_",
            "P2_",
        )
    )


def ur_parts():
    """(arm document, [(path, occurrence)] with the parts of the real gripper, skipped)"""
    D = open_doc(SD + r"\U_Arm.iam", True)
    good = []
    for o in D.ComponentDefinition.Occurrences.AllLeafOccurrences:
        p = "/".join(
            o.OccurrencePath.Item(k).Name.split(":")[0]
            for k in range(1, o.OccurrencePath.Count + 1)
        )
        if p not in SKIP_UR:
            good.append((p, o))
    assert len({p for p, _ in good}) == len(good)
    _, sg = gripper_doc()
    return D, good + sg, [{"path": k, "reason": r} for k, r in SKIP_UR.items()]


gripper_doc = gripper  # the slim function: (document, [("SG/<name>", occurrence)])
rn("arm.py")  # defines its own gripper(); the helpers of the slim script need theirs
gripper = gripper_doc


def ur_at(D, good):
    """{path: matrix} in the shoulder frame"""
    g = SH(
        matrix_mm(
            next(
                o
                for o in D.ComponentDefinition.Occurrences
                if o.Name.startswith("Gripper")
            )
        )
    )
    return {
        p: [round(x, 9) + 0.0 for x in times(g, matrix_mm(o))]
        if p[:3] == "SG/"
        else SH(matrix_mm(o))
        for p, o in good
    }


def ur_objs(start=0, stop=40, out=None):
    """one OBJ per part file, in its own coordinates, mm"""
    out = out or U_OUT
    _, good, _ = ur_parts()
    P_ = part_docs(good)
    os.makedirs(out, exist_ok=True)
    for k, q in list(P_.items())[start:stop]:
        obj_of(q, out + f"\\{k}.obj", OBJ_MEDIUM)
    print("all parts done" if stop >= len(P_) else f"{stop}/{len(P_)}")


def obj_of(q, fn, res):
    """write one part document as OBJ in mm; fails loudly"""
    tr = app.ApplicationAddIns.ItemById(OBJ_ADDIN)
    tr.Activate()
    to = app.TransientObjects
    cx = to.CreateTranslationContext()
    cx.Type = FILE_BROWSE_IO
    op = to.CreateNameValueMap()
    tr.HasSaveCopyAsOptions(q, cx, op)
    ob = op._oleobj_
    for n, v in (("ExportUnits", OBJ_MM), ("Resolution", res)):
        ob.Invoke(ob.GetIDsOfNames("Value"), 0, DISPATCH_PROPERTYPUT, 0, n, v)
    dm = to.CreateDataMedium()
    dm.FileName = fn
    if os.path.exists(fn):
        os.remove(fn)
    tr.SaveCopyAs(q, cx, op, dm)
    assert os.path.exists(fn), fn


def ur_axes():
    """joints and grip point at the zero pose, from the parameters of the CAD"""
    x3, x4 = v_("L_up") * 1.0, v_("L_up") + v_("L_fore")
    y5, z6 = (
        -(v_("z4_x") + v_("r5_o") - v_("z4_t")),
        v_("z5_x") + v_("r6_o") - v_("z5_j"),
    )
    r = lambda *p: [round(c, 6) + 0.0 for c in p]
    ax = [
        (r(0, 0, 0), [0, 0, 1]),
        (r(0, 0, 0), [0, -1, 0]),
        (r(x3, 0, 0), [0, -1, 0]),
        (r(x4, 0, 0), [0, -1, 0]),
        (r(x4, y5, 0), [0, 0, 1]),
        (r(x4, y5, z6), [1, 0, 0]),
    ]
    # the grip point is 42.7 mm in front of the back face of the tool flange, as on the slim arm (100 - 57.3)
    return [
        {"name": f"J{i}", "point_mm": p, "axis": a} for i, (p, a) in enumerate(ax, 1)
    ], r(x4 + v_("z6_x") - v_("z6_j") + 42.7, y5, z6)


def ur_json():
    """write arm.json at the zero pose with the gripper closed"""
    D, _, _ = ur_parts()
    bind(D)
    pose(D, (0,) * 6)
    with grip_pose(0):
        D, good, skipped = ur_parts()
        at = ur_at(D, good)
        parts = [
            {
                "path": p,
                "file": stem(o) + ".ipt",
                "obj": stem(o) + ".obj",
                "after_joint": 6 if p[:3] == "SG/" else linkno(o),
                "internal": ur_inside(p),
                "colour": ur_colour(p),
                "matrix": at[p],
            }
            for p, o in good
        ]
        joints, grip = ur_axes()
        data = {
            "obj_unit_mm": 1.0,
            "origin_m": [0.0, 0.0, 0.196],
            "bbox_mm": [round(v, 4) for v in mesh_box(parts, U_OUT)],
            "joints": joints,
            "grip_mm": grip,
            "gripper": gripper_block(good, at),
            "source": "hardware/arm/ur/U_Arm.iam",
            "generated_by": "hardware/arm/ur/cad/export_unity.py",
            "frame": "Right-handed, Z up, X forward, Y left, at q1...q6 = 0. origin_m: this frame's zero point, the shoulder point, in the software's base frame (J1 axis at floor level).",
            "parts": parts,
            "skipped": skipped,
        }
    with open(U_OUT + r"\arm.json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, indent=1)
    print(
        len(parts),
        "parts,",
        sum(p["internal"] for p in parts),
        "internal; bbox",
        data["bbox_mm"],
        "grip",
        grip,
        "\n",
        joints,
        data["gripper"]["mass_g"],
        data["gripper"]["centre_mm"],
    )


def carry(J, q, k, p):
    """point p of link k after the joints 1..k turned by q (deg), from the axes in arm.json"""
    for i in range(k, 0, -1):
        o, a = J[i - 1]["point_mm"], J[i - 1]["axis"]
        p = [
            x + y for x, y in zip(o, turned(a, [x - y for x, y in zip(p, o)], q[i - 1]))
        ]
    return p


def ur_check(q=(20, 50, -60, 30, 40, 55)):
    """files, volumes, box and gripper against the CAD; then a bent pose: every part carried by the JSON axes must lie where the CAD puts it"""
    data = json.load(open(U_OUT + r"\arm.json", encoding="utf-8"))
    parts, bad = data["parts"], []
    with grip_pose(0):
        D, good, _ = ur_parts()
        P_ = part_docs(good)
        g0 = next(
            o for o in D.ComponentDefinition.Occurrences if o.Name.startswith("Gripper")
        )
        flange = SH(matrix_mm(g0))
        ends = []
        for p, o in good:
            b = o.PreciseRangeBox
            for e in (b.MinPoint, b.MaxPoint):
                ends.append(
                    move(
                        flange if p[:3] == "SG/" else SH(IDM16),
                        [e.X * 10, e.Y * 10, e.Z * 10],
                    )
                )
        cad = [f(c[i] for c in ends) for f in (min, max) for i in range(3)]
        objs = {f[:-4] for f in os.listdir(U_OUT) if f.endswith(".obj")}
        if objs != set(P_):
            bad.append(f"OBJ files and parts differ: {objs ^ set(P_)}")
        n = 0
        for k, d in P_.items():
            vs, tri = read_obj(U_OUT + f"\\{k}.obj")
            n += len(tri)
            v = mesh_volume(vs, tri)[0]
            V = sum(b.Volume(1e-4) for b in d.ComponentDefinition.SurfaceBodies) * 1000
            if abs(v / V - 1) > (
                0.02
                if any(
                    x in k
                    for x in (
                        "Screws",
                        "Pins",
                        "Dowels",
                        "PlanetPin",
                        "Pin4",
                        "Pin5",
                        "Wires",
                        "Ribbon",
                    )
                )
                else 0.01
            ):
                bad.append(f"{k}: mesh volume {(v / V - 1) * 100:+.2f} %")
        box = max(abs(a - b) for a, b in zip(data["bbox_mm"], cad))
        print(
            f"{len(parts)} parts, {len(P_)} OBJ, {n} triangles; box error {box:.3f} mm"
        )
        if box > 0.2:
            bad.append(f"box off by {box:.2f} mm: {[round(x, 1) for x in cad]}")
        bad += check_moves(data, flange)
        bind(D)
        pose(D, q)
        try:
            far = (0, "")
            for p, o in ur_parts()[1]:
                e = next(x for x in parts if x["path"] == p)
                if e["internal"] or p[:3] == "SG/":
                    continue
                now = SH(matrix_mm(o))
                for c in ((0, 0, 0), (50, 0, 0), (0, 50, 0)):
                    far = max(
                        far,
                        (
                            math.dist(
                                carry(
                                    data["joints"],
                                    q,
                                    e["after_joint"],
                                    move(e["matrix"], c),
                                ),
                                move(now, c),
                            ),
                            p,
                        ),
                    )
            print(f"pose {q}: worst part {far[0]:.4f} mm ({far[1]})")
            if far[0] > 0.05:
                bad.append(f"joint axes do not carry {far[1]}: {far[0]:.2f} mm")
        finally:
            pose(D, (0,) * 6)
    print("FAILED:" if bad else "all checks passed", *bad, sep="\n")
    return bad


IDM16 = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]
