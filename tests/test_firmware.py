"""Tests for the Uno firmware logic and robotic_arm.link: the real C++ code, compiled for the
PC (tests/firmware/sim_uno.cpp), driven through the real Python link."""

import os
import shutil
import subprocess
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from numpy.testing import assert_allclose

from robotic_arm.kinematics import load_arm
from robotic_arm.link import RAMP_S, ArmLink, LinkError, identify, request
from robotic_arm.motion import load_drives, plan_move

SOURCE = Path(__file__).parent / "firmware" / "sim_uno.cpp"
ARM, DRIVES = load_arm(), load_drives()


class SimUno:
    """A simulated Uno that looks like a serial port. Time only passes in `wait`."""

    def __init__(self, exe: Path, letter: str) -> None:
        self._process = subprocess.Popen(
            [exe, letter], stdin=subprocess.PIPE, stdout=subprocess.PIPE
        )
        self.silent = False  # True = cable pulled out
        self._pending = 0

    def write(self, data: bytes) -> None:
        if self.silent:
            return
        self._process.stdin.write(data)
        self._process.stdin.flush()
        self._pending += 1

    def readline(self) -> bytes:
        if self.silent:
            return b""
        self._pending -= 1
        return self._process.stdout.readline().replace(b"\r\n", b"\n")

    def reset_input_buffer(self) -> None:
        while self._pending:
            self.readline()

    def close(self) -> None:
        self._process.stdin.close()
        self._process.wait(timeout=5)
        self._process.stdout.close()

    def wait(self, ms: int) -> np.ndarray:
        """Let time pass; returns the ms x 3 positions counted from the step pulses."""
        self._process.stdin.write(f"@{ms}\n".encode())
        self._process.stdin.flush()
        rows = self._process.stdout.readline().decode().split(";")
        return np.array([[int(n) for n in row.split()] for row in rows])


@pytest.fixture(scope="module")
def exe(tmp_path_factory) -> Path:
    """The compiled simulator. CI must have a compiler; elsewhere the tests are skipped."""
    compiler = shutil.which("g++")
    if compiler is None:
        if os.environ.get("CI"):
            pytest.fail("g++ is missing")
        pytest.skip("needs g++")
    out = tmp_path_factory.mktemp("sim") / "sim_uno.exe"
    flags = ["-std=c++17", "-Wall", "-Wextra", "-Werror", "-static"]
    subprocess.run([compiler, *flags, SOURCE, "-o", out], check=True)
    return out


@pytest.fixture
def unos(exe):
    """Uno A and Uno B, fresh after power-up."""
    pair = SimUno(exe, "A"), SimUno(exe, "B")
    yield pair
    for uno in pair:
        uno.close()


@pytest.fixture
def link(unos) -> ArmLink:
    """Both boards enabled, every joint at step 0."""
    link = ArmLink(*unos)
    link.enable(True)
    link.set_position(np.zeros(6))
    return link


