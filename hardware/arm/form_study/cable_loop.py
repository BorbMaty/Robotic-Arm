"""Shape of the J4 cable loop: an elastic rod lying in one layer on the drum.

Run: `uv run --no-project --with scipy --with numpy python cable_loop.py`
Writes loops.json (centre lines, mm, wrist frame), from which the FS_Loop_* parts were swept.

The drum surface is unrolled: x = along the J4 axis, a = Rc * angle. The rod has a fixed length
and takes the shape with the least bending energy between the two clamps (Euler's elastica);
the bend around the drum counts too. A rear wall limits how far the loop can go back.
shortcut: no friction, gravity or cable stiffness differences; replace by a bench test.
"""

import json
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

N = 50  # rod segments
X_FIXED, X_MOVING, X_WALL = (
    -118,
    -83,
    -173,
)  # clamp and rear-wall positions of the centre line, mm
PHI_FIXED, PHI_MOVING = -87, 38  # clamp angles at J4 = 0, deg (0 = +Y, 90 = +Z)
TILT = 0.1  # rad, moving clamp turned slightly outwards


def solve(length, rc, a_fixed, a_moving, guess):
    """Return x, a (mm), smallest bend radius (mm) and the solution as the next guess."""
    h = length / N

    def full(v):
        return np.r_[np.pi, v, 2 * np.pi + TILT]

    def path(v):
        q = full(v)
        m = (q[1:] + q[:-1]) / 2
        return np.r_[X_FIXED, X_FIXED + np.cumsum(np.cos(m)) * h], a_fixed - np.r_[
            0, np.cumsum(np.sin(m)) * h
        ]

    def curvature2(v):
        q = full(v)
        m = (q[1:] + q[:-1]) / 2
        return (np.diff(q) / h) ** 2 + (np.sin(m) ** 2 / rc) ** 2

    cons = [
        {
            "type": "eq",
            "fun": lambda v: (
                np.array([path(v)[0][-1] - X_MOVING, path(v)[1][-1] - a_moving]) / 10
            ),
        },
        {"type": "ineq", "fun": lambda v: (path(v)[0] - X_WALL) / 10},
    ]
    r = minimize(
        lambda v: 100 * h * curvature2(v).sum(),
        guess,
        constraints=cons,
        method="SLSQP",
        options={"maxiter": 600, "ftol": 1e-9},
    )
    if not r.success:
        raise RuntimeError(r.message)
    x, a = path(r.x)
    return x, a, 1 / np.sqrt(curvature2(r.x).max()), r.x


def centre_line(x, a, rc, q4, feed_r=29):
    """3D points: supply from the J3 side, loop, and (V2 only) the run over the J5 motor."""
    t = np.radians(np.arange(90, 0, -15))
    xs = np.r_[X_FIXED + feed_r * np.sin(t), x[::2]]
    ph = np.r_[a[0] - feed_r * (1 - np.cos(t)), a[::2]] / rc
    p = np.c_[xs, rc * np.cos(ph), rc * np.sin(ph)]
    d = np.array([0, -np.sin(ph[0]), np.cos(ph[0])])
    y, z = rc * np.cos(np.radians(PHI_MOVING)), rc * np.sin(np.radians(PHI_MOVING))
    out = [
        (-74, y - 0.5, z + 0.3),
        (-62, y - 8, z + 0.5),
        (-50, y - 20, z + 0.5),
        (-40, y - 29, z + 0.5),
        (-33, y - 34, z + 0.5),
    ]
    out = np.array(out if rc < 50 else [(-74, y - 0.5, z)])
    c, s = np.cos(np.radians(q4)), np.sin(np.radians(q4))
    out = np.c_[out[:, 0], c * out[:, 1] - s * out[:, 2], s * out[:, 1] + c * out[:, 2]]
    return np.vstack([p[0] - 16 * d, p[0] - 8 * d, p, out])


if __name__ == "__main__":
    result = {}
    for name, rc, length in (
        ("V2", 45.5, 218),
        ("V1", 67.0, 305),
    ):  # f_rcab, f_rcab1; free length
        guess = np.linspace(np.pi, 2 * np.pi, N + 1)[1:-1]
        result[name] = {}
        for q4 in (90, 45, 0, -45, -90):
            x, a, r_min, guess = solve(
                length,
                rc,
                rc * np.radians(PHI_FIXED),
                rc * np.radians(PHI_MOVING + q4),
                guess,
            )
            assert np.allclose(
                [x[-1], a[-1]], [X_MOVING, rc * np.radians(PHI_MOVING + q4)], atol=0.1
            )
            print(
                f"{name} J4 {q4:4d} deg: smallest bend radius {r_min:.1f} mm, rear end x {x.min():.1f} mm"
            )
            result[name][q4] = centre_line(x, a, rc, q4).round(3).tolist()
    Path(__file__).with_name("loops.json").write_text(json.dumps(result))
