"""Slim arm: J2/J3 gearbox gate and joint torques of two wrist types. mm, N, MPa, N*m; everything here is calculated.

Run: uv run python hardware/arm/slim_study/gate.py
Cycloid pin force F = 4 T / (Np * E * Nl), 55 % of the torque on one disc; line contact after Hertz (steel pin on PETG).
Output pins as in docs/mechanics.md: F = 4 T / (n r), p = F/(d L) + 6 F (a + L/2) / (d L^2).
"""

import numpy as np

E_PETG, NU = 2000.0, 0.35
ES = E_PETG / (1 - NU**2)


def lobe_radius(R, E, Np, rp):
    """smallest convex radius of the disc profile; negative = undercut"""
    t = np.linspace(0, 2 * np.pi / (Np - 1), 4001)
    N = Np - 1 + 1
    R * np.exp(1j * t) - E * np.exp(1j * N * t)
    d = 1j * R * np.exp(1j * t) - 1j * N * E * np.exp(1j * N * t)
    dd = -R * np.exp(1j * t) + N * N * E * np.exp(1j * N * t)
    k = (np.conj(d) * dd).imag / abs(d) ** 3
    return 1 / k.max() - rp


def cyc(T, Np, R, E, rp, b):
    rho = lobe_radius(R, E, Np, rp)
    F = 4 * 0.55 * T * 1000 / (Np * E * (Np - 1))
    return (
        F,
        np.sqrt(F * ES * (1 / rp + 1 / rho) / (np.pi * b)) if rho > 0 else np.inf,
        rho,
    )


def outpin(T, n, r, d, L=12.0, a=6.0):
    F = 4 * T * 1000 / (n * r)
    return F / (d * L) + 6 * F * (a + L / 2) / (d * L * L)


def planet(T, zs, m, b, Y=0.33, n=3):
    """root stress of a stage with sun torque T; two of three planets carry"""
    return T * 1000 / (zs * m / 2) / 2 / (b * m * Y)


assert (
    abs(cyc(10.5, 21, 40, 1.25, 2, 5)[0] - 44) < 1.5
    and abs(cyc(10.5, 21, 40, 1.25, 2, 5)[1] - 65) < 5
    and abs(outpin(10.5, 8, 20, 5) - 30.6) < 1.5
), "must reproduce J2v2"
print(
    "J2v2 check: F {:.0f} N, contact {:.0f} MPa, lobe {:.1f} mm, seat {:.1f} MPa".format(
        *cyc(10.5, 21, 40, 1.25, 2, 5), outpin(10.5, 8, 20, 5)
    )
)


def scan(D, i1, Nls, b, wall=4.0, rps=(1.5, 2.0, 2.5)):
    best = []
    for Nl in Nls:
        for rp in rps:
            R = D / 2 - wall - rp
            for E in np.arange(0.6, 2.6, 0.1):
                if E * (Nl + 1) / R > 0.8 or 2 * np.pi * R / (Nl + 1) < 2 * rp + 1.5:
                    continue
                T = 0.25 * i1 * Nl * 0.7
                F, p, rho = cyc(T, Nl + 1, R, E, rp, b)
                if rho > 1.0:
                    best.append(
                        (
                            p,
                            Nl,
                            rp,
                            round(R, 1),
                            round(E, 2),
                            round(F),
                            round(rho, 1),
                            round(T, 1),
                            round(i1 * Nl, 1),
                        )
                    )
    return sorted(best)


# what J2v2 was accepted with at its motor limit (docs/mechanics.md): contact 65 MPa, output-pin seats 33 MPa limit
P_C, P_S = 68.0, 33.0
BRG = {
    6810: (50, 65, 7),
    6811: (55, 72, 9),
    6812: (60, 78, 10),
    6809: (45, 58, 7),
    6808: (40, 52, 7),
}


def cycloid(D, T, Nls, b, need, dpin, nout, hub, ecc_od, wall=4.0):
    """best disc whose ring, disc bore, output holes and hub bearing all fit into the outside diameter D"""
    bore, od, _ = BRG[hub]
    r_out = bore / 2 - 2.5 - dpin / 2
    if D / 2 - od / 2 < 3.5:
        return None
    out = []
    for Nl in Nls:
        for rp in (1.5, 2.0, 2.5):
            R = D / 2 - wall - rp
            for E in np.arange(0.6, 2.6, 0.1):
                hole = dpin / 2 + E
                if (
                    E * (Nl + 1) / R > 0.8
                    or 2 * np.pi * R / (Nl + 1) < 2 * rp + 1.5
                    or r_out + hole + 1.5 > R - rp - E
                    or r_out - hole - 1.5 < ecc_od / 2
                ):
                    continue
                F, p, rho = cyc(T, Nl + 1, R, E, rp, b)
                if rho > 1:
                    out.append(
                        (
                            p,
                            cyc(need, Nl + 1, R, E, rp, b)[1],
                            Nl,
                            rp,
                            round(E, 1),
                            round(F),
                            outpin(T, nout, r_out, dpin),
                            outpin(need, nout, r_out, dpin),
                            r_out,
                            0.55 * T * 1000 / (Nl * E),
                        )
                    )
    return min(out) if out else None


