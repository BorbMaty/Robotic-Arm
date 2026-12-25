"""Load simulation: joint torques, tipping and J2 bearing loads for weight scenarios.

Run: `uv run python -m robotic_arm.loads`. Weights and forces: `config/loads.toml`.

Every part is a point mass on the link that carries it. Holding torque and inertia follow
from each mass's Jacobian (how it moves per rad of each joint; Craig, *Introduction to
Robotics*, 3rd ed., ch. 5-6): tau = sum(m * g * J_z) and M = sum(m * J^T J).

shortcut: point masses have no inertia of their own, and the speed-dependent forces are left
out (below ~4 % of gravity at 54 deg/s and 0.4 m); add both if the joints get much faster.
"""

import tomllib
from dataclasses import dataclass
from itertools import product
from pathlib import Path

import numpy as np

from robotic_arm.config import DEFAULT_CONFIG, six
from robotic_arm.kinematics import (
    Arm,
    joint_axes,
    link_frames,
    link_points,
    load_arm,
)
from robotic_arm.motion import Drives, load_drives

LOADS_CONFIG = DEFAULT_CONFIG.with_name("loads.toml")
G = 9.81  # m/s^2
WEIGHTS = ("light", "expected", "heavy")


@dataclass(frozen=True)
class Mass:
    """A point mass: `kg` at `offset` (m) in the frame of the link after `after_joint`."""

    name: str
    after_joint: int  # 1-6
    offset: tuple[float, float, float]
    kg: float


def load_loads(path: Path = LOADS_CONFIG, swap: Path | None = None) -> dict:
    """Read and check the load config.

    Args:
        path: config file, `config/loads.toml` in the repo by default.
        swap: file with masses that replace the ones of the same name, to try another part.
    Returns:
        The config as nested dicts.
    Raises:
        FileNotFoundError, tomllib.TOMLDecodeError, KeyError: missing file or key.
        ValueError: a joint outside 1-6, a negative mass, not six motor torques, or a swap for an unknown mass.
    """
    with path.open("rb") as f:
        cfg = tomllib.load(f)
    if swap:
        new = {
            m["name"]: m
            for m in tomllib.loads(swap.read_text(encoding="utf-8"))["mass"]
        }
        if unknown := new.keys() - {m["name"] for m in cfg["mass"]}:
            raise ValueError(
                f"{swap}: no such mass in {path.name}: {', '.join(unknown)}"
            )
        cfg["mass"] = [new.get(m["name"], m) for m in cfg["mass"]]
    six(cfg["motors"]["usable_torque_nm"], "usable_torque_nm", path)
    for m in cfg["mass"]:
        if m["after_joint"] not in range(1, 7):
            raise ValueError(f"{path}: {m['name']}: after_joint must be 1-6")
        if not all(m[f"{w}_kg"] >= 0 for w in WEIGHTS):
            raise ValueError(f"{path}: {m['name']}: masses must be >= 0")
    return cfg


def masses(cfg: dict, weight: str, payload_kg: float) -> list[Mass]:
    """The arm's moving masses for one weight scenario; the payload is the last one.

    Args:
        cfg: from `load_loads`.
        weight: "light", "expected" or "heavy".
        payload_kg: carried object, kg.
    """

    def offset(m: dict) -> tuple[float, float, float]:
        """Position in the link frame; y and z default to the link's centre line."""
        return m["x"], m.get("y", 0.0), m.get("z", 0.0)

    arm_masses = [
        Mass(m["name"], m["after_joint"], offset(m), m[f"{weight}_kg"])
        for m in cfg["mass"]
    ]
    p = cfg["payload"]
    return [*arm_masses, Mass("payload", p["after_joint"], offset(p), payload_kg)]


def jacobians(arm: Arm, q, parts: list[Mass]) -> tuple[np.ndarray, np.ndarray]:
    """Where each mass is and how it moves with each joint.

    Args:
        arm: geometry.
        q: six joint angles, rad.
        parts: K masses.
    Returns:
        pos: K x 3 positions, m, base frame.
        jac: K x 3 x 6, m/rad: column i is the velocity per rad/s of joint i (zero for
            joints further out than the mass).
    """
    rots, origins = link_frames(arm, q)
    pivots, axes = joint_axes(arm, q)

    pos = np.array(
        [origins[m.after_joint - 1] + rots[m.after_joint - 1] @ m.offset for m in parts]
    )
    # A point turning about an axis moves by axis x (point - axis point).
    jac = np.cross(axes[None], pos[:, None] - pivots[None]).transpose(0, 2, 1)
    for k, m in enumerate(parts):
        jac[k, :, m.after_joint :] = 0
    return pos, jac


