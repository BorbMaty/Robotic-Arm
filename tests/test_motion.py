"""Tests for robotic_arm.motion: step counts, shared duration, no rounding drift."""

from dataclasses import replace
from itertools import pairwise

import numpy as np
import pytest
from numpy.testing import assert_allclose
from old_arm import OLD_ARM, OLD_RATIO

from robotic_arm.kinematics import (
    UnreachableError,
    forward,
    inverse,
    largest_step,
    load_arm,
)
from robotic_arm.motion import MAX_POSE_MOVE_DEG, load_drives, move_to_pose, plan_move

ARM = load_arm()
DRIVES = load_drives()


def test_top_speed_matches_the_ratios() -> None:
    """4 kHz at 1/8 step is 2.5 motor turns/s = 900 deg/s, divided by the ratio."""
    speed_deg_s = np.degrees(4000 / DRIVES.steps_per_rad)
    assert_allclose(speed_deg_s[1], 900 / 66)
    assert_allclose(speed_deg_s[0], 900 / 11)


def test_start_speed_is_safe_without_a_ramp() -> None:
    """Moves start at full speed, so no motor may exceed the 1.5 rev/s the jog firmware
    allows from standstill. Drop this test when moves get a ramp."""
    rev_s = DRIVES.max_step_rate_hz / (DRIVES.motor_steps_per_rev * DRIVES.microstep)
    assert rev_s <= 1.5


def test_slowest_joint_sets_the_shared_duration() -> None:
    """The joint with the most steps runs at the max rate; the others run slower, so
    both boards finish at the same time."""
    q_to = np.radians([30, 10, -20, 45, 0, 90])
    move = plan_move(ARM, DRIVES, np.zeros(6), q_to)
    rates = np.abs(move.steps) / move.duration_s
    assert np.all(rates <= DRIVES.max_step_rate_hz + 1e-9)
    assert_allclose(rates.max(), DRIVES.max_step_rate_hz)
    assert_allclose(np.concatenate([move.board_a, move.board_b]), move.steps)
    assert_allclose(move.q_end, q_to, atol=1 / DRIVES.steps_per_rad.min())


def test_no_rounding_drift_over_many_moves() -> None:
    """1000 small moves add up to exactly the steps of one direct move."""
    rng = np.random.default_rng(0)
    qs = np.cumsum(rng.uniform(-0.002, 0.002, (1000, 6)), axis=0)
    total = sum(plan_move(ARM, DRIVES, a, b).steps for a, b in pairwise(qs))
    assert np.array_equal(total, plan_move(ARM, DRIVES, qs[0], qs[-1]).steps)


def test_direction_flips_the_step_sign() -> None:
    """direction = -1 sends the same joint move as negative steps."""
    q_to = np.radians([10, 10, 10, 10, 10, 10])
    flipped = replace(DRIVES, direction=np.array([1, -1, 1, 1, 1, 1]))
    a = plan_move(ARM, DRIVES, np.zeros(6), q_to)
    b = plan_move(ARM, flipped, np.zeros(6), q_to)
    assert b.steps[1] == -a.steps[1] and b.steps[0] == a.steps[0]
    assert_allclose(b.q_end, a.q_end)


def test_no_move_takes_no_time() -> None:
    """Same start and target: zero steps, zero duration (no division by zero)."""
    move = plan_move(ARM, DRIVES, np.zeros(6), np.zeros(6))
    assert not move.steps.any() and move.duration_s == 0


def test_target_outside_limits_raises() -> None:
    """J1 past its +-150 deg limit is refused before any steps are computed."""
    with pytest.raises(ValueError):
        plan_move(ARM, DRIVES, np.zeros(6), np.radians([160, 0, 0, 0, 0, 0]))


def test_move_to_pose_reaches_the_target() -> None:
    """A Cartesian target becomes a joint move that ends within a step of it (M5 exit)."""
    q_now = np.radians([0, 60, -90, 0, -60, 0])
    target = forward(ARM, np.radians([20, 40, -70, 0, -60, 20]))
    move = move_to_pose(ARM, DRIVES, q_now, target)
    assert_allclose(forward(ARM, move.q_end)[:3, 3], target[:3, 3], atol=0.5e-3)


