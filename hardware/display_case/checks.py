"""Does the display case tip or slide when it is pressed? Volumes and centres are from the CAD parts, masses are assumed.

Run: uv run python hardware/display_case/checks.py
"""

import math

LEAN = math.radians(60)
G = 9.81
SOLID = 0.7  # assumed: printed mass / solid mass, 3 walls and 25 % infill
DISPLAY_KG = 0.2  # assumed, not weighed; a light display is the worse case
PUSH_N = 5.0
H_TABLE = -71.4  # mm, table below the case origin (h_t)
FOOT_REAR, FOOT_SIDE = 115.0, (-81.0, 77.0)  # mm, lg_b and outer faces of the legs
# cm3 and centre x, y, z in the case frame, mm
PARTS = [
    (68.4, -5.1, 2.8, 1.2),  # front
    (56.7, -2.0, 3.8, -15.2),  # back
    (33.9, 131.4, 23.0, -11.5),  # hood
    (43.0, -76.0, -13.7, -58.8),  # legs
    (43.0, 72.0, -13.7, -58.8),
    (37.8, -2.0, -25.1, -86.7),  # tray
]
TRAY = (-2.0, -25.1, -86.7)


def table(y, z):
    """distance to the rear and height over the table, mm, of a point of the case frame"""
    return (
        y * math.cos(LEAN) - z * math.sin(LEAN),
        y * math.sin(LEAN) + z * math.cos(LEAN) - H_TABLE,
    )


def pressed(ballast_kg):
    """safety against tipping and the friction needed: {case: (factor, friction)}"""
    loads = [(v * 1.27e-3 * SOLID, x, y, z) for v, x, y, z in PARTS]
    loads += [(DISPLAY_KG, -0.6, 1.1, -0.9), (ballast_kg, *TRAY)]
    m = sum(p[0] for p in loads)
    x_cg = sum(p[0] * p[1] for p in loads) / m
    b_cg = sum(p[0] * table(p[2], p[3])[0] for p in loads) / m
    # top edge, square to the screen: backwards and down
    b, h = table(73.2, 8.6)
    back, down = PUSH_N * math.sin(LEAN), PUSH_N * math.cos(LEAN)
    top = (m * G * (FOOT_REAR - b_cg) + down * (FOOT_REAR - b)) / (back * h)
    # highest button, sideways to the right
    _, h = table(25.9, -5.35)
    side = m * G * (FOOT_SIDE[1] - x_cg) / (PUSH_N * h)
    return m, {
        "top edge": (top, back / (m * G + down)),
        "button": (side, PUSH_N / (m * G)),
    }


if __name__ == "__main__":
    for kg in (0.0, 0.5, 0.7):
        m, r = pressed(kg)
        print(f"ballast {kg} kg, in all {m:.2f} kg, pressed with {PUSH_N:.0f} N")
        for k, (sf, mu) in r.items():
            print(
                f"  {k:9} tipping factor {sf:.2f}, does not slide from friction {mu:.2f}"
            )
