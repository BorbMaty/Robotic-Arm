"""Forward and inverse kinematics of the 6-DOF arm (UR type: three parallel lift axes, offset wrist).

Joint convention (hardware/arm/ur/README.md):
- q1: base yaw about world +Z, counter-clockwise seen from above.
- q2, q3, q4: lift of the upper arm from horizontal, of the forearm from the upper arm, of the wrist from the
  forearm. Their axes are parallel; positive lifts.
- q5: turn about the wrist's +Z, across the lift axes; q6: right-hand roll about the tool axis.
All zeros = arm straight out along +X. Angles in radians, lengths in metres.

The three wrist axes don't meet in one point, but J2-J4 are parallel, and that also gives a closed-form inverse
(Pieper's second case; Craig, *Introduction to Robotics*, 3rd ed., sec. 4.6): the point where J5 and J6 meet stays in
a vertical plane beside the base axis, which gives q1. The tool direction then gives q5, q6 and the sum q2 + q3 + q4,
and what is left is a flat two-link arm.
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
# Below this |cos q5| the wrist is singular (J6 parallel to J4): only the sum or difference of their angles is defined.
_WRIST_SINGULAR = 1e-9
# Float slack at the workspace boundaries (full stretch, fully folded, wrist on the
# offset cylinder) and at the joint limits: rounding puts exactly reachable poses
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
    wrist_side: float  # J5 axis from the arm plane, + = left
    wrist_rise: float  # J6 axis above the J4 axis, along J5
    tool: float  # J5 axis to grip point
    q_min: np.ndarray
    q_max: np.ndarray
    min_height: float

    @property
    def reach(self) -> float:
        """No grip point is farther than this from the shoulder in any direction, m: all lengths end to end."""
        wrist = self.wrist_rise + abs(self.wrist_side)
        return self.upper_arm + self.forearm + wrist + self.tool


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


def link_frames(arm: Arm, q) -> tuple[np.ndarray, np.ndarray]:
    """Frame of the link after each joint, the shared FK maths.

    At the zero pose every frame is parallel to the base frame. Origins: links 1 and 2 at the shoulder, link 3 at the
    elbow, link 4 on the J4 axis in the arm plane, link 5 on the J5 axis at the height of the J4 axis, link 6 where the
    J5 and J6 axes meet. Each origin lies on the axis of its joint.

    Returns:
        rots: 6x3x3 rotations, link to base.
        origins: 6x3, m, base frame.
    """
    q1, q2, q3, q4, q5, q6 = q
    # J2, J3 and J4 lift: a rotation about -Y turns the link's +X towards +Z.
    r1 = rot_z(q1)
    r2 = r1 @ rot_y(-q2)
    r3 = r1 @ rot_y(-(q2 + q3))
    r4 = r1 @ rot_y(-(q2 + q3 + q4))
    r5 = r4 @ rot_z(q5)
    shoulder = np.array([0, 0, arm.shoulder_height])
    elbow = shoulder + arm.upper_arm * r2[:, 0]
    wrist = elbow + arm.forearm * r3[:, 0]
    j5 = wrist + arm.wrist_side * r4[:, 1]
    j6 = j5 + arm.wrist_rise * r4[:, 2]
    rots = np.array([r1, r2, r3, r4, r5, r5 @ rot_x(q6)])
    return rots, np.array([shoulder, shoulder, elbow, wrist, j5, j6])


def link_points(arm: Arm, q) -> np.ndarray:
    """The arm as a line to draw, 7x3, m: base origin, shoulder, elbow, J4, J5, J6, grip point.

    The upper arm of the real arm runs beside this line; both turn about the same axes."""
    rots, origins = link_frames(arm, q)
    return np.vstack([np.zeros(3), origins[1:], origins[5] + arm.tool * rots[5, :, 0]])


def forward(arm: Arm, q) -> np.ndarray:
    """Pose of the grip point for joint angles `q`.

    Args:
        arm: geometry.
        q: six joint angles, rad.
    Returns:
        4x4 homogeneous transform: rotation (tool X axis = approach direction) and
        position (m) in the base frame.
    """
    rots, origins = link_frames(arm, q)
    pose = np.eye(4)
    pose[:3, :3] = rots[5]
    pose[:3, 3] = origins[5] + arm.tool * rots[5, :, 0]
    return pose


def joint_axes(arm: Arm, q) -> tuple[np.ndarray, np.ndarray]:
    """Where each joint turns and about which direction, base frame.

    Returns:
        pivots: 6x3, m, a point on each axis.
        axes: 6x3 unit vectors; a right-hand turn about them is +q.
    """
    rots, origins = link_frames(arm, q)
    side, up, ahead = rots[0, :, 1], rots[3, :, 2], rots[4, :, 0]
    return origins, np.array([[0, 0, 1], -side, -side, -side, up, ahead])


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
    tip = forward(arm, q)[:3, 3]
    return np.vstack([np.cross(axes, tip - pivots).T, axes.T])


def _wrist_solutions(
    m: np.ndarray, tilt_hint: float, q6_limits: tuple[float, float]
) -> list[tuple[float, float, float]]:
    """Solve Ry(-tilt) Rz(q5) Rx(q6) = m for the two wrist branches; tilt = q2 + q3 + q4.

    Expanding the product gives m[1] = (sin q5, cos q5 cos q6, -cos q5 sin q6) and
    m[:, 0] = (cos tilt cos q5, sin q5, sin tilt cos q5); the sign of cos q5 picks the branch.
    In the singular case (q5 = +-90 deg, J6 parallel to J4) only tilt - q6 or tilt + q6 is defined. The tilt is then
    free, but it moves the wrist, so not every choice is in reach: the present tilt and those with q6 at a limit are
    returned, then one every 10 deg.
    shortcut: a singular pose whose only reachable tilts lie between two of these is reported as out of reach.
    """
    c5 = np.hypot(m[1, 1], m[1, 2])
    if c5 < _WRIST_SINGULAR:
        # s = sin q5 = +-1: tilt - s * q6 = total.
        s = np.sign(m[1, 0])
        total = np.arctan2(-m[2, 1] * s, -m[0, 1] * s)
        tilts = [tilt_hint, *(total + s * q6 for q6 in q6_limits)]
        tilts += list(tilt_hint + np.radians(np.arange(10, 360, 10)))
        return [(tilt, s * np.pi / 2, s * (tilt - total)) for tilt in tilts]
    return [
        (
            np.arctan2(s * m[2, 0], s * m[0, 0]),
            np.arctan2(m[1, 0], s * c5),
            np.arctan2(-s * m[1, 2], s * m[1, 1]),
        )
        for s in (1.0, -1.0)
    ]


def inverse(arm: Arm, pose: np.ndarray, q_current=None) -> list[np.ndarray]:
    """All joint solutions that reach `pose`, inside the soft limits.

    Args:
        arm: geometry and limits.
        pose: 4x4 target transform of the grip point (as returned by `forward`).
        q_current: present joint angles, rad. Solutions are sorted by distance from it
            (closest first, the one to move to) and it sets the tilt at a wrist singularity.
            Defaults to all zeros.
    Returns:
        Up to 8 solutions (shoulder left/right x wrist flip x elbow up/down; more at a wrist singularity, see
        `_wrist_solutions`), each six angles in rad wrapped to (-pi, pi]. At a boundary (full stretch, J6 above the
        base axis) some branches coincide, so the list can hold duplicates.
    Raises:
        UnreachableError: the pose is out of reach or every solution breaks a limit.
    """
    q_ref = np.zeros(6) if q_current is None else np.asarray(q_current, dtype=float)
    rot, p = pose[:3, :3], pose[:3, 3]
    j6 = (
        p - arm.tool * rot[:, 0]
    )  # where J5 and J6 meet: back off along the approach axis
    d, l2, l3 = arm.wrist_side, arm.upper_arm, arm.forearm

    # q1: J2-J4 move this point only inside a vertical plane at the distance d from the base axis, so it is (r, d) in
    # the rotated base frame and x^2 + y^2 = r^2 + d^2.
    rho2 = j6[0] ** 2 + j6[1] ** 2
    if rho2 < d**2 - _EPS**2:
        raise UnreachableError("the wrist is inside the side-offset cylinder")

    sols = []
    for r_sign in (1.0, -1.0):  # negative r: reaching over the back
        r = r_sign * np.sqrt(max(rho2 - d**2, 0.0))
        q1 = np.arctan2(j6[1], j6[0]) - np.arctan2(d, r)
        wrists = _wrist_solutions(
            rot_z(q1).T @ rot, float(np.sum(q_ref[1:4])), (arm.q_min[5], arm.q_max[5])
        )
        for (tilt, q5, q6), elbow_sign in product(wrists, (1.0, -1.0)):
            # Back from J6 to the J4 axis: (x, z) from the shoulder, in the arm plane.
            x = r + arm.wrist_rise * np.sin(tilt)
            z = j6[2] - arm.shoulder_height - arm.wrist_rise * np.cos(tilt)
            # q2, q3: two-link planar arm, law of cosines (Craig sec. 4.7).
            c3 = (x**2 + z**2 - l2**2 - l3**2) / (2 * l2 * l3)
            if abs(c3) > 1 + _EPS:
                continue
            q3 = elbow_sign * np.arccos(np.clip(c3, -1.0, 1.0))
            q2 = np.arctan2(z, x) - np.arctan2(l3 * np.sin(q3), l2 + l3 * np.cos(q3))
            sols.append(wrap(np.array([q1, q2, q3, tilt - q2 - q3, q5, q6])))

    if not sols:
        raise UnreachableError("the wrist is out of reach of the upper arm + forearm")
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
