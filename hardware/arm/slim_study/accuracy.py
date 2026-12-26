"""Slim arm J1-J3: what encoder error and gearbox play do at the grip point, 381 mm reach.

Angles are full bands (lost motion), so +- is half. Play in mm is ASSUMED until the first test prints.
Run: uv run python hardware/arm/slim_study/accuracy.py
"""

import numpy as np

LEVER = {"J1": 381.0, "J2": 381.0, "J3": 291.0}  # mm, arm straight
DEG = np.degrees(1)

# Encoder pair: radius on the output side (mm), encoder turns per output turn
GEAR = {"J1": (15.0, 60 / 52), "J2": (17.5, 50 / 31), "J3": (15.4, 44 / 32)}
TOOTH = 0.10  # mm play in the mesh, two teeth thinned 0.05 mm (0.23 deg found in the J4 CAD)
TOOTH_1S = 0.02  # mm left when the reading always comes from the same side (roughness, bearing)
BELT = 0.03  # mm, clamped GT2 strip, tensioned: stretch and seating
CHIP = 0.088 + 0.06  # deg, one AS5600 step plus noise band, at the magnet


def gearbox():
    """Lost motion at the output from assumed clearances, deg."""
    pin = 0.30  # mm, twice the 0.15 mm disc profile clearance (fit accepted in J2v2)
    hole = 0.20  # mm, output holes, same source
    teeth = 0.20  # mm per mesh, each tooth thinned 0.1 mm
    bore = 0.20  # mm, planet on its pin
    j1 = pin / (1.9 * 10) + hole / 32  # eccentricity x lobes, output-pin circle
    j2 = pin / (1.4 * 18) + hole / 22.5 + teeth / 16.5 / 18
    j3 = (teeth + bore) / 18 + (teeth + bore) / 17.85 / 6
    return {"J1": j1 * DEG, "J2": j2 * DEG, "J3": j3 * DEG}


def show(name, deg):
    """Print one source as +- deg and +- mm per joint, return the +- mm."""
    mm = {j: deg[j] / 2 / DEG * LEVER[j] for j in deg}
    tot = np.sqrt(sum(v**2 for v in mm.values()))
    cells = "  ".join(f"{j} {deg[j] / 2:.2f} deg {mm[j]:.2f} mm" for j in deg)
    print(
        f"{name:44}{cells}  | together {tot:.2f}, worst case {sum(mm.values()):.2f} mm"
    )
    return tot


def main():
    """Print the encoder options, the gearbox play and the budget."""
    print("+- values at the grip point\n\nENCODER READING")
    show(
        "a gear pair, any direction",
        {j: (TOOTH / r) * DEG + CHIP / n for j, (r, n) in GEAR.items()},
    )
    enc = show(
        "a gear pair, always from one side",
        {j: (TOOTH_1S / r) * DEG + CHIP / n for j, (r, n) in GEAR.items()},
    )
    show("b magnet on the axis (only J2 possible)", {"J2": CHIP})
    show(
        "c clamped belt strip (J2, J3 only)",
        {j: BELT / GEAR[j][0] * DEG + CHIP / GEAR[j][1] for j in ("J2", "J3")},
    )
    show(
        "d gear radius +5 mm, any direction",
        {j: (TOOTH / (r + 5)) * DEG + CHIP / n for j, (r, n) in GEAR.items()},
    )
    print("\nGEARBOX PLAY")
    g = gearbox()
    show("free play, load changes side", g)
    box = show(
        "same side loaded, 10 % of the band left", {j: v / 10 for j, v in g.items()}
    )
    print(
        f"\nBUDGET one side everywhere: {np.hypot(enc, box):.2f} mm for J1-J3 (target +-2 for the whole arm)"
    )
    free = {j: v / (1 if j == "J1" else 10) for j, v in g.items()}
    print(
        f"J1 pushed freely through its play: {np.hypot(enc, show('J1 free, J2 and J3 held by gravity', free)):.2f} mm"
    )
    # Where gravity stops holding one side: torque below 0.4 N*m (1 N push at the grip point)
    for j, t in (("J2", 5.16), ("J3", 3.09)):
        print(
            f"{j}: gravity below 0.4 N*m within +-{np.degrees(np.arcsin(0.4 / t)):.0f} deg of the balance point"
        )
    # Clamped strip: anchor opposite the pulley may not reach the tangent points (12 deg for the clamp)
    for j, (r, n) in GEAR.items():
        c = r + r / n + 1.5
        turn = 180 - np.degrees(np.arccos((r - r / n) / c)) - 12
        print(f"{j}: a clamped strip allows +-{turn:.0f} deg")
    assert abs(TOOTH / 25 * DEG - 0.23) < 0.01  # the J4 pair measured in CAD


if __name__ == "__main__":
    main()
