"""Two-storey base box: tipping, deck temperature and arm clearance, compared with the flat box.

All results are estimates. Assumed values are in the constants below; nothing here was measured on a real box.
Run: uv run python hardware/base_slim/checks.py
"""

import itertools
import math
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1] / "arm" / "slim"))
import json

import loads

from robotic_arm.loads import Mass, load_arm, load_loads, tipping_factor

TILE_T = 0.006  # m, the J1 foot stands on the tile
SHOULDER_MM = 174.4 + 6.0
BOX_MM = {  # x0, x1, half width, height with lid, front edge of the tile
    "flat (today's box)": (-335, -100, 142.5, 78.0, 100),
    "two-storey": (-235, -85, 142.5, 128.5, 100),
}
ELECTRONICS_KG = 1.35  # config/loads.toml: 1.91 total - 0.56 printed; mostly the PSU
PRINT_KG = 0.56  # light print; the solid prints weigh more, which only helps


def tipping(name: str) -> list[float]:
    """Tipping factor still and with a 5 N push, arm level, worst J1 angle."""
    x0, x1, hw, _, xf = BOX_MM[name]
    rows = json.loads((loads.HERE / "masses.json").read_text())
    cfg = load_loads()
    cfg["base"]["turret_kg"] = sum(r[6] for r in rows if r[2] <= 1) / 1000
    cfg["base"]["box_kg"] = ELECTRONICS_KG + PRINT_KG
    # PSU 21 mm behind the middle of the flat box's rear half; the light print sits around the box centre
    psu_x = x0 + 10 + 113.7 / 2
    cfg["base"]["box_x"] = (
        (0.95 * psu_x + (ELECTRONICS_KG - 0.95 + PRINT_KG) * (x0 + x1) / 2)
        / (ELECTRONICS_KG + PRINT_KG)
        / 1000
    )
    cfg["base"]["footprint"] = [
        [a / 1000, b / 1000]
        for a, b in (
            (xf, 120),
            (x1, hw),
            (x0, hw),
            (x0, -hw),
            (x1, -hw),
            (xf, -120),
        )
    ]
    arm = replace(
        load_arm(),
        upper_arm=loads.L2 / 1000,
        forearm=(loads.XW - loads.L2) / 1000,
        side_offset=0.0,
        shoulder_height=SHOULDER_MM / 1000,
    )
    origin = {2: 0, 3: loads.L2, 4: loads.XW, 5: loads.XW, 6: loads.XW}
    ms = [
        Mass(str(i), g, ((x - origin[g]) / 1000, y / 1000, z / 1000), m)
        for i, (g, (x, y, z), m) in enumerate(loads.parts()[0])
    ]
    return [tipping_factor(cfg, arm, ms, p)[0] for p in (0.0, 5.0)]


def deck_temperature(
    p_out_w: float, room_c: float = 25.0
) -> tuple[float, float, float]:
    """Estimated (PSU case, upper-storey air, deck) temperature, deg C. A lumped estimate, not a simulation.

    Assumed: PSU efficiency 0.85; PSU fan off, so the case cools only by itself (the careful case);
    10 W/(m2 K) from the case (radiation + free convection), the air around it 5 K over the room;
    13 W in the upper storey (Pi 5, six A4988 6, Unos and XL4015 2), 1.5 l/s of air from the 40 mm driver fan.
    """
    loss = p_out_w * (1 / 0.85 - 1)
    area = 0.2143 * 0.1137 * 2 + 2 * (0.2143 + 0.1137) * 0.0503
    case = room_c + 5 + loss / (10 * area)
    upper = room_c + 13 / (1.2 * 1005 * 0.0015)
    gap = 0.028 / 0.0072 + 5.0  # conduction through 7.2 mm of still air + radiation
    top, sheet = 8.0, 0.20 / 0.003  # free convection above; 3 mm PETG
    flux = (case - upper) / (1 / gap + 1 / sheet + 1 / top)
    return case, upper, case - flux / gap


def segments(q1, q2, q3, q5):
    """Capsules of the arm: (start, end, radius) in mm; J4 and J6 don't move these axes. J2 up = positive."""
    s = np.array([0.0, 0.0, SHOULDER_MM])
    rad, up = np.array([math.cos(q1), math.sin(q1), 0]), np.array([0, 0, 1.0])
    side = np.array([-math.sin(q1), math.cos(q1), 0])

    def ray(a):
        return math.cos(a) * rad + math.sin(a) * up

    a1, a2, a3 = q2, q2 - q3, q2 - q3 - q5
    e = s + loads.L2 * ray(a1)
    w = e + (loads.XW - loads.L2) * ray(a2)
    t = w + 106 * ray(a3)
    return [
        (s - 63 * side, s + 63 * side, 42.5),
        (s + 69 * side, e + 69 * side, 42.5),
        (e - 55 * side, e + 55 * side, 36.0),
        (e, w, 37.0),
        (w - 45 * side, w + 48 * side, 31.0),
        (w, t, 29.0),
    ]


def arm_grid(box) -> dict:
    """Coarse pose grid over the whole J1 range: how many poses that clear the table hit the box.

    Careful side: the joint cans have round ends here, so poses at J1 = +-90 are reported that are free in CAD.
    """
    x0, x1, hw, h, _ = box
    lo, hi = np.array([x0, -hw, 0]), np.array([x1, hw, h])
    out = {"clear of the table": 0, "hit": 0, "hit, gripper in front (x > 0)": 0}
    out["hit, arm level or higher and gripper level or higher"] = 0
    f = np.linspace(0, 1, 9)[:, None]
    for d in itertools.product(
        range(-150, 151, 15),
        range(-20, 201, 20),
        range(-115, 116, 23),
        (-90, -45, 0, 45, 90),
    ):
        seg = segments(*(math.radians(a) for a in d))
        pts = [(a + f * (b - a), r) for a, b, r in seg]
        if min(float((p[:, 2] - r).min()) for p, r in pts[1:]) < 0:
            continue
        out["clear of the table"] += 1
        hit = any(
            (np.linalg.norm(p - np.clip(p, lo, hi), axis=1) < r).any() for p, r in pts
        )
        out["hit"] += hit
        tip = seg[-1][1]
        out["hit, gripper in front (x > 0)"] += hit and tip[0] > 0
        out["hit, arm level or higher and gripper level or higher"] += (
            hit and min(seg[3][1][2], tip[2]) >= SHOULDER_MM - 1
        )
    return {k: int(v) for k, v in out.items()}


def main() -> None:
    """Print the comparison and stop when a pass limit of the layout is missed."""
    for name, box in BOX_MM.items():
        still, push = tipping(name)
        print(
            f"{name}: footprint {box[4] - box[0]:.0f} x {2 * box[2]:.0f} mm, {box[3]:.1f} mm high"
        )
        print(
            f"  tipping still {still:.2f} (limit 2.0), 5 N push {push:.2f} (limit 1.5)"
        )
        print(f"  arm grid: {arm_grid(box)}")
        assert still >= 2.0, "STOP: tips"
        assert push >= 1.5, "STOP: tips with a push"
    for p, room in ((40, 25), (100, 25), (100, 30), (150, 30)):
        case, upper, deck = deck_temperature(p, room)
        print(
            f"PSU {p} W, room {room} C: case {case:.0f}, upper air {upper:.0f}, deck {deck:.0f} C (limit 55)"
        )


if __name__ == "__main__":
    main()
