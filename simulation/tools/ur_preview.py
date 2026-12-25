"""Make a one-file browser preview of the UR-type arm from the simple shapes of the layout study.

Run: `uv run python simulation/tools/ur_preview.py`, then open simulation/build/ur_preview.html (works without a server).
Sizes and kinematics come from hardware/arm/ur_study/shapes.py. Every pose of the demos goes through that study's collision
check (arm with itself, box, table); the script stops if one collides. The held object is NOT checked.
"""

import base64
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "hardware/arm/ur_study"))
import study
from shapes import BOXPARTS, JOINTS, LIDS, LINKS, num, values

WEB = ROOT / "src/robotic_arm/web"
TEMPLATE = Path(__file__).with_suffix(".html")
OUT = ROOT / "simulation/build/ur_preview.html"

RATIOS = np.array([11, 72, 42, 36, 25, 5])  # J2 72:1 is planned, not yet in the study
MOTOR_REV_S = 1.5  # config/arm.toml: highest speed from standstill, without a ramp
MAX_DEG_S = MOTOR_REV_S * 360 / RATIOS
RATE_HZ = 20  # stored poses per second; the page interpolates between them
HOME = (0, 90, 0, -90, -90, 0)  # the pose of the UR3 reference picture
OPEN_MM, HELD_MM = 86.0, 40.0  # between the jaws in shapes.py; the demo object


def ik(v: dict, x: float, y: float, z: float, phi_deg: float) -> np.ndarray:
    """Joint angles in deg for grip point (x, y, z) in mm from the J1 axis at table height, with J5 = J6 = 0 and the elbow up.

    phi_deg is the tilt of the tool: 0 = level, -90 = straight down. J2, J3 and J4 are parallel, so this is a planar
    two-link problem (law of cosines) after J1 and the tool are taken off. Raises ValueError when out of reach.
    """
    side = v["y5"]  # the wrist stands this far beside the plane of J1
    if math.hypot(x, y) <= abs(side):
        raise ValueError("too close to the J1 axis")
    r = math.sqrt(x * x + y * y - side * side)
    phi = math.radians(phi_deg)
    # J4 axis: grip point minus the tool length and the J4-J6 offset
    a = r - v["tool"] * math.cos(phi) + v["off_d5"] * math.sin(phi)
    b = z - v["z_sh"] - v["tool"] * math.sin(phi) - v["off_d5"] * math.cos(phi)
    l1, l2 = v["L_up"], v["L_fore"]
    c3 = (a * a + b * b - l1 * l1 - l2 * l2) / (2 * l1 * l2)
    if abs(c3) > 1:
        raise ValueError(f"out of reach: {x, y, z}")
    q3 = -math.acos(c3)
    q2 = math.atan2(b, a) - math.atan2(l2 * math.sin(q3), l1 + l2 * math.cos(q3))
    q1 = math.atan2(y, x) - math.atan2(side, r)
    return np.degrees([q1, q2, q3, phi - q2 - q3, 0, 0])


def smooth(n: int) -> np.ndarray:
    """n values from 0 to 1 that start and stop with zero speed and acceleration (quintic, Craig ch. 7)."""
    t = np.linspace(0, 1, n)
    return t**3 * (10 - 15 * t + 6 * t * t)


def spline(points: np.ndarray, u: np.ndarray) -> np.ndarray:
    """Cubic spline through equally spaced points with zero end slopes, at u in 0..1: flows through without stopping."""
    n = len(points)
    m = np.zeros((n, n))
    m[0, 0] = m[-1, -1] = 1
    rhs = np.zeros_like(points, dtype=float)
    for i in range(1, n - 1):
        m[i, i - 1 : i + 2] = 1, 4, 1
        rhs[i] = 3 * (points[i + 1] - points[i - 1])
    d = np.linalg.solve(m, rhs)
    k = np.minimum((u * (n - 1)).astype(int), n - 2)
    t = (u * (n - 1) - k)[:, None]
    p, q = points[k], points[k + 1]
    return (
        p * (1 + 2 * t) * (1 - t) ** 2
        + d[k] * t * (1 - t) ** 2
        + q * t * t * (3 - 2 * t)
        + d[k + 1] * t * t * (t - 1)
    )


def timed(path) -> np.ndarray:
    """Poses at RATE_HZ of path(u), u in 0..1, as fast as the slowest joint allows (MAX_DEG_S)."""
    n = 400
    poses = path(smooth(n))
    seconds = float((np.abs(np.diff(poses, axis=0)) * (n - 1) / MAX_DEG_S).max())
    return path(smooth(max(2, math.ceil(seconds * RATE_HZ) + 1)))


def joints(*points):
    """Path in joint space through the given poses."""
    p = np.array(points, float)
    return lambda u: spline(p, u)


def line(v, a, b, phi_deg):
    """Straight line of the grip point from a to b (mm) with a constant tool tilt."""
    a, b = np.array(a, float), np.array(b, float)
    return lambda u: np.array([ik(v, *(a + s * (b - a)), phi_deg) for s in u])


def polar(radius, angle_deg, z):
    """Point at a distance from the J1 axis."""
    w = math.radians(angle_deg)
    return radius * math.cos(w), radius * math.sin(w), z


