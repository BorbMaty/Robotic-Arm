"""STL files in print orientation and print_list.json for the UR3-type arm, from the meshes that cad/export_print.py wrote.

Every mesh is turned so that its chosen side points up, set on z = 0 and centred, then checked: closed (every edge used twice, in opposite
directions), volume equal to the CAD, one body, size within the bed. Overhangs steeper than 45 deg are measured for the support note.
Run: uv run python hardware/arm/ur/print_files.py <folder with the OBJ files and cad.json>
"""

import json
import struct
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
OUT = HERE / "export" / "stl"
A1, MINI = (256, 256, 256), (180, 180, 180)  # mm, bed and height

# side of the CAD part that points up on the bed; joint axis z unless noted. Default +z.
# Housings stand on the cap end: bearing shoulder and chamber floor face up and need no support. Encoder mounts lie on their side: the clip then prints in one layer plane.
UP = {
    "GapRing": "-z",
    "WebRing": "-z",
    "Eccentric": "-z",
    "EncMount": "+y",
    "MuxTray": "+x",
    "BandUp": "+x",
    "BandFore": "+x",
}
# parallel gripper: the positions of its own README and stl folder
UP_SG = {"Base": "+z", "JawA": "+y", "JawB": "-y"}
FACES_SG = {
    "Base": "rim on the flange, pin holes, servo seat",
    "Strap": "pin bores",
    "Pinion": "teeth, horn seat",
    "Idler": "teeth, bore",
    "DriveA": "teeth, bores",
    "DriveB": "teeth, bores",
    "Follower": "bores",
    "JawA": "pad face, pin bores",
    "JawB": "pad face, pin bores",
}
GEARS = ("Sun", "Planet", "Planet1", "Planet2", "Carrier1", "RingGear")
FACES = {
    "Housing": "bearing seat with its shoulder, cartridge bore, chamber wall; at J1/J2 the ring pin holes",
    "Hub": "bearing seat (outside), dowel and pin holes, insert holes",
    "OutPlate": "encoder teeth, both flat faces, dowel holes",
    "Disc": "lobe outline, bearing bore, output holes",
    "Eccentric": "four bearing seats, shaft bore",
    "WebRing": "teeth, bearing seat, ring pin holes",
    "RingGear": "both tooth rings, outside diameter",
    "Carrier": "hexagon, pin holes",
    "Carrier1": "sun teeth, pin holes, blind shaft bore",
    "EncMount": "bearing seat of the 6800, four board posts, curved tongue",
    "EncPinion": "teeth, bearing seat, magnet pocket",
    "MotorPlate": "motor face, outside diameter",
    "Elbow": "joint face with dowel holes, spigot of the forearm tube",
    "Foot": "joint face with dowel holes, wide end on the bridge",
    "Flange": "both faces, 52 mm rim, snap grooves and steps in the window",
    "WireCover": "two snaps, 1.2 mm tongue, rounded inner edge",
    "Spacer": "both faces: they set the bearing pair",
}
# parts whose mass or stress counted as solid and that carry load: print them solid
SOLID = {
    "Hub",
    "Disc",
    "Eccentric",
    "Carrier",
    "Carrier1",
    "Sun",
    "Planet",
    "Planet1",
    "Planet2",
    "OutPlate",
    "StopBlock",
    "StopBlockB",
    "EncPinion",
    "Spacer",
    "EncShim",
    "GapRing",
    "PodLid",
    "WireCover",
    "BandUp",
    "BandFore",
    "Flange",
}


def read(path):
    """vertices (n, 3) with doubles merged, triangles (m, 3)"""
    v, f = [], []
    for line in path.read_text().splitlines():
        if line.startswith("v "):
            v.append([float(x) for x in line.split()[1:4]])
        elif line.startswith("f "):
            f.append([int(x.split("/")[0]) - 1 for x in line.split()[1:]])
    v = np.array(v)
    _, first, back = np.unique(
        np.round(v, 4), axis=0, return_index=True, return_inverse=True
    )
    f = back.ravel()[np.array(f)]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    return v[first], f


def open_edges(f):
    """number of edges that are not used exactly once in each direction"""
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    n = f.max() + 1
    a = e[:, 0].astype(np.int64) * n + e[:, 1]
    b = e[:, 1].astype(np.int64) * n + e[:, 0]
    ua, ca = np.unique(a, return_counts=True)
    ub, cb = np.unique(b, return_counts=True)
    both = np.intersect1d(ua, ub)
    return int(
        len(ua)
        + len(ub)
        - 2 * len(both)
        + (ca[np.isin(ua, both)] != cb[np.isin(ub, both)]).sum()
    )


