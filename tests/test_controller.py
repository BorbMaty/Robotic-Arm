"""Tests for robotic_arm.controller: ramps, dead-man jog, STOP, limits and storage."""

import json

import numpy as np
import pytest
from numpy.testing import assert_allclose

from robotic_arm.controller import JOG_TIMEOUT_S, RAMP_S, Controller
from robotic_arm.kinematics import load_arm
from robotic_arm.motion import load_drives

ARM, DRIVES = load_arm(), load_drives()
TOP = DRIVES.max_step_rate_hz / DRIVES.steps_per_rad  # rad/s
START = np.radians([0, 60, -90, 0, -60, 0])
DT = 0.02


@pytest.fixture
def ctl(tmp_path) -> Controller:
    """A controller at the start pose with an empty store."""
    return Controller(ARM, DRIVES, tmp_path / "poses.json", START)


def angles(ctl: Controller) -> np.ndarray:
    """Current joint angles, deg."""
    return np.array(ctl.state()["angles_deg"])


def run(ctl: Controller, seconds: float, jog=None) -> np.ndarray:
    """Tick for `seconds`, renewing `jog` every tick. Returns the angles per tick, rad."""
    path = [ctl._q.copy()]
    for _ in range(round(seconds / DT)):
        if jog:
            ctl.jog(*jog)
        ctl.tick(DT)
        path.append(ctl._q.copy())
    return np.array(path)


def assert_ramped(path: np.ndarray) -> None:
    """No joint exceeds its top speed or changes speed faster than the ramp allows.
    The path starts at rest; the 0.03 allows for the 2 % creep at the end of a leg."""
    speed = np.diff(path, axis=0, prepend=path[:1]) / DT / TOP
    assert np.abs(speed).max() <= 1 + 1e-6
    assert np.abs(np.diff(speed, axis=0)).max() <= DT / RAMP_S + 0.03


def test_jog_ramps_up_and_stops_when_not_renewed(ctl) -> None:
    """A lost connection: the arm stops by itself within the timeout plus the ramp."""
    held, after = run(ctl, 1, ("j1", 1)), run(ctl, JOG_TIMEOUT_S + RAMP_S + 0.1)
    path = np.vstack([held, after[1:]])
    assert_ramped(path)
    assert path[-1, 0] > START[0] and not ctl.state()["moving"]


def test_lifting_the_finger_ramps_down_at_once(ctl) -> None:
    """Regression: J1 turned 26 deg after the release, waiting for the timeout. Now it only
    needs the ramp: half of RAMP_S at full speed."""
    held = run(ctl, 1, ("j1", 1))
    ctl.end_jog()
    after = run(ctl, RAMP_S + 2 * DT)
    assert_ramped(np.vstack([held, after[1:]]))
    assert not ctl.state()["moving"]
    assert after[-1, 0] - after[0, 0] <= TOP[0] * RAMP_S / 2 + 1e-9


def test_stop_ramps_down_and_blocks_motion_until_release(ctl) -> None:
    """STOP during a jog and a sequence; afterwards nothing resumes by itself."""
    ctl.save_pose()
    held = run(ctl, 2, ("j1", 1))
    ctl.stop()
    assert_ramped(np.vstack([held, run(ctl, 1)[1:]]))
    assert not ctl.state()["moving"]
    with pytest.raises(ValueError, match="STOP"):
        ctl.jog("j1", 1)
    ctl.release()
    ctl.play("P1")
    run(ctl, 0.5)
    with pytest.raises(ValueError, match="running"):
        ctl.jog("j2", 1)
    ctl.stop()
    with pytest.raises(ValueError, match="moving"):
        ctl.release()
    run(ctl, 1)
    ctl.release()
    before = angles(ctl)
    run(ctl, 1)
    assert_allclose(angles(ctl), before)
    assert ctl.state()["playing"] is None


def test_sequence_plays_every_pose_in_order(ctl) -> None:
    """The plan's exit check: a stored sequence runs to its end on the simulated arm."""
    ctl.save_pose()
    run(ctl, 1, ("j1", 1))
    run(ctl, 1)
    second = angles(ctl)
    ctl.save_pose()
    assert ctl.save_sequence(["P1", "P2", "P1"]) == "S1"
    ctl.play("S1")
    path = run(ctl, 10)
    assert_ramped(path)
    assert_allclose(np.degrees(path[:, 0].max()), second[0], atol=0.01)
    assert_allclose(path[-1], START, atol=1e-4)
    assert ctl.state()["playing"] is None


def test_reversing_a_jog_waits_for_standstill(ctl) -> None:
    """Switching from + to - never flips the speed at once."""
    path = np.vstack([run(ctl, 1, ("j1", 1)), run(ctl, 2, ("j1", -1))[1:]])
    assert_ramped(path)
    assert path[-1, 0] < path[50, 0]


def test_jog_stops_at_the_joint_limit(ctl) -> None:
    """J1 brakes before its limit and ends on it, however long the button is held."""
    ctl._q[0] = ARM.q_max[0] - 1
    path = run(ctl, 5, ("j1", 1))
    assert_ramped(path)
    assert path[:, 0].max() <= ARM.q_max[0]
    assert_allclose(path[-1, 0], ARM.q_max[0], atol=np.radians(0.1))


def test_xyz_jog_moves_the_grip_point_straight(ctl) -> None:
    """A Z jog leaves X and Y alone; jogging into the table is refused with a message."""
    tip = np.array(ctl.state()["tip_m"])
    run(ctl, 1, ("z", 1))
    moved = np.array(ctl.state()["tip_m"]) - tip
    assert moved[2] > 0.01
    assert_allclose(moved[:2], 0, atol=2e-4)
    run(ctl, 1)
    run(ctl, 20, ("z", -1))
    assert ctl.state()["tip_m"][2] >= ARM.min_height - 1e-3
    assert ctl.state()["message"]


def test_store_survives_a_restart_and_protects_used_poses(ctl, tmp_path) -> None:
    """Poses and sequences reload; a pose in use can't be deleted."""
    ctl.save_pose()
    ctl.save_sequence(["P1"])
    again = Controller(ARM, DRIVES, tmp_path / "poses.json", START)
    assert again.state()["sequences"] == {"S1": ["P1"]}
    with pytest.raises(ValueError, match="used by S1"):
        again.delete("P1")
    again.delete("S1")
    again.delete("P1")
    assert again.state()["poses"] == []


@pytest.mark.parametrize(
    "data",
    [
        {"poses": {"P1": [0, 0]}, "sequences": {}},
        {"poses": {}, "sequences": {"S1": ["P9"]}},
        {"poses": {}},
        [],
    ],
)
def test_broken_store_is_refused(tmp_path, data) -> None:
    """A damaged file stops the start instead of being overwritten later."""
    store = tmp_path / "poses.json"
    store.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="poses.json"):
        Controller(ARM, DRIVES, store, START)


def test_play_refuses_a_pose_outside_the_limits(tmp_path) -> None:
    """A hand-edited pose past a limit never starts."""
    store = tmp_path / "poses.json"
    pose = {"P1": [170, 60, -90, 0, -60, 0]}
    store.write_text(json.dumps({"poses": pose, "sequences": {}}))
    ctl = Controller(ARM, DRIVES, store, START)
    with pytest.raises(ValueError, match="P1.*limits"):
        ctl.play("P1")
    assert ctl.state()["playing"] is None