def build(steps) -> dict:
    """Join steps to one motion: a path, or ("grip", opening in mm, held afterwards). Frame = six angles, jaw opening, held."""
    out, jaw, held = [], OPEN_MM, 0
    for s in steps:
        if isinstance(s, tuple):
            _, target, after = s
            q = out[-1][:6]
            out += [[*q, jaw + (target - jaw) * k, held] for k in smooth(RATE_HZ)]
            jaw, held = target, after
            out.append([*q, jaw, held])
        else:
            out += [[*q, jaw, held] for q in timed(s)]
    return {"rate": RATE_HZ, "frames": np.round(out, 3).tolist()}


def demos(v: dict) -> dict:
    """The three motions of the page."""
    pick, place = (225, -25), (225, 35)
    over_a, at_a = polar(*pick, 130), polar(*pick, 35)
    over_b, at_b = polar(*place, 130), polar(*place, 35)
    qa, qb = ik(v, *over_a, -90), ik(v, *over_b, -90)
    ready = (0, 80, -70, -40, -60, 0)
    carry = build(
        [
            joints(HOME, ready, qa),
            line(v, over_a, at_a, -90),
            ("grip", HELD_MM, 1),
            line(v, at_a, over_a, -90),
            joints(qa, qb),
            line(v, over_b, at_b, -90),
            ("grip", OPEN_MM, 0),
            line(v, at_b, over_b, -90),
            joints(qb, ready, HOME),
        ]
    )
    carry |= {"name": "Tárgy áthelyezése", "object": [*at_a], "drop": [*at_b]}

    corners = [(235, 0, 215), (235, 0, 370), (205, 0, 370), (205, 0, 235)]
    level = [line(v, a, b, 0) for a, b in zip(corners, corners[1:] + corners[:1])]
    level = build(level)
    for f in level["frames"]:
        f[6], f[7] = HELD_MM, 1
    level |= {"name": "Szintben tartott emelés", "object": None, "drop": None}

    hello = build(
        [
            joints(
                HOME,
                (30, 65, -60, -20, -60, 0),
                (45, 45, -35, -10, 0, 60),
                (0, 70, -80, 10, 0, 0),
                (-45, 45, -35, -10, 0, -60),
                (-30, 65, -60, -20, -60, 0),
                HOME,
            )
        ]
    )
    hello |= {"name": "Bemutatkozás", "object": None, "drop": None}
    return {"hello": hello, "carry": carry, "level": level}


def collisions(v: dict, poses: np.ndarray) -> list:
    """Indices of the poses (n, 6) in deg that hit something."""
    return np.nonzero(study.is_hit(study.Checker(v).run(poses)))[0].tolist()


def drawn(v: dict, rows) -> list:
    """Shape rows of shapes.py with their numbers."""
    out = []
    for r in rows:
        if r[0] == "cyl":
            _, col, ax, a, b, rad, s0, s1, end, f = r
            n = [num(e, v) for e in (a, b, rad, s0, s1)]
            out.append(["cyl", col, ax, *n, end, num(f, v) if end else 0])
        else:
            out.append([r[0], r[1], *(num(e, v) for e in r[2:])])
    return out


def page(data: dict) -> str:
    """The HTML with three.js and the data inside, so that it opens with a double click."""

    def url(text: str) -> str:
        return "data:text/javascript;base64," + base64.b64encode(text.encode()).decode()

    def read(name: str) -> str:
        return (WEB / name).read_text(encoding="utf-8")

    imports = {
        "three-core": url(read("three.core.js")),
        # a data: address has no folder, so the relative import needs a name
        "three": url(read("three.module.js").replace("./three.core.js", "three-core")),
        "orbit": url(read("OrbitControls.js")),
    }
    html = TEMPLATE.read_text(encoding="utf-8")
    html = html.replace("__IMPORTS__", json.dumps({"imports": imports}))
    return html.replace("__DATA__", json.dumps(data, ensure_ascii=False))


def main() -> None:
    """Check the motions and write the page."""
    v = values()
    motions = demos(v)
    paths = {key: np.array(m["frames"])[:, :6] for key, m in motions.items()}
    with ProcessPoolExecutor(len(paths)) as ex:  # every pose, one process per motion
        found = dict(zip(paths, ex.map(collisions, [v] * len(paths), paths.values())))
    for key, q in paths.items():
        bad = found[key]
        print(f"{key}: {len(q) / RATE_HZ:.0f} s, {len(q)} poses, {len(bad)} collide")
        if bad:
            i = bad[0]
            res = study.Checker(v).run(q[i : i + 1])
            pairs = [k for k, g in res.items() if g[0] < study.HIT]
            sys.exit(f"STOP: {key} collides at pose {i}: {q[i].round()} {pairs}")
    links = [
        {
            "shapes": drawn(v, LINKS[n]),
            "axis": JOINTS[n][1] if n in JOINTS else 0,
            "sense": JOINTS[n][2] if n in JOINTS else 1,
            "origin": [num(e, v) for e in JOINTS[n][3]] if n in JOINTS else [0, 0, 0],
        }
        for n in LINKS
    ]
    box = [r for n, rows in BOXPARTS.items() if n[0] == "B" for r in rows]
    box += BOXPARTS["E_Inlet"] + [row for row, _ in LIDS.values()]
    data = {
        "links": links,
        "box": drawn(v, box),
        "arm_fwd": v["arm_fwd"],
        "tool": v["tool"],
        "home": HOME,
        "open": OPEN_MM,
        "held": HELD_MM,
        "max_deg_s": MAX_DEG_S.round(1).tolist(),
        "demos": motions,
    }
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(page(data), encoding="utf-8")
    print(f"{OUT} ({OUT.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
