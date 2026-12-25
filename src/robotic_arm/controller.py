"""Arm controller behind the touchscreen UI: jogging, stored poses, sequences and STOP.

It drives a simulated arm: `tick` moves the joint angles in memory. The motion rules are the
ones the real arm needs: every start and stop is ramped, a jog stops by itself when the
screen stops renewing it, and STOP blocks all motion until it is released.

shortcut: simulation only; send the moves to the Unos here once the serial protocol exists.
"""

import json
import os
import threading
import time
from pathlib import Path

import numpy as np

from robotic_arm.collision import Bodies, Clearance, too_close
from robotic_arm.kinematics import (
    Arm,
    UnreachableError,
    forward,
    inverse,
    link_points,
)
from robotic_arm.motion import Drives, plan_move

# Ramp from standstill to full speed, s. Same as start_time_s in config/loads.toml, where
# every joint has torque to spare; a 0.05 s stop would overload J1.
RAMP_S = 0.3
# A jog ends when it isn't renewed for this long (page closed, link lost).
# The page renews every 100 ms, so two lost messages are tolerated.
JOG_TIMEOUT_S = 0.35
JOG_M_S = 0.03  # X/Y/Z jog speed; below the 50 mm/s typical in docs/requirements.md
# Parallel gripper (hardware/arm/slim/gripper_parallel/README.md): angle of its links when open, 0 = closed.
GRIP_OPEN_DEG = 84.03
GRIP_LINK_MM = 31.0
CHECK_TIMEOUT_S = (
    15  # a program whose check takes longer is refused; the page gives up at 20 s
)
GRIP_DEG_S = 168.0  # half a second per stroke; a guess, the servo isn't measured yet
NEAR_M = 0.002  # the pictures warn this much before the margin; standing parts are 3 mm outside it
MAX_NAME = 20  # characters; longer names don't fit the 7" screen
_AXES = ("x", "y", "z")


