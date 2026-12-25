"""STL files of the flat box in print orientation and print_list.json, from the meshes that cad/export.py (box_print) wrote.

Same checks as for the arm (hardware/arm/ur/print_files.py): closed mesh, volume equal to the CAD, one body, fits the bed.
Run: uv run python hardware/base_ur/print_files.py <folder with the OBJ files and cad.json>
"""

import json
import struct
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "arm" / "ur"))
from print_files import measure, open_edges, read, turn

# side of the CAD part that points up on the bed; default +z. Lids and bridge lie on their outside
UP = {
    k: "-z"
    for k in (
        "Bridge",
        "LidFront",
        "LidRight",
        "LidLeft",
        "LidPSU",
        "LidMains",
        "TermCover",
    )
}
UP |= {"UnoClip": "+x", "LeadGate": "-z"}
PURPLE = ("Bridge", "TermCover", "LeadGate")
FACES = {
    "Bridge": "ring under the foot, 8 foot holes, 6 screw holes",
    "Tray_RL": "wall x -7.8 (seam), inlet window, insert holes, 24 V gate",
    "Tray_RR": "wall x -7.8 (seam), PSU screw holes",
    "Tray_FL": "rib tops and columns (carry the arm), insert holes, Uno A groove and rail",
    "Tray_FR": "rib tops and columns (carry the arm), insert holes, plug windows",
    "LeadGate": "two wire slots",
}


def main(src):
    """write all STL files and the list; stops if a mesh is broken"""
    cad = json.loads((src / "cad.json").read_text())
    out = HERE / "export" / "stl"
    out.mkdir(parents=True, exist_ok=True)
    rows, bad = [], []
    for k, info in cad.items():
        name = k[3:]
        v, f = read(src / f"{k}.obj")
        up = UP.get(name, "+z")
        v = turn(v, up)
        v = v - [*(v[:, :2].min(0) + v[:, :2].max(0)) / 2, v[:, 2].min()]
        vol, over, foot, n = measure(v, f)
        size, gaps = np.ptp(v, axis=0), open_edges(f)
        if (
            gaps
            or abs(vol / info["cm3"] - 1) > 0.01
            or info["bodies"] != 1
            or (size > 250).any()
        ):
            bad.append(
                f"{k}: {gaps} open edges, volume {vol:.2f} against {info['cm3']:.2f}, bodies {info['bodies']}, size {size}"
            )
        tri = np.zeros(len(f), dtype=[("n", "<3f4"), ("p", "<9f4"), ("a", "<u2")])
        tri["n"], tri["p"] = n, v[f].reshape(-1, 9)
        (out / f"{k}.stl").write_bytes(
            k.encode().ljust(80) + struct.pack("<I", len(f)) + tri.tobytes()
        )
        load = name == "Bridge"
        rows.append(
            {
                "part": k,
                "file": f"stl/{k}.stl",
                "quantity": info["qty"],
                "joint": "box",
                "nozzle_mm": 0.4,
                "printer": "A1 mini" if max(size) < 100 else "A1",
                "material": "PETG",
                "colour": "purple" if name in PURPLE else "white",
                "supports": bool(over > 0.6),
                "overhang_over_45deg_cm2": round(over, 2),
                "bed_contact_cm2": round(foot, 2),
                "up": up,
                "size_mm": [round(float(x), 1) for x in size],
                "solid_mass_g": round(info["cm3"] * 1.27, 1),
                "critical_faces": FACES.get(name, "none"),
                "walls": 5,
                "infill_percent": 60 if load else 40,
                "reason": "carries the arm"
                if load
                else "walls of 3 to 4 mm come out solid with 5 walls",
            }
        )
        print(
            f"{k:14} {rows[-1]['size_mm']} up {up} overhang {over:.2f} bed {foot:.1f} cm2"
        )
    (HERE / "export" / "print_list.json").write_text(
        json.dumps(rows, indent=1), encoding="utf-8", newline="\n"
    )
    print(len(rows), "files,", round(sum(r["solid_mass_g"] for r in rows)), "g solid")
    assert not bad, "\n".join(bad)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
