"""Tests for robotic_arm.kinematics: known poses from the CAD skeleton + FK/IK round trips."""

from dataclasses import replace

import numpy as np
import pytest
from numpy.testing import assert_allclose
from old_arm import OLD_ARM

from robotic_arm.kinematics import (
    SEAM_MARGIN_DEG,
    UnreachableError,
    forward,
    inverse,
    jacobian,
    largest_step,
    link_points,
    load_arm,
)

ARM = load_arm()
DEG = np.pi / 180
ATOL = 1e-9  # m and rad; pure geometry, so only float rounding is allowed
# Same geometry with +-180 deg limits, for tests of the maths at the wrap seam (the real
# config keeps every joint SEAM_MARGIN_DEG away from it).
WIDE = replace(ARM, q_min=np.full(6, -np.pi), q_max=np.full(6, np.pi))


def test_config_loads_si_values() -> None:
    """The config gives lengths in m and limits converted to rad."""
    assert ARM.upper_arm == 0.09 and ARM.forearm == 0.2002
    assert_allclose(ARM.q_max[0], 150 * DEG)


def test_zero_pose_is_straight_out_along_x() -> None:
    """All zeros: tool along +X, grip point at L2 + L3 + L_tool, shoulder height."""
    pose = forward(ARM, np.zeros(6))
    assert_allclose(pose[:3, :3], np.eye(3), atol=ATOL)
    assert_allclose(pose[:3, 3], [0.3902, 0, 0.1804], atol=ATOL)


def test_matches_cad_skeleton_check_pose() -> None:
    """hardware/arm/README.md: L1 = 100 mm, q2 = 45, q3 = -90, q5 = -45 -> tip (176.8, -42.9) mm.

    The skeleton is a side view, so the side offset is set to 0 here. The link lengths are
    the ones the check pose was measured with (2026-12-10), not today's config.
    """
    arm = replace(
        ARM,
        shoulder_height=0.10,
        upper_arm=0.13,
        forearm=0.12,
        tool=0.15,
        side_offset=0.0,
    )
    pose = forward(arm, np.array([0, 45, -90, 0, -45, 0]) * DEG)
    assert_allclose(pose[[0, 2], 3], [0.1768, -0.0429], atol=1e-4)


def test_base_yaw_turns_the_side_offset_too() -> None:
    """q1 = 90 deg rotates the whole arm, offset included, about +Z."""
    pose = forward(OLD_ARM, np.array([90, 0, 0, 0, 0, 0]) * DEG)
    assert_allclose(pose[:3, 3], [-0.071, 0.31, 0.16], atol=ATOL)


def test_link_points_end_at_forward_pose() -> None:
    """The drawn arm ends at the grip point and starts at the base origin."""
    q = np.array([30, 20, -50, 10, -40, 5]) * DEG
    pts = link_points(ARM, q)
    assert_allclose(pts[0], 0, atol=ATOL)
    assert_allclose(pts[-1], forward(ARM, q)[:3, 3], atol=ATOL)


def test_round_trip_random_poses() -> None:
    """For random joint angles, every IK solution reproduces the pose and the closest one
    is the original angles."""
    rng = np.random.default_rng(0)
    for _ in range(200):
        q = rng.uniform(ARM.q_min, ARM.q_max)
        pose = forward(ARM, q)
        sols = inverse(ARM, pose, q_current=q)
        assert 1 <= len(sols) <= 8
        for s in sols:
            assert_allclose(forward(ARM, s), pose, atol=ATOL)
        assert_allclose(sols[0], q, atol=1e-6)


def test_wrist_singularity_keeps_q4() -> None:
    """q5 = 0 lines up J4 and J6: IK keeps the current q4 and still reaches the pose."""
    q = np.array([10, 30, -40, 5, 0, 15]) * DEG
    q_now = np.array([0, 0, 0, 20 * DEG, 0, 0])
    sols = inverse(ARM, forward(ARM, q), q_current=q_now)
    assert_allclose(sols[0][3], 20 * DEG, atol=ATOL)
    assert_allclose(forward(ARM, sols[0]), forward(ARM, q), atol=ATOL)


