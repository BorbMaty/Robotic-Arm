"""UR3-type layout study: holding torque, tipping, table reach, box heat and the collision grid.

Motor torques and efficiencies are ASSUMED, not measured. Masses: CAD of the present drives plus estimates, see `masses`.
Run: uv run python hardware/arm/ur_study/study.py           (all, about a minute)
     uv run python hardware/arm/ur_study/study.py --quick   (without the collision grid)
"""

import itertools
import json
import math
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import wrist
from shapes import BOXPARTS, JOINTS, LIDS, LINKS, num, values

HERE = Path(__file__).parent
SLIM = HERE.parent / "slim"
sys.path[:0] = [str(HERE.parent / "slim_study"), str(SLIM)]
from layouts import hold

G = 9.81
MOTOR = {2: 0.25, 3: 0.25, 4: 0.08, 5: 0.08}  # usable N*m, assumed (config/loads.toml)
RATIO = {2: 66, 3: 42, 4: 36, 5: 25}
ETAS = (0.70, 0.60, 0.54)
PAYLOAD = 0.5
GRIP_OFF = 20.0  # mm, payload beside the J6 axis, as in config/loads.toml
NAMES = list(LINKS)


# ---------------------------------------------------------------- masses
def shell(r, length, t=2.4):
    """grams of a PETG tube, wall t mm (2.4 = six 0.4 mm lines)"""
    return 2 * math.pi * r * t * length * 1.27e-3


def masses(v, k=1.0, payload=PAYLOAD):
    """[(link 0-6, position in the link frame mm, kg, name)]; k scales everything but the payload."""
    rows = [
        r
        for r in json.loads((SLIM / "masses.json").read_text())
        if not (
            r[0] == 6
            and r[1] in ("GripBase", "Servo", "FingerPin", "FingerA", "FingerB")
        )
    ]
    # J1 and J2 keep their drives: grams by joint and by side of the joint (group as in masses.json)
    s = lambda j, g: sum(r[6] for r in rows if r[0] == j and r[2] == g)
    link = sum(
        r[6]
        for r in rows
        if r[0] == 2 and r[1] in ("Link", "LinkCover", "ScrewsLink", "PlugLink")
    )
    foot = sum(r[6] for r in rows if r[0] == 1 and r[1] == "Foot")
    w4, w5, w6 = (wrist.mass(j, v) for j in (4, 5, 6))
    ym2, ym3 = v["y2i"] + v["L2c"] / 2, v["y3i"] + v["L3c"] / 2
    plate = lambda r: math.pi * r * r * 5 * 1.27e-3
    up = shell(v["r_up"], v["L_up"] - 30) + 2 * plate(v["r_up"])
    fore = (
        shell(v["r_fore"], v["L_fore"] - 40)
        + shell(v["r_el"], 50)
        + 2 * plate(v["r_fore"])
        + plate(v["r_el"])
    )
    y4 = v["y_fore"]
    out = [
        # upside down: the present fixed side of J1 now turns with the head, the hub stays with the foot
        (0, (0, 0, v["box_h"] + 20), s(1, 1) + foot, "J1 output side and foot"),
        (1, (0, 0, v["z1a"] + 65), s(1, 0) - foot + 90, "J1 drive, head shell est"),
        (1, (0, v["y2i"] - 10, 0), s(2, 2) - link + 40, "J2 output, saddle est"),
        (2, (0, ym2, 0), s(2, 1), "J2 drive"),
        (
            2,
            (v["L_up"] / 2, v["y_up"], 0),
            up + 40,
            "upper arm tube est, wires 40 g est",
        ),
        (2, (v["L_up"], ym3, 0), s(3, 3), "J3 drive"),
        (3, (0, v["y3i"] - 10, 0), s(3, 2), "J3 output"),
        (
            3,
            (v["L_fore"] * 0.45, y4 + 5, 0),
            fore + 30,
            "bend and forearm tube est, wires 30 g est",
        ),
        # wrist: masses of the section layouts in wrist.py; saddle = shell between two cans, est
        (3, (v["L_fore"], v["L4c"] / 2 - v["h4b"] + 5, 0), w4[0], "J4 drive, layout"),
        (4, (0, 5 - v["h4b"], 0), w4[1] + 20, "J4 output, layout, saddle est"),
        (4, (0, v["y5"], v["h5b"] - v["L5c"] / 2 - 6), w5[0], "J5 drive, layout"),
        (5, (0, 0, v["h5b"] - 5), w5[1] + 20, "J5 output, layout, saddle est"),
        (5, (v["x6a"] + v["L6c"] / 2 - 6, 0, v["off_d5"]), w6[0], "J6 drive, layout"),
        (6, (v["x6b"] - 5, 0, 0), w6[1], "J6 output and tool flange, layout"),
        (6, (76.5 - v["sh6"], 0, 7), 117.6, "parallel gripper"),
    ]
    out = [(a, tuple(map(float, b)), m / 1000 * k, n) for a, b, m, n in out]
    return [*out, (6, (v["tool"], 0.0, GRIP_OFF), payload, "payload")]