def gearstage(Tsun, zs, zp, m, b, Y=0.28, al=25):
    """root stress and sun-planet contact, printed on printed, two of three planets carrying"""
    F = Tsun * 1000 / (zs * m / 2) / 2
    s = np.sin(np.radians(al))
    k = 2 / (zs * m * s) + 2 / (zp * m * s)
    return F / (b * m * Y), np.sqrt(
        F / np.cos(np.radians(al)) * ES / 2 * k / (np.pi * b)
    )


if __name__ == "__main__":
    NEED, HEAVY = 5.22, 5.86  # layouts.py, a2s
    print(
        f"\nJ2 GATE. need {NEED:.2f} N*m, heavy {HEAVY:.2f}. contact/seat at motor limit (at need). limits {P_C:.0f} / {P_S:.0f} MPa"
    )
    for hub in (6810, 6811, 6812):
        for D in (75, 80, 85, 90, 95):
            for i1, name in ((11 / 3, "18/15/48"), (5.0, "12/18/48")):
                for Nls in ((16,), (18,), (20,)):
                    i = i1 * Nls[0]
                    if not 58 <= i <= 81:
                        continue
                    T = 0.25 * i * 0.70
                    r = cycloid(D, T, Nls, 6.0, NEED, 5, 8, hub, 26)
                    if r:
                        print(
                            f"D{D} hub {hub} {name} x{Nls[0]} = {i:.0f}:1  T {T:.1f}  SF "
                            + "/".join(
                                f"{0.25 * i * e / NEED:.2f}" for e in (0.7, 0.6, 0.54)
                            )
                            + f" heavy {T / HEAVY:.2f}  contact {r[0]:.0f} ({r[1]:.0f})  seat {r[6]:.0f} ({r[7]:.0f}) r {r[8]}  E {r[4]} rp {r[3]} pin {r[5]} N  disc brg {r[9]:.0f} N  "
                            + ("OK" if r[0] <= P_C and r[6] <= P_S else "FAILS")
                        )
    print("\nJ2 all planetary, 5 x 4 x 4 = 80:1, last stage 18/18/54 m1.25 b16")
    for e in (0.70, 0.60, 0.54):
        T = 0.25 * 80 * e
        a, c = gearstage(T / 4 / 0.95, 18, 18, 1.25, 16, Y=0.33)
        print(
            f"  eta {e}: T {T:.1f} SF {T / NEED:.2f} root {a:.0f} contact {c:.0f} MPa, carrier pin {T * 1000 / 2 / 22.5:.0f} N"
        )
    N3 = 2.98
    print(f"\nJ3 need {N3:.2f} N*m")
    for D in (70, 72, 75):
        for i1, Nl in ((11 / 3, 8), (11 / 3, 10), (5.0, 8)):
            i = i1 * Nl
            T = 0.25 * i * 0.7
            r = cycloid(D, T, (Nl,), 7.0, N3, 4, 8, 6809, 24)
            if r:
                print(
                    f"  D{D} cycloid {i:.0f}:1 T {T:.1f} SF "
                    + "/".join(f"{0.25 * i * e / N3:.2f}" for e in (0.7, 0.6, 0.54))
                    + f" contact {r[0]:.0f} ({r[1]:.0f}) seat {r[6]:.0f} ({r[7]:.0f})"
                )
    for e in (0.78, 0.70, 0.60, 0.54):
        T = 0.25 * 36 * e
        a, c = gearstage(T / 6 / 0.95, 12, 24, 1.0, 15)
        print(
            f"  D72 planetary 6 x 6 = 36:1 (12/24/60 m1) eta {e}: T {T:.1f} SF {T / N3:.2f} root {a:.0f} contact {c:.0f} MPa, carrier pin {T * 1000 / 2 / 18:.0f} N"
        )
    a, c = gearstage(N3 / 6 / 0.95, 12, 24, 1.0, 15)
    print(f"  at need: root {a:.0f} contact {c:.0f}")
    print("\nJ4 C005, J5 NEMA 14, 5 x 5 = 25:1 (12/18/48 m1), need 0.61")
    for e in (0.75, 0.70, 0.60):
        T = 0.08 * 25 * e
        a, c = gearstage(T / 5 / 0.95, 12, 18, 1.0, 8)
        print(f"  eta {e}: T {T:.2f} SF {T / 0.61:.2f} root {a:.0f} contact {c:.0f}")