def run(link: ArmLink, unos, ms: int, every: int = 100) -> np.ndarray:
    """Let time pass while asking for the status, as the Pi does. Returns ms x 6 positions."""
    parts = []
    for _ in range(ms // every):
        parts.append(np.hstack([uno.wait(every) for uno in unos]))
        link.positions()
    return np.vstack(parts)


def rates(path: np.ndarray, window_ms: int = 20) -> np.ndarray:
    """Step rates, Hz, averaged over a window (single steps are too coarse at 1 ms)."""
    path = np.vstack([np.zeros((window_ms, path.shape[1])), path])
    return (path[window_ms:] - path[:-window_ms]) * 1000 / window_ms


def test_planned_move_arrives_exactly_and_together(link, unos) -> None:
    """A planned move ends on the exact step on all six axes, at the same time, within the
    planned speed, and the ramp has no jumps."""
    move = plan_move(ARM, DRIVES, np.zeros(6), np.radians([40, 20, -30, 60, 25, -90]))
    ms = int(np.ceil(link.start(move) * 1000))
    path = run(link, unos, ms + 100)
    assert np.array_equal(path[-1], move.steps)
    assert np.array_equal(link.positions()[1], move.steps)
    assert not link.positions()[0]
    # Every axis is still moving shortly before the end, and the joints stay in proportion.
    assert np.all(path[ms - 150] != move.steps)
    half = path[ms // 2] / move.steps
    assert_allclose(half, 0.5, atol=0.01)
    speed = np.abs(rates(path))
    top = DRIVES.max_step_rate_hz
    # +-1 step in the 20 ms window is 50 Hz.
    assert speed.max() <= top + 51
    jump = np.abs(np.diff(speed[::20], axis=0)).max()
    assert jump <= top * 20 / (RAMP_S * 1000) + 101


@pytest.mark.parametrize("steps", [1, 2, 7, 100_000])
def test_short_and_long_moves_lose_no_step(link, unos, steps) -> None:
    """Rounding never loses or adds a step, whatever the length."""
    move = plan_move(ARM, DRIVES, np.zeros(6), np.zeros(6))
    target = np.array([steps, -1, 0, -steps, 1, 0])
    move = replace(move, steps=target, duration_s=steps / DRIVES.max_step_rate_hz)
    ms = int(np.ceil(link.start(move) * 1000))
    path = run(link, unos, (ms // 100 + 2) * 100)
    assert np.array_equal(path[-1], target)


def _long_move(link) -> None:
    """Start 90 deg on J1, and J4 slower: J1 must set the pace to reach top speed."""
    link.start(plan_move(ARM, DRIVES, np.zeros(6), np.radians([90, 0, 0, 30, 0, 0])))


def _assert_ramped_stop(path: np.ndarray) -> None:
    """Moving at first, then slowing down over about RAMP_S to a standstill."""
    speed = np.abs(rates(path))[20:, 0]
    top = DRIVES.max_step_rate_hz
    assert speed[0] > 0.9 * top and speed[-1] == 0
    slowing = np.count_nonzero((speed > 0.1 * top) & (speed < 0.9 * top))
    assert_allclose(slowing, 0.8 * RAMP_S * 1000, atol=40)


def test_stop_ramps_down_and_keeps_the_position(link, unos) -> None:
    """Stop mid-move: a ramp, then a known position from which the next move is exact."""
    _long_move(link)
    before = run(link, unos, 800)
    link.stop()
    _assert_ramped_stop(np.vstack([before, run(link, unos, 500)])[750:])
    moving, at = link.positions()
    assert not moving and 0 < at[0] < DRIVES.steps_per_rad[0] * np.pi / 2
    back = plan_move(ARM, DRIVES, np.zeros(6), np.zeros(6))
    seconds = np.abs(at).max() / DRIVES.max_step_rate_hz
    back = replace(back, start=at, steps=-at, duration_s=seconds)
    ms = int(np.ceil(link.start(back) * 1000))
    assert not run(link, unos, (ms // 100 + 2) * 100)[-1].any()


def test_silence_stops_the_arm(link, unos) -> None:
    """The connection drops mid-move: each Uno ramps down by itself after 0.5 s."""
    _long_move(link)
    path = np.vstack([run(link, unos, 400), np.hstack([u.wait(1000) for u in unos])])
    _assert_ramped_stop(path[850:])
    assert np.array_equal(path[-1], path[-100])


def test_one_lost_board_stops_the_other(link, unos) -> None:
    """Uno B is gone: the move is refused and Uno A doesn't carry on alone."""
    _long_move(link)
    run(link, unos, 400)
    unos[1].silent = True
    with pytest.raises(LinkError):
        link.stop()
    path = unos[0].wait(450)
    assert np.array_equal(path[-1], path[-50])


def test_board_reset_is_noticed(exe, link, unos) -> None:
    """After a reset the Uno counts from 0; a move from there would be wild."""
    fresh = SimUno(exe, "A")
    try:
        with pytest.raises(LinkError, match="position"):
            _long_move(ArmLink(fresh, unos[1]))
        request(fresh, "E 1")
        with pytest.raises(LinkError, match="position unknown"):
            request(fresh, "M 100 0 0 1000 300")
    finally:
        fresh.close()


def test_boards_identify_themselves(unos) -> None:
    """The Pi can tell the two Unos apart whatever USB port they are on."""
    assert [identify(uno) for uno in unos] == ["A", "B"]


@pytest.mark.parametrize(
    ("command", "error"),
    [
        ("M 1 2 3 1000", "syntax"),  # a number missing
        ("M 1 2 3 1000 300 5", "syntax"),
        ("M 1 2 x 1000 300", "syntax"),
        ("M 1 2 99999999999 1000 300", "syntax"),
        ("M 1 2 3 500 300", "syntax"),  # shorter than two ramps
        ("M 1 2 3 1000 0", "syntax"),  # no ramp
        ("M 9000 0 0 1000 300", "too fast"),
        ("E 2", "syntax"),
        ("Q", "syntax"),
    ],
)
def test_bad_commands_are_refused(link, unos, command, error) -> None:
    """Nothing moves on a malformed or impossible command."""
    with pytest.raises(LinkError, match=error):
        request(unos[0], command)
    assert not unos[0].wait(200).any()


def test_damaged_line_is_refused(link, unos) -> None:
    """One flipped character in a target must not move the arm there."""
    unos[0].write(b"M 900 0 0 1000 300*00\n")
    assert unos[0].readline().startswith(b"err checksum")
    assert not unos[0].wait(200).any()


def test_moving_board_refuses_changes(link, unos) -> None:
    """No new move, position or power-off while the motors turn."""
    _long_move(link)
    for command in ("M 0 0 0 1000 300", "P 0 0 0", "E 0"):
        with pytest.raises(LinkError, match="moving"):
            request(unos[0], command)