# ---------------------------------------------------------------- kinematics
def rot(ax, a):
    """rotation about axis 1 X, 2 Y, 3 Z; a may be an array (..., ) -> (..., 3, 3)"""
    a = np.asarray(a, float)
    m = np.zeros((*a.shape, 3, 3))
    i, j = {1: (1, 2), 2: (2, 0), 3: (0, 1)}[ax]
    m[..., ax - 1, ax - 1] = 1
    m[..., i, i] = m[..., j, j] = np.cos(a)
    m[..., i, j], m[..., j, i] = -np.sin(a), np.sin(a)
    return m


def step(v, k, q):
    """(R, t) of link k (1-6) in the frame of link k-1 for joint angle q in rad (array allowed)"""
    _, ax, sense, org = JOINTS[NAMES[k]]
    return rot(ax, sense * np.asarray(q, float)), np.array([num(e, v) for e in org])


def chain(v, q, a=0, b=6):
    """(R, t) of link b in the frame of link a; q: the six angles in rad, scalars or equal-length arrays"""
    R, t = np.eye(3), np.zeros(3)
    for k in range(a + 1, b + 1):
        r, o = step(v, k, q[k - 1])
        t = t + R @ o
        R = R @ r
    return R, t


# ---------------------------------------------------------------- torque
def need(v, ms):
    """Largest holding torque J2..J5 in N*m over all poses.

    J2-J4 are parallel, so the first moments of the links are vectors in one plane that can all be turned into line:
    the worst case is the sum of their lengths. Only J5 changes the shape of the last one, so it is searched in 1 deg steps.
    """
    q5 = np.radians(np.arange(-180, 180, 1.0))
    q6 = np.radians(np.arange(0, 360, 5.0))
    m = lambda a: sum(x[2] for x in ms if x[0] >= a)
    fixed = lambda a, o: np.array(
        [
            sum(x[2] * x[1][0] for x in ms if x[0] == a) + o,
            sum(x[2] * x[1][2] for x in ms if x[0] == a),
        ]
    )
    v2 = np.linalg.norm(fixed(2, m(3) * v["L_up"]))
    v3 = np.linalg.norm(fixed(3, m(4) * v["L_fore"]))
    a5, a6 = np.meshgrid(q5, q6, indexing="ij")
    p = np.zeros(
        (*a5.shape, 3)
    )  # first moment of links 5 and 6 about the J5 axis origin, in link 4 axes
    r5, r6 = rot(3, a5), rot(1, a6)
    for a, x, kg, _ in ms:
        x = np.array(x)
        if a == 6:
            x = r6 @ x + [0, 0, v["off_d5"]]
        if a >= 5:
            p += kg * np.einsum("...ij,...j->...i", r5, np.broadcast_to(x, p.shape))
    f4 = fixed(4, 0.0)
    v4 = np.hypot(p[..., 0] + f4[0], p[..., 2] + f4[1]).max()
    v5 = np.hypot(p[..., 0], p[..., 1]).max()
    return np.array([v2 + v3 + v4, v3 + v4, v4, v5]) * G / 1000


def tilt(v, ms, push=5.0):
    """Largest moment across the J4 and J5 axes in N*m, still and with a push at the grip point: what their bearings and column screws hold.

    The load can point anywhere in space, so it is the largest distance of the mass centre along the axis plus across it.
    """
    q5, q6 = np.meshgrid(
        np.radians(np.arange(-180, 180, 5.0)),
        np.radians(np.arange(0, 360, 10.0)),
        indexing="ij",
    )
    p5 = np.zeros((*q5.shape, 3))  # first moment about the J5 origin, J4 link axes
    grip = 0.0
    for a, x, kg, _ in ms:
        x = np.array(x, float)
        if a == 6:
            x = rot(1, q6) @ x + [0, 0, v["off_d5"]]
        if a >= 5:
            x = np.einsum("...ij,...j->...i", rot(3, q5), np.broadcast_to(x, p5.shape))
            p5 += kg * x
            grip = x  # payload is the last row
    own = sum(kg * np.array(x, float) for a, x, kg, _ in ms if a == 4)
    m56 = sum(m[2] for m in ms if m[0] >= 5)
    p4 = p5 + own + m56 * np.array([0, v["y5"], 0])
    # moments count from the middle of the bearing pair, not from the axis origin
    y4 = -v["h4b"] + v["L4c"] - v["s4_a"] - 7.25
    z5 = v["h5b"] - v["L5c"] + v["s5_a"] + 7.25
    p4 = p4 - np.array([0, y4, 0]) * sum(m[2] for m in ms if m[0] >= 4)
    p5 = p5 - np.array([0, 0, z5]) * m56
    big = lambda p: float(np.linalg.norm(p, axis=-1).max())
    out = {4: big(p4) * G / 1000, 5: big(p5) * G / 1000}
    out["4p"] = out[4] + push * big(grip + np.array([0, v["y5"] - y4, 0])) / 1000
    out["5p"] = out[5] + push * big(grip - np.array([0, 0, z5])) / 1000
    return out


