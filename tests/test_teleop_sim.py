"""Tests for the roll/pitch/yaw conversion used by the interactive simulator."""

import matplotlib.pyplot as plt
import numpy as np
import pytest
from numpy.testing import assert_allclose
from old_arm import OLD_ARM

from robotic_arm.kinematics import forward, load_arm
from robotic_arm.sim import TOOL_DOWN
from robotic_arm.teleop_sim import MAX_STEP_DEG, make_ui, rot_to_rpy, rpy_to_rot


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


# --- UI behaviour, driven through the real sliders on the non-interactive Agg backend ---


@pytest.fixture
def ui(request):
    """A simulator with the configured arm (or the parametrized one), closed after the test."""
    plt.switch_backend("Agg")
    ui = make_ui(getattr(request, "param", None) or load_arm())
    # Agg redraws the whole 3D figure on every set_val (~13 per event, tens of seconds
    # per test); the tests only check values, so skip drawing.
    ui.fig.canvas.draw_idle = lambda *args, **kwargs: None
    yield ui
    plt.close(ui.fig)


def _joints(ui) -> np.ndarray:
    """Current joint angles, rad, as shown (and used) by the UI."""
    return np.radians([s.val for s in ui.joint_sliders])


def test_roll_drag_at_gimbal_lock_does_not_accumulate(ui) -> None:
    """Regression (maiev-review): at pitch -90 deg, dragging roll 1..10 deg used to spin
    the tool by 1 + 2 + ... + 10 = 55 deg, because each event re-read roll into yaw."""
    for s, v in zip(ui.joint_sliders, [0, 30, -60, 0, 30, 0], strict=True):
        s.set_val(v)  # tool horizontal along +X: pitch -90 (gimbal lock)
    _, pitch, yaw = (s.val for s in ui.pose_sliders[3:])
    assert_allclose(pitch, -90, atol=1e-6)
    for roll in range(1, 11):
        ui.pose_sliders[3].set_val(roll)
    rot = forward(load_arm(), _joints(ui))[:3, :3]
    assert_allclose(rot, rpy_to_rot(*np.radians([10, pitch, yaw])), atol=1e-9)


@pytest.mark.parametrize("ui", [OLD_ARM], indirect=True)
def test_pose_sweep_never_jumps_a_joint(ui) -> None:
    """Small pose-slider steps never move a joint more than MAX_STEP_DEG: a branch switch
    (reproduced by maiev-review on this sweep, J5 346 deg) is refused instead."""
    steps = [(0, x) for x in np.linspace(0.169, 0.05, 12)]
    steps += [(2, z) for z in np.linspace(0.063, 0.25, 12)]
    steps += [(4, p) for p in range(0, 91, 5)]
    refused = False
    for idx, value in steps:
        q_before = _joints(ui)
        ui.pose_sliders[idx].set_val(value)
        assert np.max(np.abs(_joints(ui) - q_before)) <= np.radians(MAX_STEP_DEG) + 1e-9
        refused |= ui.status.get_text().startswith("Refused")
    assert refused  # the sweep does reach the branch switch


def test_pose_sliders_cover_every_fk_pose(ui) -> None:
    """Whatever the joint sliders do, the pose sliders can show it (no handle past the
    end, which snapped back and moved the arm on the next click)."""
    rng = np.random.default_rng(0)
    for _ in range(50):
        for s in ui.joint_sliders:
            s.set_val(rng.uniform(s.valmin, s.valmax))
        for s in ui.pose_sliders:
            assert s.valmin - 1e-9 <= s.val <= s.valmax + 1e-9, s.label.get_text()
