"""Stand-in for the electronics box in the page and in Unity until hardware/base_ur/ is designed: one plain block.

Run: `uv run python simulation/tools/ur_box_block.py`. Writes simulation/Assets/Models_UR/Box/ in the format of the CAD
export. It refuses to replace a real CAD export.
"""

import json
import sys
import tomllib

import numpy as np
from web_model import MODELS

from robotic_arm.collision import BODIES

NAME = "ur_box_block.py"


def block_obj(low: np.ndarray, high: np.ndarray) -> str:
    """OBJ text of a closed box between two corners, normals outwards."""
    lines, normals = [], []
    for axis in range(3):
        for side in (0, 1):
            u, v = (axis + 1) % 3, (axis + 2) % 3
            corners = []
            for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
                p = low.copy()
                p[axis] = (low, high)[side][axis]
                p[u], p[v] = (low, high)[a][u], (low, high)[b][v]
                corners.append(p)
            # Counter-clockwise seen from outside, so the far side of the axis keeps this order.
            for p in corners if side else corners[::-1]:
                lines.append("v " + " ".join(f"{x:.3f}" for x in p))
            normals.append(
                "vn " + " ".join(str((2 * side - 1) * (i == axis)) for i in range(3))
            )
    for face in range(6):
        i, n = 4 * face + 1, face + 1
        normals += [
            f"f {i}//{n} {i + 1}//{n} {i + 2}//{n}",
            f"f {i}//{n} {i + 2}//{n} {i + 3}//{n}",
        ]
    return "\n".join(lines + normals) + "\n"


def main() -> None:
    """Write the block; its size is the first box of the group Box in config/collision.toml."""
    folder = MODELS / "Box"
    target = folder / "box.json"
    if (
        target.exists()
        and json.loads(target.read_text(encoding="utf-8"))["generated_by"] != NAME
    ):
        sys.exit("Models_UR/Box holds a CAD export already, nothing written")
    body = np.array(
        tomllib.loads(BODIES.read_text(encoding="utf-8"))["Box"]["boxes"][0], float
    )
    body[[2, 5]] -= body[2]  # stands on the table; J1 axis at x = y = 0
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "Block_Tray.obj").write_text(
        block_obj(body[:3], body[3:]), encoding="utf-8"
    )
    part = {
        "path": "Block",
        "file": "Block_Tray.ipt",
        "obj": "Block_Tray.obj",
        "after_joint": 0,
        "internal": False,
        "matrix": np.eye(4).ravel().tolist(),
    }
    export = {
        "obj_unit_mm": 1.0,
        "origin_m": [0, 0, 0],
        "bbox_mm": body.tolist(),
        "joints": [],
        "grip_mm": [],
    }
    export |= {"source": "config/collision.toml", "generated_by": NAME, "parts": [part]}
    target.write_text(json.dumps(export, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