def turn(v, up):
    """rotate so that the axis `up` (+x, -z ...) points to +z"""
    s, k = (1 if up[0] == "+" else -1), "xyz".index(up[1])
    if k == 2:
        return v if s > 0 else v * [1, -1, -1]
    # cyclic change of axes keeps the part right-handed, a second half turn gives the other sign
    v = np.roll(v, 2 - k, axis=1)
    return v if s > 0 else v * [1, -1, -1]


def measure(v, f):
    """(volume cm3, area of overhangs steeper than 45 deg above the first layer in cm2, contact area on the bed in cm2, normals)"""
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    n = np.cross(b - a, c - a)
    area = np.linalg.norm(n, axis=1) / 2
    n = n / np.maximum(2 * area, 1e-12)[:, None]
    vol = np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6000
    low = np.minimum(np.minimum(a[:, 2], b[:, 2]), c[:, 2])
    down = n[:, 2] < -0.72
    return (
        vol,
        area[down & (low > 0.3)].sum() / 100,
        area[(n[:, 2] < -0.99) & (low < 0.05)].sum() / 100,
        n,
    )


def main(src):
    """write all STL files and the list; stops at the first broken mesh"""
    cad = json.loads((src / "cad.json").read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    rows, bad = [], []
    for k, info in sorted(cad.items()):
        joint, name = k[:2], k.split("_", 1)[1]
        v, f = read(src / f"{k}.obj")
        up = (
            UP_SG.get(name, "+x")
            if joint == "SG"
            else "-z"
            if k == "U1_Housing"
            else UP.get(name, "+z")
        )  # its J2 boss reaches lower than the cap end
        v = turn(v, up)
        v = v - [*(v[:, :2].min(0) + v[:, :2].max(0)) / 2, v[:, 2].min()]
        vol, over, foot, n = measure(v, f)
        size = np.ptp(v, axis=0)
        gaps = open_edges(f)
        if (
            gaps
            or abs(vol / info["cm3"] - 1) > 0.01
            or info["bodies"] != 1
            or (size > 250).any()
        ):
            bad.append(
                f"{k}: {gaps} open edges, volume {vol:.3f} against {info['cm3']:.3f}, bodies {info['bodies']}, size {size.round(1)}"
            )
        tri = np.zeros(len(f), dtype=[("n", "<3f4"), ("p", "<9f4"), ("a", "<u2")])
        tri["n"], tri["p"] = n, v[f].reshape(-1, 9)
        (OUT / f"{k}.stl").write_bytes(
            k.encode().ljust(80) + struct.pack("<I", len(f)) + tri.tobytes()
        )
        fine = joint in ("U4", "U5", "U6") and name in GEARS and name != "RingGear"
        purple, black = (
            name in ("Cap", "ElbowCap", "WireCover"),
            name in ("GapRing", "BandUp", "BandFore", "Flange", "PodLid"),
        )
        solid = (
            name in SOLID or joint == "SG"
        )  # the gripper was weighed and calculated solid
        rows.append(
            {
                "part": k,
                "file": f"stl/{k}.stl",
                "quantity": info["qty"],
                "joint": "gripper" if joint == "SG" else f"J{joint[1]}",
                "nozzle_mm": 0.2 if fine else 0.4,
                "printer": "A1 mini"
                if (size + 5 < MINI).all() and max(size) < 100
                else "A1",
                "material": "PETG",
                "colour": "purple" if purple else "black" if black else "white",
                "supports": bool(over > 0.6),
                "overhang_over_45deg_cm2": round(over, 2),
                "bed_contact_cm2": round(foot, 2),
                "up": up,
                "size_mm": [round(float(x), 1) for x in size],
                "solid_mass_g": round(info["cm3"] * 1.27, 1),
                "critical_faces": FACES_SG[name]
                if joint == "SG"
                else FACES.get(name, "teeth and bore" if name in GEARS else "none"),
                "walls": 4 if solid or fine else 5,
                "infill_percent": 100 if solid or fine else 40,
                "reason": "gear or load path, calculated as solid"
                if solid or fine or name == "RingGear"
                else "shell; mass was counted solid, so 40 % infill is on the light side of the calculation",
            }
        )
        if name in ("RingGear", "WebRing"):
            rows[-1]["infill_percent"] = 100
    (HERE / "export" / "print_list.json").write_text(
        json.dumps(rows, indent=1), encoding="utf-8", newline="\n"
    )
    for r in rows:
        print(
            f"{r['part']:16} x{r['quantity']} {r['size_mm']} up {r['up']} overhang {r['overhang_over_45deg_cm2']} bed {r['bed_contact_cm2']}"
        )
    n = {p.stem for p in OUT.glob("*.stl")}
    assert n == set(cad), f"files and parts differ: {n ^ set(cad)}"
    print(
        len(rows),
        "files,",
        sum(r["quantity"] for r in rows),
        "pieces,",
        round(sum(r["quantity"] * r["solid_mass_g"] for r in rows)),
        "g solid",
    )
    assert not bad, "\n".join(bad)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