def cross_check(v, ms):
    """the same with the pose grid of slim_study/layouts.py; it samples 30 deg steps, so it may only be a little lower"""
    y, o = v["y5"], v["L_up"] + v["L_fore"]
    ax = [
        ((0, 0, 0), (0, -1, 0)),
        ((v["L_up"], 0, 0), (0, -1, 0)),
        ((o, 0, 0), (0, -1, 0)),
        ((o, y, 0), (0, 0, 1)),
        ((o, y, v["off_d5"]), (1, 0, 0)),
    ]
    org = {
        2: (0, 0, 0),
        3: (v["L_up"], 0, 0),
        4: (o, 0, 0),
        5: (o, y, 0),
        6: (o, y, v["off_d5"]),
    }
    return hold(ax, [(a, tuple(np.add(org[a], x)), kg) for a, x, kg, _ in ms if a >= 2])


# ---------------------------------------------------------------- tipping
def box_masses(v):
    """[(x, y, kg)] seen from the J1 axis, which stands arm_fwd in front of the box centre: the box, PSU 0.95 kg and the other parts 0.40 kg as in base_slim/checks.py; printed 1.2 kg est (light print)"""
    return [
        (
            (v["psu_xb"] + v["psu_xf"]) / 2 - v["arm_fwd"],
            (v["psu_y0"] + v["psu_y1"]) / 2,
            0.95,
        ),
        (75.5 - v["arm_fwd"], 0.0, 0.40),
        (-v["arm_fwd"], 0.0, 1.20),
    ]


def tipping(v, ms, hw=None, push=0.0):
    """Lowest (holding moment / tipping moment) over every edge and J1 angle, arm level or folded: poses that reach furthest."""
    hw = hw or v["box_hw"]
    qs = np.array(
        list(
            itertools.product(
                range(0, 360, 5), [0], [0], range(-90, 91, 45), range(-90, 91, 45), [0]
            )
        ),
        float,
    )
    q = np.radians(qs).T
    kg = np.array([m[2] for m in ms])
    f = np.append(kg * G, [b[2] * G for b in box_masses(v)])
    f[len(ms) - 1] += push
    xy = np.zeros((len(qs), len(f), 2))
    for k in range(7):
        R, t = chain(v, q, 0, k)
        for i, (a, x, *_) in enumerate(ms):
            if a == k:
                xy[:, i] = (R @ np.array(x) + t)[..., :2]
    xy[:, len(ms) :] = [b[:2] for b in box_masses(v)]
    worst = (9e9, None)
    d = v["arm_fwd"]
    for ax, s, edge in ((0, 1, hw - d), (0, -1, hw + d), (1, 1, hw), (1, -1, hw)):
        mom = f * (edge - s * xy[:, :, ax])
        sf = np.maximum(mom, 0).sum(1) / np.maximum(-np.minimum(mom, 0).sum(1), 1e-9)
        i = sf.argmin()
        worst = min(worst, (float(sf[i]), tuple(int(d) for d in qs[i, [0, 3, 4]])))
    return worst


# ---------------------------------------------------------------- heat
def heat(p_out, room=25.0):
    """(PSU case, bridge underside, electronics air) deg C; model and constants of base_slim/checks.py, here 6.7 mm gap and a 10 mm bridge.

    Assumed: PSU efficiency 0.85, PSU fan not running, 10 W/(m2 K) from the case, 13 W of electronics, 1.5 l/s from the 40 mm fan.
    """
    area = 0.2143 * 0.1137 * 2 + 2 * (0.2143 + 0.1137) * 0.0503
    case = room + 5 + p_out * (1 / 0.85 - 1) / (10 * area)
    gap, sheet, top = 0.028 / 0.0067 + 5.0, 0.20 / 0.010, 8.0
    flux = (case - room) / (1 / gap + 1 / sheet + 1 / top)
    return case, case - flux / gap, room + 13 / (1.2 * 1005 * 0.0015)


# ---------------------------------------------------------------- shapes as distance functions
def prims(v, rows):
    """numbers of a shape list; the cone becomes four stacked cylinders"""
    out = []
    for r in rows:
        if r[0] == "cyl":
            _, _, ax, a, b, rad, s0, s1, end, f = r
            out.append(
                (
                    "cyl",
                    ax,
                    *(num(e, v) for e in (a, b, rad, s0, s1)),
                    end,
                    num(f, v) if end else 0.0,
                )
            )
        elif r[0] == "box":
            out.append(("box", *(num(e, v) for e in r[2:])))
        else:
            ra, rb, z0, z1 = (num(e, v) for e in r[2:])
            for i in range(4):
                h = (z1 - z0) / 4
                out.append(
                    (
                        "cyl",
                        3,
                        0.0,
                        0.0,
                        ra + (rb - ra) * i / 4,
                        z0 + i * h,
                        z0 + (i + 1) * h,
                        None,
                        0.0,
                    )
                )
    return out


