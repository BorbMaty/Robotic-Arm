"""Parallel gripper: layout calculation, without Inventor. mm, N, MPa, g; calculated, nothing measured.

The shapes are typed again here from ../cad/gripper_parallel.py as boolean functions on a grid (gears as plain discs, no teeth), for mass
and overlap. The CAD model replaces this once it is built. Frame: z = J6 axis from the wrist centre, x = down, y = J5 axis.
Run: uv run python hardware/arm/slim/gripper_parallel/layout.py
"""

import sys
from math import asin, cos, degrees, hypot, pi, radians, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[2] / "slim_study"))
from j3_gears import root

OPEN, RUB, L, D, W, B = 83.0, 1.5, 31.0, 11.0, 7.5, 5.0
ZT, GRIP = 61.3, 100.0  # tool face and grip point at half stroke
ZP = ZT + 3 + 19.7 / 2 + 0.3  # all base pivots
YI, YO, RATIO = 10.0, 32.0, 24 / 20
QM = asin(OPEN / 4 / L)  # half swing
A = YO - OPEN / 4  # rubber face to drive joint
ARC = L * (1 - cos(QM))
REAR, NOSE = L - ARC - 10.9 - 0.4, 5.5
XT, XP, XG = -0.5, 5.5, 5.7  # servo top, plate front, gear layer
XS, TS = XG + B + 0.2, 2.0  # strap
F = (
    0.5 * 9.81 * 1.5 / (2 * 0.4)
)  # N per jaw: 500 g, reserve 1.5, friction 0.4 (assumed)
ETA, STALL = 0.85, 0.9  # gears and pins, MG996R at 5 V in N*m: both assumed
LIGHT = [(-10.5, 0, 6.5), (-10.5, -15, 6), (-18.5, 6.5, 3.5), (14.5, 0, 4)]
S = 0.25  # grid step


def drive(q_deg):
    """Relation for the simulation. q_deg = link turn from closed (0 to 2*QM). Returns servo deg, opening mm, grip z mm."""
    t = radians(q_deg) - QM
    return q_deg * RATIO, OPEN / 2 + 2 * L * sin(t), GRIP - L * (1 - cos(t))