def test_wrist_singularity_shares_the_roll_within_limits() -> None:
    """Regression: q4 + q6 = 178 deg from q4 = 0 put q6 past 175 deg, so the pose was
    dropped and J1 swung 141 deg. J4 must take the excess instead."""
    q = np.radians([0, 40, -70, 10, 0, 168])
    best = inverse(OLD_ARM, forward(OLD_ARM, q))[0]
    assert_allclose(np.degrees(best), [0, 40, -70, 3, 0, 175], atol=1e-6)
    assert_allclose(forward(OLD_ARM, best), forward(OLD_ARM, q), atol=ATOL)


@pytest.mark.parametrize("q5", [0, np.pi])
def test_wrist_singularity_always_finds_a_split(q5) -> None:
    """Any reachable J4/J6 split is found from any current angles, for both singular
    wrist poses (straight, and folded back with the limits opened)."""
    q_min, q_max = ARM.q_min.copy(), ARM.q_max.copy()
    q_min[4], q_max[4] = -np.pi, np.pi
    arm = replace(ARM, q_min=q_min, q_max=q_max)
    rng = np.random.default_rng(0)
    for _ in range(200):
        q, q_now = rng.uniform(q_min, q_max, (2, 6))
        q[4] = q5
        pose = forward(arm, q)
        sols = inverse(arm, pose, q_current=q_now)
        for s in sols:
            assert_allclose(forward(arm, s), pose, atol=1e-7)
        assert any(np.allclose(s[:3], q[:3], atol=1e-6) for s in sols)


def test_solution_exactly_at_a_limit_is_kept() -> None:
    """Regression: rounding put J1 = 150 deg ~1e-16 past its limit, so a third of these
    poses came back unreachable or in another arm shape."""
    rng = np.random.default_rng(1)
    for _ in range(200):
        q = rng.uniform(ARM.q_min, ARM.q_max)
        q[0] = ARM.q_max[0]
        best = inverse(ARM, forward(ARM, q), q_current=q)[0]
        assert_allclose(best, q, atol=1e-6)
        assert np.all(best <= ARM.q_max)


def test_out_of_reach_raises() -> None:
    """A target past L2 + L3 + L_tool has no solution."""
    pose = np.eye(4)
    pose[:3, 3] = [1.0, 0, 0.16]
    with pytest.raises(UnreachableError):
        inverse(ARM, pose)


def test_wrist_inside_offset_cylinder_raises() -> None:
    """The wrist centre can't come closer to the base axis than the side offset."""
    pose = np.eye(4)
    pose[:3, 3] = [OLD_ARM.tool, 0, 0.30]  # wrist centre on the base axis
    with pytest.raises(UnreachableError, match="side-offset"):
        inverse(OLD_ARM, pose)


def test_joint_limits_filter_solutions() -> None:
    """A reachable pose whose every solution breaks a limit raises."""
    arm = replace(ARM, q_min=np.full(6, -5 * DEG), q_max=np.full(6, 5 * DEG))
    pose = forward(ARM, np.array([90, 0, 0, 0, 0, 0]) * DEG)
    with pytest.raises(UnreachableError):
        inverse(arm, pose)


# Exact workspace boundaries, where float rounding used to make IK raise (maiev-review).
_R0_Q3 = (
    np.degrees(np.arccos(-ARM.upper_arm * 0.5 / ARM.forearm)) - 60
)  # wrist centre right above shoulder


@pytest.mark.parametrize(
    "q_deg",
    [
        [0, 0, 0, 0, 0, 0],  # home pose, full stretch (q3 = 0)
        [40, 30, 0, 10, 20, 30],  # full stretch, other directions
        [-120, -60, 0, 0, 0, 0],
        [0, 90, 0, 0, 0, 0],  # straight up: full stretch and r = 0 at once
        [30, 20, 180, 0, 30, 0],  # fully folded (q3 = 180)
        [70, 60, _R0_Q3, 0, 0, 0],  # r = 0: wrist centre on the offset cylinder
        [10, 20, -30, 40, 180, 50],  # wrist flipped right over (q5 = 180)
    ],
)
def test_round_trip_at_boundaries(q_deg) -> None:
    """Poses exactly on a workspace boundary are still solved."""
    pose = forward(WIDE, np.radians(q_deg))
    for s in inverse(WIDE, pose):
        assert_allclose(forward(WIDE, s), pose, atol=1e-7)


