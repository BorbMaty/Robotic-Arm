"""Move timing: joint targets -> step counts and one shared duration for both Unos.

The boards are coordinated by sending equal-duration moves (CLAUDE.md, "Architecture"):
Uno A steps J1-J3 and Uno B steps J4-J6, each axis at its own constant rate, so all six
joints start and finish together. Step generation stays on the Unos.

Durations here are at constant speed. The firmware shapes the ramp; `link.ArmLink.start` adds
its time.
"""

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from robotic_arm.config import DEFAULT_CONFIG, read_section, signs, six
from robotic_arm.kinematics import Arm, inverse, largest_step, link_points

# Largest joint turn one `move_to_pose` may make. More usually means the IK switched to
# another arm shape, a big swing for what can be a tiny tool move. Heuristic: a wide but
# normal pick-and-place swing still fits; go through an in-between pose for more.
MAX_POSE_MOVE_DEG = 90
# Joint travel between two height checks along a move. The grip point moves at most ~7 mm
# per deg of one joint (0.4 m reach), and its height is almost linear over that.
_PATH_CHECK_DEG = 1


@dataclass(frozen=True)
class Drives:
    """Stepper drive train per joint J1..J6 (from the `[drives]` config section)."""

    gear_ratio: np.ndarray  # motor turns per output turn (10 = 10:1)
    motor_steps_per_rev: int
    microstep: int
    max_step_rate_hz: float
    direction: np.ndarray  # +1 / -1 per joint

    @property
    def steps_per_rad(self) -> np.ndarray:
        """Microsteps per radian of joint output, per joint."""
        return self.motor_steps_per_rev * self.microstep * self.gear_ratio / (2 * np.pi)


@dataclass(frozen=True)
class Move:
    """One coordinated move, ready to send to both boards.

    start: absolute step position the plan begins at. The limits, the table and collisions were
        checked for the way from here, so `link.ArmLink.start` refuses to run it from elsewhere.
    steps: signed microsteps per joint J1..J6 (direction already applied).
    duration_s: shared duration, s; 0 if nothing moves.
    q_end: joint angles actually reached, rad (the target rounded to whole steps, so
        up to half a step past a target that sits exactly on a limit).
    """

    start: np.ndarray
    steps: np.ndarray
    duration_s: float
    q_end: np.ndarray

    @property
    def board_a(self) -> np.ndarray:
        """Steps for Uno A: J1 base, J2 shoulder, J3 elbow (X, Y, Z)."""
        return self.steps[:3]

    @property
    def board_b(self) -> np.ndarray:
        """Steps for Uno B: J4, J5, J6 (X, Y, Z)."""
        return self.steps[3:]


def load_drives(path: Path = DEFAULT_CONFIG) -> Drives:
    """Read the `[drives]` section of the arm config.

    Args:
        path: config file, `config/arm.toml` in the repo by default.
    Returns:
        The drive train.
    Raises:
        FileNotFoundError, tomllib.TOMLDecodeError, KeyError: missing file or key.
        ValueError: wrong list length, a sign that isn't +-1, or a non-positive value.
    """
    cfg = read_section(path, "drives")
    drives = Drives(
        gear_ratio=six(cfg["gear_ratio"], "gear_ratio", path),
        motor_steps_per_rev=int(cfg["motor_steps_per_rev"]),
        microstep=int(cfg["microstep"]),
        max_step_rate_hz=float(cfg["max_step_rate_hz"]),
        direction=signs(cfg["direction"], "direction", path),
    )
    if (
        np.any(drives.gear_ratio <= 0)
        or min(drives.motor_steps_per_rev, drives.microstep, drives.max_step_rate_hz)
        <= 0
    ):
        raise ValueError(f"{path}: ratios, steps, microstep and rate must be > 0")
    return drives


def _step_position(drives: Drives, q: np.ndarray) -> np.ndarray:
    """Absolute step position of each joint for angles `q` (rad), signed by direction.

    Why absolute: rounding each target position (not each move's delta) means rounding
    errors never add up, however many small moves are chained.
    """
    return np.round(drives.direction * q * drives.steps_per_rad).astype(np.int64)