def sample_poses(arm: Arm) -> np.ndarray:
    """Joint angles covering the workspace: every 30 deg (J4 and J5 every 45), above the table.

    The grid holds 0 and 90 deg, where the gravity torques peak (link level, wrist bent
    square). J1 stays at 0: turning the base changes no joint torque.

    Returns:
        N x 6 joint angles, rad.
    """
    wide = np.radians(np.arange(-150, 151, 30))
    wrist = np.radians(np.arange(-135, 136, 45))
    grid = product([0.0], wide, wide, wrist, wrist, [-np.pi / 2, 0, np.pi / 2])
    return np.array(
        [
            q
            for q in grid
            if np.all(np.asarray(q) >= arm.q_min)
            and np.all(np.asarray(q) <= arm.q_max)
            and link_points(arm, q)[2:, 2].min() >= arm.min_height
        ]
    )


def capacity(cfg: dict, drives: Drives) -> np.ndarray:
    """Torque each joint can give at its output, N*m: motor * ratio * efficiency."""
    motors = cfg["motors"]
    return (
        np.array(motors["usable_torque_nm"]) * drives.gear_ratio * motors["efficiency"]
    )


def torque_cases(
    cfg: dict, drives: Drives, kg: np.ndarray, jac: np.ndarray
) -> dict[str, np.ndarray]:
    """Largest torque each joint needs, per pose and force scenario.

    Accelerations and the push are added with the worst sign and direction, with every joint
    speeding up or stopping at once, so these are upper bounds.

    Args:
        cfg: forces.
        drives: top speeds (from the step rate).
        kg: K masses, payload last.
        jac: N x K x 3 x 6 Jacobians (N poses).
    Returns:
        Scenario name -> N x 6 torques, N*m, all >= 0.
    """
    hold = np.abs(G * np.einsum("k,nkj->nj", kg, jac[:, :, 2]))
    inertia = np.einsum("k,nkci,nkcj->nij", kg, jac, jac, optimize=True)
    top_speed = drives.max_step_rate_hz / drives.steps_per_rad  # rad/s
    forces = cfg["forces"]
    start = np.abs(inertia) @ (top_speed / forces["start_time_s"])
    stop = np.abs(inertia) @ (top_speed / forces["sudden_stop_time_s"])
    push = forces["push_n"] * np.linalg.norm(jac[:, -1], axis=1)
    return {
        "hold": hold,
        "start/stop": hold + start,
        "sudden stop": hold + stop,
        "push": hold + push,
    }


def allowed_mass(k: int, kg: np.ndarray, jac: np.ndarray, limit: np.ndarray) -> float:
    """Heaviest mass `k` may be so every joint can hold every pose within `limit`.

    Args:
        k: index of the mass.
        kg, jac: as in `torque_cases`.
        limit: six torque limits, N*m (capacity / safety factor).
    Returns:
        kg; 0 if the other masses alone already break a limit, infinite if gravity on this
        mass loads no joint (it rides on J1 only).
    """
    per_kg = G * jac[:, k, 2]
    others = G * np.einsum("k,nkj->nj", kg, jac[:, :, 2]) - kg[k] * per_kg
    if np.any(np.abs(others) > limit):
        return 0.0
    moves = np.abs(per_kg) > 1e-9
    room = (limit - np.sign(per_kg) * others)[moves] / np.abs(per_kg)[moves]
    return float(room.min(initial=np.inf))


def tipping_at(
    cfg: dict,
    parts: list[Mass],
    pos: np.ndarray,
    jac: np.ndarray,
    push_n=0.0,
    accel=0.0,
) -> float:
    """Tipping safety factor of one pose: moment holding the base down / moment tipping it, at the worst edge.

    Args:
        cfg: base masses and footprint.
        parts: K moving masses, payload last.
        pos, jac: from `jacobians` for this pose.
        push_n: extra downward force at the last mass (the grip point), N.
        accel: six joint accelerations, rad/s^2 (sizes; every sign is tried, so this is an upper bound), or 0.
    """
    base = cfg["base"]
    corners = np.array(base["footprint"])
    edges = np.roll(corners, -1, axis=0) - corners
    # Inward normals of a counter-clockwise outline.
    normal = np.column_stack([-edges[:, 1], edges[:, 0]])
    normal /= np.linalg.norm(normal, axis=1)[:, None]
    kg = np.array([m.kg for m in parts])
    box = np.array(base["box"], float).reshape(-1, 3)  # x, y, kg
    force = G * np.concatenate([kg, [base["foot_kg"]], box[:, 2]])
    force[len(parts) - 1] += push_n
    xy = np.vstack([pos[:, :2], [0, 0], box[:, :2]])
    # Signed distance of every mass inside each edge (negative = past it, tips).
    inside = np.einsum("ec,mec->me", normal, xy[:, None] - corners[None])
    moment = force[:, None] * inside
    down = np.where(moment > 0, moment, 0).sum(axis=0)
    tips = -np.where(moment < 0, moment, 0).sum(axis=0)
    # Inertia: the force -m a acts at the height and place of each mass (d'Alembert).
    lift = np.einsum("k,kj,ke->je", kg, jac[:, 2], inside[: len(parts)])
    level = np.einsum("k,kcj,ec,k->je", kg, jac[:, :2], normal, pos[:, 2])
    tips += np.abs(lift - level).T @ np.broadcast_to(accel, 6)
    return float(
        np.divide(down, tips, out=np.full_like(down, np.inf), where=tips > 0).min()
    )


