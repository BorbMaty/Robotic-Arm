"""Guided flat ribbon in an annular channel round the J4 drum, 2D elastic strip in the plane normal to the J4 axis.
mm, deg; u=wrist y, v=wrist z. No friction, gravity or set. Walls are the real channel walls."""

import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

RI, RO = 30.0, 50.0  # housing surface and inside of the guard: r_ci, r_co in J4P_Params


def solve(L, d, f, m, rf, rm, v, N=90, ks=(0.3, 3, 30, 300)):
    h = L / N
    F, M = np.radians(f), np.radians(m)
    e = lambda a: np.array([np.cos(a), np.sin(a)])
    t = lambda a: np.array([-np.sin(a), np.cos(a)])
    a = rf * e(F)
    a1 = a + h * t(F)
    b = rm * e(M)
    b1 = b + h * t(M)

    def fun(x, k):
        p = np.vstack([a, a1, x.reshape(-1, 2), b1, b])
        g = np.zeros_like(p)
        c = p[2:] - 2 * p[1:-1] + p[:-2]
        E = 1000 * (c**2).sum() / h**3
        w = 2000 * c / h**3
        g[2:] += w
        g[1:-1] -= 2 * w
        g[:-2] += w
        D = np.diff(p, axis=0)
        l = np.linalg.norm(D, axis=1)
        q = l / h - 1
        E += 200 * k * (q**2).sum()
        w = (400 * k * q / h / l)[:, None] * D
        g[1:] += w
        g[:-1] -= w
        r = np.linalg.norm(p, axis=1)
        s = np.maximum(RI + d / 2 - r, 0) - np.maximum(r - RO + d / 2, 0)
        E += k * (s**2).sum()
        g -= (2 * k * s / r)[:, None] * p
        return E, g[2:-2].ravel()

    for k in ks:
        v = minimize(
            fun,
            v,
            args=(k,),
            jac=True,
            method="L-BFGS-B",
            options={"maxiter": 8000, "maxfun": 12000, "ftol": 1e-13, "gtol": 1e-7},
        ).x
    return np.vstack([a, a1, v.reshape(-1, 2), b1, b]), v


def guess(L, d, f, m, rf, rm, N=90):
    ri, ro = RI + d / 2, RO - d / 2
    R = (ro - ri) / 2
    u = (L - np.pi * R + np.radians(ri * f + ro * m)) / (ri + ro)
    U = np.degrees(u)
    A = np.linspace(np.radians(f), u, 200)
    B = np.linspace(np.pi, 0, 120)
    c = (ri + ro) / 2 * np.array([np.cos(u), np.sin(u)])
    er = np.array([np.cos(u), np.sin(u)])
    et = np.array([-er[1], er[0]])
    P = np.vstack(
        [
            ri * np.c_[np.cos(A), np.sin(A)],
            [c + R * (np.cos(x) * er + np.sin(x) * et) for x in B],
            ro * np.c_[np.cos(A2 := np.linspace(u, np.radians(m), 150)), np.sin(A2)],
        ]
    )
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    q = np.linspace(0, s[-1], N + 1)
    return np.c_[np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1])][2:-2].ravel(), U


def R3(p):
    a, b, c = p[:-2], p[1:-1], p[2:]
    x, y, z = b - a, c - b, c - a
    ar = abs(x[:, 0] * y[:, 1] - x[:, 1] * y[:, 0])
    return (
        np.linalg.norm(x, axis=1)
        * np.linalg.norm(y, axis=1)
        * np.linalg.norm(z, axis=1)
        / np.maximum(2 * ar, 1e-9)
    )


def sweep(L, d, f=-122, m0=-23, rm=None, qs=None, pr=True):
    rf = RI + d / 2
    rm = rm or RO - 2.5 - d / 2
    qs = qs or [95] + list(range(90, -91, -10)) + [-95] + list(range(-90, 91, 10)) + [
        95
    ]
    v, _ = guess(L, d, f, m0 + qs[0], rf, rm)
    out = {}
    seen = {}
    for q in qs:
        p, v = solve(L, d, f, m0 + q, rf, rm, v)
        r = np.linalg.norm(p, axis=1)
        R = R3(p)
        n = len(p)
        i = np.arange(n)
        D = np.linalg.norm(p[:, None] - p[None], axis=2)
        D[abs(i[:, None] - i[None]) * L / 90 < 30] = 99
        ph = np.degrees(np.unwrap(np.arctan2(p[:, 1], p[:, 0])))
        L_ = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
        dv = np.abs(p - seen[q]).max() if q in seen else -1
        seen[q] = p
        out[q] = p
        if pr and q % 30 == 0 or abs(q) == 95:
            print(
                f"  q{q:4d} Rmin {R.min():5.1f} r {r.min() - d / 2:5.1f}..{r.max() + d / 2:5.1f} self {D.min() - d:5.1f} front of U {ph.max() + np.degrees(d / 2 / 47):6.1f} L {L_:.1f} back/forth {dv:.2f}"
            )
    return out


if __name__ == "__main__":
    # single wires of 1.3 mm side by side, 146 mm between the clamps. Steps must stay small: with jumps of 30 deg the solver finds
    # folded shapes that a real ribbon cannot reach. From 152 mm on there are two resting shapes at 75..85 deg (the ribbon snaps over).
    down = list(range(95, -96, -5))
    there = sweep(146, 1.3, qs=down)
    back = sweep(146, 1.3, qs=down + down[-2::-1], pr=False)
    for q, p in back.items():
        r = np.linalg.norm(p, axis=1)
        assert R3(p).min() > 6.0 and r.min() > RI + 0.5 and r.max() < RO - 0.5, (
            "ribbon bent too tightly or outside the channel"
        )
        assert np.abs(p - there[q]).max() < 1, f"two resting shapes at {q} deg"
    if len(sys.argv) > 1:
        shapes = {q: back[q].round(3).tolist() for q in (-90, -45, 0, 45, 90)}
        Path(sys.argv[1]).write_text(json.dumps(shapes), encoding="utf-8")
