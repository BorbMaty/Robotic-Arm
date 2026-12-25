"""Pack the printed parts of the arm (or the box) onto plates and slice them with Bambu Studio. It never prints.

Reads export/print_list.json, writes one folder per plate to print/: the project for Bambu Studio, its report and plate.json.
Run with the Python of the slicer tool, which has the bambu_studio_mcp package (Windows path; elsewhere `uv tool dir`):
    <uv tool dir>/bambu-studio-mcp/Scripts/python hardware/arm/ur/print_plates.py [folder, default this one]
The box: the same with hardware/base_ur at the end.
"""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).parent
EXPORT, OUT = HERE / "export", HERE / "print"
BED_MM = {
    "A1": 236,
    "A1 mini": 168,
}  # usable square; leaves room for the brim and the nozzle wipe
LARGEST_MM = 250  # a single part this long still fits the A1, on a plate of its own
GAP_MM = 7  # between parts: brim and tree supports of both neighbours
COLOUR = {"white": "#F2F2F2", "purple": "#5F2D8C", "black": "#1A1A1A"}
STL = np.dtype([("n", "<3f4"), ("v", "<(3,3)f4"), ("a", "<u2")])


def plate_of(p: dict) -> str:
    """Name of the group a part is printed with: everything on a plate shares nozzle, layer height and filament."""
    if p["nozzle_mm"] == 0.2:
        return "small_gears"  # one nozzle change for all of them
    if p["part"].endswith("_Spacer"):
        return "spacers"  # 0.5 mm thick, needs 0.1 mm layers
    if p["colour"] != "white":
        return f"all_{p['colour']}"
    return f"{p['joint']}_white_{'support' if p['supports'] else 'plain'}"


def read_stl(path: Path) -> np.ndarray:
    """Records of a binary STL."""
    return np.frombuffer(path.read_bytes(), STL, offset=84).copy()


def pack(parts: list[dict], bed: float) -> list[list[tuple[dict, float, float]]]:
    """Rows of parts, deepest first; a new plate when one is full. Returns (part, x, y) of each lower corner."""
    plates, x, y, row = [[]], 0.0, 0.0, 0.0
    for p in sorted(parts, key=lambda p: -p["size_mm"][1]):
        w, d = p["size_mm"][:2]
        if max(w, d) > LARGEST_MM:
            raise ValueError(f"{p['part']} does not fit on a {bed} mm bed")
        if x and x + w > bed:
            x, y, row = 0.0, y + row + GAP_MM, 0.0
        if y and y + d > bed:
            plates.append([])
            x, y, row = 0.0, 0.0, 0.0
        plates[-1].append((p, x, y))
        x, row = x + w + GAP_MM, max(row, d)
    return plates


def slice_plate(job: tuple) -> dict:
    """Write the placed meshes of one plate and slice them as one object, so every part keeps its own settings."""
    from bambu_studio_mcp.engine import Engine

    name, placed = job
    first = placed[0][0]
    stl_dir = (
        OUT / name / "placed"
    )  # own folder per plate: Bambu Studio always calls its G-code plate_1.gcode
    stl_dir.mkdir(parents=True, exist_ok=True)
    parts = []
    for i, (p, x, y) in enumerate(placed):
        mesh = read_stl(EXPORT / p["file"])
        mesh["v"] += np.array([x, y, 0], "f4") - mesh["v"].reshape(-1, 3).min(0)
        path = stl_dir / f"{i:02}_{p['part']}.stl"
        path.write_bytes(bytes(80) + np.uint32(len(mesh)).tobytes() + mesh.tobytes())
        solid = p["infill_percent"] == 100
        settings = {
            "wall_loops": p["walls"],
            "sparse_infill_density": f"{p['infill_percent']}%",
            "sparse_infill_pattern": "zig-zag"
            if solid
            else "gyroid",  # 100 % works with zig-zag only
        }
        parts.append({"path": str(path), "filament": 1, "settings": settings})
    shared = {
        "curr_bed_type": "Textured PEI Plate",  # the default cool plate is refused for PETG
        "wall_generator": "arachne",  # classic leaves voids at the tooth roots
        "enable_support": int(any(p["supports"] for p, *_ in placed)),
    }
    if name.startswith("spacers"):
        shared["layer_height"] = 0.1
    result = Engine().slice_objects(
        [{"name": name, "parts": parts, "settings": {}, "copies": 1}],
        str(OUT / name),
        job_printer(placed),
        first["nozzle_mm"],
        None,
        [{"preset": "Generic PETG", "color": COLOUR[first["colour"]]}],
        None,
        shared,
        False,
        False,
        name,
    )
    return {"plate": name, "parts": [p["part"] for p, *_ in placed], "result": result}


def job_printer(placed: list[tuple]) -> str:
    """The A1 mini if everything on the plate lies within its bed and no part is listed for the A1."""
    if any(p["printer"] == "A1" for p, *_ in placed):
        return "A1"
    far = max(max(x + p["size_mm"][0], y + p["size_mm"][1]) for p, x, y in placed)
    high = max(p["size_mm"][2] for p, *_ in placed)
    return "A1 mini" if far <= BED_MM["A1 mini"] and high < 175 else "A1"


def main() -> None:
    """Slice every plate."""
    groups: dict[str, list[dict]] = {}
    for p in json.loads((EXPORT / "print_list.json").read_text(encoding="utf-8")):
        groups.setdefault(plate_of(p), []).extend([p] * p["quantity"])
    jobs = []
    for name, parts in groups.items():
        small = all(max(p["size_mm"][:2]) <= BED_MM["A1 mini"] for p in parts)
        plates = pack(parts, BED_MM["A1 mini" if small else "A1"])
        # One plate on the big printer is less work than two on the small one.
        if len(plates) > 1 and parts[0]["nozzle_mm"] != 0.2:
            plates = pack(parts, BED_MM["A1"])
        jobs += [
            (name if len(plates) == 1 else f"{name}_{i + 1}", p)
            for i, p in enumerate(plates)
        ]
    with ProcessPoolExecutor(4) as pool:
        for done in pool.map(slice_plate, jobs):
            (OUT / done["plate"] / "plate.json").write_text(
                json.dumps(done, indent=1), encoding="utf-8"
            )
            print(
                done["plate"],
                len(done["parts"]),
                json.dumps(done["result"])[: 1500 if len(jobs) < 3 else 300],
            )


if __name__ == "__main__":
    main()