def tipping_factor(cfg: dict, arm: Arm, parts: list[Mass], push_n: float = 0.0):
    """Lowest tipping safety factor with the arm level, over all base angles and the wrist turned in 45 deg steps.

    J4 and J5 are varied because the offset wrist puts the payload beside the arm. Poses the limits forbid are skipped.

    Args:
        cfg, parts, push_n: as in `tipping_at`.
        arm: geometry and J1 range.
    Returns:
        (safety factor, J1, J4 and J5 in deg where it happens).
    """
    lo, hi = np.degrees([arm.q_min, arm.q_max])
    bend = [[a for a in range(-135, 136, 45) if lo[j] <= a <= hi[j]] for j in (3, 4)]
    worst = (np.inf, (0.0, 0.0, 0.0))
    # J6 turns the payload, which sits beside its axis, to every side.
    turns = np.arange(np.ceil(lo[0]), hi[0] + 1, 10), *bend, (-90, 0, 90)
    for j1, j4, j5, j6 in product(*turns):
        pos, jac = jacobians(arm, np.radians([j1, 0, 0, j4, j5, j6]), parts)
        factor = tipping_at(cfg, parts, pos, jac, push_n)
        worst = min(worst, (factor, (float(j1), float(j4), float(j5))))
    return worst


def j2_bearing_load(cfg: dict, pos: np.ndarray, parts: list[Mass]):
    """Static load the J2 output bearing carries besides the drive torque.

    Args:
        cfg: `j2_bearing.side`, m.
        pos: N x K x 3 mass positions with J1 = 0, m.
        parts: K masses; those that don't move with J2 are left out.
    Returns:
        (radial force N, worst tilting moment N*m about the axes across the J2 axis).
    """
    weight = G * np.array([m.kg if m.after_joint >= 2 else 0.0 for m in parts])
    # r x F with F = (0, 0, -w): only the part about X tilts the bearing (J2 is along Y).
    tilt = np.abs(
        np.einsum("k,nk->n", weight, pos[:, :, 1] - cfg["j2_bearing"]["side"])
    )
    return float(weight.sum()), float(tilt.max())


def main() -> None:
    """Print the results for every weight and payload scenario."""
    cfg, arm, drives = load_loads(), load_arm(), load_drives()
    cap = capacity(cfg, drives)
    poses = sample_poses(arm)
    parts = masses(cfg, "light", 0.0)
    sampled = [jacobians(arm, q, parts) for q in poses]
    pos = np.array([s[0] for s in sampled])
    jac = np.array([s[1] for s in sampled])

    print(
        f"{len(poses)} poses. Safety factor = what the joint can give / what it needs."
    )
    print("Below 1 the motor slips. Target when holding: 2 (docs/mechanics.md).")
    print("can give [N*m]            " + "".join(f"{c:7.2f}" for c in cap))
    for weight in WEIGHTS:
        for payload in cfg["payload"]["masses_kg"]:
            parts = masses(cfg, weight, payload)
            kg = np.array([m.kg for m in parts])
            print(
                f"\n{weight}, payload {payload:.2f} kg (moving mass {kg.sum():.2f} kg)"
            )
            print(
                "                          "
                + "".join(f"     J{j}" for j in range(1, 7))
            )
            cases = torque_cases(cfg, drives, kg, jac)
            for name, tau in cases.items():
                worst = tau.max(axis=0)
                factor = cap / np.maximum(worst, 1e-6)
                print(
                    f"  {name:<12} safety factor"
                    + "".join(f"{f:7.2f}" if f < 99 else "    >99" for f in factor)
                )
            at = np.degrees(poses[cases["hold"][:, 1].argmax()]).round()
            print(f"  hold, J2 worst {cases['hold'][:, 1].max():.2f} N*m at {at} deg")
            tip, at = tipping_factor(cfg, arm, parts)
            pushed, _ = tipping_factor(cfg, arm, parts, cfg["forces"]["push_n"])
            print(
                f"  tipping factor {tip:.2f} at J1, J4, J5 = {at} deg, pushed {pushed:.2f}"
            )
            force, tilt = j2_bearing_load(cfg, pos, parts)
            print(f"  J2 bearing {force:.0f} N, tilting moment {tilt:.2f} N*m")

        # Weight budget: how heavy one part may be if the others stay as in this scenario.
        parts = masses(cfg, weight, cfg["payload"]["masses_kg"][-1])
        kg = np.array([m.kg for m in parts])
        print(f"\n{weight}: heaviest allowed when holding, others unchanged [kg]")
        print("  (now)  SF 1.5  SF 2")
        for k, m in enumerate(parts):
            limits = [allowed_mass(k, kg, jac, cap / sf) for sf in (1.5, 2)]
            print(f"  {m.kg:5.2f}  {limits[0]:6.2f}  {limits[1]:4.2f}  {m.name}")


if __name__ == "__main__":
    main()
