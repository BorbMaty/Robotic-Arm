"""Forward and inverse kinematics of the 6-DOF arm (spherical wrist, side offset).

Joint convention (matches hardware/arm/README.md, "Frame and parameters"):
- q1: base yaw about world +Z, counter-clockwise seen from above.
- q2: upper arm angle from horizontal; q3: forearm relative to the upper arm;
  q5: tool relative to the forearm. Positive lifts the link.
- q4, q6: right-hand roll about the forearm and tool axes.
All zeros = arm straight out along +X. Angles in radians, lengths in metres.

The model is the PUMA 560 layout: a planar shoulder/elbow pair shifted sideways by
`side_offset`, followed by a wrist whose three axes meet at the wrist centre. That makes
the inverse kinematics closed-form (Pieper's method, Craig, *Introduction to Robotics*,
3rd ed., sec. 4.6-4.7): q1-q3 place the wrist centre, q4-q6 set the orientation.
"""

from dataclasses import dataclass
from itertools import product
from pathlib import Path

import numpy as np

from robotic_arm.config import DEFAULT_CONFIG, read_section, six

# Every joint limit stays this far inside +-180 deg. Why: angles are wrapped to (-180, 180]
# (IK solutions and the AS5600 readings alike), so a joint near the +-180 seam would read
# as the far end of its range and be driven a full turn back. The margin keeps the seam in
# a dead zone the joint can't reach, with room for encoder noise (0.09 deg), backlash and
# overshoot (both unknown until M2, so 5 deg is generous).
SEAM_MARGIN_DEG = 5
# Below this |sin q5| the wrist is singular (J4 and J6 line up): only q4 + q6 is defined.
_WRIST_SINGULAR = 1e-9
# Float slack at the workspace boundaries (full stretch, fully folded, wrist centre right
# above the shoulder) and at the joint limits: rounding puts exactly reachable poses
# ~1e-16 past them.
_EPS = 1e-9


class UnreachableError(ValueError):
    """The target pose is outside the workspace or every solution breaks a joint limit."""


@dataclass(frozen=True)
class Arm:
    """Arm geometry (m), soft joint limits (rad, one entry per joint J1..J6) and the lowest
    height (m) the arm may move through."""

    shoulder_height: float
    upper_arm: float
    forearm: float
    tool: float
    side_offset: float
    q_min: np.ndarray
    q_max: np.ndarray
    min_height: float


def load_arm(path: Path = DEFAULT_CONFIG) -> Arm:
    """Read the arm geometry and joint limits from a TOML config.

    Args:
        path: config file, `config/arm.toml` in the repo by default.
    Returns:
        The arm, with limits converted from degrees to radians.
    Raises:
        FileNotFoundError, tomllib.TOMLDecodeError, KeyError: missing file or section.
        ValueError: limits are not six min < max pairs within +-(180 - SEAM_MARGIN_DEG).
    """
    lim = read_section(path, "limits")
    q_min = np.radians(six(lim["min_deg"], "min_deg", path))
    q_max = np.radians(six(lim["max_deg"], "max_deg", path))
    edge = np.radians(180 - SEAM_MARGIN_DEG)
    if np.any(q_min >= q_max) or np.any(q_min < -edge) or np.any(q_max > edge):
        raise ValueError(
            f"{path}: each limit needs -{180 - SEAM_MARGIN_DEG} <= min_deg < max_deg"
            f" <= {180 - SEAM_MARGIN_DEG}"
        )
    return Arm(
        **read_section(path, "geometry"),
        q_min=q_min,
        q_max=q_max,
        min_height=float(lim["min_height"]),
    )


def rot_x(a: float) -> np.ndarray:
    """Rotation matrix about X by `a` rad."""
    c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def rot_y(a: float) -> np.ndarray:
    """Rotation matrix about Y by `a` rad."""
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rot_z(a: float) -> np.ndarray:
    """Rotation matrix about Z by `a` rad."""
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def wrap(q: np.ndarray) -> np.ndarray:
    """Wrap angles to (-pi, pi]."""
    return np.pi - np.mod(np.pi - q, 2 * np.pi)


