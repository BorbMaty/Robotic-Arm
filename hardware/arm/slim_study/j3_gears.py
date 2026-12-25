"""J3 two-stage planetary in dia 72: tooth geometry, stresses, safety factor. mm, N, MPa, N*m; all calculated.

Teeth: 25 deg involute, addendum 0.9 m, dedendum 1.25 m, each tooth thinned 0.1 mm at the pitch circle.
Profile shift: sun +0.15 m, planet -0.15 m, ring to match, so the centre distance stays standard.
Run: uv run python hardware/arm/slim_study/j3_gears.py   (also writes j3_teeth.json for the CAD parts)
"""

import json
from pathlib import Path

import numpy as np
from gate import outpin
from j5_options import shifted
from layouts import X, Y, hold

AL = np.radians(25)
HA, HD, THIN = 0.9, 1.25, 0.1
E_RED = 1140.0  # PETG on PETG, reduced modulus, MPa (as in gate.py)
PIN = 5.0
SHIFT = 0.15  # thicker sun root; more would make its tips too thin to print
R_SHELL = 34.0  # inside of the J3 shell


def half(z, m, r, c=THIN):
    """Half tooth angle at radius r (rad); negative c gives a ring space."""
    rb = z * m / 2 * np.cos(AL)
    a = np.arccos(np.clip(rb / np.maximum(r, rb), -1, 1))
    inv = np.tan(AL) - AL
    return (np.pi / 2 * m - c) / (z * m) + inv - (np.tan(a) - a)


def thin(m, x, c=THIN):
    """Thinning that also holds the profile shift x (a positive shift makes the tooth thicker)."""
    return c - 2 * x * m * np.tan(AL)


def tooth(z, m, x, c=THIN, ha=HA, hd=HD, n=9):
    """Closed outline of one tooth on angle 0; for a ring this is the space to cut."""
    rr, rt = z * m / 2 - (hd - x) * m, z * m / 2 + (ha + x) * m
    c = thin(m, x, c)
    r = np.r_[rr - 0.3, np.linspace(max(rr, z * m / 2 * np.cos(AL)), rt, n)]
    h = half(z, m, r, c)
    up = np.c_[r * np.cos(h), r * np.sin(h)]
    return np.vstack([up * [1, -1], up[::-1]])


def root(force, z, m, b, x):
    """Bending stress of the real tooth section, whole load at the tip (worst case)."""
    rt, c = z * m / 2 + (HA + x) * m, thin(m, x)
    r = np.linspace(z * m / 2 - (HD - x) * m, rt - 0.2 * m, 200)
    s = 2 * r * np.sin(half(z, m, r, c))
    a_tip = np.arccos(z * m / 2 * np.cos(AL) / rt) - half(z, m, rt, c)
    return (6 * force / np.cos(AL) * np.cos(a_tip) * (rt - r) / (b * s**2)).max()


