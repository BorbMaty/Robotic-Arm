"""Print the [[mass]] tables of config/loads.toml from the CAD masses of the UR-type arm.

Run: uv run python simulation/tools/ur_masses.py, then paste the result over the old tables.
"""

import json
from collections import defaultdict
from pathlib import Path

CAD = Path(__file__).parents[2] / "hardware/arm/ur/masses.json"
# (link, joint assembly) -> name; the link is the one that carries the part.
NAMES = {
    (1, "U1"): "J1 drive and head",
    (1, "U2"): "J2 output",
    (2, "U2"): "J2 drive and upper arm",
    (2, "U3"): "J3 drive",
    (3, "U3"): "J3 output and forearm",
    (3, "U4"): "J4 drive",
    (4, "U4"): "J4 output",
    (4, "U5"): "J5 drive",
    (5, "U5"): "J5 output",
    (5, "U6"): "J6 drive",
    (6, "U6"): "J6 output and flange",
}
RISE_MM = 60.5  # masses.json counts link 6 from the J4 axis height, its frame sits on the J6 axis


def main() -> None:
    """Sum the parts per link and joint assembly. J0 (the foot) is in [base]."""
    rows = defaultdict(list)
    for link, part, *xyz, grams, _ in json.loads(CAD.read_text(encoding="utf-8")):
        rows[link, part.split("/")[0]].append((*xyz, grams))
    foot = sum(r[3] for r in rows.pop((0, "U1")))
    for key, parts in sorted(rows.items()):
        kg = sum(r[3] for r in parts) / 1000
        x, y, z = (sum(r[i] * r[3] for r in parts) / kg / 1e6 for i in range(3))
        z -= RISE_MM / 1000 if key[0] == 6 else 0
        print(f'[[mass]]\nname = "{NAMES[key]}"\nafter_joint = {key[0]}')
        print(f"x = {x:.4f}\ny = {y:.4f}\nz = {z:.4f}")
        for name, k in (("light", 0.8), ("expected", 1), ("heavy", 1.2)):
            print(f"{name}_kg = {kg * k:.3f}")
        print('source = "cad"\n')
    print(f"# foot on the box: {foot / 1000:.3f} kg")


if __name__ == "__main__":
    main()
