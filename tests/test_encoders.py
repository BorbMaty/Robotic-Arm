"""Tests for robotic_arm.encoders: counts -> angles and the arrival check."""

from dataclasses import replace

import numpy as np
import pytest
from numpy.testing import assert_allclose

from robotic_arm.config import DEFAULT_CONFIG
from robotic_arm.encoders import (
    COUNTS_PER_TURN,
    check_arrival,
    counts_to_angles,
    load_encoders,
)

# The config stays uncalibrated until M7; the maths is tested as if it were done.
ENC = replace(load_encoders(), calibrated=True)
COUNT_RAD = 2 * np.pi / COUNTS_PER_TURN  # 0.088 deg, one count


# Hard stops of the CAD, deg (hardware/arm/ur/README.md).
HARD_MIN = np.array([-153, -36, -117, -152, -110, -112])
HARD_MAX = np.array([153, 188, 117, 78, 110, 112])


def test_known_reading() -> None:
    """A quarter turn of the chip is 90 / 1.1364 deg at J1 (counting down) and 90 / 1.5588 deg from the middle at J2."""
    q = counts_to_angles(ENC, [1024, 1024, 0, 0, 0, 0])
    assert_allclose(np.degrees(q[:4]), [-79.2, 76 + 57.736, 0, -37], atol=1e-3)


@pytest.mark.parametrize("reading_deg", [0, 123, 359])
def test_whole_hard_stop_range_is_unique(reading_deg) -> None:
    """Regression: the geared chip passes +-180 deg from q = 0, so every angle between the stops must come back right,
    wherever the magnet was glued in."""
    enc = replace(ENC, reading_at_middle=np.full(6, np.radians(reading_deg)))
    for q in np.radians(np.linspace(HARD_MIN, HARD_MAX, 500)):
        chip = enc.reading_at_middle + enc.direction * enc.ratio * (q - enc.middle)
        counts = np.round(chip / COUNT_RAD).astype(int) % COUNTS_PER_TURN
        assert_allclose(counts_to_angles(enc, counts), q, atol=COUNT_RAD)


@pytest.mark.parametrize(
    "teeth", ["[[50, 44]]", "[[50, 0], [1, 1], [1, 1], [1, 1], [1, 1], [1, 1]]"]
)
def test_bad_teeth_raise(tmp_path, teeth) -> None:
    """A missing pair or a zero would give wrong or infinite angles without a warning."""
    text = DEFAULT_CONFIG.read_text(encoding="utf-8")
    lines = [
        f"gear_teeth = {teeth}" if x.startswith("gear_teeth") else x
        for x in text.splitlines()
    ]
    path = tmp_path / "arm.toml"
    path.write_text("\n".join(lines), encoding="utf-8")
    with pytest.raises(ValueError, match="gear_teeth"):
        load_encoders(path)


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


def test_uncalibrated_encoders_give_no_angles() -> None:
    """Regression (maiev-review): placeholder zeros came back as believable angles."""
    with pytest.raises(RuntimeError, match="not calibrated"):
        counts_to_angles(replace(ENC, calibrated=False), [0] * 6)


def test_angle_past_a_hard_stop_raises() -> None:
    """Regression (maiev-review): J4 came back as -185 deg, though its stop is at -152."""
    with pytest.raises(ValueError, match="J4"):
        counts_to_angles(ENC, [0, 0, 0, 2047, 0, 0])


def test_calibrated_must_be_a_bool(tmp_path) -> None:
    """The text "false" would count as true and let the arm move."""
    text = DEFAULT_CONFIG.read_text(encoding="utf-8")
    path = tmp_path / "arm.toml"
    path.write_text(
        text.replace("calibrated = false", 'calibrated = "false"'), encoding="utf-8"
    )
    with pytest.raises(TypeError, match="calibrated"):
        load_encoders(path)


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