def test_move_to_unreachable_pose_raises() -> None:
    """Out of reach: no steps are planned."""
    target = np.eye(4)
    target[:3, 3] = [1.0, 0, 0.2]
    with pytest.raises(UnreachableError):
        move_to_pose(ARM, DRIVES, np.zeros(6), target)


@pytest.mark.parametrize(
    "line",
    [
        "gear_ratio = [10, 45, 20, 20, 20]",  # 5 values
        "gear_ratio = [10, 45, 20, 20, 20, 0]",  # zero ratio
        "direction = [1, 1, 1, 1, 1, 0]",  # not +-1
    ],
)
def test_load_drives_rejects_bad_config(tmp_path, line) -> None:
    """Config mistakes fail at load with a ValueError, not later as a numpy error."""
    good = {
        "gear_ratio": "[10, 45, 20, 20, 20, 20]",
        "motor_steps_per_rev": "200",
        "microstep": "8",
        "max_step_rate_hz": "4000",
        "direction": "[1, 1, 1, 1, 1, 1]",
    }
    key = line.split(" =")[0]
    body = "\n".join(line if k == key else f"{k} = {v}" for k, v in good.items())
    cfg = tmp_path / "arm.toml"
    cfg.write_text(f"[drives]\n{body}\n")
    with pytest.raises(ValueError):
        load_drives(cfg)


@pytest.mark.parametrize("which", ["from", "to"])
def test_nan_angle_is_refused(which) -> None:
    """Regression (maiev-review): a NaN target passed the limit check (NaN compares False)
    and became ~9e18 steps with a 0 s duration."""
    bad = np.array([np.nan, 0, 0, 0, 0, 0])
    q_from, q_to = (bad, np.zeros(6)) if which == "from" else (np.zeros(6), bad)
    with pytest.raises(ValueError):
        plan_move(ARM, DRIVES, q_from, q_to)


def test_move_to_a_limit_can_be_repeated() -> None:
    """Regression: 150 deg on J1 rounds to 150.0075 deg, and sending that `q_end` again
    was refused as outside the limits."""
    q_to = np.radians([150, 40, -70, 0, -60, 0])
    drives = replace(DRIVES, gear_ratio=OLD_RATIO)
    first = plan_move(OLD_ARM, drives, np.zeros(6), q_to)
    assert first.q_end[0] > OLD_ARM.q_max[0]  # the case under test
    again = plan_move(OLD_ARM, drives, first.q_end, first.q_end)
    assert not again.steps.any()


def test_small_tool_move_never_swings_a_joint() -> None:
    """Regression: a tool move of about 1 cm could turn J4 by 346 deg (another arm shape)."""
    q_now = np.radians([-26.78, 37.23, -171.06, 173.06, -109.19, 17.21])
    target = forward(
        OLD_ARM, np.radians([-11.95, 49.26, -163.88, -173.05, -90.09, 25.65])
    )
    nearest = inverse(OLD_ARM, target, q_current=q_now)[0]
    assert np.degrees(largest_step(q_now, nearest)[1]) > MAX_POSE_MOVE_DEG
    with pytest.raises(ValueError, match="J4 would turn"):
        move_to_pose(OLD_ARM, DRIVES, q_now, target)


def test_path_through_the_table_is_refused() -> None:
    """Both ends are above the table, but the straight-out arm swings through it."""
    q_from, q_to = np.radians([[0, 10, 0, 0, 0, 0], [0, -170, 0, 0, 0, 0]])
    for q in (q_from, q_to):
        assert forward(OLD_ARM, q)[2, 3] > 0
    with pytest.raises(ValueError, match="min_height"):
        plan_move(OLD_ARM, DRIVES, q_from, q_to)


def test_arm_below_the_table_height_can_move_up_only() -> None:
    """A start that is already too low may go up (recovery), not further down."""
    low, lower, up = np.radians(
        [[0, a, 0, 0, 0, 0] for a in (-30, -40, 0)]
    )  # grip point at z = -0.04, -0.10 and 0.16 m
    assert plan_move(OLD_ARM, DRIVES, low, up).steps.any()
    with pytest.raises(ValueError, match="min_height"):
        plan_move(OLD_ARM, DRIVES, low, lower)
