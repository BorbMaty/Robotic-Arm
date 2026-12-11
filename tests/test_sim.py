"""Tests for robotic_arm.sim: the demo path is reachable and solved without flips."""

import numpy as np
from numpy.testing import assert_allclose

from robotic_arm.kinematics import forward, load_arm
from robotic_arm.sim import solve_path, square_path


def test_square_path_is_followed_without_jumps() -> None:
    """Every pose is reached, and no joint moves more than 10 deg between frames
    (a larger step would mean the IK switched configuration mid-path)."""
    arm = load_arm()
    poses = square_path()
    qs = solve_path(arm, poses)
    for q, pose in zip(qs, poses):
        assert_allclose(forward(arm, q), pose, atol=1e-9)
    assert np.max(np.abs(np.diff(qs, axis=0))) < np.radians(10)
