"""Tests for robotic_arm.controller: ramps, dead-man jog, STOP, limits and storage."""

import json

import numpy as np
import pytest
from numpy.testing import assert_allclose

from robotic_arm.controller import (
    GRIP_OPEN_DEG,
    JOG_TIMEOUT_S,
    RAMP_S,
    Controller,
    opening_mm,
)
from robotic_arm.kinematics import load_arm
from robotic_arm.motion import load_drives

ARM, DRIVES = load_arm(), load_drives()
TOP = DRIVES.max_step_rate_hz / DRIVES.steps_per_rad  # rad/s
START = np.radians([0, 60, -90, -60, 0, 0])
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


def test_opening_matches_the_cad() -> None:
    """Values of hardware/arm/slim/gripper_parallel/README.md."""
    assert opening_mm(0) == 0
    assert opening_mm(GRIP_OPEN_DEG / 2) == pytest.approx(41.5, abs=0.05)
    assert opening_mm(GRIP_OPEN_DEG) == pytest.approx(83.0, abs=0.05)


def test_gripper_opens_closes_and_holds_on_stop(ctl) -> None:
    """Full stroke both ways; STOP freezes the fingers and release doesn't resume them."""
    ctl.grip(True)
    run(ctl, 1)
    assert ctl.state()["grip_deg"] == GRIP_OPEN_DEG
    ctl.grip(False)
    run(ctl, 0.2)
    ctl.stop()
    held = ctl.state()["grip_deg"]
    with pytest.raises(ValueError, match="STOP"):
        ctl.grip(False)
    ctl.release()
    run(ctl, 1)
    assert 0 < held < GRIP_OPEN_DEG and ctl.state()["grip_deg"] == held
    ctl.grip(False)
    run(ctl, 1)
    assert ctl.state()["grip_deg"] == 0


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


def test_pick_and_place_waits_for_the_fingers(ctl) -> None:
    """A pose stores the gripper: it changes only after arriving, and the arm waits for it."""
    ctl.save_pose("place")
    run(ctl, 1, ("j1", 1))
    run(ctl, 1)
    ctl.grip(True)
    run(ctl, 1)
    ctl.save_pose("open")
    ctl.save_sequence(["place", "open", "place"])
    ctl.play("S1")
    q, grip = [], []
    for _ in range(500):
        ctl.tick(DT)
        q.append(ctl._q[0])
        grip.append(ctl._grip)
    changing = np.abs(np.diff(grip)) > 0
    assert changing.any() and np.all(np.diff(q)[changing] == 0)
    assert max(grip) == GRIP_OPEN_DEG and ctl.state()["grip_deg"] == 0
    assert ctl.state()["playing"] is None


@pytest.mark.parametrize("ticks", [0, 1])
def test_stop_while_waiting_for_the_fingers(ctl, ticks) -> None:
    """Regression: a release before the next tick let the program go on."""
    ctl.save_pose("closed")
    run(ctl, 1, ("j1", 1))
    run(ctl, 1)
    ctl.save_pose("away")
    ctl.save_sequence(["closed", "away"])
    ctl.grip(True)
    run(ctl, 1)
    ctl.play("S1")
    while ctl.state()["grip_deg"] == GRIP_OPEN_DEG:
        ctl.tick(DT)
    before = ctl.state()
    assert before["playing"] and not before["moving"] and before["grip_deg"] > 0
    ctl.stop()
    run(ctl, ticks * DT)
    ctl.release()
    run(ctl, 2)
    after = ctl.state()
    assert after["playing"] is None
    assert after["angles_deg"] == before["angles_deg"]
    assert after["grip_deg"] == before["grip_deg"]


def test_nothing_is_saved_while_moving(ctl) -> None:
    """Saving holds the lock during the disk write, so STOP would have to wait for it."""
    ctl.save_pose()
    ctl.save_sequence(["P1"])

    def refused() -> None:
        """Every command that writes the file."""
        for command in (
            ctl.save_pose,
            lambda: ctl.save_sequence(["P1"]),
            lambda: ctl.rename("P1", "x"),
            lambda: ctl.delete("S1"),
        ):
            with pytest.raises(ValueError, match="moving|running"):
                command()

    run(ctl, 1, ("j1", 1))
    refused()
    run(ctl, 1)
    ctl.grip(True)
    refused()
    run(ctl, 1)
    ctl.play("S1")
    refused()


def test_failed_save_keeps_the_old_data(ctl, tmp_path, monkeypatch) -> None:
    """Disk full: the file and the list on the screen stay as they were."""
    ctl.save_pose()
    before = (tmp_path / "poses.json").read_text()

    def full(_) -> None:
        """Stands in for os.fsync."""
        raise OSError("disk full")

    monkeypatch.setattr("robotic_arm.controller.os.fsync", full)
    with pytest.raises(OSError, match="disk full"):
        ctl.save_pose()
    assert (tmp_path / "poses.json").read_text() == before
    assert ctl.state()["poses"] == ["P1"]


