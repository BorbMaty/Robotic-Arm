"""Simulation gate before printing: the worst torque and tipping over all poses the arm can really take.

Run: `uv run python -m robotic_arm.gate`. `robotic_arm.loads` checks a coarse grid; this one tries thousands of
collision-free poses and refines the worst ones. Findings: docs/simulation-report.md.
"""

from concurrent.futures import ProcessPoolExecutor

import numpy as np

from robotic_arm.collision import Bodies
from robotic_arm.controller import RAMP_S
from robotic_arm.kinematics import load_arm
from robotic_arm.loads import (
    capacity,
    jacobians,
    load_loads,
    masses,
    tipping_at,
    torque_cases,
)
from robotic_arm.motion import load_drives

POSES = 24_000
WORKERS = 6
EFFICIENCIES = (0.7, 0.6, 0.54)


class Gate:
    """Everything needed to rate a pose, for one weight scenario with the heaviest payload."""

    def __init__(self, weight: str) -> None:
        self.arm, self.drives, self.cfg = load_arm(), load_drives(), load_loads()
        self.bodies = Bodies(self.arm)
        self.parts = masses(self.cfg, weight, max(self.cfg["payload"]["masses_kg"]))
        self.kg = np.array([m.kg for m in self.parts])
        self.top_speed = self.drives.max_step_rate_hz / self.drives.steps_per_rad

    def free(self, q) -> bool:
        """No collision."""
        return self.bodies.clearance(q).distance_m >= self.bodies.margin_m

    def rate(self, q) -> dict[str, np.ndarray]:
        """Torques (N*m, six per scenario) and 1 / tipping factor per scenario; larger is worse for all of them."""
        pos, jac = jacobians(self.arm, q, self.parts)
        cases = torque_cases(self.cfg, self.drives, self.kg, jac[None])
        found = {name: tau[0] for name, tau in cases.items()}
        push = self.cfg["forces"]["push_n"]
        for name, push_n, stop_s in (
            ("tip still", 0, np.inf),
            ("tip push", push, np.inf),
            ("tip ramp", 0, RAMP_S),
            ("tip sudden", 0, self.cfg["forces"]["sudden_stop_time_s"]),
        ):
            accel = self.top_speed / stop_s
            found[name] = np.array(
                [1 / tipping_at(self.cfg, self.parts, pos, jac, push_n, accel)]
            )
        return found


def _search(job: tuple[str, int, int]) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Worst values and their poses for one share of the random poses, each refined by small random steps."""
    weight, seed, count = job
    gate, rng = Gate(weight), np.random.default_rng(seed)
    lo, hi = gate.arm.q_min, gate.arm.q_max
    worst: dict[str, tuple[np.ndarray, np.ndarray]] = {}

    def note(q) -> None:
        """Keep the pose wherever it beats the worst so far; the slow collision check runs only then."""
        better = {}
        for name, value in gate.rate(q).items():
            old = worst.get(name, (np.zeros(len(value)), np.zeros((len(value), 6))))
            if np.any(value > old[0]):
                better[name] = (value, old)
        if better and gate.free(q):
            for name, (value, old) in better.items():
                mask = value > old[0]
                worst[name] = (
                    np.where(mask, value, old[0]),
                    np.where(mask[:, None], q, old[1]),
                )

    for q in rng.uniform(lo, hi, (count, 6)):
        note(q)
    for size_deg in (10, 3, 1):
        for q in np.unique(np.concatenate([p for _, p in worst.values()]), axis=0):
            for step in rng.normal(0, np.radians(size_deg), (25, 6)):
                note(np.clip(q + step, lo, hi))
    return worst


def search(
    weight: str, pool: ProcessPoolExecutor
) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Worst values (n,) and their poses (n, 6), rad, per scenario."""
    total: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    for part in pool.map(
        _search, [(weight, seed, POSES // WORKERS) for seed in range(WORKERS)]
    ):
        for name, (value, q) in part.items():
            old = total.get(name, (np.zeros_like(value), np.zeros_like(q)))
            mask = value > old[0]
            total[name] = (
                np.where(mask, value, old[0]),
                np.where(mask[:, None], q, old[1]),
            )
    return total


def main() -> None:
    """Print the results as markdown tables."""
    cfg, drives = load_loads(), load_drives()
    can = capacity(cfg, drives) / cfg["motors"]["efficiency"]
    with ProcessPoolExecutor(WORKERS) as pool:
        for weight in ("expected", "heavy"):
            found = search(weight, pool)
            print(
                f"\n## {weight} masses, {max(cfg['payload']['masses_kg'])} kg payload\n"
            )
            print(
                "| Load | Efficiency | "
                + " | ".join(f"J{j}" for j in range(1, 7))
                + " |"
            )
            print("|---|---|" + "---|" * 6)
            for name in ("hold", "start/stop", "push", "sudden stop"):
                for eff in EFFICIENCIES if name == "hold" else EFFICIENCIES[:1]:
                    sf = can * eff / np.maximum(found[name][0], 1e-6)
                    cells = " | ".join(f"{x:.2f}" if x < 99 else ">99" for x in sf)
                    print(f"| {name} | {eff:.2f} | {cells} |")
            for j in (1, 2):
                q = np.degrees(found["hold"][1][j]).round().astype(int).tolist()
                print(
                    f"\nJ{j + 1} worst when holding: {found['hold'][0][j]:.2f} N*m at {q} deg"
                )
            for name in ("tip still", "tip push", "tip ramp", "tip sudden"):
                q = np.degrees(found[name][1][0]).round().astype(int).tolist()
                print(f"\n{name}: factor {1 / found[name][0][0]:.2f} at {q} deg")


if __name__ == "__main__":
    main()