OTHER = {1: (1, 2), 2: (0, 2), 3: (0, 1)}


def sdf(p, x):
    """signed distance in mm of points x (..., 3) to one primitive, negative inside"""
    if p[0] == "box":
        c = np.array([(p[1] + p[2]) / 2, (p[3] + p[4]) / 2, (p[5] + p[6]) / 2])
        d = np.abs(x - c) - np.array([p[2] - p[1], p[4] - p[3], p[6] - p[5]]) / 2
        return np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0)
    _, ax, a, b, r, s0, s1, end, f = p
    i, j = OTHER[ax]
    rho = np.hypot(x[..., i] - a, x[..., j] - b)
    s = x[..., ax - 1]
    d0, d1 = rho - r, np.maximum(s0 - s, s - s1)
    out = np.hypot(np.maximum(d0, 0), np.maximum(d1, 0)) + np.minimum(
        np.maximum(d0, d1), 0
    )
    if (
        end
    ):  # rounded edge: distance to the torus where both offsets are in the corner zone
        u, w = d0 + f, (s - s1 if end == "s1" else s0 - s) + f
        out = np.where((u > 0) & (w > 0), np.hypot(u, w) - f, out)
    return out


def surface(p, h=7.0):
    """points on the surface of a primitive, at most about h mm apart"""
    if p[0] == "box":
        ax = [
            np.linspace(
                p[1 + 2 * k],
                p[2 + 2 * k],
                max(2, math.ceil((p[2 + 2 * k] - p[1 + 2 * k]) / h) + 1),
            )
            for k in range(3)
        ]
        g = np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3)
        lo, hi = [a[0] for a in ax], [a[-1] for a in ax]
        return g[((g == lo) | (g == hi)).any(1)]
    _, ax, a, b, r, s0, s1, end, f = p
    n = math.ceil(2 * math.pi * r / h)
    t = np.arange(n) * 2 * math.pi / n
    prof = [(r, s) for s in np.linspace(s0, s1, max(2, math.ceil((s1 - s0) / h) + 1))]
    prof += [(q, s) for s in (s0, s1) for q in np.arange(r - h, 0, -h)] + [
        (0, s0),
        (0, s1),
    ]
    pts = []
    for q, s in prof:
        e = np.zeros((n if q else 1, 3))
        e[:, OTHER[ax][0]], e[:, OTHER[ax][1]], e[:, ax - 1] = (
            a + q * np.cos(t[: len(e)]),
            b + q * np.sin(t[: len(e)]),
            s,
        )
        pts.append(e)
    pts = np.concatenate(pts)
    if end:  # drop what the rounding cuts off, add its middle line
        pts = pts[sdf(p, pts) < 0.3]
        s, k = (s1, -1) if end == "s1" else (s0, 1)
        for g in np.radians((15, 45, 75)):
            e = np.zeros((n, 3))
            q = r - f + f * math.cos(g)
            e[:, OTHER[ax][0]], e[:, OTHER[ax][1]], e[:, ax - 1] = (
                a + q * np.cos(t),
                b + q * np.sin(t),
                s + k * (f - f * math.sin(g)),
            )
            pts = np.concatenate([pts, e])
    return pts


def ball(p):
    """bounding sphere (centre, radius) of a primitive"""
    if p[0] == "box":
        lo, hi = np.array(p[1::2], float), np.array(p[2::2], float)
        return (lo + hi) / 2, np.linalg.norm(hi - lo) / 2
    _, ax, a, b, r, s0, s1, *_ = p
    c = np.zeros(3)
    c[OTHER[ax][0]], c[OTHER[ax][1]], c[ax - 1] = a, b, (s0 + s1) / 2
    return c, math.hypot(r, (s1 - s0) / 2)


def gap(A, B, R, t):
    """Smallest distance between shape lists A and B, B placed by R (n,3,3) and t (n,3) in the frame of A; negative = overlap.

    Poses whose bounding spheres stay apart are not looked at closer; they get the sphere distance, which is a lower bound.
    """
    pa, pb = (
        np.concatenate([surface(p) for p in A]),
        np.concatenate([surface(p) for p in B]),
    )
    best = np.full(len(R), 9e9)
    for (ca, ra), (cb, rb) in itertools.product(map(ball, A), map(ball, B)):
        best = np.minimum(best, np.linalg.norm(R @ cb + t - ca, axis=1) - ra - rb)
    near = np.nonzero(best < 0.5)[0]
    for c in range(0, len(near), 200):  # chunks keep the memory small
        sel = near[c : c + 200]
        r, o = R[sel], t[sel]
        x = np.einsum("nij,pj->npi", r, pb) + o[:, None]
        y = np.einsum("nji,npj->npi", r, pa[None] - o[:, None])
        m = np.minimum(
            np.min([sdf(p, x).min(1) for p in A], axis=0),
            np.min([sdf(p, y).min(1) for p in B], axis=0),
        )
        best[sel] = m
    return best