def _check_height(arm: Arm, q_from: np.ndarray, q_to: np.ndarray) -> None:
    """Refuse a joint-space move that takes the arm below `arm.min_height`.

    A move that starts too low may still go up, so the arm can be driven back out.
    Why sampling the joints is enough: links are straight, so a link is never lower than
    its ends.

    shortcut: checks the centre lines only, against a flat table. `collision.Bodies` knows the
    real shapes, but only the UI's controller uses it; use it here before anything else drives the real arm.

    Args:
        arm: geometry and minimum height.
        q_from, q_to: start and end joint angles, rad.
    Raises:
        ValueError: some point of the path is too low.
    """
    n = int(np.ceil(np.degrees(largest_step(q_from, q_to)[1]) / _PATH_CHECK_DEG)) + 1
    # The first two points are the base and shoulder, which never change height.
    z = [link_points(arm, q)[2:, 2].min() for q in np.linspace(q_from, q_to, max(n, 2))]
    if min(z) < min(arm.min_height, z[0]):
        raise ValueError(
            f"move takes the arm down to z = {min(z):.3f} m (min_height {arm.min_height} m)"
        )


def plan_move(arm: Arm, drives: Drives, q_from, q_to) -> Move:
    """Step counts and shared duration to go from `q_from` to `q_to`.

    The duration is set by the joint that needs the most time at `max_step_rate_hz`;
    every other joint runs slower so all of them finish together.

    Args:
        arm: joint limits.
        drives: drive train.
        q_from, q_to: six joint angles each, rad.
    Returns:
        The move.
    Raises:
        ValueError: `q_to` is more than one step outside the soft limits or not finite,
            `q_from` is not finite, or the path goes below `arm.min_height`. A joint that starts
            outside its limits may stay there or move inwards, never further out.
    """
    q_from, q_to = np.asarray(q_from, dtype=float), np.asarray(q_to, dtype=float)
    # Written so NaN fails: NaN compares False, and rounding it to int64 gives ~9e18 steps.
    # q_from is not limit-checked, only checked to be a real number.
    if not np.all(np.isfinite(q_from)):
        raise ValueError(f"start angles not finite: {q_from}")
    # One step of slack: `q_end` of a move to a limit can sit up to half a step past it, and
    # sending the arm back there must work. The clip stops repeats from creeping outwards.
    step = 1 / drives.steps_per_rad
    # A joint already outside may come back in small steps, so its start widens the range.
    low, high = np.minimum(arm.q_min, q_from), np.maximum(arm.q_max, q_from)
    if not np.all((q_to >= low - step) & (q_to <= high + step)):
        raise ValueError(
            f"target outside the joint limits: {np.degrees(q_to).round(1)} deg"
        )
    pos_from = _step_position(drives, q_from)
    pos_to = _step_position(drives, np.clip(q_to, low, high))
    steps = pos_to - pos_from
    duration_s = float(np.max(np.abs(steps))) / drives.max_step_rate_hz
    q_end = pos_to / (drives.direction * drives.steps_per_rad)
    _check_height(arm, q_from, q_end)
    return Move(start=pos_from, steps=steps, duration_s=duration_s, q_end=q_end)


def move_to_pose(arm: Arm, drives: Drives, q_now, target: np.ndarray) -> Move:
    """Plan a joint-space move that puts the grip point at `target`.

    Takes the IK solution nearest `q_now` (least total joint travel). The joints move in
    straight lines in joint space, so the grip point's path between the two poses is a
    curve, not a straight line.

    Args:
        arm: geometry and limits.
        drives: drive train.
        q_now: current joint angles, rad (from the encoders on the real arm).
        target: 4x4 grip-point pose (as returned by `kinematics.forward`).
    Returns:
        The move.
    Raises:
        UnreachableError: no solution inside the limits.
        ValueError: a joint would turn more than `MAX_POSE_MOVE_DEG`, or `plan_move`
            refuses the move.
    """
    q_to = inverse(arm, target, q_current=q_now)[0]
    j, step = largest_step(q_now, q_to)
    if np.degrees(step) > MAX_POSE_MOVE_DEG:
        raise ValueError(
            f"J{j + 1} would turn {np.degrees(step):.0f} deg (max {MAX_POSE_MOVE_DEG});"
            " go through an in-between pose"
        )
    return plan_move(arm, drives, q_now, q_to)
