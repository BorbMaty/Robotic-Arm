"""Tests for robotic_arm.kinematics: known poses from the CAD + FK/IK round trips."""

from dataclasses import replace

import numpy as np
import pytest
from numpy.testing import assert_allclose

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
# From hardware/arm/ur_study/study.py, see test_matches_a_pose_of_the_cad_layout.
TIP = [0.201481, 0.109354, 0.239159]
AHEAD = [-0.104687, 0.824111, -0.55667]
UP = [0.870229, -0.195038, -0.452395]
WIDE = replace(ARM, q_min=np.full(6, -np.pi), q_max=np.full(6, np.pi))


def test_config_loads_si_values() -> None:
    """The config gives lengths in m and limits converted to rad."""
    assert ARM.upper_arm == 0.110 and ARM.wrist_side == -0.0723
    assert_allclose(ARM.q_max[0], 148 * DEG)


def test_zero_pose_points_along_x() -> None:
    """All zeros: tool along +X, 110 + 100 + 86.5 mm out, 72.3 mm to the right, 196 + 60.5 mm high."""
    pose = forward(ARM, np.zeros(6))
    assert_allclose(pose[:3, :3], np.eye(3), atol=ATOL)
    assert_allclose(pose[:3, 3], [0.2965, -0.0723, 0.2565], atol=ATOL)


def test_matches_a_pose_of_the_cad_layout() -> None:
    """Computed with hardware/arm/ur_study/study.py (chain), which was compared with the Inventor assembly: all six
    joints turned, so a wrong axis, sign or order shows."""
    pose = forward(ARM, np.radians([30, 60, -80, -40, 50, 70]))
    assert_allclose(pose[:3, 3], TIP, atol=1e-6)
    assert_allclose(pose[:3, 0], AHEAD, atol=1e-6)
    assert_allclose(pose[:3, 2], UP, atol=1e-6)


def test_base_yaw_turns_the_side_offset_too() -> None:
    """q1 = 90 deg rotates the whole arm, offset included, about +Z."""
    pose = forward(ARM, np.array([90, 0, 0, 0, 0, 0]) * DEG)
    assert_allclose(pose[:3, 3], [0.0723, 0.2965, 0.2565], atol=ATOL)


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


@pytest.mark.parametrize("q5", [90, -90])
def test_wrist_singularity_does_not_move_a_standing_arm(q5) -> None:
    """q5 = +-90 lines up J4 and J6, so many angles give the same pose: IK returns the present ones."""
    q = np.array([10, 60, -80, -30, q5, 15]) * DEG
    assert_allclose(inverse(ARM, forward(ARM, q), q_current=q)[0], q, atol=ATOL)


def test_wrist_singularity_stays_within_the_limits() -> None:
    """Keeping the tilt would push J6 past its limit here: the tilt takes the excess instead of the pose being lost."""
    q = np.radians([0, 60, -80, -10, 90, 100])  # J6 stops at 107
    pose = forward(ARM, q)
    q_now = np.radians([0, 60, -80, 20, 90, 100])
    for s in inverse(ARM, pose, q_current=q_now):
        assert_allclose(forward(ARM, s), pose, atol=ATOL)


@pytest.mark.parametrize("q5", [np.pi / 2, -np.pi / 2])
def test_wrist_singularity_is_solved_from_anywhere(q5) -> None:
    """The tilts tried reach nearly every singular pose from any present angles (one in 200 may fall between two)."""
    rng = np.random.default_rng(0)
    lost = 0
    for _ in range(200):
        q, q_now = rng.uniform(ARM.q_min, ARM.q_max, (2, 6))
        q[4] = q5
        pose = forward(ARM, q)
        try:
            for s in inverse(ARM, pose, q_current=q_now):
                assert_allclose(forward(ARM, s), pose, atol=1e-7)
        except UnreachableError:
            lost += 1
    assert lost <= 1


def test_solution_exactly_at_a_limit_is_kept() -> None:
    """Regression: rounding put J1 at its limit ~1e-16 past its limit, so a third of these
    poses came back unreachable or in another arm shape."""
    rng = np.random.default_rng(1)
    for _ in range(200):
        q = rng.uniform(ARM.q_min, ARM.q_max)
        q[0] = ARM.q_max[0]
        best = inverse(ARM, forward(ARM, q), q_current=q)[0]
        assert_allclose(best, q, atol=1e-6)
        assert np.all(best <= ARM.q_max)


