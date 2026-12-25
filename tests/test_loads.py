"""Tests for robotic_arm.loads: torques against the CAD load script and hand calculations."""

from dataclasses import replace

import numpy as np
import pytest
from numpy.testing import assert_allclose

from robotic_arm.kinematics import forward, load_arm
from robotic_arm.loads import (
    LOADS_CONFIG,
    G,
    Mass,
    allowed_mass,
    capacity,
    j2_bearing_load,
    jacobians,
    load_loads,
    masses,
    sample_poses,
    tipping_at,
    tipping_factor,
    torque_cases,
)
from robotic_arm.motion import load_drives

ARM = load_arm()
DRIVES = load_drives()
CFG = load_loads()
PARTS = masses(CFG, "expected", 0.5)
KG = np.array([m.kg for m in PARTS])


@pytest.fixture(scope="module")
def jac() -> np.ndarray:
    """Jacobians of the arm's masses over the whole pose grid."""
    return np.array([jacobians(ARM, q, PARTS)[1] for q in sample_poses(ARM)])


def test_jacobian_matches_forward_kinematics() -> None:
    """A mass at the grip point sits where `forward` puts it and moves as it does (central
    differences), for all six joints. Catches any wrong axis, sign or origin."""
    tip = [Mass("tip", 6, (ARM.tool, 0, 0), 1.0)]
    rng = np.random.default_rng(0)
    h = 1e-6
    for q in rng.uniform(-2, 2, (20, 6)):
        pos, j = jacobians(ARM, q, tip)
        assert_allclose(pos[0], forward(ARM, q)[:3, 3], atol=1e-12)
        for i, d in enumerate(np.eye(6) * h):
            moved = forward(ARM, q + d)[:3, 3] - forward(ARM, q - d)[:3, 3]
            assert_allclose(j[0, :, i], moved / (2 * h), atol=1e-8)


def test_joints_past_a_mass_do_not_carry_it() -> None:
    """The elbow drive rides on the upper arm, so it loads J1 and J2 only."""
    k = [m.name for m in PARTS].index("J3 drive")
    _, j = jacobians(ARM, np.radians([10, 20, 30, 40, 50, 60]), PARTS)
    assert np.any(j[k, :, 1] != 0) and not np.any(j[k, :, 2:])


def test_worst_holding_torque_matches_the_cad_script(jac) -> None:
    """hardware/arm/ur/loads.py, which has its own code and every part of the CAD: J2 5.37, J3 2.55, J4 0.80, J5 0.51,
    J6 0.11 N*m; J1 carries none. The grid here may miss a little of the worst case."""
    worst = torque_cases(CFG, DRIVES, KG, jac)["hold"].max(axis=0)
    assert_allclose(worst, [0, 5.37, 2.55, 0.80, 0.51, 0.11], atol=0.03)


def test_design_holds_500_g_with_margin() -> None:
    """The signed-off target: holding 500 g with the configured (budget) weights leaves a
    safety factor of 2 on every joint, and 1.5 with the heavy ones."""
    poses = sample_poses(ARM)
    for weight, target in (("expected", 2.0), ("heavy", 1.5)):
        parts = masses(CFG, weight, 0.5)
        kg = np.array([m.kg for m in parts])
        j = np.array([jacobians(ARM, q, parts)[1] for q in poses])
        hold = torque_cases(CFG, DRIVES, kg, j)["hold"].max(axis=0)
        assert np.all(capacity(CFG, DRIVES) >= target * hold), weight


def test_start_torque_of_a_single_mass() -> None:
    """1 kg at full stretch, J1 only: tau = m * r^2 * speed / time."""
    part = [Mass("tip", 6, (ARM.tool, 0, 0), 1.0)]
    _, j = jacobians(ARM, np.zeros(6), part)
    only_j1 = j.copy()
    only_j1[:, :, 1:] = 0
    tau = torque_cases(CFG, DRIVES, np.array([1.0]), only_j1[None])["start/stop"][0, 0]
    speed = DRIVES.max_step_rate_hz / DRIVES.steps_per_rad[0]
    r2 = 0.2965**2 + 0.0723**2
    assert_allclose(tau, r2 * speed / CFG["forces"]["start_time_s"])