# ---------------------------------------------------------------- collision grid
HIT = (
    -0.5
)  # mm: deeper than this counts as a collision (faces that only touch are fine)
GRID = {  # deg. The arm is not in the middle of the box, so J1 goes all the way round
    1: np.arange(0, 360, 22.5),
    2: np.arange(-20, 201, 20),
    3: np.arange(-138, 139, 23),
    4: np.arange(-120, 121, 30),
    5: np.arange(-120, 121, 40),
    6: np.array([0, 90]),
}


class Checker:
    """arm against itself, the box block and the table"""

    def __init__(self, v):
        self.v = v
        self.p = [prims(v, LINKS[n]) for n in NAMES]
        h, d = v["box_hw"], v["arm_fwd"]
        self.box = [("box", -h - d, h - d, -h, h, 0.0, v["box_h"])]

    def pair(self, a, b, qs):
        """gap between links a < b for angles qs (n, 6) in deg; only the joints between them matter"""
        use, back = np.unique(qs[:, a:b], axis=0, return_inverse=True)
        q = np.zeros((len(use), 6))
        q[:, a:b] = np.radians(use)
        R, t = chain(self.v, q.T, a, b)
        n = len(use)
        return gap(
            self.p[a],
            self.p[b],
            np.broadcast_to(R, (n, 3, 3)),
            np.broadcast_to(t, (n, 3)),
        )[back.ravel()]

    def world(self, k, qs):
        """(gap to the box, height above the table) of link k"""
        use, back = np.unique(qs[:, :k], axis=0, return_inverse=True)
        q = np.zeros((len(use), 6))
        q[:, :k] = np.radians(use)
        R, t = chain(self.v, q.T, 0, k)
        z = np.concatenate([surface(p) for p in self.p[k]])
        low = np.concatenate(  # in pieces: all poses at once need more than 1 GB
            [
                (R[i : i + 5000, 2] @ z.T).min(1) + t[i : i + 5000, 2]
                for i in range(0, len(R), 5000)
            ]
        )
        return gap(self.box, self.p[k], R, t)[back.ravel()], low[back.ravel()]

    def run(self, qs):
        """{what: gap per pose}; links that share a joint are checked too"""
        qs = np.asarray(qs, float)
        pairs = list(itertools.combinations(range(1, 7), 2)) + [
            (0, k) for k in range(2, 7)
        ]
        with ThreadPoolExecutor() as ex:  # numpy works outside the interpreter lock
            own = [ex.submit(self.pair, a, b, qs) for a, b in pairs]
            world = {k: ex.submit(self.world, k, qs) for k in range(2, 7)}
        out = {p: f.result() for p, f in zip(pairs, own)}
        for k, f in world.items():
            out[(k, "box")], out[(k, "table")] = f.result()
        return out


def is_hit(res):
    """per pose: does anything collide?"""
    return np.min(list(res.values()), axis=0) < HIT


CONTROLS = {  # poses that must collide: expected pair
    "elbow folded 170 deg": ((0, 90, 170, 0, 0, 0), (1, 3)),
    "arm straight down": ((0, -60, 0, 0, 0, 0), (3, "table")),
    "open gripper turned into the J4 can": ((0, 90, 0, 0, 90, 90), (3, 6)),
    "gripper pushed into the box": ((0, 150, 110, 10, 0, 0), (6, "box")),
}
SAFE = {
    "level": (0, 0, 0, 0, 0, 0),
    "upright, as the reference picture": (0, 90, 0, -90, -90, 0),
    "upright, gripper to the other side": (0, 90, 0, -90, 90, 0),
    "bent, gripper down": (0, 60, -100, -50, 0, 0),
}


def controls(c):
    """prove that the check finds collisions, and that it does not see any in plain poses"""
    for n, (q, pair) in CONTROLS.items():
        r = c.run([q])
        g = r[pair][0]
        print(f"  control {n}: {pair} overlaps by {-g:.0f} mm")
        assert g < HIT, f"control not found: {n}"
    for n, q in SAFE.items():
        r = c.run([q])
        k = min(r, key=lambda x: r[x][0])
        print(f"  {n}: smallest gap {r[k][0]:.1f} mm at {k}")
        assert not is_hit(r)[0], f"plain pose collides: {n} {k}"


