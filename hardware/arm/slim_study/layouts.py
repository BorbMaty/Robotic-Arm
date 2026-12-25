"""Slim arm: holding torque of the layouts compared. Positions in mm, masses in kg; masses are estimates, torques calculated.

Zero pose: arm level along +X, shoulder axis at the origin, y = 0 in the J1 axis plane, joint axes given as (point, direction).
Run: uv run python hardware/arm/slim_study/layouts.py
"""

import numpy as np

G = 9.81


def rot(a, t):
    a = np.asarray(a, float)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K


def hold(joints, parts, grid=30):
    """largest gravity torque per joint [N*m] over a pose grid. joints J2..J6: (point, axis); parts: (after_joint, pos, kg)"""
    r = np.radians
    g = (
        [r(np.arange(-150, 151, grid))] * 2
        + [r(np.arange(-90, 91, 45))]
        + [r(np.arange(-90, 91, grid))]
        + [[0]]
    )
    if len(joints) == 5 and abs(joints[2][1][1]) == 1:
        g[2] = r(np.arange(-90, 91, grid))
    best = np.zeros(5)
    P = np.array([p[1] for p in parts], float) / 1000
    kg = np.array([p[2] for p in parts])
    aj = np.array([p[0] for p in parts])
    J = [(np.array(p, float) / 1000, np.array(a, float)) for p, a in joints]
    for q in np.array(np.meshgrid(*g)).reshape(5, -1).T:
        R = np.eye(3)
        t = np.zeros(3)
        X = P.copy()
        ax = []
        for i, (p, a) in enumerate(J):
            ax.append((R @ p + t, R @ a))
            Rn = R @ rot(a, q[i])
            t = R @ (p - rot(a, q[i]) @ p) + t
            R = Rn
            m = aj >= i + 2
            X[m] = P[m] @ R.T + t
        for i, (p, a) in enumerate(ax):
            m = aj >= i + 2
            best[i] = max(
                best[i],
                abs(np.dot(a, np.cross(X[m] - p, np.outer(kg[m], [0, 0, -G])).sum(0))),
            )
    return best


X, Y = (1, 0, 0), (0, -1, 0)


def sph(
    L2,
    L3,
    off,
    j3,
    j4,
    x4,
    y4,
    j5,
    j5m,
    up=0.15,
    fore=0.15,
    tool=100,
    cab=0.05,
    j6=0.28,
):
    w = L2 + L3
    return [
        ((0, 0, 0), Y),
        ((L2, off, 0), Y),
        ((w, off, 0), X),
        ((w, off, 0), Y),
        ((w, off, 0), X),
    ], [
        (2, (L2 / 2, off, 0), up),
        (2, (L2, off, 0), j3),
        (3, (L2 + (40 if L3 > 120 else 20), off, 0), fore),
        (3, (L2 + 50, off, 0), cab),
        (3, (L2 + x4, off + y4, 0), j4),
        *[(4, (w + x, off + y, 0), m) for x, y, m in j5m],
        (5, (w + 15, off, 0), j6),
        (6, (w + tool - 30, off, 0), 0.12),
        (6, (w + tool, off, 20), 0.5),
    ]


LAY = {
    "today (V1 J4, wrist B)": sph(
        110,
        100,
        61,
        0.61,
        0.62,
        -35,
        12,
        0.39,
        [(-54, 29, 0.14), (-20, 35, 0.25)],
        fore=0.07,
    ),
    "a1 slim drives, same arrangement": sph(
        110,
        100,
        61,
        0.63,
        0.54,
        -31,
        0,
        0.33,
        [(-54, 29, 0.14), (-20, 35, 0.25)],
        fore=0.07,
    ),
    "a2 forearm out of the J3 can": sph(
        100,
        168,
        0,
        0.63,
        0.56,
        88,
        0,
        0.33,
        [(0, 50, 0.33), (-20, 25, 0.06)],
        up=0.14,
        fore=0.05,
    ),
    "a2s short: C005 on J4, NEMA 14 on J5": sph(
        90,
        155,
        0,
        0.63,
        0.44,
        83,
        0,
        0.34,
        [(0, 50, 0.34), (-20, 25, 0.06)],
        up=0.14,
        fore=0.05,
    ),
    "a2 with today L2": sph(
        110,
        168,
        0,
        0.63,
        0.56,
        88,
        0,
        0.33,
        [(0, 50, 0.33), (-20, 25, 0.06)],
        up=0.14,
        fore=0.05,
    ),
}


# b: UR-type wrist. J4 can along Y at the end of the forearm, J5 can vertical beside it, J6 along X from the J5 can
def ur(L2, L3, tool=145, y5=78, z5=0):
    w = L2 + L3
    return [
        ((0, 0, 0), Y),
        ((L2, 0, 0), Y),
        ((w, 0, 0), Y),
        ((w, y5, 0), (0, 0, 1)),
        ((w, y5, z5), X),
    ], [
        (2, (L2 / 2, 40, 0), 0.14),
        (2, (L2, 0, 0), 0.63),
        (3, (L2 + L3 / 2, 0, 0), 0.10),
        (3, (L2 + 50, 0, 0), 0.05),
        (3, (w, 0, 0), 0.56),
        (4, (w, y5, 0), 0.33),
        (5, (w + 45, y5, z5), 0.28),
        (6, (w + tool - 30, y5, z5), 0.12),
        (6, (w + tool, y5, z5 + 20), 0.5),
    ]


LAY["b UR-type offset wrist"] = ur(100, 112)
CAP = [(0.25, "J2"), (0.25, "J3"), (0.25, "J4"), (0.08, "J5"), (0.08, "J6")]
if __name__ == "__main__":
    c = hold(*LAY["today (V1 J4, wrist B)"])
    assert abs(c[0] - 4.43) < 0.12, (
        c
    )  # same case as the repo's load model (SF 2.37 at 10.5 N*m)
    print(
        "layout, reach from J2 [mm], holding torque J2..J6 [N*m]; heavy = drives and links +20 %"
    )
    for n, (j, p) in LAY.items():
        t = hold(j, p)
        h = hold(j, [(a, b, c * (1.2 if c not in (0.5, 0.12) else 1)) for a, b, c in p])
        print(
            f"{n:40}{p[-1][1][0]:4.0f}  "
            + " ".join(f"{x:5.2f}" for x in t)
            + f"   heavy J2 {h[0]:.2f} J3 {h[1]:.2f}  moving {sum(c for *_, c in p):.2f} kg"
        )