def test_roll_is_right_handed() -> None:
    """q4 = +90 deg rolls the forearm right-hand about +X: a tool pitched up 45 deg
    (q5 = +45) then points towards -Y. Round trips can't catch a flipped roll sign."""
    pose = forward(ARM, np.radians([0, 0, 0, 90, 45, 0]))
    assert_allclose(pose[:3, 0], [np.sqrt(0.5), -np.sqrt(0.5), 0], atol=ATOL)


def test_closest_solution_does_not_cross_180() -> None:
    """From J4 = 170 deg, a target at J4 = -179 deg is a 349 deg roll the joint can't
    take through +-180; the wrist-flip solution (J4 = 1 deg) is the shorter real move."""
    q_now = np.radians([0, 30, -40, 170, 5, 90])
    pose = forward(ARM, np.radians([0, 30, -40, -179, 20, 0]))
    assert_allclose(
        np.degrees(inverse(WIDE, pose, q_current=q_now)[0][3]), 1, atol=1e-6
    )


@pytest.mark.parametrize(
    "limits",
    [
        "min_deg = [-150, -180, -180, -180, -180]\nmax_deg = [150, 180, 180, 180, 180]",
        "min_deg = [10, 0, 0, 0, 0, 0]\nmax_deg = [10, 1, 1, 1, 1, 1]",
        "min_deg = [-200, 0, 0, 0, 0, 0]\nmax_deg = [10, 1, 1, 1, 1, 1]",
        # Within +-180 but inside the seam margin: J4 at 176 deg could read as -184.
        "min_deg = [-150, -175, -175, -175, -175, -175]\nmax_deg = [150, 175, 175, 176, 175, 175]",
    ],
)
def test_load_arm_rejects_bad_limits(tmp_path, limits) -> None:
    """Too few values, min >= max, or a limit within SEAM_MARGIN_DEG of +-180 deg fail
    at load, not later."""
    cfg = tmp_path / "arm.toml"
    geometry = "\n".join(
        f"{k} = 0.1"
        for k in ["shoulder_height", "upper_arm", "forearm", "tool", "side_offset"]
    )
    cfg.write_text(f"[geometry]\n{geometry}\n[limits]\n{limits}\n")
    with pytest.raises(ValueError):
        load_arm(cfg)


@pytest.mark.parametrize("arm", [ARM, OLD_ARM])
def test_jacobian_matches_numeric_derivative(arm) -> None:
    """Every column equals the measured change of the pose per rad of that joint."""
    rng = np.random.default_rng(0)
    h = 1e-6
    for q in rng.uniform(arm.q_min, arm.q_max, (30, 6)):
        rot = forward(arm, q)[:3, :3]
        for i, d in enumerate(np.eye(6) * h):
            slope = (forward(arm, q + d) - forward(arm, q - d)) / (2 * h)
            w = slope[:3, :3] @ rot.T  # skew matrix of the angular velocity
            expected = [*slope[:3, 3], w[2, 1], w[0, 2], w[1, 0]]
            assert_allclose(jacobian(arm, q)[:, i], expected, atol=1e-8)


def test_largest_step_names_the_joint() -> None:
    """Picks the joint with the biggest move, using plain (unwrapped) differences."""
    j, step = largest_step(
        np.radians([0, 0, 0, 0, 179, 0]), np.radians([0, 5, 0, 0, -179, 0])
    )
    assert j == 4
    assert_allclose(np.degrees(step), 358)


def test_config_limits_keep_the_wrap_seam_unreachable() -> None:
    """Every configured limit sits at least SEAM_MARGIN_DEG inside +-180 deg, so neither
    an IK solution nor an encoder reading can land on the wrong side of the seam."""
    edge = np.radians(180 - SEAM_MARGIN_DEG)
    assert np.all(ARM.q_min >= -edge) and np.all(ARM.q_max <= edge)
