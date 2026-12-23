"""Slim arm: tooth, disc, pin, seat, dowel, screw and stop loads of every detailed joint at the motor limit. N, mm, MPa, N*m; calculated.

Planetary stages: efficiency 0.88 per stage (high on purpose, gives more load), two of three planets carry, load at the tooth tip.
Cycloids: total efficiency 0.70 and 55 % on one disc, the same way J2v2 was accepted. Limits: root 45 (PETG yield), seats 33,
lobe contact 68 (what J2v2 was accepted with), dowel in a plastic hole 33.
Run: uv run python hardware/arm/slim/strength.py
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1] / "slim_study"))
from gate import cyc
from j3_gears import AL, E_RED, HA, root

BAD = []


def chk(name, value, limit, unit="MPa"):
    """Print one value against its limit and remember a failure."""
    ok = value <= limit
    print(
        f"    {name:44}{value:7.1f} {unit:4} limit {limit:g}{'' if ok else '   FAILS'}"
    )
    if not ok:
        BAD.append(name)


def seat(q, d, length, arm):
    """Largest pressure under a cantilever pin: load q at `arm` from the seat face."""
    return q / (d * length) + 6 * q * (arm + length / 2) / (d * length**2)


def planetary(name, t_sun, zs, zp, m, b, pin, length, arm, x=0.0):
    """One stage: root, contact, pin seat and pin bending."""
    f = t_sun * 1000 / (zs * m / 2) / 2
    rho = m * np.sin(AL) / 2 * zs * zp / (zs + zp)
    print(f"  {name}: {zs}/{zp}/{zs + 2 * zp} m{m} b{b}, tooth force {f:.0f} N")
    chk("tooth root, sun / worst", max(root(f, zs, m, b, x), root(f, zp, m, b, -x)), 45)
    chk("tooth contact", np.sqrt(f / np.cos(AL) / b * E_RED / np.pi / rho), 68)
    chk("planet pin seat", seat(2 * f, pin, length, arm), 33)
    chk("steel pin bending", 2 * f * (arm + length / 4) / (np.pi * pin**3 / 32), 600)
    assert HA == 0.9
    return f


def cycloid(
    name, t_out, pins, r_ring, ecc, rp, b, n_out, r_out, length, arm, d_out=5.0
):
    """Two-disc cycloid stage."""
    f, contact, lobe = cyc(t_out, pins, r_ring, ecc, rp, b)
    print(
        f"  {name}: {pins - 1} lobes, ring pin {f:.0f} N, smallest lobe radius {lobe:.1f} mm"
    )
    chk("lobe contact", contact, 68)
    q = 4 * t_out * 1000 / (n_out * r_out)
    chk("output pin seat", seat(q, d_out, length, arm), 33)
    chk("disc bearing load", 0.55 * t_out * 1000 / ((pins - 1) * ecc), 1200, "N")


def joint(t_out, r_dowel, n_dowel, depth, r_screw, n_screw, stop_r, stop_area, d=5.0):
    """Output connection and hard stop."""
    chk(
        "dowels to the link, hole pressure",
        t_out * 1000 / n_dowel / r_dowel / (d * depth),
        33,
    )
    chk("screws alone, shear each", t_out * 1000 / n_screw / r_screw, 600, "N")
    if stop_area:
        chk("hard stop at full motor torque", t_out * 1000 / stop_r / stop_area, 33)


def main():
    """All joints."""
    print("J1, 0.25 N*m motor, 11:1")
    t1 = 0.25 * 11 * 0.70
    cycloid("cycloid", t1, 12, 38, 1.9, 2.5, 6, 6, 20.5, 13, 6.65)
    joint(t1, 13, 3, 6, 13, 6, 30.9, 1.8 * 1.9)
    tilt = 8.0  # N*m on the base bearings: arm level 5.1 N*m at the shoulder, +50 % for a push, rounded up
    chk("6810 force from 8 N*m tilt", tilt * 1000 / 11, 3000, "N")
    chk("column screws, pull each at 8 N*m tilt", tilt * 1000 / (13 * 3), 500, "N")
    chk("foot joint screws, pull each", tilt * 1000 / (45.5 * 3), 300, "N")
    print("J2, 0.25 N*m motor, 66:1")
    planetary("stage 1", 0.25, 18, 15, 1.0, 6, 4, 3.9, 3.4)
    t2 = 0.25 * 66 * 0.70
    cycloid("cycloid", t2, 19, 36, 1.4, 2.5, 6, 8, 22.5, 13, 6.65)
    joint(t2, 15, 3, 6, 15, 6, 32, 3.7 * 4.7)
    chk("foot screws, pull each (3 of 6)", t2 * 1000 / 80 / 3, 300, "N")
    print("J3, 0.25 N*m motor, 42:1")
    planetary("stage 1", 0.25, 12, 30, 0.85, 6.5, 4, 4.0, 3.75, 0.15)
    planetary("stage 2", 0.25 * 7 * 0.88, 12, 24, 1.0, 15, 5, 15.0, 8.0, 0.15)
    t3 = 0.25 * 42 * 0.88**2
    joint(t3, 10.5, 3, 6, 10.5, 3, 26, 2.7 * 4.7)
    chk("ring 2 screws, shear each", t3 * 1000 * 60 / 72 / 34.8 / 5, 300, "N")
    chk("saddle screws, pull each (2 of 5)", t3 * 1000 / 48 / 2, 300, "N")
    print("J4, 0.08 N*m motor, 25:1")
    planetary("stage 1", 0.08, 12, 18, 1.0, 6, 4, 3.5, 3.5, 0.15)
    planetary("stage 2", 0.08 * 5 * 0.88, 12, 18, 1.0, 10, 5, 15.5, 5.5, 0.15)
    t4 = 0.08 * 25 * 0.88**2
    joint(t4, 7.3, 3, 6, 7.3, 3, 24, 2.0 * 2.2)
    bend4 = 4.0  # N*m on the forearm at J4: 0.5 kg payload and the wrist, level, with 50 % for a push (rounded up)
    chk("6808 force from 4 N*m bending", bend4 * 1000 / 7.5, 1500, "N")
    chk("column screws, pull each at 4 N*m", bend4 * 1000 / (7.3 * 1.5) / 1, 500, "N")
    chk("saddle screws, pull each (2 of 5)", 7.0 * 1000 / 48 / 2, 300, "N")
    print("J5, 0.08 N*m motor, belt 18:80 then 7:1 = 31.1:1")
    planetary("planetary", 0.08 * 80 / 18 * 0.95, 12, 30, 0.75, 8, 4, 7.5, 4.5, 0.15)
    t5 = 0.08 * 80 / 18 * 7 * 0.95 * 0.88
    chk("hard stop at full motor torque", t5 * 1000 / 27.0 / (3.1 * 3.0), 33)
    chk("belt pull, 6 mm GT2", 0.08 * 1000 / 5.73, 60, "N")
    side = (
        2.0 * 9.81 * 1.5
    )  # N across the cradle: 0.9 kg wrist and payload, doubled for pushes
    chk("6808 force, all on one side", side * (1 + 40 / 60), 1500, "N")
    chk("idler arm screws, pull each", side * 40 / 15 / 2, 300, "N")
    print("J6, 0.08 N*m motor, 5:1")
    planetary("planetary", 0.08, 12, 18, 0.75, 6, 4, 3.5, 3.5, 0.15)
    chk("sun on the shaft flat, 5.2 mm", 3 * 0.08 * 1000 / (5.2 * 1.8**2), 33)
    t6 = 0.08 * 5 * 0.88
    joint(t6, 6.3, 3, 4, 6.3, 3, 14.6, 2.0 * 2.2, d=4.0)
    chk("column screws, pull each at 1 N*m", 1000 / (6.3 * 1.5), 500, "N")
    print("Gripper, 500 g between two fingers, friction 0.4 (assumed)")
    grip = 0.5 * 9.81 / 2 / 0.4 * 1.5  # N per finger, with a reserve of 1.5
    chk("servo torque for both fingers", 2 * grip * 25.6 / 1000, 0.9, "N*m")
    chk("finger root, across the layers", grip * 26 / (12 * 5**2 / 6), 15)
    chk("finger pin seat", seat(grip * 25.6 / 12, 4, 3.4, 4.9), 33)
    print("\nFAILS: " + ", ".join(BAD) if BAD else "\nall within limits")


if __name__ == "__main__":
    main()
