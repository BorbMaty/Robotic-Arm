"""Tests for robotic_arm.analysis: the determinant formula, warnings and torques."""

import numpy as np
import pytest
from numpy.testing import assert_allclose

from robotic_arm.analysis import analyse, singularity
from robotic_arm.kinematics import jacobian, load_arm
from robotic_arm.loads import load_loads
from robotic_arm.motion import load_drives

ARM = load_arm()


def test_determinant_formula() -> None:
    """|det J| = L2 L3 |sin q3| |r_w| |sin q5|, the formula the warnings rest on."""
    for q in np.random.default_rng(0).uniform(ARM.q_min, ARM.q_max, (50, 6)):
        r_w = ARM.upper_arm * np.cos(q[1]) + ARM.forearm * np.cos(q[1] + q[2])
        expected = ARM.upper_arm * ARM.forearm * np.sin(q[2]) * r_w * np.sin(q[4])
        assert_allclose(abs(np.linalg.det(jacobian(ARM, q))), abs(expected), atol=1e-12)


@pytest.mark.parametrize(
    ("q_deg", "words"),
    [
        ([0, 60, -90, 0, -60, 0], []),
        ([0, 60, 0, 0, -60, 0], ["elbow"]),
        ([0, 60, -90, 0, 5, 0], ["wrist straight"]),
        ([0, 0, 116.71, 0, 60, 0], ["above the base"]),  # cos q3 = -L2 / L3
    ],
)
def test_singular_poses_are_named(q_deg, words) -> None:
    """Each of the three singular poses gives its own warning, a normal pose none."""
    text = singularity(ARM, np.radians(q_deg))
    assert all(w in text for w in words) and bool(text) == bool(words)


def test_level_arm_needs_the_documented_torque() -> None:
    """docs/kinematics.md, section 5, by hand: J2 9.81 x 0.557 kg*m = 5.47 N*m, 11.55 available."""
    data = analyse(ARM, load_drives(), load_loads(), np.zeros(6))
    assert_allclose(data["torque_nm"][1], 5.47, atol=0.01)
    assert_allclose(data["available_nm"][1], 11.55, atol=0.01)