def _chain(arm: Arm, q) -> tuple[np.ndarray, np.ndarray]:
    """Joint positions and tool rotation for joint angles `q` (the shared FK maths).

    Returns:
        points: 6x3 array, m: base origin, shoulder on the base axis, shoulder on the arm
            plane (side offset), elbow, wrist centre, grip point.
        rot: 3x3 tool rotation (tool X axis = approach direction).
    """
    q1, q2, q3, q4, q5, q6 = q
    # A lift is a rotation about -Y: it turns the link's +X towards +Z.
    r_arm = rot_z(q1) @ rot_y(-(q2 + q3))
    rot = r_arm @ rot_x(q4) @ rot_y(-q5) @ rot_x(q6)
    # Points in the arm plane before the base yaw, then all rotated by q1 at once.
    shoulder = np.array([0, arm.side_offset, arm.shoulder_height])
    elbow = shoulder + arm.upper_arm * np.array([np.cos(q2), 0, np.sin(q2)])
    wrist = elbow + arm.forearm * np.array([np.cos(q2 + q3), 0, np.sin(q2 + q3)])
    local = np.array([[0, 0, 0], [0, 0, arm.shoulder_height], shoulder, elbow, wrist])
    points = local @ rot_z(q1).T
    tip = points[-1] + arm.tool * rot[:, 0]
    return np.vstack([points, tip]), rot


def link_points(arm: Arm, q) -> np.ndarray:
    """Positions of the arm's joints for drawing it (see `_chain` for the order), m."""
    return _chain(arm, q)[0]


def forward(arm: Arm, q) -> np.ndarray:
    """Pose of the grip point for joint angles `q`.

    Args:
        arm: geometry.
        q: six joint angles, rad.
    Returns:
        4x4 homogeneous transform: rotation (tool X axis = approach direction) and
        position (m) in the base frame.
    """
    points, rot = _chain(arm, q)
    pose = np.eye(4)
    pose[:3, :3] = rot
    pose[:3, 3] = points[-1]
    return pose


def joint_axes(arm: Arm, q) -> tuple[np.ndarray, np.ndarray]:
    """Where each joint turns and about which direction, base frame.

    Returns:
        pivots: 6x3, m, a point on each axis (J1: base origin, not the offset shoulder).
        axes: 6x3 unit vectors; a right-hand turn about them is +q.
    """
    q1, q2, q3, q4, q5, _ = q
    r1 = rot_z(q1)
    r3 = r1 @ rot_y(-(q2 + q3))
    r4 = r3 @ rot_x(q4)
    r5 = r4 @ rot_y(-q5)
    # J2, J3 and J5 lift about their link's -Y; J4 and J6 roll about +X.
    axes = np.array([[0, 0, 1], -r1[:, 1], -r1[:, 1], r3[:, 0], -r4[:, 1], r5[:, 0]])
    return link_points(arm, q)[[1, 2, 3, 4, 4, 4]], axes


def jacobian(arm: Arm, q) -> np.ndarray:
    """Geometric Jacobian of the grip point (Craig ch. 5): [v; w] = J @ dq/dt.

    Column i is [a_i x (p - p_i); a_i] for a joint turning about axis a_i through p_i.
    Its transpose turns a force at the grip point into joint torques: tau = J^T @ F.

    Args:
        arm: geometry.
        q: six joint angles, rad.
    Returns:
        6x6: rows 0-2 velocity (m/rad), rows 3-5 angular velocity (rad/rad), base frame.
    """
    pivots, axes = joint_axes(arm, q)
    tip = link_points(arm, q)[-1]
    return np.vstack([np.cross(axes, tip - pivots).T, axes.T])


def _wrist_solutions(
    m: np.ndarray, q4_hint: float, q6_limits: tuple[float, float]
) -> list[tuple[float, float, float]]:
    """Solve Rx(q4) Ry(-q5) Rx(q6) = m for the two wrist branches (flip / no flip).

    Expanding the product with b = -q5 gives m[0,0] = cos b, m[0,1:] = sin b (sin q6,
    cos q6), m[1:,0] = sin b (sin q4, -cos q4); the sign of sin b picks the branch.
    In the singular case (sin b ~ 0) only q4 + q6 (or q4 - q6) is defined, so q4 keeps
    `q4_hint` and q6 takes the rest. That can push q6 past its limit, so the splits with q6
    at either limit (q4 takes the rest) are returned too: if any split fits the limits,
    one of these three does.
    """
    sb = np.hypot(m[0, 1], m[0, 2])
    if sb < _WRIST_SINGULAR:
        # b = 0: m = Rx(q4 + q6). b = pi: m[1,1] = cos(q4 - q6), m[2,1] = sin(q4 - q6).
        # Both are total = q4 + s * q6.
        s, q5 = (1, 0.0) if m[0, 0] > 0 else (-1, -np.pi)
        total = np.arctan2(m[2, 1], m[1, 1])
        return [
            (q4_hint, q5, s * (total - q4_hint)),
            *((total - s * q6, q5, q6) for q6 in q6_limits),
        ]
    sols = []
    for s in (1.0, -1.0):
        b = np.arctan2(s * sb, m[0, 0])
        q4 = np.arctan2(s * m[1, 0], -s * m[2, 0])
        q6 = np.arctan2(s * m[0, 1], s * m[0, 2])
        sols.append((q4, -b, q6))
    return sols


