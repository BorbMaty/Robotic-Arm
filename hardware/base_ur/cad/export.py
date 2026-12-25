# ruff: noqa - build scripts that share one Inventor session namespace, not importable modules
"""Exports of the flat box: meshes and box.json for Unity and the web page, STEP, fine meshes for print_files.py. Saves no CAD file.

Run after asm.py and hardware/arm/ur/cad/export_unity.py + export_print.py (their obj_of, step_of and step_check are used).
Frame of box.json: J1 axis at table level, so the box is moved by -arm_fwd along X.
"""

B_OUT = os.path.dirname(os.path.dirname(R)) + r"\simulation\Assets\Models_UR\Box"
B_STP = BU + r"\export\step"
B_COL = {
    **{k: "white" for k in ("Tray", "Lid", "UnoClip", "CableRest", "D_Leads")},
    **{k: "purple" for k in ("Bridge", "TermCover", "LeadGate")},
    **{k: "metal" for k in ("D_PSU", "D_Screws")},
    **{k: "black" for k in ("D_Inlet", "D_Fan", "D_Wires", "D_Uno", "D_Pi", "D_Small")},
}


def box_unity():
    """one OBJ per part and box.json; the box of all vertices is compared with the CAD"""
    fwd = VB["arm_fwd"]
    parts, lo, hi = [], [9e9] * 3, [-9e9] * 3
    for n in BUN:
        d = app.Documents.Open(BU + rf"\BU_{n}.ipt", False)
        obj_of(d, B_OUT + rf"\BU_{n}.obj", OBJ_MEDIUM)
        vs, _ = read_obj(B_OUT + rf"\BU_{n}.obj")
        r = d.ComponentDefinition.RangeBox
        for i, a in enumerate("XYZ"):
            m, M = min(v[i] for v in vs), max(v[i] for v in vs)
            assert (
                abs(m - 10 * getattr(r.MinPoint, a)) < 0.3
                and abs(M - 10 * getattr(r.MaxPoint, a)) < 0.3
            ), (n, a, m, M)
            s = -fwd if i == 0 else 0
            lo[i], hi[i] = min(lo[i], m + s), max(hi[i], M + s)
        parts.append(
            {
                "path": n,
                "file": f"BU_{n}.ipt",
                "obj": f"BU_{n}.obj",
                "after_joint": 0,
                "internal": False,
                "colour": next(c for k, c in B_COL.items() if n.startswith(k)),
                "matrix": [
                    1.0,
                    0.0,
                    0.0,
                    -fwd,
                    0.0,
                    1.0,
                    0.0,
                    0.0,
                    0.0,
                    0.0,
                    1.0,
                    0.0,
                    0.0,
                    0.0,
                    0.0,
                    1.0,
                ],
            }
        )
    data = {
        "obj_unit_mm": 1.0,
        "origin_m": [0, 0, 0],
        "bbox_mm": [round(x, 3) for x in lo + hi],
        "joints": [],
        "grip_mm": [],
        "source": "hardware/base_ur/BU_Box.iam",
        "generated_by": "hardware/base_ur/cad/export.py",
        "frame": "Right-handed, Z up, X forward, Y left; origin: J1 axis at table level. The outer walls are 285 x 285 x 78 mm; inlet, plugs, cable rest and PSU screws stand out of them.",
        "parts": parts,
    }
    with open(B_OUT + r"\box.json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, indent=1)
    print(len(parts), "parts, bbox", data["bbox_mm"])


def box_print(out):
    """finest mesh of every printed part and cad.json with its volume"""
    os.makedirs(out, exist_ok=True)
    info = {}
    for n, _ in BUPARTS:
        d = app.Documents.Open(BU + rf"\BU_{n}.ipt", False)
        obj_of(d, out + rf"\BU_{n}.obj", 0)
        b = d.ComponentDefinition.SurfaceBodies
        info["BU_" + n] = {
            "qty": 1,
            "bodies": b.Count,
            "cm3": sum(x.Volume(1e-4) for x in b),
        }
    json.dump(info, open(out + r"\cad.json", "w"), indent=0)


def box_step():
    """STEP of the printed parts and of the whole box, read back and compared with the CAD"""
    pairs = [
        (BU + rf"\BU_{n}.ipt", B_STP + rf"\parts\BU_{n}.stp") for n, _ in BUPARTS
    ] + [(BU + r"\BU_Box.iam", B_STP + r"\BU_Box.stp")]
    for src, fn in pairs:
        step_of(app.Documents.Open(src, src.endswith(".iam")), fn)
    return step_check([(fn, src) for src, fn in pairs])
