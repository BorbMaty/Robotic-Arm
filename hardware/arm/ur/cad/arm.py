# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""Whole arm: the six joint assemblies, coupled through their own parts. The pose is set in one place, U_Pose.ipt (q1 ... q6).

The bridge of the box is the fixed base part. Which part of a joint belongs to which link: LINKP.
"""

SPO = SD + r"\U_Pose.ipt"
DRV = {
    1: "-11 ul * q1",
    2: "72 ul * q2",
    3: "42 ul * q3",
    4: "36 ul * q4",
    5: "25 ul * q5",
    6: "5 ul * q6",
}
UP3 = (
    (0, -1, 0),
    (1, 0, 0),
    (0, 0, 1),
)  # the gripper keeps the J6 frame of the slim arm: x down, y left, z forward


def pose_link():
    """pose part, and q_in of every joint assembly tied to it"""
    params(
        [
            (f"q{i}", "0 deg", f"J{i} angle, kinematics convention of the software")
            for i in range(1, 7)
        ],
        SPO,
    )
    for j in range(1, 7):
        d = app.Documents.Open(jd(j) + f"\\U{j}.iam", True)
        P_ = d.ComponentDefinition.Parameters
        if SPO not in [
            t.ReferencedDocumentDescriptor.FullDocumentName
            for t in P_.DerivedParameterTables
        ]:
            P_.DerivedParameterTables.Add(SPO)
        P_.UserParameters.Item("q_in").Expression = DRV[j]
        d.Update()
        d.Save2(False)


def gripper():
    """copy of the present parallel gripper as one body, link to the original cut, so nothing here can change it"""
    fn = SD + r"\U_Gripper.ipt"
    if os.path.exists(fn):
        return fn
    d = _new(12290)
    A_ = d.ComponentDefinition.ReferenceComponents.DerivedAssemblyComponents
    df = A_.CreateDefinition(R + r"\slim\gripper_parallel\SG_Gripper.iam")
    c = A_.Add(df)
    c.BreakLinkToFile()
    d.SaveAs(fn, False)
    return fn


def nested(k, part):
    o = next(x for x in occ[k].SubOccurrences if x.Name.split(":")[0] == part)
    occ[k + "/" + part] = o
    return k + "/" + part


def arm_asm():
    D = asm(0, "U_Arm", SD)
    A_ = lambda j: jd(j) + f"\\U{j}.iam"
    place("Bridge", FNU(1, "Bridge"), IDENT, grounded=True)
    side = ((1, 0, 0), (0, 0, -1), (0, 1, 0))
    chain_ = [  # joint, its part on the earlier link, joint and part it stands on, axes, origin in that frame
        (1, "Hub", None, None, IDENT, ("0 mm",) * 3),
        (2, "Hub", 1, "Housing", side, ("0 mm", "-1 ul * ( y2_i + L2 )", "z1_j2")),
        (3, "Housing", 2, "Housing", IDENT, ("L_up", "0 mm", "y2_i + L2 - y3_i - L3")),
        (4, "Housing", 3, "Hub", IDENT, ("L_fore", "0 mm", "z3_e - z4_t")),
        (5, "Housing", 4, "Hub", side_(-1), ("0 mm", "-1 ul * z5_j", "z4_x + r5_o")),
        (
            6,
            "Housing",
            5,
            "Hub",
            ((0, 1, 0), (0, 0, 1), (1, 0, 0)),
            ("-1 ul * z6_j", "0 mm", "z5_x + r6_o"),
        ),
    ]
    for j, mine, on, part_, cols, off in chain_:
        lead = "Bridge" if on is None else nested(f"U{on}", part_)
        # start near the final place, else the mates may pick the mirrored solution
        m = tg.CreateMatrix()
        m.SetCoordinateSystem(
            tg.CreatePoint(*[val(D, e) for e in off]),
            *[tg.CreateVector(*c) for c in cols],
        )
        m.TransformBy(occ[lead].Transformation)
        place(f"U{j}", A_(j), IDENT)
        occ[f"U{j}"].Transformation = m
        rigid(nested(f"U{j}", mine), lead, cols, off)
        D.Update()
    fl = nested("U6", "Flange")
    place("Gripper", gripper(), IDENT)
    m = tg.CreateMatrix()
    m.SetCoordinateSystem(
        tg.CreatePoint(0, 0, val(D, "z6_x - 57.3 mm")),
        *[tg.CreateVector(*c) for c in UP3],
    )
    m.TransformBy(occ[fl].Transformation)
    occ["Gripper"].Transformation = m
    rigid("Gripper", fl, UP3, ("0 mm", "0 mm", "z6_x - 57.3 mm"))
    finish(D)
    return D


def side_(s):
    """axes of J5 in the frame of J4"""
    return ((1, 0, 0), (0, 0, s), (0, 1, 0))


def pose(D, q):
    """set the six angles in U_Pose.ipt and update everything below"""
    d = next(x for x in app.Documents if x.FullFileName == SPO)
    U = d.ComponentDefinition.Parameters.UserParameters
    for i, a in enumerate(q, 1):
        U.Item(f"q{i}").Expression = f"{a} deg"
    d.Update()
    for j in range(1, 7):
        next(
            x for x in app.Documents if x.FullFileName == jd(j) + f"\\U{j}.iam"
        ).Update()
    D.Update()


def linkno(o):
    """link of a part, from its joint assembly and name"""
    p = o.OccurrencePath
    top = p.Item(1).Name.split(":")[0]
    if top == "Bridge":
        return 0
    if top == "Gripper":
        return 6
    j, n = int(top[1]), p.Item(2).Name.split(":")[0]
    # planets and pins of the last stage sit in the hub
    turning = n in OUTP or (
        j > 2
        and n.startswith(("P1_", "PlanetPin1_") if j == 6 else ("P2_", "PlanetPin2_"))
    )
    return (j - 1 if turning else j) if j < 3 else (j if turning else j - 1)


OUTP = {
    "Hub",
    "OutPlate",
    "Dowels",
    "ScrewsOut",
    "OutPins",
    "BrgHub",
    "Foot",
    "ScrewsFoot",
    "Elbow",
    "ElbowCap",
    "ScrewsElbow",
    "BandFore",
    "Flange",
    "WireCover",
    "WiresFoot",
    "WiresElbow",
    "WiresTool",
}


def arm_hits(D, tol=0.03):
    """clashes between parts of different links only; the joints were swept on their own"""
    out = []
    G = {}
    for o in D.ComponentDefinition.Occurrences.AllLeafOccurrences:
        G.setdefault(linkno(o), []).append(o)
    for a in sorted(G):
        for b in sorted(G):
            if b <= a:
                continue
            A_, B_ = (app.TransientObjects.CreateObjectCollection() for _ in range(2))
            [A_.Add(o) for o in G[a]]
            [B_.Add(o) for o in G[b]]
            I = D.ComponentDefinition.AnalyzeInterference(A_, B_)
            for i in range(1, I.Count + 1):
                x = I.Item(i)
                n = [y.OccurrencePath for y in (x.OccurrenceOne, x.OccurrenceTwo)]
                nm = [
                    "/".join(
                        p.Item(k).Name.split(":")[0] for k in range(1, p.Count + 1)
                    )
                    for p in n
                ]
                if x.Volume * 1000 > tol:
                    out.append((a, b, *nm, round(x.Volume * 1000, 2)))
    return out


BUYU = {
    "Motor": (0, 280, 280, 218, 129, 140, 140),
    "Brg": (0, 52, 83, 40, 33, 26, 18),
}  # g per joint: C003 C003 C004 C005 NEMA14; 6810 6811 6809 6808 6806 6804


def grams(o):
    """mass of one part in g: bought parts from the slim table, the rest from volume"""
    p = o.OccurrencePath
    j = int(p.Item(1).Name[1]) if p.Count > 1 else 0
    n = p.Item(p.Count).Name.split(":")[0]
    f = o.Definition.Document.FullFileName.split("\\")[-1][:-4].split("_", 1)[1]
    if f in BUYU:
        return BUYU[f][j]
    if f in ("Mux1", "Mux2"):
        return BUY["Mux"]
    if f in BUY:
        return BUY[f]
    V = sum(b.Volume(0.001) for b in o.Definition.SurfaceBodies)
    steel = any(s in f for s in ("Pin", "Dowel", "Screws")) and "Pinion" not in f
    return V * (7.85 if steel else 2.5 if "Ribbon" in f or "Wires" in f else 1.27)


def arm_masses(D):
    """masses.json: [link, joint/part, x, y, z in mm in the axes of the link (origin on its joint, parallel to the world at the zero pose), g, printed]"""
    up = lambda x, y, z: (x, -y, -z)  # frame of the bridge -> forward, left, up
    O = {0: (0, 0, 0), 1: (0, 0, 0)}
    s = up(0, 0, v_("z1_j2") - (v_("z1_x") + v_("h_foot")))
    sh = -(v_("z1_j2"))
    y5 = -(v_("z4_x") + v_("r5_o") - v_("z4_t"))
    ax = {
        0: (0, 0, sh),
        1: (0, 0, sh),
        2: (0, 0, sh),
        3: (v_("L_up"), 0, sh),
        4: (v_("L_up") + v_("L_fore"), 0, sh),
    }
    ax[5] = (ax[4][0], y5, sh)
    ax[6] = ax[5]
    T_ = []
    for o in D.ComponentDefinition.Occurrences.AllLeafOccurrences:
        k = linkno(o)
        p = o.OccurrencePath
        nm = "/".join(p.Item(i).Name.split(":")[0] for i in range(1, p.Count + 1))
        if nm in ("Gripper", "Bridge"):
            continue
        c = o.MassProperties.CenterOfMass
        x = up(c.X * 10, c.Y * 10, c.Z * 10)
        f = o.Definition.Document.FullFileName
        bought = any(
            s in f
            for s in (
                "Motor.",
                "Brg",
                "Mux1",
                "Mux2",
                "AS5600",
                "Magnet",
                "Screws",
                "Dowel",
                "Pins.",
                "PlanetPin",
                "Ribbon",
                "Wires",
            )
        )
        T_.append(
            [
                k,
                nm,
                *(round(a - b, 1) for a, b in zip(x, ax[k])),
                round(grams(o), 2),
                int(not bought),
            ]
        )
    json.dump(T_, open(SD + r"\masses.json", "w"), indent=0)
    return T_


def arm_pods(D):
    """pods.json: range box of every encoder mount in the axes of its link at the zero pose, mm; the clearance check of loads.py needs them"""
    s = v_("z1_j2")
    y5 = -(v_("z4_x") + v_("r5_o") - v_("z4_t"))
    x = {
        1: 0,
        2: 0,
        3: v_("L_up"),
        4: v_("L_up") + v_("L_fore"),
        5: v_("L_up") + v_("L_fore"),
    }
    T_ = {}
    for o in D.ComponentDefinition.Occurrences.AllLeafOccurrences:
        if "EncMount" in o.Name:
            k = linkno(o)
            b = o.RangeBox
            a, c = [
                (
                    p.X * 10 - x.get(k, 0),
                    -p.Y * 10 - (y5 if k == 5 else 0),
                    s - p.Z * 10,
                )
                for p in (b.MinPoint, b.MaxPoint)
            ]
            T_[f"{o.OccurrencePath.Item(1).Name[:2]}"] = [
                k,
                *[round(v, 2) for i in range(3) for v in sorted((a[i], c[i]))],
            ]
    json.dump(T_, open(SD + r"\pods.json", "w"), indent=0)
    return T_


def same_link_hits(D, tol=0.03):
    """clashes between neighbouring joint assemblies inside one link: tubes, spigots, bands, wires; arm_hits looks at different links only"""
    G = {}
    for o in D.ComponentDefinition.Occurrences.AllLeafOccurrences:
        G.setdefault(o.OccurrencePath.Item(1).Name.split(":")[0], []).append(o)
    out = []
    for a, b in (
        ("Bridge", "U1"),
        ("U1", "U2"),
        ("U2", "U3"),
        ("U3", "U4"),
        ("U4", "U5"),
        ("U5", "U6"),
        ("U6", "Gripper"),
    ):
        A_, B_ = (app.TransientObjects.CreateObjectCollection() for _ in range(2))
        [A_.Add(o) for o in G[a]]
        [B_.Add(o) for o in G[b]]
        I = D.ComponentDefinition.AnalyzeInterference(A_, B_)
        for i in range(1, I.Count + 1):
            x = I.Item(i)
            n = [
                "/".join(p.Item(k).Name.split(":")[0] for k in range(1, p.Count + 1))
                for p in (y.OccurrencePath for y in (x.OccurrenceOne, x.OccurrenceTwo))
            ]
            if x.Volume * 1000 > tol and not all(
                "Wires" in k for k in n
            ):  # the drawn pieces of one cable overlap
                out.append((*n, round(x.Volume * 1000, 2)))
    return out


SKIN = {
    "Housing": "a",
    "Elbow": "a",
    "Foot": "a",
    "EncMount": "a",
    "Cap": "p",
    "ElbowCap": "p",
    "GapRing": "black",
    "BandUp": "black",
    "BandFore": "black",
    "Flange": "black",
    "PodLid": "black",
    "WireCover": "p",
    "Wires": "orange",
    "WiresFoot": "orange",
    "WiresElbow": "orange",
    "WiresTool": "orange",
    "Ribbon": "orange",
    "Motor": "dark",
    "Bridge": "steel",
    "Gripper": "dark",
    "Mux1": "mux1",
    "Mux2": "mux2",
    "AS5600": "blue",
}
RGB["mux1"], RGB["mux2"] = (230, 20, 160), (20, 190, 60)
COVERS = ("Cap", "ElbowCap", "GapRing", "BandUp", "BandFore", "PodLid")


def arm_pics(D):
    """whole arm outside, covers off, cable path; the model is painted, all parts are shown again afterwards"""
    im = SD + r"\img"
    L = [
        (o, o.OccurrencePath.Item(o.OccurrencePath.Count).Name.split(":")[0])
        for o in D.ComponentDefinition.Occurrences.AllLeafOccurrences
    ]
    for o, n in L:
        k = (
            SKIN.get(n)
            or next((c for s, c in COLS if s in n), None)
            or "bcde"[sum(map(ord, n.rstrip("0123456789"))) % 4]
        )
        _paint(D, o, k)
    D.SelectSet.Clear()
    app.ActiveView.DisplayMode = 8708
    f = lambda p: (p[0], -p[1], -p[2])  # forward, left, up -> frame of the bridge

    def shot(n, eye, ext, w=1200, h=1200):
        D.Update()
        b = [o.RangeBox for o, _ in L if o.Visible]
        c = [
            (
                min(getattr(x.MinPoint, a) for x in b)
                + max(getattr(x.MaxPoint, a) for x in b)
            )
            * 5
            for a in "XYZ"
        ]
        e = f(eye)
        snap(
            D,
            [a + 4 * v for a, v in zip(c, e)],
            c,
            im + f"\\{n}.png",
            ext,
            up=(0, 0, -1),
            w=w,
            h=h,
        )

    front, back = (200, -330, 150), (-150, 340, 130)
    pose(D, (0, 90, 0, -90, -90, 0))
    shot("arm_outside_reference_pose", front, 560)
    pose(D, (0, 60, -100, -50, 0, 0))
    shot("arm_outside_working_pose", front, 520)
    shot("arm_outside_working_pose_left", back, 520)
    pose(
        D, (0, 76, 0, -37, 0, 0)
    )  # middle of every range: here the drawn ribbons are the real ones
    hid = [o for o, n in L if n in COVERS]
    for o in hid:
        o.Visible = False
    shot("arm_covers_off", front, 560)
    shot("arm_covers_off_left", back, 560)
    for o, n in L:
        if n not in (
            "Wires",
            "WiresFoot",
            "WiresElbow",
            "WiresTool",
            "Ribbon",
            "Mux1",
            "Mux2",
            "AS5600",
            "Motor",
        ):
            if n in ("Housing", "Elbow", "Foot", "Bridge", "Gripper"):
                o.Transparent = True
            else:
                o.Visible = False
    shot("arm_cables", front, 560)
    shot("arm_cables_left", back, 560)
    for o, n in L:
        o.Visible = True
        if o.Transparent:
            o.Transparent = False
    pose(D, (0,) * 6)