def opening_mm(grip_deg: float) -> float:
    """Distance between the jaws, mm, for the link angle from closed. Each jaw moves by the sine of its links' angle
    to the tool axis, which runs from minus to plus half the stroke."""
    half = np.radians(GRIP_OPEN_DEG / 2)
    return float(
        2 * GRIP_LINK_MM * (np.sin(np.radians(grip_deg) - half) + np.sin(half))
    )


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
        self.bodies = Bodies(arm)
        self._clear: tuple[np.ndarray, Clearance] | None = None  # last checked pose
        self._lock = threading.RLock()
        self._q = np.array(q, dtype=float)
        self._speed = 0.0  # fraction of full speed, 0..1
        self._stopped = False
        self._request = 0  # counts STOPs, jogs and programs: tells play() that something came in between
        self._message = ""
        self._jog: tuple[str, int] | None = None
        self._jog_age = 0.0  # s since the last renewal
        # Targets still to reach: angles (rad) and the finger angle to set there (deg, None = leave).
        self._legs: list[tuple[np.ndarray, float | None]] = []
        self._scale = 1.0  # speed chosen on the screen, fraction of full speed
        self._name: str | None = None  # sequence or pose being played
        self._grip = self._grip_target = 0.0  # link angle, deg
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
            self._request += 1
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

        Every leg is checked before the first one starts, also for collisions. That takes a while, so it
        runs without the lock: STOP must not wait for it. A STOP (even if released again), a jog or a newer program
        during the check cancels this one.

        Raises:
            KeyError: no such pose or sequence.
            ValueError: the arm is busy or stopped, a leg is not allowed, or the check was overtaken.
        """
        began = time.monotonic()
        with self._lock:
            self._check_free()
            self._request += 1
            request = self._request
            if self._speed > 0:
                raise ValueError("the arm is still moving")
            names = self._sequences.get(name, [name])
            # A pose saved before the gripper existed has six numbers: it leaves the fingers alone.
            legs = [
                (np.radians(p[:6]), p[6] * GRIP_OPEN_DEG if len(p) > 6 else None)
                for p in (self._poses[n] for n in names)
            ]
            start = q = self._q
        for n, (target, _) in zip(names, legs, strict=True):
            try:
                plan_move(self._arm, self._drives, q, target)
                self.bodies.check_path(q, target)
            except ValueError as e:
                raise ValueError(f"{n}: {e}") from e
            if self._request != request:
                break  # refused below
            if time.monotonic() - began > CHECK_TIMEOUT_S:
                raise ValueError("checking the way took too long")
            q = target
        with self._lock:
            if self._request != request:
                raise ValueError(f"{name}: cancelled during the check")
            self._check_free()
            if self._q is not start or self._speed > 0:
                raise ValueError("the arm is still moving")
            self._legs, self._name, self._message = legs, name, ""

    def grip(self, is_open: bool) -> None:
        """Open or close the gripper; the arm may move meanwhile.

        Raises:
            TypeError: `is_open` is not a bool.
            ValueError: STOP is active, or a sequence is running.
        """
        if not isinstance(is_open, bool):
            raise TypeError("open must be true or false")
        with self._lock:
            self._check_free()
            self._grip_target = GRIP_OPEN_DEG if is_open else 0.0

    def stop(self) -> None:
        """Ramp down to standstill and refuse motion until `release`. The fingers stay where
        they are, so a held object isn't dropped."""
        with self._lock:
            self._stopped = True
            self._request += 1
            self._grip_target = self._grip

    def release(self) -> None:
        """Allow motion again after `stop`. Nothing resumes by itself."""
        with self._lock:
            if self._speed > 0:
                raise ValueError("the arm is still moving")
            # A program waiting for the fingers stands still too: drop it here, not only in the next tick.
            self._legs, self._name, self._jog = [], None, None
            self._stopped = False

    def set_speed(self, fraction: float) -> None:
        """Slow down every motion: 0.1 to 1 of full speed. Works while moving, with a ramp."""
        if isinstance(fraction, bool) or not isinstance(fraction, (int, float)):
            raise TypeError("speed must be a number")
        if not 0.1 <= fraction <= 1:
            raise ValueError("speed must be 0.1 to 1")
        with self._lock:
            self._scale = float(fraction)

    def save_pose(self, name: str = "") -> str:
        """Store the current angles and gripper; without a name as the next free P1, P2, ..."""
        with self._lock:
            self._check_idle()
            name = self._new_name(name) if name else _next_name("P", self._used())
            pose = [round(float(a), 3) for a in np.degrees(self._q)]
            pose.append(round(self._grip / GRIP_OPEN_DEG, 3))  # 0 closed, 1 open
            self._save({**self._poses, name: pose}, self._sequences)
            return name

    def rename(self, old: str, new: str) -> None:
        """Rename a pose (also inside the sequences that use it) or a sequence.

        Raises:
            KeyError: no pose or sequence called `old`.
            TypeError, ValueError: `new` is not usable, or something is moving.
        """
        with self._lock:
            self._check_idle()
            if old not in self._used():
                raise KeyError(old)
            new = self._new_name(new)

            def swap(n: str) -> str:
                """The name after the change."""
                return new if n == old else n

            self._save(
                {swap(n): p for n, p in self._poses.items()},
                {swap(n): [swap(m) for m in s] for n, s in self._sequences.items()},
            )

    def save_sequence(self, names: list[str]) -> str:
        """Store a list of pose names under the next free name (S1, S2, ...)."""
        with self._lock:
            self._check_idle()
            if not names or any(n not in self._poses for n in names):
                raise ValueError("a sequence needs one or more stored poses")
            name = _next_name("S", self._used())
            self._save(self._poses, {**self._sequences, name: list(names)})
            return name

    def delete(self, name: str) -> None:
        """Delete a pose or a sequence.

        Raises:
            KeyError: no such name.
            ValueError: the pose is used by a sequence, or something is moving.
        """
        with self._lock:
            self._check_idle()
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
            tip, near = forward(self._arm, self._q), self._clearance()
            is_near = near.distance_m < self.bodies.margin_m + NEAR_M
            return {
                "angles_deg": np.degrees(self._q).round(2).tolist(),
                "tip_m": tip[:3, 3].round(4).tolist(),
                "points_m": link_points(self._arm, self._q).round(4).tolist(),
                "min_deg": np.degrees(self._arm.q_min).round(1).tolist(),
                "max_deg": np.degrees(self._arm.q_max).round(1).tolist(),
                "clearance_mm": round(near.distance_m * 1000, 1),
                "near_a": near.a if is_near else "",  # what the pictures paint red
                "near_b": near.b if is_near else "",
                "grip_deg": round(self._grip, 2),
                "grip_mm": round(opening_mm(self._grip), 1),
                "speed": self._scale,
                "moving": self._speed > 0,
                "stopped": self._stopped,
                "playing": self._name,
                "message": self._message,
                "poses": list(self._poses),
                "pose_grip": {n: (p + [None])[6] for n, p in self._poses.items()},
                "sequences": self._sequences,
            }

    # --- motion ---

    def tick(self, dt: float, elapsed: float | None = None) -> None:
        """Advance the motion by `dt` seconds.

        Args:
            dt: how far to move on, s.
            elapsed: time that really passed, s, if `dt` was cut short: the jog timeout counts this.
        """
        with self._lock:
            self._jog_age += dt if elapsed is None else elapsed
            step = GRIP_DEG_S * dt
            self._grip += float(np.clip(self._grip_target - self._grip, -step, step))
            if self._legs:
                self._tick_leg(dt)
            elif self._jog:
                self._tick_jog(dt)

    def _tick_leg(self, dt: float) -> None:
        """Move along the current leg: all joints in proportion, ramped at both ends."""
        target, grip = self._legs[0]
        delta = target - self._q
        # Time left at full speed, set by the slowest joint.
        left_s = float(np.max(np.abs(delta) / self._top_speed()))
        wanted = min(self._scale, _braking_speed(left_s, dt))
        self._ramp(0.0 if self._stopped else wanted, dt)
        if self._stopped and self._speed == 0:
            self._legs, self._name = [], None
            return
        step_s = max(self._speed, 0.02) * dt  # the floor makes sure the end is reached
        if step_s >= left_s:
            self._q, self._speed = target, 0.0
            if grip is not None and not self._stopped:
                self._grip_target = grip
                if abs(self._grip - grip) > 1e-6:
                    return  # wait for the fingers before moving on
            self._legs.pop(0)
            if not self._legs:
                self._name = None
            return
        self._q = self._q + delta * step_s / left_s

    def _tick_jog(self, dt: float) -> None:
        """Move the jogged joint or the grip point; ramp down once it isn't renewed."""
        held = self._jog_age <= JOG_TIMEOUT_S and not self._stopped
        axis, sign = self._jog
        wanted = self._scale
        if axis not in _AXES:  # slow down before the joint limit
            j = int(axis[1]) - 1
            limit = self._arm.q_max[j] if sign > 0 else self._arm.q_min[j]
            left_s = max(0.0, sign * (limit - self._q[j]) / self._top_speed()[j])
            wanted = min(wanted, _braking_speed(left_s, dt))
        if held and (close := self._blocked_ahead(axis, sign, dt)):
            wanted, self._message = 0.0, too_close(close)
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
                q = self._inside(q)
            plan_move(self._arm, self._drives, self._q, q)  # limits and table height
            before, now = self._clearance(), self.bodies.clearance(q)
            if self.bodies.blocks(before, now):
                raise ValueError(too_close(now))
        except (UnreachableError, ValueError) as e:
            # shortcut: at the edge of the reach or a singular pose the jog stops
            # at once, without a ramp (near an obstacle it has slowed down before); add look-ahead before this drives the real arm.
            self._jog, self._speed, self._message = None, 0.0, str(e)
            return
        self._q, self._clear = q, (q, now)

    def _blocked_ahead(self, axis: str, sign: int, dt: float) -> Clearance | None:
        """What the arm would get too close to if it started braking only after this tick."""
        if axis in _AXES:
            try:
                rate = (self._step_xyz(axis, sign * JOG_M_S * dt, dt) - self._q) / dt
            except (UnreachableError, ValueError):
                return None  # the step itself decides, at its real speed
        else:
            rate = np.zeros(6)
            rate[int(axis[1]) - 1] = sign * self._top_speed()[int(axis[1]) - 1]
        speed = min(self._scale, self._speed + dt / RAMP_S)
        # Way of one more tick plus braking, as in _braking_speed.
        q = self._q + rate * (speed * dt + speed**2 * RAMP_S / 2)
        ahead = self.bodies.clearance(self._inside(q))
        return ahead if self.bodies.blocks(self._clearance(), ahead) else None

    def _inside(self, q: np.ndarray) -> np.ndarray:
        """Clip to the soft limits. A joint that is already outside isn't pulled to the limit in
        one jump: it may only not go further out."""
        low = np.minimum(self._arm.q_min, self._q)
        return np.clip(q, low, np.maximum(self._arm.q_max, self._q))

    def _clearance(self) -> Clearance:
        """Clearance of the current pose, measured once per pose."""
        if self._clear is None or self._clear[0] is not self._q:
            self._clear = (self._q, self.bodies.clearance(self._q))
        return self._clear[1]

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

    def _check_idle(self) -> None:
        """Raise ValueError while anything moves. Saving waits for the disk with the lock held,
        and STOP must never have to wait for that."""
        if self._legs:
            raise ValueError("a sequence is running")
        if self._speed > 0 or self._jog or self._grip != self._grip_target:
            raise ValueError("the arm is still moving")

    # --- storage ---

    def _used(self) -> dict:
        """Every name in use: poses and sequences share one list, `play` takes either."""
        return {**self._poses, **self._sequences}

    def _new_name(self, name: str) -> str:
        """A name from the screen, without outer spaces.

        Raises:
            TypeError: not text.
            ValueError: empty, too long, control characters, or already used.
        """
        if not isinstance(name, str):
            raise TypeError("the name must be text")
        name = name.strip()
        if not 0 < len(name) <= MAX_NAME or not name.isprintable():
            raise ValueError(f"a name needs 1 to {MAX_NAME} characters")
        if name in self._used():
            raise ValueError(f"{name} already exists")
        return name

    def _load(self) -> tuple[dict, dict]:
        """Read and check the stored poses and sequences; empty if there is no file yet."""
        if not self._store.exists():
            return {}, {}
        try:
            data = json.loads(self._store.read_text(encoding="utf-8"))
            poses, sequences = data["poses"], data["sequences"]
            for name, pose in poses.items():
                if len(pose) not in (6, 7) or not np.all(np.isfinite(pose)):
                    raise ValueError(f"{name} needs six angles and the gripper")
                if len(pose) == 7 and not 0 <= pose[6] <= 1:
                    raise ValueError(f"{name}: gripper outside 0 to 1")
            for name, names in sequences.items():
                if name in poses:
                    raise ValueError(f"{name} is both a pose and a sequence")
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
