"""Tests for robotic_arm.encoders: counts -> angles and the arrival check."""

from dataclasses import replace

import numpy as np
import pytest
from numpy.testing import assert_allclose

from robotic_arm.encoders import (
    COUNTS_PER_TURN,
    check_arrival,
    counts_to_angles,
    load_encoders,
)

ENC = load_encoders()
COUNT_RAD = 2 * np.pi / COUNTS_PER_TURN  # 0.088 deg, one count


def test_quarter_turns() -> None:
    """With zero offset 0: 1024 counts = +90 deg, 3072 counts = -90 deg (wrapped)."""
    q = counts_to_angles(ENC, [0, 1024, 2048, 3072, 0, 0])
    assert_allclose(np.degrees(q[:4]), [0, 90, 180, -90], atol=1e-9)


def test_small_angles_either_side_of_zero() -> None:
    """A joint just below its zero reads as a small negative angle, not ~360 deg."""
    q = counts_to_angles(ENC, [114, COUNTS_PER_TURN - 114, 0, 0, 0, 0])
    assert_allclose(np.degrees(q[:2]), [10.02, -10.02], atol=0.01)


def test_zero_offset_and_direction() -> None:
    """The offset moves the zero; direction -1 reverses the count direction."""
    enc = replace(
        ENC,
        zero_offset=np.radians([270, 0, 0, 0, 0, 0]),
        direction=np.array([1, -1, 1, 1, 1, 1]),
    )
    q = counts_to_angles(enc, [0, 1024, 0, 0, 0, 0])
    assert_allclose(np.degrees(q[:2]), [90, -90], atol=1e-9)


@pytest.mark.parametrize(
    "bad",
    [
        [4096, 0, 0, 0, 0, 0],
        [-1, 0, 0, 0, 0, 0],
        [0] * 5,
        [np.nan, 0, 0, 0, 0, 0],  # regression: NaN used to come back as a NaN angle
        [0.5, 0, 0, 0, 0, 0],  # a fraction is not a register value
    ],
)
def test_bad_reading_raises(bad) -> None:
    """A reading outside 12 bits (or a missing one) is a bad I2C read, not an angle."""
    with pytest.raises(ValueError):
        counts_to_angles(ENC, bad)


def test_check_arrival_lists_joints_off_target() -> None:
    """Joints further than the tolerance (1 deg) are listed; others are not."""
    cmd = np.radians([10, 20, 30, 40, 50, 60])
    meas = cmd + np.radians([0.5, 0, 3, 0, -2, 0.9])
    assert check_arrival(ENC, cmd, meas) == [2, 4]


def test_check_arrival_across_180() -> None:
    """179.9 vs -179.9 deg is 0.2 deg apart, so the joint arrived."""
    cmd = np.radians([179.9, 0, 0, 0, 0, 0])
    meas = np.radians([-179.9, 0, 0, 0, 0, 0])
    assert check_arrival(ENC, cmd, meas) == []