def grid(c):
    """collision grid; prints totals, the main pairs and the free share for every joint value"""
    qs = np.array(np.meshgrid(*GRID.values(), indexing="ij")).reshape(6, -1).T
    res = c.run(qs)
    table = np.min([g for (a, b), g in res.items() if b == "table"], axis=0) < HIT
    box = np.min([g for (a, b), g in res.items() if b == "box"], axis=0) < HIT
    own = (
        np.min([g for (a, b), g in res.items() if not isinstance(b, str)], axis=0) < HIT
    )
    free = ~(table | box | own)
    print(
        f"  {len(qs)} poses: {free.mean():.0%} free; table {table.mean():.0%}, box {box.mean():.0%}, arm with itself {own.mean():.0%}"
    )
    for k in sorted(
        (k for k in res if not isinstance(k[1], str)),
        key=lambda k: -(res[k] < HIT).sum(),
    )[:8]:
        print(f"    links {k}: {(res[k] < HIT).mean():.1%}")
    for j in range(2, 6):
        print(
            f"  J{j} deg:free %  "
            + " ".join(
                f"{a:.0f}:{free[qs[:, j - 1] == a].mean() * 100:.0f}" for a in GRID[j]
            )
        )
    return free


def limits(c):
    """per joint in 1 deg steps: the free band around plain poses; the others stay as given"""
    base = {
        "J2, arm stretched, gripper in line": (2, (0, 0, 0, 0, 0, 0), range(-40, 221)),
        "J2, arm stretched, J1 turned 45 deg": (
            2,
            (45, 0, 0, 0, 0, 0),
            range(-40, 221),
        ),
        "J3, upper arm up": (3, (0, 90, 0, 0, 0, 0), range(-180, 181)),
        "J3, upper arm up, wrist straight on": (
            3,
            (0, 90, 0, -90, 0, 0),
            range(-180, 181),
        ),
        "J4, arm level at 45 deg": (4, (0, 45, 0, 0, 0, 0), range(-180, 181)),
        "J4, gripper sideways": (4, (0, 45, 0, 0, 90, 0), range(-180, 181)),
        "J5, arm at 45 deg": (5, (0, 45, 0, 0, 0, 0), range(-180, 181)),
        "J5, arm at 45 deg, J6 at 90": (5, (0, 45, 0, 0, 0, 90), range(-180, 181)),
        "J6, arm at 45 deg": (6, (0, 45, 0, 0, 0, 0), range(-180, 181)),
    }
    for n, (j, q, rng) in base.items():
        qs = np.array([q] * len(rng), float)
        qs[:, j - 1] = list(rng)
        ok = ~is_hit(c.run(qs))
        i0 = list(rng).index(q[j - 1])
        lo = hi = i0
        while lo > 0 and ok[lo - 1]:
            lo -= 1
        while hi < len(rng) - 1 and ok[hi + 1]:
            hi += 1
        full = lo == 0 and hi == len(rng) - 1
        print(f"  {n}: {rng[lo]} to {rng[hi]} deg" + (" (whole sweep)" if full else ""))


def beyond(v, p):
    """mm that points p (n, 3), seen from the J1 axis, lie outside the box outline; negative inside"""
    h, d = v["box_hw"], v["arm_fwd"]
    return np.max([p[:, 0] - (h - d), -p[:, 0] - (h + d), np.abs(p[:, 1]) - h], axis=0)


def table_reach(c, zs=(15, 20, 30, 50, 80), tilts=(0, -20, -40)):
    """Distance of the grip point from the J1 axis for a gripper that points down, or leans back towards the base by `-tilt` deg.

    Leaning outwards is worse: it turns the rear cap of J5 down onto the box.

    J3 in 1 deg steps, J2 solved for the height; only collision-free poses outside the box count.
    q2 + q3 + q4 = tilt - 90 deg gives the tool direction; d5 then points outwards.
    The jaws end 11 mm beyond the grip point, so 15 mm is about the lowest useful height.
    """
    v = c.v
    a = np.radians(np.arange(-20, 200, 0.5))
    for tilt, z in itertools.product(tilts, zs):
        s = math.radians(tilt - 90)
        rows = []
        for q3 in range(-116, 117):
            h = (
                v["z_sh"]
                + v["L_up"] * np.sin(a)
                + v["L_fore"] * np.sin(a + math.radians(q3))
                + v["tool"] * math.sin(s)
                + v["off_d5"] * math.cos(s)
                - z
            )
            for i in np.nonzero(np.diff(np.sign(h)))[0]:
                q2 = math.degrees(a[i])
                q4 = tilt - 90 - q2 - q3
                if -120 <= q4 <= 120:
                    rows.append((0, q2, q3, q4, 0, 0))
        txt = [] if rows else ["out of reach"]
        for q1 in (0, 45, 180) if rows else ():
            qs = np.array(rows)
            qs[:, 0] = q1
            R, t = chain(v, np.radians(qs).T)
            g = R @ np.array([v["tool"], 0, 0]) + t
            edge = beyond(v, g)
            sel = ~is_hit(c.run(qs)) & (edge > 0)
            rad = np.hypot(g[sel, 0], g[sel, 1])
            txt.append(
                f"J1 {q1}: {rad.min():.0f} to {rad.max():.0f} mm, up to {edge[sel].max():.0f} past the box"
                if sel.any()
                else f"J1 {q1}: not possible"
            )
        print(
            f"  gripper down, leaning back {-tilt} deg, grip point {z} mm high: "
            + "; ".join(txt)
        )


