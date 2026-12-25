"""UR3-type arm: tooth, disc, pin, seat, dowel, screw, stop and bearing loads of every joint at the motor limit. N, mm, MPa, N*m; calculated.

Same method and limits as slim/strength.py (its functions are used): planetary stages at efficiency 0.88, two of three planets carry; cycloids at 0.70,
55 % on one disc. Added here: the rim factor for small gears with a large bore (AGMA 2001, K_B = 1.6 ln(2.242 / m_B) for m_B < 1.2,
m_B = rim / tooth height). It was set up for steel, so for plastic it is an estimate. Motor torques and efficiencies are assumed, not measured.
Run: uv run python hardware/arm/ur/strength.py
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "slim"))
sys.path.insert(0, str(Path(__file__).parents[1] / "slim_study"))
from j3_gears import root
from strength import BAD, chk, cycloid, joint, planetary

E17, E14 = 0.25, 0.08  # usable motor torque, assumed


def rim(name, t_sun, z, m, b, bore, hollow=None):
    """Tooth root of a sun with 0.15 profile shift; the hollow part of its width counts 1 / rim factor."""
    f = t_sun * 1000 / (z * m / 2) / 2
    back, high = m * (z / 2 + 0.15 - 1.25) - bore, 2.15 * m
    k = max(1.0, 1.6 * math.log(2.242 / (back / high)))
    hollow = b if hollow is None else hollow
    chk(
        f"{name}: root, rim {back:.1f} on {hollow:.1f} of {b} mm",
        root(f, z, m, b - hollow + hollow / k, 0.15),
        45,
    )


def bearings(name, moment, span, r_screw, pull=500):
    """Bearing pair and column screws under a moment across the axis."""
    chk(f"{name}: bearing force at {moment} N*m", moment * 1000 / span, 1500, "N")
    if r_screw:
        chk("column screws, pull each", moment * 1000 / (r_screw * 1.5), pull, "N")


def main():
    """All joints. Moments across the axis: arm level with 0.5 kg and a 5 N push at the grip point, from study.py, rounded up."""
    print("J1, 11:1")
    t = E17 * 11 * 0.70
    cycloid("cycloid", t, 12, 38, 1.9, 2.5, 6, 6, 20.5, 13, 6.65)
    joint(t, 13, 3, 5, 13, 6, 29, 1.8 * 4.0)
    bearings("6810", 8.0, 11, 0)
    chk("column screws, pull each", 8000 / (13 * 3), 500, "N")

    for ratio, z in ((72, (15, 15)), (66, (18, 15))):
        print(
            f"J2, {ratio}:1"
            + (", for comparison: with the same 7 mm discs" if ratio == 66 else "")
        )
        planetary("stage 1", E17, *z, 1.0, 6, 4, 3.9, 3.4)
        t = E17 * ratio * 0.70
        cycloid("cycloid", t, 19, 36, 1.4, 2.5, 7, 8, 22.5, 13.1, 7.65)
        joint(t, 13.5, 3, 4, 13.5, 6, 32, 4.5 * 4.5)
    chk(
        "eccentric in the carrier, 10 mm hexagon",
        E17 * 4 * 1000 / (6 * 4 * 5.77 / 2 * 4),
        33,
    )
    bearings("6811", 8.0, 9.5, 0)
    chk("column screws, pull each", 8000 / (13.5 * 3), 500, "N")
    chk(
        "tube joint, edge pressure on the spigot at 13 N*m",
        6 * 13000 / (56 * 14**2),
        33,
    )

    print("J3, 42:1")
    planetary("stage 1", E17, 12, 30, 0.85, 6.5, 4, 4.0, 3.75, 0.15)
    planetary("stage 2", E17 * 7 * 0.88, 12, 24, 1.0, 15, 5, 15.0, 8.0, 0.15)
    rim("sun 1 on the shaft", E17, 12, 0.85, 6.5, 2.55)
    rim("sun 2, blind bore for the shaft", E17 * 7 * 0.88, 12, 1.0, 15, 2.7, 4.1)
    t = E17 * 42 * 0.88**2
    joint(t, 10.5, 3, 4, 10.5, 3, 26, 4.5 * 3.4)
    chk("ring gear screws, shear each", t * 1000 / 34 / 5, 300, "N")
    bearings("6809", 4.5, 7.5, 10.5)

    print("J4, 36:1")
    planetary("stage 1", E14, 12, 24, 0.75, 6, 4, 3.5, 3.5, 0.15)
    planetary("stage 2", E14 * 6 * 0.88, 12, 24, 0.75, 10, 5, 13.5, 5.5, 0.15)
    rim("sun 1 on the shaft", E14, 12, 0.75, 6, 2.55)
    rim("sun 2, blind bore, shaft cut to 18.3", E14 * 6 * 0.88, 12, 0.75, 10, 2.7, 3.8)
    t = E14 * 36 * 0.88**2
    joint(t, 6.0, 3, 3, 6.0, 3, 23, 4.5 * 3.2, d=4.0)
    chk("ring gear screws, shear each", t * 1000 / 26.3 / 4, 300, "N")
    bearings("6808", 2.3, 7.5, 6.0)

    print("J5, 25:1")
    planetary("stage 1", E14, 12, 18, 0.75, 6, 4, 3.5, 3.5, 0.15)
    planetary("stage 2", E14 * 5 * 0.88, 12, 18, 0.75, 8, 4, 11.5, 4.5, 0.15)
    rim("sun 2, blind bore, shaft cut to 16", E14 * 5 * 0.88, 12, 0.75, 8, 2.7, 1.5)
    t = E14 * 25 * 0.88**2
    chk("two keys at the column end", t * 1000 / 2 / 4.95 / (2.3 * 2.5), 33)
    chk("dowels under the plate", t * 1000 / 3 / 9.5 / (4 * 2.2), 33)
    chk("hard stop", t * 1000 / 18.5 / (4.5 * 3.1), 33)
    bearings("6806", 1.4, 7.5, 0)
    chk("M4 in the column, pull from the moment", 1400 / 4.2, 800, "N")
    chk(
        "nut on the plastic hub at 800 N (0.6 N*m)",
        800 / (0.866 * 7**2 - math.pi * 2.2**2),
        33,
    )

    print("J6, 5:1")
    planetary("planetary", E14, 12, 18, 0.75, 6, 4, 3.5, 3.5, 0.15)
    chk("sun on the shaft flat, 5 mm", 3 * E14 * 1000 / (5 * 1.8**2), 33)
    t = E14 * 5 * 0.88
    joint(t, 5.4, 3, 3, 5.4, 3, 14, 4.5 * 3, d=3.0)
    bearings("6804", 1.0, 7.5, 5.4)
    print("\nFAILS: " + ", ".join(BAD) if BAD else "\nall within limits")


if __name__ == "__main__":
    main()
