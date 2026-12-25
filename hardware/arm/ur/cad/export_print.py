# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""Files for others: STEP of every own part, the joint assemblies and the arm; fine meshes of the printed parts for print_files.py. Saves no CAD file.

Run after export_unity.py (it uses obj_of and open_doc):  step_parts(0, 60) ...; step_asms(); print_objs(folder)
"""

STP = SD + r"\export\step"
BOUGHT = (
    "Motor",
    "Brg",
    "Brg6800",
    "Brg6801",
    "Brg6803",
    "AS5600",
    "Magnet",
    "Mux1",
    "Mux2",
    "RingPins",
    "OutPins",
    "PlanetPin",
    "PlanetPin1",
    "PlanetPin2",
    "Dowels",
    "ScrewsFixed",
    "ScrewsOut",
    "ScrewsFoot",
    "ScrewsElbow",
    "ScrewsEnc",
    "Wires",
    "WiresFoot",
    "WiresElbow",
    "WiresTool",
    "Ribbon_mid",
    "Bridge",
)


def own_parts():
    """{file name: quantity} of the printed parts, from the occurrences of U_Arm.iam"""
    c = json.load(open(SD + r"\counts.json"))
    return {
        k: n
        for k, n in c.items()
        if k != "U_Gripper" and k.split("_", 1)[1] not in BOUGHT
    }


def ipt(k):
    return app.Documents.Open(jd(k[1]) + f"\\{k}.ipt", False)


def step_of(d, fn):
    os.makedirs(os.path.dirname(fn), exist_ok=True)
    if os.path.exists(fn):
        os.remove(fn)
    d.SaveAs(fn, True)  # True: a copy, the CAD file stays as it is
    assert os.path.exists(fn), fn


def step_parts(a, b):
    L = sorted(own_parts())
    for k in L[a:b]:
        step_of(ipt(k), STP + f"\\parts\\{k}.stp")
    print(min(b, len(L)), "of", len(L))


def step_asms():
    """joints and whole arm at the zero pose"""
    for j in range(1, 7):
        step_of(app.Documents.Open(jd(j) + f"\\U{j}.iam", True), STP + f"\\U{j}.stp")
    step_of(app.Documents.Open(SD + r"\U_Arm.iam", True), STP + r"\U_Arm.stp")


def print_objs(out):
    """finest mesh of every printed part and cad.json with size and volume, for print_files.py"""
    os.makedirs(out, exist_ok=True)
    info = {}
    for k, n in own_parts().items():
        d = ipt(k)
        obj_of(d, out + f"\\{k}.obj", 0)
        b = d.ComponentDefinition.SurfaceBodies
        r = [
            b.Item(i).PreciseRangeBox if False else b.Item(i).RangeBox
            for i in range(1, b.Count + 1)
        ]
        info[k] = {"qty": n, "bodies": b.Count, "cm3": sum(x.Volume(1e-4) for x in b)}
    json.dump(info, open(out + r"\cad.json", "w"), indent=0)
    print(len(info), "parts")


def vol_box(d):
    """(volume cm3, sorted box sizes mm) of a part or assembly"""
    if d.DocumentType == 12291:
        L = [
            o for o in d.ComponentDefinition.Occurrences.AllLeafOccurrences if o.Visible
        ]
        v = sum(sum(b.Volume(1e-3) for b in o.Definition.SurfaceBodies) for o in L)
        b = [o.RangeBox for o in L]
    else:
        v = sum(x.Volume(1e-3) for x in d.ComponentDefinition.SurfaceBodies)
        b = [x.RangeBox for x in d.ComponentDefinition.SurfaceBodies]
    return v, sorted(
        round(
            10
            * (
                max(getattr(x.MaxPoint, a) for x in b)
                - min(getattr(x.MinPoint, a) for x in b)
            ),
            1,
        )
        for a in "XYZ"
    )


def step_check(pairs):
    """read every STEP file back and compare it with its CAD document; imports are closed without saving"""
    bad = []
    for fn, src in pairs:
        want = vol_box(app.Documents.Open(src, src.endswith(".iam")))
        d = app.Documents.Open(fn, False)
        got = vol_box(d)
        d.Close(True)
        if (
            abs(got[0] / want[0] - 1) > 0.005
            or max(abs(a - b) for a, b in zip(got[1], want[1])) > 0.5
        ):
            bad.append((os.path.basename(fn), want, got))
    print(len(pairs), "STEP files read back,", len(bad), "differ", bad[:5])
    return bad


GPR = {
    "Base": 1,
    "Strap": 1,
    "Pinion": 1,
    "Idler": 1,
    "DriveA": 1,
    "DriveB": 1,
    "Follower": 2,
    "JawA": 1,
    "JawB": 1,
}  # printed parts of the parallel gripper
GP = R + r"\slim\gripper_parallel"
DCP = os.path.dirname(R) + r"\display_case"


def others(out):
    """gripper (meshes for print_files.py and STEP), display case and the layout of the flat box (STEP only); their CAD files are only read. Returns pairs for step_check"""
    info = json.load(open(out + r"\cad.json"))
    pairs = []

    def one(src, fn):
        d = app.Documents.Open(src, src.endswith(".iam"))
        step_of(d, fn)
        pairs.append((fn, src))
        return d

    for k, n in GPR.items():
        d = one(GP + f"\\SG_{k}.ipt", STP + f"\\gripper\\SG_{k}.stp")
        obj_of(d, out + f"\\SG_{k}.obj", 0)
        info["SG_" + k] = {
            "qty": n,
            "bodies": d.ComponentDefinition.SurfaceBodies.Count,
            "cm3": sum(b.Volume(1e-4) for b in d.ComponentDefinition.SurfaceBodies),
        }
    one(GP + r"\SG_Gripper.iam", STP + r"\gripper\SG_Gripper.stp")
    for k in ("Front", "Back", "Hood", "Leg", "Tray", "PushPin"):
        one(DCP + f"\\DC_{k}.ipt", STP + f"\\display_case\\DC_{k}.stp")
    one(DCP + r"\DC_Case.iam", STP + r"\display_case\DC_Case.stp")
    for f in sorted(os.listdir(R + r"\ur_study")):
        if f.startswith("US_B_") and f.endswith(".ipt"):
            one(
                R + "\\ur_study\\" + f,
                STP + "\\box_LAYOUT_NOT_FINAL\\" + f[:-4] + ".stp",
            )
    json.dump(info, open(out + r"\cad.json", "w"), indent=0)
    return pairs