def shapes(t):
    """{part: (test function, box)} with the links at angle t; box = x0, x1, y0, y1, z0, z1."""

    def rod(y, z, r, x0, x1):  # cylinder along x
        return lambda X, Y, Z: (
            ((Y - y) ** 2 + (Z - z) ** 2 <= r * r) & (X >= x0) & (X <= x1)
        )

    def box(x0, x1, y0, y1, z0, z1):
        y0, y1 = min(y0, y1), max(y0, y1)
        return lambda X, Y, Z: (
            (X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1) & (Z >= z0) & (Z <= z1)
        )

    def disc(x, y, r, z0, z1):
        return lambda X, Y, Z: (
            ((X - x) ** 2 + (Y - y) ** 2 <= r * r) & (Z >= z0) & (Z <= z1)
        )

    def mix(add, cut):
        return lambda *p: (
            np.any([f(*p) for f in add], axis=0) & ~np.any([f(*p) for f in cut], axis=0)
        )

    gl, st = (XG, XG + B), (XS, XS + TS)
    out = {}
    add = [
        disc(0, 0, 28.3, ZT - 1.5, ZT + 3),
        box(XT + 0.3, XP, -47, -0.2, ZT + 1, ZP + 5),
        box(XT + 0.3, XP, 20.2, 47, ZT + 1, ZP + 5),
        box(-6.6, XP, 20.5, 28.8, ZT + 1, ZP + 8),
        box(-6.6, XP, -28.9, -20.8, ZT + 1, ZP + 8),
    ]
    cut = [
        disc(0, 0, 26.1, ZT - 1.5, ZT),
        rod(-YI, ZP, 2.5, XT, XP),
        box(XP, XS + 0.2, -24, 24, ZP - 11.4, ZP - 7),
        lambda X, Y, Z: (
            (np.abs(np.degrees(np.arctan2(Y, X)) - 44) <= 16)
            & (np.hypot(X, Y) <= 24)
            & (np.hypot(X, Y) >= 11)
            & (Z <= ZT + 3)
        ),
    ]
    cut += [
        disc(21 * cos(radians(a)), 21 * sin(radians(a)), 2.2, ZT, ZT + 3)
        for a in (130, 200, 320)
    ]
    cut += [disc(x, y, r, ZT, ZT + 3) for x, y, r in LIGHT]
    cut += [rod(y, ZP + z, 1.25, -7, XP) for y in (24.8, -24.7) for z in (5, -5)]
    for s in (1, -1):
        add += [rod(s * y, ZP, 4, -3, XP) for y in (YO, YO + D)] + [
            rod(s * 39.5, ZP - 6.95, 3, XP - 1, XS)
        ]
        cut += [rod(s * y, ZP, 2, -3, XP) for y in (YO, YO + D)] + [
            rod(s * 39.5, ZP - 6.95, 1.25, XT, XS)
        ]
        cut += [box(XP, XS + 0.2, s * 23, s * 30, ZT - 2, ZP - 7)]
        k = "A" if s > 0 else "B"
        dy, dz = s * sin(t), cos(t)

        def bar(y, r=W / 2, dy=dy, dz=dz):
            def f(X, Y, Z):
                u, v = (Y - y) * dy + (Z - ZP) * dz, (Y - y) * dz - (Z - ZP) * dy
                return (
                    (np.hypot(v, u - np.clip(u, 0, L)) <= r)
                    & (X >= gl[0])
                    & (X <= gl[1])
                )

            return f

        def sector(
            X, Y, Z, s=s, dy=dy, dz=dz
        ):  # outer radius = pitch, root for the mass is close enough
            u, v = (
                (Y - s * YO) * dy + (Z - ZP) * dz,
                s * ((Y - s * YO) * dz - (Z - ZP) * dy),
            )
            return (
                (np.hypot(u, v) <= 12)
                & (np.abs(np.degrees(np.arctan2(u, -v))) <= 64)
                & (X >= gl[0])
                & (X <= gl[1])
            )

        for n, y, more in ((f"Drive{k}", YO, [sector]), (f"Follower{k}", YO + D, [])):
            holes = [
                rod(s * y, ZP, 2.1, 0, 20),
                rod(s * y + L * dy, ZP + L * dz, 2.1, 0, 20),
            ]
            out[n] = (mix([bar(s * y), *more], holes), None)
        jy, jz = s * YO + L * dy, ZP + L * dz
        pad, far = jy - s * (A - RUB), jy + s * (D + 3.75)
        out[f"Jaw{k}"] = (
            mix(
                [
                    box(-8, XP - 0.1, pad, pad + s * 4, jz - REAR, jz + NOSE),
                    box(-3.4, XP, pad, far, jz - 3.75, jz + NOSE),
                    box(-3.4, XS + TS, pad, far, jz + W / 2 + 0.3, jz + NOSE),
                    box(XS, XS + TS, pad, far, jz - 3.75, jz + NOSE),
                ],
                [rod(jy, jz, 2, -9, 20), rod(jy + s * D, jz, 2, -9, 20)],
            ),
            None,
        )
        out[f"Pad{k}"] = (
            box(-8, XP - 0.1, jy - s * A, pad, jz - REAR, jz + NOSE),
            None,
        )
    out["Base"] = (mix(add, cut), None)
    tabs = [box(*st, s * 36.5, s * 42.5, ZP - 10, ZP - 3) for s in (1, -1)]
    out["Strap"] = (
        mix(
            [box(*st, -46.5, 46.5, ZP - 3.5, ZP + 3.5), rod(YI, ZP, 5.5, *st), *tabs],
            [rod(YI, ZP, 3.3, 0, 20), rod(-YI, ZP, 2.5, 0, 20)]
            + [rod(s * y, ZP, 2, 0, 20) for s in (1, -1) for y in (YO, YO + D)],
        ),
        None,
    )
    for n, y, h in (("Pinion", YI, 3.2), ("Idler", -YI, 2.6)):
        out[n] = (mix([rod(y, ZP, 10, *gl)], [rod(y, ZP, h, 0, 20)]), None)
    out["Servo"] = (
        mix(
            [
                box(XT - 37, XT, YI - 30.5, YI + 10.2, ZP - 9.85, ZP + 9.85),
                box(-9.1, -6.6, YI - 37.4, YI + 17.1, ZP - 9.85, ZP + 9.85),
                rod(YI, ZP, 9.5, XP - 2.2, XP),
            ],
            [],
        ),
        None,
    )
    return {k: v[0] for k, v in out.items()}


# all counts: density g/mm3 of printed parts (solid) and rubber
STEEL = (
    9 * pi * 4 * 16 * 7.85e-3 - pi * 4 * 16 * 7.85e-3 + pi * 6.25 * 12 * 7.85e-3
)  # 8 dowels 4x16, one 5x12
SCREWS = 9 * (pi * 1.5**2 * 8 + pi * 2.75**2 * 2.5) * 7.85e-3  # 9 M3x8