def test_speed_change_during_a_move_is_ramped(ctl) -> None:
    """Slower and faster again on the way: no jump, and the move still arrives."""
    ctl.save_pose()
    run(ctl, 3, ("j1", 1))
    run(ctl, 1)
    ctl.play("P1")
    path = [run(ctl, 0.5)]
    for speed in (0.1, 1, 0.3, 1):
        ctl.set_speed(speed)
        path.append(run(ctl, 0.3)[1:])
    path.append(run(ctl, 10)[1:])
    assert_ramped(np.vstack(path))
    assert_allclose(path[-1][-1], START, atol=1e-4)


def test_jog_brakes_before_the_box_and_can_leave_again(ctl) -> None:
    """The gripper swings towards the box: a ramped stop at the margin, a message, and a way out."""
    ctl._q = np.radians([0, 20, -90, -20, 0, 0])  # gripper low in front of the box
    path = run(ctl, 8, ("j1", 1))
    state = ctl.state()
    assert_ramped(path)
    margin_mm = ctl.bodies.margin_m * 1000
    assert margin_mm - 0.1 <= state["clearance_mm"] < margin_mm + 2
    assert state["near_b"] == "Box" and state["message"].startswith("too close")
    run(ctl, 1, ("j1", -1))
    assert ctl.state()["clearance_mm"] > state["clearance_mm"]


@pytest.mark.parametrize("q1", [0, 45, 90])
@pytest.mark.parametrize("axis", ["j2", "j3", "x", "y", "z"])
@pytest.mark.parametrize("sign", [1, -1])
def test_no_jog_gets_into_the_margin(ctl, q1, axis, sign) -> None:
    """Held as long as you like, in any direction: always stops before contact."""
    ctl._q = np.radians([q1, 60, -90, -60, 0, 0])
    run(ctl, 3, (axis, sign))
    assert ctl.state()["clearance_mm"] >= ctl.bodies.margin_m * 1000 - 0.1


def test_play_refuses_a_way_through_the_box(tmp_path) -> None:
    """Refused before the first step, and the arm stays usable."""
    store = tmp_path / "poses.json"
    pose = {"P1": [100, 20, -90, -20, 0, 0]}
    store.write_text(json.dumps({"poses": pose, "sequences": {}}))
    low = np.radians([0, 20, -90, -20, 0, 0])
    ctl = Controller(ARM, DRIVES, store, low)
    with pytest.raises(ValueError, match="P1: too close: J. and Box"):
        ctl.play("P1")
    assert ctl.state()["playing"] is None
    assert_allclose(run(ctl, 0.5)[-1], low)


def _stop_and_release(ctl: Controller) -> None:
    ctl.stop()
    ctl.tick(DT)
    ctl.release()


@pytest.mark.parametrize(
    "meanwhile",
    [
        _stop_and_release,
        lambda ctl: ctl.stop(),
        lambda ctl: ctl.jog("j2", 1),
        lambda ctl: ctl.play("P2"),  # the newest tap wins
    ],
    ids=["stop and release", "stop", "jog", "another program"],
)
def test_nothing_starts_after_its_check_was_overtaken(tmp_path, meanwhile) -> None:
    """Checking the way takes seconds; what the user does meanwhile must cancel the program."""
    store = tmp_path / "poses.json"
    poses = {"P1": [40, 60, -90, -60, 0, 0], "P2": [0, 70, -90, -60, 0, 0]}
    store.write_text(json.dumps({"poses": poses, "sequences": {}}))
    ctl = Controller(ARM, DRIVES, store, START)
    check = ctl.bodies.check_path

    def slow_check(q_from, q_to) -> None:
        """The real check, with the user doing something before it ends."""
        ctl.bodies.check_path = check
        meanwhile(ctl)
        check(q_from, q_to)

    ctl.bodies.check_path = slow_check
    with pytest.raises(ValueError):
        ctl.play("P1")
    assert run(ctl, 1)[-1, 0] == pytest.approx(START[0])


def test_an_overtaken_check_ends_at_once(tmp_path) -> None:
    """Not only after the last leg: until then the page would wait for an answer."""
    store = tmp_path / "poses.json"
    poses = {"P1": [10, 60, -90, -60, 0, 0], "P2": [0, 70, -90, -60, 0, 0]}
    store.write_text(
        json.dumps({"poses": poses, "sequences": {"S1": ["P1", "P2", "P1"]}})
    )
    ctl = Controller(ARM, DRIVES, store, START)
    checked = []

    def check(q_from, q_to) -> None:
        """STOP comes during the first leg."""
        checked.append(q_to)
        _stop_and_release(ctl)

    ctl.bodies.check_path = check
    with pytest.raises(ValueError, match="S1: cancelled"):
        ctl.play("S1")
    assert len(checked) == 1


