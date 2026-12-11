"""Tests for the roll/pitch/yaw conversion used by the interactive simulator."""

import numpy as np
import pytest
from numpy.testing import assert_allclose

from robotic_arm.sim import TOOL_DOWN
from robotic_arm.teleop_sim import rot_to_rpy, rpy_to_rot


def test_zero_is_tool_down() -> None:
    """All-zero angles give the tool pointing straight down."""
    assert_allclose(rpy_to_rot(0, 0, 0), TOOL_DOWN, atol=1e-12)


def test_pitch_sign() -> None:
    """Pins the pitch sign: +30 deg about world Y turns the down-pointing tool (-Z) to
    (-sin 30, 0, -cos 30), so its tip swings back towards -X (right-hand rule)."""
    approach = rpy_to_rot(0, np.radians(30), 0)[:, 0]
    assert_allclose(approach, [-0.5, 0, -np.cos(np.radians(30))], atol=1e-12)


def test_round_trip_random_angles() -> None:
    """rpy -> rotation -> rpy gives the same angles away from gimbal lock."""
    rng = np.random.default_rng(0)
    for _ in range(200):
        rpy = rng.uniform([-np.pi, -1.5, -np.pi], [np.pi, 1.5, np.pi])
        assert_allclose(rot_to_rpy(rpy_to_rot(*rpy)), rpy, atol=1e-9)


@pytest.mark.parametrize("pitch", [np.pi / 2, -np.pi / 2])
def test_gimbal_lock_keeps_the_rotation(pitch) -> None:
    """At pitch +-90 deg the angles aren't unique, but they must give the same rotation."""
    rot = rpy_to_rot(0.4, pitch, 1.1)
    assert_allclose(rpy_to_rot(*rot_to_rpy(rot)), rot, atol=1e-9)