def test_out_of_reach_raises() -> None:
    """A target past the full stretch has no solution."""
    pose = np.eye(4)
    pose[:3, 3] = [1.0, 0, 0.16]
    with pytest.raises(UnreachableError):
        inverse(ARM, pose)


def test_wrist_inside_offset_cylinder_raises() -> None:
    """The J5 axis can't come closer to the base axis than the side offset."""
    pose = np.eye(4)
    pose[:3, 3] = [ARM.tool, 0, 0.30]  # J5 on the base axis
    with pytest.raises(UnreachableError, match="side-offset"):
        inverse(ARM, pose)


def test_joint_limits_filter_solutions() -> None:
    """A reachable pose whose every solution breaks a limit raises."""
    arm = replace(ARM, q_min=np.full(6, -5 * DEG), q_max=np.full(6, 5 * DEG))
    pose = forward(ARM, np.array([90, 0, 0, 0, 0, 0]) * DEG)
    with pytest.raises(UnreachableError):
        inverse(arm, pose)


# Exact workspace boundaries, where float rounding used to make IK raise (maiev-review).
@pytest.mark.parametrize(
    "q_deg",
    [
        [0, 0, 0, 0, 0, 0],  # home pose, full stretch (q3 = 0)
        [40, 30, 0, 10, 20, 30],  # full stretch, other directions
        [-120, -60, 0, 0, 0, 0],
        [0, 90, 0, 0, 0, 0],  # J5 axis beside the base axis: on the offset cylinder
        [30, 20, 170, 0, 30, 0],  # nearly folded
        [10, 20, -30, 40, 90, 50],  # J6 parallel to J4
        [10, 20, -30, 40, 180, 50],  # wrist flipped right over (q5 = 180)
    ],
)
def test_round_trip_at_boundaries(q_deg) -> None:
    """Poses exactly on a workspace boundary are still solved."""
    pose = forward(WIDE, np.radians(q_deg))
    for s in inverse(WIDE, pose):
        assert_allclose(forward(WIDE, s), pose, atol=1e-7)


def test_wrist_turns_are_right_handed() -> None:
    """q5 = +90 deg points the tool to the left (+Y), and q6 = +90 deg then turns its left side up.
    Round trips can't catch a flipped sign."""
    pose = forward(ARM, np.radians([0, 0, 0, 0, 90, 90]))
    assert_allclose(pose[:3, 0], [0, 1, 0], atol=ATOL)
    assert_allclose(pose[:3, 1], [0, 0, 1], atol=ATOL)


def test_solutions_are_sorted_by_real_travel() -> None:
    """No joint passes +-180 deg, so from J6 = 170 a target at -179 costs 349 deg, not 11."""
    q_now = np.radians([0, 30, -60, 20, 95, 170])
    pose = forward(ARM, np.radians([0, 30, -60, 20, 85, -179]))
    travel = [np.abs(q - q_now).sum() for q in inverse(WIDE, pose, q_current=q_now)]
    assert travel == sorted(travel)
    assert_allclose(np.degrees(travel[0]), 359, atol=1e-6)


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
        for k in [
            "shoulder_height",
            "upper_arm",
            "forearm",
            "wrist_side",
            "wrist_rise",
            "tool",
        ]
    )
    cfg.write_text(f"[geometry]\n{geometry}\n[limits]\n{limits}\n")
    with pytest.raises(ValueError):
        load_arm(cfg)


def test_jacobian_matches_numeric_derivative() -> None:
    """Every column equals the measured change of the pose per rad of that joint."""
    rng = np.random.default_rng(0)
    h = 1e-6
    for q in rng.uniform(ARM.q_min, ARM.q_max, (30, 6)):
        rot = forward(ARM, q)[:3, :3]
        for i, d in enumerate(np.eye(6) * h):
            slope = (forward(ARM, q + d) - forward(ARM, q - d)) / (2 * h)
            w = slope[:3, :3] @ rot.T  # skew matrix of the angular velocity
            expected = [*slope[:3, 3], w[2, 1], w[0, 2], w[1, 0]]
            assert_allclose(jacobian(ARM, q)[:, i], expected, atol=1e-8)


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