def compare_cad(c):
    """cad_check.json (written by check_cad in cad/build.py) against this script: link positions and collision verdict of every pose"""
    for r in json.loads((HERE / "cad_check.json").read_text()):
        err = 0.0
        for k, n in enumerate(NAMES):
            R, t = chain(c.v, np.radians(r["q"]), 0, k)
            m = np.array(r["T"][n])
            err = max(err, np.abs(m[:, :3] - R).max() * 100, np.abs(m[:, 3] - t).max())
        mine = [k for k, g in c.run([r["q"]]).items() if g[0] < HIT and k[1] != "table"]
        same = bool(mine) == bool(r["clash"])
        print(
            f"  {r['q']}: position {err:.4f} mm, CAD {len(r['clash'])} clashes, here {mine[:3]}",
            "" if same else "DIFFERENT",
        )
        assert err < 0.01 and same and r["must"] in (None, bool(mine)) and not r["sick"]


# ---------------------------------------------------------------- stiffness of the base
def stiffness(v, moment=7.0):
    """(foot tilt from the columns, from the ribs) as mm at 300 mm distance, and the column screw force N; PETG 2 000 MPa, assumed.

    Columns: four springs EA/L around their middle. Ribs: two walls as cantilevers from the columns to the front wall.
    """
    M, E = moment * 1000, 2000.0
    L, A = v["box_h"] - v["br_t"] - v["floor_t"], math.pi * v["col_r"] ** 2
    k = E * A / L
    lever = (v["col_x2"] - v["col_x1"]) / 2
    tilt = M / (4 * k * lever**2)
    h = L
    ribs = M * (v["bx_i"] - v["col_x2"]) / (E * 2 * v["rib_t"] * h**3 / 12)
    floor = (
        M * (v["bx_i"] - v["col_x2"]) / (E * 2 * v["box_hw"] * v["floor_t"] ** 3 / 12)
    )
    return tilt * 300, ribs * 300, floor * 300, M / (2 * lever) / 2


# ---------------------------------------------------------------- MDH
def mdh_tool(v, q):
    """grip point and tool direction from the MDH table (q in rad)"""
    T = np.eye(4)
    th = [q[0], q[1], q[2], q[3], q[4], q[5]]
    for (al, a, d, _), t in zip(mdh_rows(v), th):
        ca, sa, off = (
            math.cos(math.radians(al)),
            math.sin(math.radians(al)),
            math.radians(_),
        )
        c, s = math.cos(t + off), math.sin(t + off)
        T = T @ np.array(
            [
                [c, -s, 0, a],
                [s * ca, c * ca, -sa, -d * sa],
                [s * sa, c * sa, ca, d * ca],
                [0, 0, 0, 1],
            ]
        )
    return T[:3, 3], T[:3, 2]


def mdh_rows(v):
    """(alpha i-1 deg, a i-1 mm, d i mm, offset of theta i deg)"""
    return [
        (0, 0, v["z_sh"], 0),
        (90, 0, 0, 0),
        (0, v["L_up"], 0, 0),
        (0, v["L_fore"], -v["y5"], 0),
        (-90, 0, v["off_d5"], 90),
        (90, 0, v["tool"], 0),
    ]