def test_a_check_that_took_too_long_starts_nothing(ctl, monkeypatch) -> None:
    """The page has given up by then, so nobody expects the arm to move."""
    ctl.save_pose()
    monkeypatch.setattr("robotic_arm.controller.CHECK_TIMEOUT_S", -1)
    with pytest.raises(ValueError, match="took too long"):
        ctl.play("P1")
    assert ctl.state()["playing"] is None


def test_jog_timeout_counts_real_time(ctl) -> None:
    """A stalled motion thread cuts `dt` short; the dead-man timeout must not stretch with it."""
    run(ctl, 0.2, ("j1", 1))
    speed = ctl._speed
    ctl.tick(DT, elapsed=JOG_TIMEOUT_S + 0.1)
    assert ctl._speed < speed


def test_six_number_poses_still_play(tmp_path) -> None:
    """Files from before the gripper load, and such a pose leaves the fingers alone."""
    store = tmp_path / "poses.json"
    pose = {"P1": [10, 60, -90, -60, 0, 0]}
    store.write_text(json.dumps({"poses": pose, "sequences": {}}))
    ctl = Controller(ARM, DRIVES, store, START)
    ctl.grip(True)
    run(ctl, 1)
    ctl.play("P1")
    run(ctl, 2)
    assert_allclose(angles(ctl)[0], 10)
    assert ctl.state()["grip_deg"] == GRIP_OPEN_DEG


def test_rename_follows_into_sequences(ctl) -> None:
    """The sequence keeps working; bad and taken names are refused."""
    ctl.save_pose()
    ctl.save_sequence(["P1"])
    ctl.rename("P1", " Felvétel ")
    assert ctl.state()["sequences"] == {"S1": ["Felvétel"]}
    ctl.save_pose()
    for bad in ("", "x" * 21, "a\nb", "S1", "Felvétel"):
        with pytest.raises(ValueError):
            ctl.rename("P1", bad)
    with pytest.raises(KeyError):
        ctl.rename("nope", "x")


def test_speed_setting_scales_the_jog(ctl) -> None:
    """Quarter speed: J1 never turns faster than a quarter of its top speed."""
    ctl.set_speed(0.25)
    path = run(ctl, 1, ("j1", 1))
    assert_allclose(np.diff(path[:, 0]).max() / DT, TOP[0] / 4)
    for bad in (0, 1.5, float("nan")):
        with pytest.raises(ValueError):
            ctl.set_speed(bad)


def test_reversing_a_jog_waits_for_standstill(ctl) -> None:
    """Switching from + to - never flips the speed at once."""
    path = np.vstack([run(ctl, 1, ("j1", 1)), run(ctl, 2, ("j1", -1))[1:]])
    assert_ramped(path)
    assert path[-1, 0] < path[50, 0]


def test_jog_stops_at_the_joint_limit(ctl) -> None:
    """J1 brakes before its limit and ends on it, however long the button is held."""
    ctl._q = np.radians([0, 90, 0, 0, 0, 0])  # straight up, clear of the box
    ctl._q[0] = ARM.q_max[0] - 1
    path = run(ctl, 5, ("j1", 1))
    assert_ramped(path)
    assert path[:, 0].max() <= ARM.q_max[0]
    assert_allclose(path[-1, 0], ARM.q_max[0], atol=np.radians(0.1))


def test_jog_from_outside_the_limit_comes_back_without_a_jump(ctl) -> None:
    """Regression (maiev-review): from 152 deg one tick put J1 on its 148 deg limit."""
    ctl._q = np.radians([152.0, 90, 0, 0, 0, 0])
    assert_allclose(run(ctl, 0.5, ("j1", 1))[:, 0], np.radians(152))  # not further out
    path = run(ctl, 2, ("j1", -1))
    assert_ramped(path)
    assert path[-1, 0] < ARM.q_max[0]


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
        {"poses": {"P1": [0, 60, -90, -60, 0, 0, 1.1]}, "sequences": {}},
        {"poses": {"P1": [0] * 6}, "sequences": {"P1": ["P1"]}},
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
    pose = {"P1": [170, 60, -90, -60, 0, 0]}
    store.write_text(json.dumps({"poses": pose, "sequences": {}}))
    ctl = Controller(ARM, DRIVES, store, START)
    with pytest.raises(ValueError, match="P1.*limits"):
        ctl.play("P1")
    assert ctl.state()["playing"] is None