def test_allowed_mass_just_meets_the_limit(jac) -> None:
    """With the J4 drive at its allowed mass, the worst joint sits exactly at the limit."""
    limit = capacity(CFG, DRIVES) / 1.5
    kg = KG.copy()
    k = [m.name for m in PARTS].index("J4 drive")
    kg[k] = allowed_mass(k, KG, jac, limit)
    worst = torque_cases(CFG, DRIVES, kg, jac)["hold"].max(axis=0)
    assert_allclose((worst / limit).max(), 1)
    assert allowed_mass(k, KG, jac, limit / 10) == 0  # the others alone are too heavy


def test_a_mass_on_the_turret_has_no_holding_limit() -> None:
    """Regression: a mass that only J1 moves crashed the weight budget."""
    part = [Mass("J2 drive", 1, (0, -0.1, 0), 1.0)]
    j = np.array([jacobians(ARM, np.zeros(6), part)[1]])
    assert allowed_mass(0, np.array([1.0]), j, capacity(CFG, DRIVES)) == np.inf


def test_tipping_of_one_mass_by_hand() -> None:
    """A 1 kg mass 0.31 m out on a 0.2 m square base of 4 kg: at the front edge the base
    holds with 4 * 0.1 and the mass tips with 1 * 0.21, so the factor is 1.90."""
    cfg = {
        "base": {
            "foot_kg": 1.0,
            "box": [[0.05, 0, 1.5], [-0.05, 0, 1.5]],
            "footprint": [[0.1, 0.1], [-0.1, 0.1], [-0.1, -0.1], [0.1, -0.1]],
        }
    }
    # Without the wrist offsets, and stretched: the wrist can only make it shorter.
    arm = replace(ARM, wrist_side=0.0, wrist_rise=0.0, tool=0.10)
    part = [Mass("tip", 6, (arm.tool, 0, 0), 1.0)]
    assert_allclose(tipping_factor(cfg, arm, part)[0], 0.4 / 0.21, rtol=0.01)
    # The same force as a push on a weightless part tips the same.
    weightless = [replace(part[0], kg=0.0)]
    pushed = tipping_factor(cfg, arm, weightless, push_n=G)[0]
    assert_allclose(pushed, tipping_factor(cfg, arm, part)[0])
    # Inertia: J2 speeding up at 10 rad/s^2 throws the mass straight up or down, a = 10 * 0.31 m/s^2.
    pos, jac = jacobians(arm, np.zeros(6), part)
    accel = np.array([0, 10.0, 0, 0, 0, 0])
    tips = (G + 10 * 0.31) * 0.21
    assert_allclose(tipping_at(cfg, part, pos, jac, accel=accel), G * 0.4 / tips)
    # Straight up, the same acceleration pushes the mass sideways at its full height; its weight now holds the base down.
    pos, jac = jacobians(arm, np.radians([0, 90, 0, 0, 0, 0]), part)
    push = 10 * (pos[0, 2] - arm.shoulder_height)  # N, 1 kg at a = 10 rad/s^2 * lever
    assert_allclose(
        tipping_at(cfg, part, pos, jac, accel=accel), G * 0.5 / (push * pos[0, 2])
    )


@pytest.mark.parametrize(
    ("old", "new"),
    [("after_joint = 2", "after_joint = 7"), ("light_kg = 0.094", "light_kg = -1")],
)
def test_bad_load_config_is_refused(tmp_path, old, new) -> None:
    """A typo in a joint number or a negative mass fails at load."""
    text = LOADS_CONFIG.read_text(encoding="utf-8")
    assert old in text
    bad = tmp_path / "loads.toml"
    bad.write_text(text.replace(old, new, 1), encoding="utf-8")
    with pytest.raises(ValueError):
        load_loads(bad)


def test_j2_bearing_ignores_the_drive_that_holds_it() -> None:
    """1 kg on the arm plane tilts the race with 1 kg * g * its distance; a mass on the J1
    head adds nothing."""
    parts = [Mass("head", 1, (0, -0.1, 0), 5.0), Mass("arm", 2, (0.1, 0, 0), 1.0)]
    pos = np.array([jacobians(ARM, np.zeros(6), parts)[0]])
    cfg = {"j2_bearing": {"side": 0.05}}
    assert_allclose(j2_bearing_load(cfg, pos, parts), [G, 0.05 * G])