def main():
    """Torque, stress, stroke, grid mass and overlap, arm envelope, floor. Ends with a list of failed limits."""
    bad = []

    def chk(name, v, lim, low=False):
        ok = v >= lim if low else v <= lim
        print(
            f"  {name:52}{v:8.2f}  {'min' if low else 'max'} {lim:g}{'' if ok else '  FAILS'}"
        )
        if not ok:
            bad.append(name)

    print(
        f"half swing {degrees(QM):.2f} deg, pivots z {ZP:.2f}, y {YI:g}/{YO:g}/{YO + D:g}, jaw {REAR:.2f} behind and {NOSE:g} in front of the joints"
    )
    print("  link deg | servo deg | opening | grip z | servo N*m")
    for q in np.linspace(0, 2 * degrees(QM), 9):
        sv, o, z = drive(q)
        print(
            f"  {q:8.1f} {sv:10.1f} {o:9.1f} {z:8.1f} {2 * F * L * cos(radians(q) - QM) / 1000 / RATIO / ETA:9.2f}"
        )
    assert abs(drive(0)[1]) < 1e-9 and abs(drive(2 * degrees(QM))[1] - OPEN) < 1e-9
    chk("opening", OPEN, 82, True)
    chk("servo torque, half stroke, N*m", 2 * F * L / 1000 / RATIO / ETA, STALL)
    ft = F * L / 12
    print(f"grip force {F:.1f} N per jaw, tooth force {ft:.0f} N")
    one = STALL * 1000 * RATIO / L  # N on one jaw if it alone blocks the stalled servo
    for name, f in (("500 g", F), ("servo stalled on one jaw", one)):
        wl = B * (W**3 - 4.2**3) / (6 * W)
        chk(
            f"tooth root, {name}, MPa",
            max(root(f * L / 12, z, 1.0, B, 0.0) for z in (20, 24)),
            45,
        )
        chk(f"link at its bore, {name}, MPa", f * L / wl, 45)
        q, ln, arm = 2 * f * L / 12, 5.7, 0.2 + B / 2  # idler pin, strap ignored
        chk(
            f"idler pin seat, {name}, MPa",
            q / (5 * ln) + 6 * q * (arm + ln / 2) / (5 * ln**2),
            33,
        )
    h = L - (GRIP - ZP)  # joints in front of the grip point
    print(
        f"pair force in the links from the grip offset {h:.1f} mm: {F * h / (D * cos(QM)):.1f} N at the ends of the stroke"
    )
    side = 0.5 * 9.81 / 2 * L**3 / (3 * 1500 * W * B**3 / 12) / 2
    print(
        f"jaw sag by bending, tool level, weight along x: {side:.2f} mm; by side play about {0.4 / 17 * L:.1f} mm"
    )
    print(
        f"jaw turn from 0.1 mm play in each bore: {degrees(0.2 / (D * cos(QM))):.1f} deg (0 by geometry)"
    )

    ax = [np.arange(a, b, S) + S / 2 for a, b in ((-38, 14), (-72, 72), (59, 112))]
    G = np.meshgrid(*ax, indexing="ij", sparse=True)
    cloud = {}
    for i, t in enumerate(np.linspace(-QM, QM, 9)):
        sh = {
            k: np.broadcast_to(f(*G), [len(a) for a in ax])
            for k, f in shapes(t).items()
        }
        if i == 0:
            mass = {
                k: v.sum() * S**3 * (1.2e-3 if k[:3] == "Pad" else 1.27e-3)
                for k, v in sh.items()
            }
            mass |= {"Servo": 55.0, "Dowels": STEEL, "Screws": SCREWS}
        ks = list(sh)
        hit = {
            (a, b): (sh[a] & sh[b]).sum() * S**3
            for n, a in enumerate(ks)
            for b in ks[n + 1 :]
        }
        hit = {
            k: round(float(v), 1)
            for k, v in hit.items()
            if v > 0.5 and not {k[0], k[1]} & {"Pinion", "Idler"} >= {"Pinion", "Idler"}
        }
        print(f"  overlap at {degrees(t):6.1f} deg, mm3:", hit or "none")
        u = np.any(list(sh.values()), axis=0)
        cloud[i] = np.argwhere(u)[::23] * S + np.array([-38, -72, 59]) + S / 2
    print("mass, g:", {k: round(float(v), 1) for k, v in mass.items()})
    chk("tool mass, g", sum(mass.values()), 120)
    print(f"  of it bought or steel {55 + STEEL + SCREWS:.1f}")

    near = 1e9  # forearm: cylinder radius 34 behind the wrist; J5: cylinder radius 32.5, half width 46 about y
    for p in (cloud[0], cloud[4], cloud[8]):
        for j6 in np.radians(np.arange(-95, 96, 5)):
            x, y = (
                p[:, 0] * cos(j6) - p[:, 1] * sin(j6),
                p[:, 0] * sin(j6) + p[:, 1] * cos(j6),
            )
            near = min(near, (np.hypot(x, p[:, 2]) - 32.5)[np.abs(y) <= 46].min())
            for j5 in np.radians(np.arange(-100, 101, 10)):
                along, up = (
                    p[:, 2] * cos(j5) - x * sin(j5),
                    p[:, 2] * sin(j5) + x * cos(j5),
                )
                b = along < 0
                if b.any():
                    near = min(near, (np.hypot(up, y)[b] - 34).min())
    chk("gap to J5 and forearm cylinders, J5 +-100, J6 +-95", near, 0, True)
    for sh_z in (174.4, 180.4):
        wrist = sh_z + 90 * sin(radians(60)) - 200.2 * sin(radians(30))
        print(
            f"  start pose, shoulder {sh_z}: jaw tips above the floor {wrist - ZP - L * cos(QM) - NOSE:.1f} open or closed, {wrist - ZP - L - NOSE:.1f} at half stroke"
        )
    print(
        f"width: open {2 * (YO + L * sin(QM) + D + 3.75):.0f} mm, closed {2 * 47:.0f} mm; corner radius {hypot(37.5, 20.5):.0f} mm at the servo"
    )
    print("FAILS: " + ", ".join(bad) if bad else "all within limits")


if __name__ == "__main__":
    main()