def stage(name, t_sun, zs, zp, zr, m, b, pin_d, seat, gap, share=2.0, x=SHIFT):
    """Check one stage; `share` = planets that really carry (2 of 3 is careful)."""
    f = t_sun * 1000 / (zs * m / 2) / share
    a = m * (zs + zp) / 2
    rb = [z * m / 2 * np.cos(AL) for z in (zs, zp)]
    ra = [z * m / 2 + (HA + k) * m for z, k in ((zs, x), (zp, -x))]
    reach = [np.sqrt(ra[i] ** 2 - rb[i] ** 2) for i in (0, 1)]
    eps = (sum(reach) - a * np.sin(AL)) / (np.pi * m * np.cos(AL))
    rho = 1 / (2 / (zs * m * np.sin(AL)) + 2 / (zp * m * np.sin(AL)))
    hertz = np.sqrt(f / np.cos(AL) / b * E_RED / np.pi / rho)
    q = 2 * f  # a planet pin takes the sun mesh and the ring mesh
    d = pin_d
    p_seat = q / (d * seat) + 6 * q * (gap + seat / 2) / (d * seat**2)
    bend = q * (gap + seat / 4) / (np.pi * d**3 / 32)
    ring_root = zr * m / 2 + (HD - x) * m
    print(
        f"{name} {zs}/{zp}/{zr} m{m} b{b}: tooth {f:.0f} N, root sun {root(f, zs, m, b, x):.0f}"
        f" planet {root(f, zp, m, b, -x):.0f}, contact {hertz:.0f} MPa, contact ratio {eps:.2f}"
    )
    print(
        f"   pin {q:.0f} N: seat {p_seat:.0f} MPa, pin bending {bend:.0f}, planet bore {q / d / b:.1f} MPa;"
        f" planet spacing {2 * a * np.sin(np.pi / 3) - 2 * ra[1]:.1f} mm, ring rim {R_SHELL - ring_root:.2f} mm,"
        f" sun root radius {zs * m / 2 - (HD - x) * m:.2f}, sun tip width {2 * ra[0] * half(zs, m, ra[0], thin(m, x)):.2f}"
    )
    assert (zs + zr) % 3 == 0 and zr == zs + 2 * zp, "does not assemble"
    # No undercut and no digging of the planet tip into the sun below its base circle.
    print(
        f"   undercut limit at 25 deg: {2 * HA / np.sin(AL) ** 2:.1f} teeth (rack addendum 0.9 m);"
        f" planet tip clears the sun base circle by {a * np.sin(AL) - reach[1]:.2f} mm along the line of contact"
    )
    return a


def main():
    """Print the options and write the tooth outlines."""
    axes = [((0, 0, 0), Y), ((90, 0, 0), Y), ((281, 0, 0), X), ((281, 0, 0), Y)]
    axes.append(((281, 0, 0), X))
    need = hold(axes, shifted("cad", 34))[1]
    heavy = hold(axes, shifted("cad", 34, 1.2))[1]
    print(f"J3 needs {need:.2f} N*m, masses +20 % {heavy:.2f}")
    for i in (36, 42, 49):
        sf = [
            " / ".join(f"{0.25 * i * e / t:.2f}" for e in (0.7, 0.6, 0.54))
            for t in (need, heavy)
        ]
        print(f"{i}:1  SF {sf[0]}   +20 % {sf[1]}   speed {540 / i:.1f} deg/s")
    # Stresses at the motor limit with a good efficiency (0.88 per stage): the worst case.
    for i1, first, last in (
        (7, (12, 30, 72, 0.85), (12, 24, 60, 1.0)),
        (6, (12, 24, 60, 1.0), (12, 30, 72, 0.85)),
        (7, (12, 30, 72, 0.85), (12, 30, 72, 0.85)),
    ):
        print(
            f"\n--- {i1} x {1 + last[2] // last[0]} = {i1 * (1 + last[2] // last[0])}:1"
        )
        stage("stage 1", 0.25, *first, 6.5, 4.0, 4.0, 3.75)
        stage("stage 2", 0.25 * i1 * 0.88, *last, 15.0, PIN, 14.0, 8.0)
    print("\nstage 2 of 7 x 6 if all three planets share: 2/3 of these values")
    t = {
        "s1": tooth(12, 0.85, SHIFT), "p1": tooth(30, 0.85, -SHIFT), "s2": tooth(12, 1.0, SHIFT), "p2": tooth(24, 1.0, -SHIFT),
        "r1": tooth(72, 0.85, -SHIFT, -THIN, ha=1.25, hd=1.2), "r2": tooth(60, 1.0, -SHIFT, -THIN, ha=1.25, hd=1.2),
    }  # fmt: skip
    path = Path(__file__).with_name("j3_teeth.json")
    path.write_text(json.dumps({k: v.round(5).tolist() for k, v in t.items()}))
    assert abs(outpin(10.5, 8, 20, 5) - 30.6) < 1.5  # same seat formula as gate.py


if __name__ == "__main__":
    main()
