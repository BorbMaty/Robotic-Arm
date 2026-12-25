"""Tests for simulation/tools/ur_preview.py: the inverse kinematics, the timing and the collision stop."""

import importlib.util
from pathlib import Path

import numpy as np
import pytest

PATH = Path(__file__).resolve().parents[1] / "simulation/tools/ur_preview.py"
spec = importlib.util.spec_from_file_location("ur_preview", PATH)
ur = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ur)
V = ur.values()


@pytest.mark.parametrize(
    "point, phi", [((225, 0, 35), -90), ((180, 90, 150), -90), ((220, -40, 300), 0)]
)
def test_ik_reaches_the_point_with_the_wanted_tilt(point, phi) -> None:
    """Forward kinematics of the layout study gives the target back."""
    r, t = ur.study.chain(V, np.radians(ur.ik(V, *point, phi)))
    np.testing.assert_allclose(r @ [V["tool"], 0, 0] + t, point, atol=1e-6)
    assert r[2, 0] == pytest.approx(np.sin(np.radians(phi)))


def test_ik_refuses_a_point_out_of_reach() -> None:
    with pytest.raises(ValueError):
        ur.ik(V, 600, 0, 100, -90)


def test_motion_starts_at_rest_and_keeps_the_joint_speeds() -> None:
    """No joint faster than its motor allows, and no jump at the start."""
    q = ur.timed(ur.joints(ur.HOME, (30, 60, -60, -20, -60, 0), ur.HOME))
    speed = np.abs(np.diff(q, axis=0)) * ur.RATE_HZ
    assert (speed <= ur.MAX_DEG_S * 1.02).all()
    assert speed[0].max() < 0.5
    np.testing.assert_allclose(q[[0, -1]], [ur.HOME, ur.HOME])


def test_collision_check_sees_a_folded_elbow() -> None:
    """Control: the check that guards the demos reports a pose that must collide."""
    assert ur.collisions(V, np.array([ur.HOME, (0, 90, 170, 0, 0, 0)], float)) == [1]