def inverse(arm: Arm, pose: np.ndarray, q_current=None) -> list[np.ndarray]:
    """All joint solutions that reach `pose`, inside the soft limits.

    Args:
        arm: geometry and limits.
        pose: 4x4 target transform of the grip point (as returned by `forward`).
        q_current: present joint angles, rad. Solutions are sorted by distance from it
            (closest first, the one to move to) and it sets q4 at a wrist singularity.
            Defaults to all zeros.
    Returns:
        Up to 8 solutions (12 at a wrist singularity, see `_wrist_solutions`) (shoulder left/right x elbow up/down x wrist flip), each six
        angles in rad wrapped to (-pi, pi]. At a boundary (full stretch, wrist centre
        above the shoulder) some branches coincide, so the list can hold duplicates.
    Raises:
        UnreachableError: the pose is out of reach or every solution breaks a limit.
    """
    q_ref = np.zeros(6) if q_current is None else np.asarray(q_current, dtype=float)
    rot, p = pose[:3, :3], pose[:3, 3]
    wc = p - arm.tool * rot[:, 0]  # wrist centre: back off along the approach axis
    d, l2, l3 = arm.side_offset, arm.upper_arm, arm.forearm
    q4_hint = np.clip(q_ref[3], arm.q_min[3], arm.q_max[3])

    # q1: the wrist centre is (r, d) in the rotated base frame, so x^2 + y^2 = r^2 + d^2.
    rho2 = wc[0] ** 2 + wc[1] ** 2
    if rho2 < d**2 - _EPS**2:
        raise UnreachableError("wrist centre is inside the side-offset cylinder")
    h = wc[2] - arm.shoulder_height

    sols = []
    for r_sign, elbow_sign in product((1.0, -1.0), (1.0, -1.0)):
        r = r_sign * np.sqrt(
            max(rho2 - d**2, 0.0)
        )  # negative r: reaching over the back
        q1 = np.arctan2(wc[1], wc[0]) - np.arctan2(d, r)
        # q2, q3: two-link planar arm, law of cosines (Craig sec. 4.7).
        c3 = (r**2 + h**2 - l2**2 - l3**2) / (2 * l2 * l3)
        if abs(c3) > 1 + _EPS:
            continue
        q3 = elbow_sign * np.arccos(np.clip(c3, -1.0, 1.0))
        q2 = np.arctan2(h, r) - np.arctan2(l3 * np.sin(q3), l2 + l3 * np.cos(q3))
        # q4-q6 from the rotation left over after the arm.
        m = (rot_z(q1) @ rot_y(-(q2 + q3))).T @ rot
        for q4, q5, q6 in _wrist_solutions(m, q4_hint, (arm.q_min[5], arm.q_max[5])):
            sols.append(wrap(np.array([q1, q2, q3, q4, q5, q6])))

    if not sols:
        raise UnreachableError(
            "wrist centre is out of reach of the upper arm + forearm"
        )
    # _EPS slack, then clip: without it a pose exactly at a limit loses its right solution to
    # rounding, and the arm swings to another branch.
    ok = [
        np.clip(q, arm.q_min, arm.q_max)
        for q in sols
        if np.all(q >= arm.q_min - _EPS) and np.all(q <= arm.q_max + _EPS)
    ]
    if not ok:
        raise UnreachableError("every solution breaks a joint limit")
    # Plain (unwrapped) distance: no joint can pass through +-180 deg (limits are inside
    # it, checked in load_arm), so 179 -> -179 deg is a 358 deg move, not 2 deg.
    return sorted(ok, key=lambda q: float(np.sum(np.abs(q - q_ref))))


def largest_step(q_from, q_to) -> tuple[int, float]:
    """The joint that moves most between two joint vectors, and how far.

    Why: `inverse` returns the nearest solution *inside the limits*, so when the current
    branch hits a limit the result can jump to another branch (a near-full wrist turn).
    Callers compare this step against their own threshold and refuse the move.

    Args:
        q_from, q_to: six joint angles each, rad (unwrapped: a joint can't cross +-180 deg).
    Returns:
        (joint index 0-5, absolute step in rad).
    """
    step = np.abs(np.asarray(q_to, dtype=float) - np.asarray(q_from, dtype=float))
    i = int(np.argmax(step))
    return i, float(step[i])
