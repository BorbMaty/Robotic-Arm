"""Arm controller behind the touchscreen UI: jogging, stored poses, sequences and STOP.

It drives a simulated arm: `tick` moves the joint angles in memory. The motion rules are the
ones the real arm needs: every start and stop is ramped, a jog stops by itself when the
screen stops renewing it, and STOP blocks all motion until it is released.

shortcut: simulation only; send the moves to the Unos here once the serial protocol exists.
"""

import json
import os
import threading
from pathlib import Path

import numpy as np

from robotic_arm.kinematics import Arm, UnreachableError, forward, inverse, link_points
from robotic_arm.motion import Drives, plan_move

# Ramp from standstill to full speed, s. Same as start_time_s in config/loads.toml, where
# every joint has torque to spare; a 0.05 s stop would overload J1.
RAMP_S = 0.3
# A jog ends when it isn't renewed for this long (page closed, link lost).
# The page renews every 100 ms, so two lost messages are tolerated.
JOG_TIMEOUT_S = 0.35
JOG_M_S = 0.03  # X/Y/Z jog speed; below the 50 mm/s typical in docs/requirements.md
_AXES = ("x", "y", "z")


class Controller:
    """State of the arm and the motion it is doing. Safe to call from several threads.

    Args:
        arm, drives: geometry, limits and top speeds.
        store: JSON file with the poses and sequences; created on the first save.
        q: start angles, rad.
    Raises:
        ValueError: `store` exists but isn't valid.
    """

    def __init__(self, arm: Arm, drives: Drives, store: Path, q) -> None:
        self._arm, self._drives, self._store = arm, drives, store
        self._lock = threading.RLock()
        self._q = np.array(q, dtype=float)
        self._speed = 0.0  # fraction of full speed, 0..1
        self._stopped = False
        self._message = ""
        self._jog: tuple[str, int] | None = None
        self._jog_age = 0.0  # s since the last renewal
        self._legs: list[np.ndarray] = []  # targets still to reach, rad
        self._name: str | None = None  # sequence or pose being played
        self._poses, self._sequences = self._load()

    # --- commands from the screen ---

    def jog(self, axis: str, sign: int) -> None:
        """Start or renew a jog: axis "j1".."j6" or "x"/"y"/"z", sign +1 or -1.

        Raises:
            ValueError: unknown axis or sign, STOP is active, or a sequence is running.
        """
        if axis not in _AXES + tuple(f"j{i}" for i in range(1, 7)) or sign not in (
            1,
            -1,
        ):
            raise ValueError(f"unknown jog: {axis} {sign}")
        with self._lock:
            self._check_free()
            if self._jog != (axis, sign):
                # Another direction must start from standstill, not at the old speed.
                if self._speed > 0:
                    self._jog_age = np.inf  # ramp the old one down now
                    return
                self._message = ""
            self._jog, self._jog_age = (axis, sign), 0.0

    def end_jog(self) -> None:
        """Ramp the jog down now (finger lifted); the timeout is only the fallback."""
        with self._lock:
            self._jog_age = np.inf

    def play(self, name: str) -> None:
        """Go to a stored pose, or run a stored sequence.

        Every leg is checked before the first one starts.

        Raises:
            KeyError: no such pose or sequence.
            ValueError: the arm is busy or stopped, or a leg is not allowed.
        """
        with self._lock:
            self._check_free()
            if self._speed > 0:
                raise ValueError("the arm is still moving")
            names = self._sequences.get(name, [name])
            targets = [np.radians(self._poses[n]) for n in names]
            q = self._q
            for n, target in zip(names, targets, strict=True):
                try:
                    plan_move(self._arm, self._drives, q, target)
                except ValueError as e:
                    raise ValueError(f"{n}: {e}") from e
                q = target
            self._legs, self._name, self._message = targets, name, ""

    def stop(self) -> None:
        """Ramp down to standstill and refuse motion until `release`."""
        with self._lock:
            self._stopped = True

    def release(self) -> None:
        """Allow motion again after `stop`. Nothing resumes by itself."""
        with self._lock:
            if self._speed > 0:
                raise ValueError("the arm is still moving")
            self._stopped = False

    def save_pose(self) -> str:
        """Store the current angles under the next free name (P1, P2, ...)."""
        with self._lock:
            if self._speed > 0:
                raise ValueError("the arm is still moving")
            name = _next_name("P", self._poses)
            angles = [round(float(a), 3) for a in np.degrees(self._q)]
            self._save({**self._poses, name: angles}, self._sequences)
            return name

    def save_sequence(self, names: list[str]) -> str:
        """Store a list of pose names under the next free name (S1, S2, ...)."""
        with self._lock:
            if not names or any(n not in self._poses for n in names):
                raise ValueError("a sequence needs one or more stored poses")
            name = _next_name("S", self._sequences)
            self._save(self._poses, {**self._sequences, name: list(names)})
            return name

    def delete(self, name: str) -> None:
        """Delete a pose or a sequence.

        Raises:
            KeyError: no such name.
            ValueError: the pose is used by a sequence.
        """
        with self._lock:
            poses, sequences = dict(self._poses), dict(self._sequences)
            if name in sequences:
                del sequences[name]
            else:
                users = [s for s, names in sequences.items() if name in names]
                if users:
                    raise ValueError(f"{name} is used by {', '.join(users)}")
                del poses[name]
            self._save(poses, sequences)

    def state(self) -> dict:
        """Everything the screen shows, ready for JSON. Angles in deg, lengths in m."""
        with self._lock:
            return {
                "angles_deg": np.degrees(self._q).round(2).tolist(),
                "tip_m": forward(self._arm, self._q)[:3, 3].round(4).tolist(),
                "points_m": link_points(self._arm, self._q).round(4).tolist(),
                "min_deg": np.degrees(self._arm.q_min).round(1).tolist(),
                "max_deg": np.degrees(self._arm.q_max).round(1).tolist(),
                "moving": self._speed > 0,
                "stopped": self._stopped,
                "playing": self._name,
                "message": self._message,
                "poses": list(self._poses),
                "sequences": self._sequences,
            }

    # --- motion ---

    def tick(self, dt: float) -> None:
        """Advance the motion by `dt` seconds."""
        with self._lock:
            self._jog_age += dt
            if self._legs:
                self._tick_leg(dt)
            elif self._jog:
                self._tick_jog(dt)

    def _tick_leg(self, dt: float) -> None:
        """Move along the current leg: all joints in proportion, ramped at both ends."""
        delta = self._legs[0] - self._q
        # Time left at full speed, set by the slowest joint.
        left_s = float(np.max(np.abs(delta) / self._top_speed()))
        self._ramp(0.0 if self._stopped else _braking_speed(left_s, dt), dt)
        if self._stopped and self._speed == 0:
            self._legs, self._name = [], None
            return
        step_s = max(self._speed, 0.02) * dt  # the floor makes sure the end is reached
        if step_s >= left_s:
            self._q, self._speed = self._legs.pop(0), 0.0
            if not self._legs:
                self._name = None
            return
        self._q = self._q + delta * step_s / left_s

    def _tick_jog(self, dt: float) -> None:
        """Move the jogged joint or the grip point; ramp down once it isn't renewed."""
        held = self._jog_age <= JOG_TIMEOUT_S and not self._stopped
        axis, sign = self._jog
        wanted = 1.0
        if axis not in _AXES:  # slow down before the joint limit
            j = int(axis[1]) - 1
            limit = self._arm.q_max[j] if sign > 0 else self._arm.q_min[j]
            left_s = max(0.0, sign * (limit - self._q[j]) / self._top_speed()[j])
            wanted = _braking_speed(left_s, dt)
        self._ramp(wanted if held else 0.0, dt)
        if self._speed == 0:
            self._jog = None
            return
        try:
            if axis in _AXES:
                q = self._step_xyz(axis, sign * JOG_M_S * self._speed * dt, dt)
            else:
                q = self._q.copy()
                q[j] += sign * self._top_speed()[j] * self._speed * dt
                q[j] = np.clip(q[j], self._arm.q_min[j], self._arm.q_max[j])
            plan_move(self._arm, self._drives, self._q, q)  # limits and table height
        except (UnreachableError, ValueError) as e:
            # shortcut: at the table, the edge of the reach or a singular pose the jog stops
            # at once, without a ramp; add look-ahead before this drives the real arm.
            self._jog, self._speed, self._message = None, 0.0, str(e)
            return
        self._q = q

    def _step_xyz(self, axis: str, distance: float, dt: float) -> np.ndarray:
        """Joint angles after moving the grip point `distance` m along a base axis."""
        pose = forward(self._arm, self._q)
        pose[_AXES.index(axis), 3] += distance
        q = inverse(self._arm, pose, q_current=self._q)[0]
        # Near a singular pose a tiny tool move needs a huge joint move: refuse it.
        if np.any(np.abs(q - self._q) > self._top_speed() * dt * 1.001):
            raise ValueError(
                "a joint would have to turn too fast here; jog it by joint"
            )
        return q

    def _top_speed(self) -> np.ndarray:
        """Highest joint speeds, rad/s."""
        return self._drives.max_step_rate_hz / self._drives.steps_per_rad

    def _ramp(self, wanted: float, dt: float) -> None:
        """Bring the speed fraction towards `wanted`, at most dt / RAMP_S per call."""
        change = dt / RAMP_S
        self._speed = float(np.clip(wanted, self._speed - change, self._speed + change))

    def _check_free(self) -> None:
        """Raise ValueError if new motion isn't allowed now."""
        if self._stopped:
            raise ValueError("STOP is active")
        if self._legs:
            raise ValueError("a sequence is running")

    # --- storage ---

    def _load(self) -> tuple[dict, dict]:
        """Read and check the stored poses and sequences; empty if there is no file yet."""
        if not self._store.exists():
            return {}, {}
        try:
            data = json.loads(self._store.read_text(encoding="utf-8"))
            poses, sequences = data["poses"], data["sequences"]
            for name, angles in poses.items():
                if np.shape(angles) != (6,) or not np.all(np.isfinite(angles)):
                    raise ValueError(f"{name} needs six angles")
            for name, names in sequences.items():
                if not names or any(n not in poses for n in names):
                    raise ValueError(f"{name} uses an unknown pose")
        except (AttributeError, KeyError, TypeError, ValueError) as e:
            raise ValueError(f"{self._store}: {e}") from e
        return poses, sequences

    def _save(self, poses: dict, sequences: dict) -> None:
        """Write the file, then use the new data. Replacing a finished temporary file means
        a power cut can't leave a half-written one."""
        self._store.parent.mkdir(parents=True, exist_ok=True)
        tmp = self._store.with_suffix(".tmp")
        with tmp.open("w", encoding="utf-8") as f:
            json.dump({"poses": poses, "sequences": sequences}, f, indent=2)
            f.flush()
            os.fsync(f.fileno())
        tmp.replace(self._store)
        self._poses, self._sequences = poses, sequences


def _braking_speed(left_s: float, dt: float) -> float:
    """Highest speed fraction that can still ramp down to 0 in the distance left.

    Moving one tick at v and then braking at 1/RAMP_S covers v dt + v^2 RAMP_S / 2 (constant
    deceleration, s = v^2 / 2a). Setting that equal to `left_s` and solving for v.

    Args:
        left_s: distance left, as seconds at full speed.
        dt: tick length, s.
    """
    return min(1.0, float(np.sqrt(dt**2 + 2 * RAMP_S * left_s) - dt) / RAMP_S)


def _next_name(prefix: str, used: dict) -> str:
    """First free name: prefix + 1, 2, 3, ... (no keyboard needed on the touchscreen)."""
    i = 1
    while f"{prefix}{i}" in used:
        i += 1
    return f"{prefix}{i}"
