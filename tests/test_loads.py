"""Tests for robotic_arm.loads: torques against docs/mechanics.md and hand calculations."""

from dataclasses import replace

import numpy as np
import pytest
from numpy.testing import assert_allclose
from old_arm import OLD_ARM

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
# The point masses of docs/mechanics.md, "Assumptions" and "Torque per joint".
DOCS = [
    Mass("upper arm", 2, (0.055, 0, 0), 0.15),
    Mass("elbow", 2, (0.11, 0, 0), 0.60),
    Mass("forearm", 3, (0.05, 0, 0), 0.15),
    Mass("cables", 3, (0.05, 0, 0), 0.05),
    Mass("J4 drive", 3, (0.03, 0, 0), 0.49),
    Mass("J5 drive", 4, (0, 0, 0), 0.25),
    Mass("J6 drive", 5, (0.057, 0, 0), 0.25),
    Mass("gripper", 6, (0.07, 0, 0), 0.12),
    Mass("payload", 6, (0.10, 0.02, 0), 0.50),
]
KG = np.array([m.kg for m in DOCS])


@pytest.fixture(scope="module")
def jac() -> np.ndarray:
    """Jacobians of the docs masses over the whole pose grid (docs/mechanics.md still
    describes the arm before the slim redesign)."""
    return np.array([jacobians(OLD_ARM, q, DOCS)[1] for q in sample_poses(OLD_ARM)])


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
    """The elbow drive loads J1 and J2 only."""
    _, j = jacobians(ARM, np.radians([10, 20, 30, 40, 50, 60]), DOCS)
    assert np.any(j[1, :, 1] != 0) and not np.any(j[1, :, 2:])


def test_worst_holding_torque_matches_mechanics_table(jac) -> None:
    """docs/mechanics.md: J2 4.74, J3 2.05, J4 and J5 0.71, J6 0.10 N*m; J1 carries none.

    J4 is slightly above the table, which leaves out the payload's 20 mm offset there."""
    worst = torque_cases(CFG, DRIVES, KG, jac)["hold"].max(axis=0)
    assert_allclose(worst, [0, 4.74, 2.05, 0.71, 0.71, 0.10], atol=0.02)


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
    r2 = 0.3902**2
    assert_allclose(tau, r2 * speed / CFG["forces"]["start_time_s"])


def test_allowed_mass_just_meets_the_limit(jac) -> None:
    """With the elbow at its allowed mass, the worst joint sits exactly at the limit."""
    limit = capacity(CFG, DRIVES) / 1.5
    kg = KG.copy()
    kg[1] = allowed_mass(1, KG, jac, limit)
    worst = torque_cases(CFG, DRIVES, kg, jac)["hold"].max(axis=0)
    assert_allclose((worst / limit).max(), 1)
    assert allowed_mass(1, KG, jac, limit / 10) == 0  # the others alone are too heavy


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
            "turret_kg": 4.0,
            "box_kg": 0.0,
            "box_x": 0.0,
            "footprint": [[0.1, 0.1], [-0.1, 0.1], [-0.1, -0.1], [0.1, -0.1]],
        }
    }
    arm = replace(OLD_ARM, side_offset=0.0)
    part = [Mass("tip", 6, (ARM.tool, 0, 0), 1.0)]
    assert_allclose(tipping_factor(cfg, arm, part)[0], 0.4 / 0.21)
    # The same force as a push on a weightless part tips the same.
    weightless = [replace(part[0], kg=0.0)]
    assert_allclose(tipping_factor(cfg, arm, weightless, push_n=G)[0], 0.4 / 0.21)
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
    [("after_joint = 2", "after_joint = 7"), ("light_kg = 0.230", "light_kg = -1")],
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
    """1 kg on the arm plane tilts the race with 1 kg * g * overhang; a mass on the J1
    turret adds nothing."""
    parts = [Mass("turret", 1, (0, -0.1, 0), 5.0), Mass("arm", 2, (0.1, 0, 0), 1.0)]
    q = np.zeros((1, 6))
    pos = np.array([jacobians(ARM, q[0], parts)[0]])
    cfg = {"j2_bearing": {"overhang": 0.05}}
    assert_allclose(j2_bearing_load(cfg, ARM, q, pos, parts), [G, 0.05 * G])
