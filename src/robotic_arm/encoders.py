"""AS5600 joint encoders: raw counts -> joint angles, and the after-move arrival check.

Only the maths lives here. Reading the chips over I2C (through the PCA9548 multiplexer, the
TCA9548A-compatible part bought;
docs/wiring.md section 8) comes with the hardware.
"""

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from robotic_arm.config import DEFAULT_CONFIG, read_section, signs, six
from robotic_arm.kinematics import wrap

# AS5600 angle output: 12 bits per turn (ams AS5600 datasheet, "RAW ANGLE" register).
COUNTS_PER_TURN = 4096
# How far past a hard stop a reading may be, deg: arrival tolerance plus some give in the stop (a guess).
# Must stay under 3.5: the J2 chip turns 349 of 360 deg, so past that it wraps to the other stop.
_STOP_TOLERANCE_DEG = 2.0


@dataclass(frozen=True)
class Encoders:
    """Calibration of the six joint encoders (from the `[encoders]` config section)."""

    calibrated: bool  # False = the readings at the middle are placeholders
    ratio: np.ndarray  # chip turns per joint turn (gear pair, > 1)
    stop_min: np.ndarray  # rad: hard stops
    stop_max: np.ndarray
    reading_at_middle: np.ndarray  # rad: raw chip angle with the joint there
    direction: np.ndarray  # +1 / -1 per joint
    arrival_tolerance: float  # rad

    @property
    def middle(self) -> np.ndarray:
        """Joint angles in the middle of the hard stop range, rad."""
        return (self.stop_min + self.stop_max) / 2


def load_encoders(path: Path = DEFAULT_CONFIG) -> Encoders:
    """Read the `[encoders]` section of the arm config.

    Args:
        path: config file, `config/arm.toml` in the repo by default.
    Returns:
        The calibration, angles converted to rad.
    Raises:
        FileNotFoundError, tomllib.TOMLDecodeError, KeyError: missing file or key.
        ValueError: wrong list length, a sign that isn't +-1, tooth counts that aren't positive pairs,
            tolerance <= 0, or stops in the wrong order.
        TypeError: `calibrated` is not true or false.
    """
    cfg = read_section(path, "encoders")
    tol_deg = float(cfg["arrival_tolerance_deg"])
    if tol_deg <= 0:
        raise ValueError(f"{path}: arrival_tolerance_deg must be > 0")
    teeth = np.array(cfg["gear_teeth"], dtype=float)
    if teeth.shape != (6, 2) or np.any(teeth <= 0):
        raise ValueError(f"{path}: gear_teeth needs six pairs of positive tooth counts")
    stop_min = np.radians(six(cfg["hard_stop_min_deg"], "hard_stop_min_deg", path))
    stop_max = np.radians(six(cfg["hard_stop_max_deg"], "hard_stop_max_deg", path))
    if np.any(stop_min >= stop_max):
        raise ValueError(f"{path}: each hard_stop_min_deg must be below its max")
    if not isinstance(cfg["calibrated"], bool):  # the text "false" would count as true
        raise TypeError(f"{path}: calibrated must be true or false")
    return Encoders(
        calibrated=cfg["calibrated"],
        ratio=teeth[:, 0] / teeth[:, 1],
        stop_min=stop_min,
        stop_max=stop_max,
        reading_at_middle=np.radians(
            six(cfg["reading_at_middle_deg"], "reading_at_middle_deg", path)
        ),
        direction=signs(cfg["direction"], "direction", path),
        arrival_tolerance=np.radians(tol_deg),
    )


def counts_to_angles(enc: Encoders, counts) -> np.ndarray:
    """Joint angles from the six raw encoder readings.

    The chip angle is wrapped before the division by the gear ratio, measured from the middle of the joint range.
    Unique because the chip turns less than 360 deg between the hard stops (at most 349 deg, at J2),
    so no homing is needed (docs/wiring.md section 8).

    Args:
        enc: calibration.
        counts: six raw readings, integers 0..4095.
    Returns:
        Six joint angles, rad.
    Raises:
        RuntimeError: the encoders aren't calibrated, so no angle would be true.
        ValueError: not six integers in 0..4095 (a bad I2C read), or an angle past a hard stop
            (wrong calibration, a slipped magnet or gear).
    """
    if not enc.calibrated:
        raise RuntimeError(
            "encoders not calibrated: set reading_at_middle_deg, then calibrated = true"
        )
    c = np.asarray(counts)
    if (
        c.shape != (6,)
        or not np.issubdtype(c.dtype, np.integer)  # also rejects NaN (a float)
        or np.any(c < 0)
        or np.any(c >= COUNTS_PER_TURN)
    ):
        raise ValueError(f"need six readings in 0..{COUNTS_PER_TURN - 1}, got {counts}")
    chip = wrap(c * (2 * np.pi / COUNTS_PER_TURN) - enc.reading_at_middle)
    q = enc.middle + enc.direction * chip / enc.ratio
    slack = np.radians(_STOP_TOLERANCE_DEG)
    bad = np.flatnonzero((q < enc.stop_min - slack) | (q > enc.stop_max + slack))
    if bad.size:
        found = ", ".join(f"J{i + 1} at {np.degrees(q[i]):.1f} deg" for i in bad)
        raise ValueError(f"past the hard stop: {found}; check the calibration")
    return q


def check_arrival(enc: Encoders, q_commanded, q_measured) -> list[int]:
    """Joints that ended further than the tolerance from where they were sent.

    Compare against `Move.q_end` (the target rounded to whole steps). A joint on this list
    has missed steps or is blocked: stop and re-sync from the encoders.

    Args:
        enc: calibration (tolerance).
        q_commanded, q_measured: six joint angles each, rad.
    Returns:
        Indices 0-5 of the joints off target; empty if all arrived.
    """
    err = np.abs(wrap(np.asarray(q_measured) - np.asarray(q_commanded)))
    return [int(i) for i in np.flatnonzero(err > enc.arrival_tolerance)]