def main():
    """print everything and stop loudly when a control fails; a missed pass limit is printed, not hidden"""
    v = values()
    bad = [n for n, x in v.items() if n.startswith("chk_") and x < -1e-9]
    print("design checks below 0:", bad or "none")
    # box parts and lids against each other, each part as a block envelope
    parts = {n: prims(v, r) for n, r in BOXPARTS.items()} | {
        n: prims(v, [r]) for n, (r, _) in LIDS.items()
    }
    I, O = np.eye(3)[None], np.zeros((1, 3))
    hits = [
        (a, b)
        for a, b in itertools.combinations(parts, 2)
        if gap(parts[a], parts[b], I, O)[0] < HIT and "Bridge" not in a + b
    ]
    print("box parts that overlap:", hits or "none")

    err = 0.0
    for q in np.random.default_rng(1).uniform(-3, 3, (200, 6)):
        R, t = chain(v, q)
        p, z = mdh_tool(v, q)
        err = max(
            err, np.abs(R @ [v["tool"], 0, 0] + t - p).max(), np.abs(R[:, 0] - z).max()
        )
    print(f"MDH table against the model, 200 poses: largest difference {err:.1e}")
    assert err < 1e-6

    ms = masses(v)
    print("masses, kg:")
    for a, x, m, n in ms:
        print(f"  link {a} {m:6.3f}  {n}")
    print(
        f"  arm without box and payload {sum(m[2] for m in ms) - PAYLOAD:.2f}, moving with J2 {sum(m[2] for m in ms if m[0] >= 2) - PAYLOAD:.2f}"
    )
    for k in (1.0, 1.2):
        t = need(v, masses(v, k))
        print(
            f"holding torque, masses x{k}: "
            + ", ".join(f"J{j} {x:.2f}" for j, x in zip(range(2, 6), t))
            + " N*m"
        )
        for j, x in zip(range(2, 6), t):
            print(
                f"  J{j} {RATIO[j]}:1 SF "
                + " / ".join(f"{MOTOR[j] * RATIO[j] * e / x:.2f}" for e in ETAS)
                + f"   smallest ratio for SF 2 at 0.70: {2 * x / MOTOR[j] / 0.7:.0f}"
            )
    t, g = need(v, ms), cross_check(v, ms)
    print(
        "  grid check (30 deg steps, never higher):",
        " ".join(f"{x:.2f}" for x in g[:4]),
    )
    assert (g[:4] <= t + 1e-6).all() and (g[:3] > 0.93 * t[:3]).all()
    print(
        "options, arm lengths and payload (NOT applied): J2 / J3 SF at 0.70, x1.0 and x1.2; reach = J2 axis to grip point, stretched"
    )
    for lu, lf, pay in (
        (110, 100, 0.5),
        (100, 100, 0.5),
        (100, 90, 0.5),
        (120, 110, 0.5),
        (130, 120, 0.5),
        (140, 130, 0.5),
        (110, 100, 0.25),
        (140, 130, 0.25),
    ):
        w = values({"L_up": f"{lu} mm", "L_fore": f"{lf} mm"})
        r = [need(w, masses(w, k, pay)) for k in (1.0, 1.2)]
        print(
            f"  {lu}+{lf}, {pay} kg: J2 {11.55 / r[0][0]:.2f} {11.55 / r[1][0]:.2f}  J3 {7.35 / r[0][1]:.2f} {7.35 / r[1][1]:.2f}  reach {lu + lf + w['tool']:.0f}  tipping {tipping(w, masses(w, 1, pay))[0]:.2f} / {tipping(w, masses(w, 1, pay), push=5)[0]:.2f}"
        )

    t1 = need(v, ms)[0]
    pay = next(
        p for p in np.arange(1.0, 0, -0.01) if 11.55 / need(v, masses(v, 1, p))[0] >= 2
    )
    print(
        f"other ways to J2 SF 2: payload {pay:.2f} kg; 73:1 instead of 66:1 gives {0.25 * 73.3 * 0.7 / t1:.2f}"
    )
    print(
        "arm in front of the box centre (box 285 x 285; front edge from the J1 axis):"
    )
    for d in (0, 20, 30, 40, 50):
        w = {**v, "arm_fwd": float(d)}
        a, b = tipping(w, ms), tipping(w, ms, push=5.0)
        print(
            f"  {d} mm, front edge {v['box_hw'] - d:.1f}: still {a[0]:.2f}, 5 N push {b[0]:.2f}, worst at J1/J4/J5 {b[1]}"
        )
    # control: hand calculation of one pose, arm level to the front, gripper in line, front edge
    edge = v["box_hw"] - v["arm_fwd"]
    good = bad = 0.0
    for a, x, kg, _ in ms:
        R0 = chain(v, np.zeros(6), 0, a)
        lever = edge - (R0[0] @ np.array(x) + R0[1])[0]
        good, bad = good + max(lever, 0) * kg, bad + max(-lever, 0) * kg
    good += sum(m * (edge - x) for x, _, m in box_masses(v))
    print(
        f"  one pose summed by hand, arm level to the front: {good / bad:.2f} (never below the worst case)"
    )
    assert good / bad >= tipping(v, ms)[0] - 1e-6
    for hw in (120, 128, 135, v["box_hw"], 150):
        a, b = tipping(v, ms, hw), tipping(v, ms, hw, 5.0)
        print(
            f"tipping, box {2 * hw:.0f} x {2 * hw:.0f}: still {a[0]:.2f}, 5 N push {b[0]:.2f}, worst at J1/J4/J5 {a[1]}"
        )
    for p, room in ((40, 25), (100, 25), (100, 30), (150, 30)):
        a, b, e = heat(p, room)
        print(
            f"PSU {p} W, room {room} C: case {a:.0f}, bridge underside {b:.0f}, electronics air {e:.0f} C"
        )
    a, b, fl, n = stiffness(v)
    print(
        f"7 N*m on the foot: grip point moves {a:.2f} mm from the columns, {b:.2f} from the ribs ({fl:.0f} mm if the 3 mm floor had to carry it alone); {n:.0f} N per column screw"
    )

    c = Checker(v)
    print("collision check:")
    controls(c)
    if (HERE / "cad_check.json").exists():
        compare_cad(c)
    limits(c)
    table_reach(c)
    if "--quick" not in sys.argv:
        grid(c)


if __name__ == "__main__":
    main()
