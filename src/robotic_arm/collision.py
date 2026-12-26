"""Collision check: how much room is left between the arm, the base box, the display and the floor.

The CAD parts are wrapped in cylinders and boxes (`config/collision.toml`). Points spread over the surface of each
body are measured against the bodies of the other links; the smallest distance is the clearance.
"""

import tomllib
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from robotic_arm.config import DEFAULT_CONFIG
from robotic_arm.kinematics import Arm, link_frames

BODIES = DEFAULT_CONFIG.with_name("collision.toml")
MOVING = ("J1", "J2", "J3", "J4", "J5", "J6")  # the link after each joint
# Which groups can meet. Neighbours share a joint; the joint limits in config/arm.toml keep them apart. The shoulder
# (J1) turns above the box at a fixed height.
FIXED = ("J0", "Box", "Display")
PAIRS = {
    "J2": FIXED,
    "J3": (*FIXED, "J1"),
    "J4": (*FIXED, "J1", "J2"),
    "J5": (*FIXED, "J1", "J2", "J3"),
    "J6": (*FIXED, "J1", "J2", "J3", "J4"),
}
WRIST = ("J5", "J3")  # these two pass each other closely by design (wrist_margin_mm)
# Longest way any part may move between two checks of a path. The middle is at most half of it from a checked pose.
PATH_STEP_M = 0.012
# No part is farther than this from the axis of the joint, m: turns joint angles into the longest way moved.
LEVER_M = np.array([0.40, 0.385, 0.275, 0.17, 0.125, 0.075])
SPACING_M = 0.008  # between surface points; an edge can slip between two of them by less than half of this


@dataclass(frozen=True)
class Group:
    """Bodies that move together, in the frame of their joint, m."""

    cylinders: np.ndarray  # (n, 7): axis start, axis end, radius
    boxes: np.ndarray  # (n, 6): min and max corner
    points: np.ndarray  # (m, 3): spread over all surfaces
    centre: (
        np.ndarray
    )  # sphere around all points: far groups are skipped without measuring
    radius: float

    def distance(self, p: np.ndarray) -> np.ndarray:
        """Distance of each point (k, 3) to the nearest body, m; negative inside."""
        best = np.full(len(p), np.inf)
        for c in self.cylinders:
            axis = c[3:6] - c[:3]
            length = np.linalg.norm(axis)
            along = (p - c[:3]) @ (axis / length)
            radial = np.linalg.norm(p - c[:3] - np.outer(along, axis / length), axis=1)
            outside = np.stack([radial - c[6], np.maximum(-along, along - length)], 1)
            best = np.minimum(best, _signed(outside))
        for b in self.boxes:
            best = np.minimum(best, _signed(np.maximum(b[:3] - p, p - b[3:])))
        return best


@dataclass(frozen=True)
class Clearance:
    """The tightest place of one pose."""

    distance_m: float  # negative: the bodies overlap; stretched for the WRIST pair
    a: str  # moving group, a key of PAIRS
    b: str  # what it is close to: a group or "Floor"


def too_close(c: Clearance) -> str:
    """Message for the screen."""
    return f"too close: {c.a} and {c.b}"


def _signed(outside: np.ndarray) -> np.ndarray:
    """Distance from the overshoot per direction (k, n): positive outside a body, negative inside."""
    return np.linalg.norm(np.maximum(outside, 0), axis=1) + np.minimum(
        outside.max(1), 0
    )


def _surface(cylinders: np.ndarray, boxes: np.ndarray) -> np.ndarray:
    """Points at most SPACING_M apart on box edges and round surfaces.

    Flat faces need none: whatever touches the inside of a face does so with its own edge, corner or round side.
    """

    def steps(length: float) -> np.ndarray:
        """0 to 1, close enough for `length`."""
        return np.linspace(0, 1, int(np.ceil(length / SPACING_M)) + 1)

    found = []
    for c in cylinders:
        axis = c[3:6] - c[:3]
        u = np.cross(axis, np.eye(3)[np.argmin(np.abs(axis))])
        u /= np.linalg.norm(u)
        v = np.cross(axis / np.linalg.norm(axis), u)
        turn = 2 * np.pi * steps(2 * np.pi * c[6])[:-1]
        ring = np.outer(np.cos(turn), u) + np.outer(np.sin(turn), v)
        found += [c[:3] + t * axis + c[6] * ring for t in steps(np.linalg.norm(axis))]
    for b in boxes:
        size = b[3:] - b[:3]
        grid = np.stack(np.meshgrid(*map(steps, size), indexing="ij"), -1).reshape(
            -1, 3
        )
        found.append(
            b[:3] + size * grid[np.sum((grid == 0) | (grid == 1), axis=1) >= 2]
        )
    return np.concatenate(found)


class Bodies:
    """All bodies of `config/collision.toml`.

    Args:
        arm: geometry, for the position of the joints.
        path: config file, lengths in mm.
    Raises:
        FileNotFoundError, KeyError, ValueError: missing or malformed file.
    """

    def __init__(self, arm: Arm, path: Path = BODIES) -> None:
        with path.open("rb") as f:
            data = tomllib.load(f)
        self._arm = arm
        self.margin_m = data.pop("margin_mm") / 1000
        # The distance of the WRIST pair is stretched by this, so that one margin fits every pair.
        self._wrist_scale = self.margin_m * 1000 / data.pop("wrist_margin_mm")
        self.groups: dict[str, Group] = {}
        for name in (*FIXED, *MOVING):
            cylinders = (
                np.array(data[name].get("cylinders", []), float).reshape(-1, 7) / 1000
            )
            boxes = np.array(data[name].get("boxes", []), float).reshape(-1, 6) / 1000
            if not np.all(boxes[:, 3:] > boxes[:, :3]) or not np.all(
                cylinders[:, 6] > 0
            ):
                raise ValueError(f"{path}: {name} has a body without volume")
            points = _surface(cylinders, boxes)
            centre = (points.min(0) + points.max(0)) / 2
            radius = float(np.linalg.norm(points - centre, axis=1).max())
            self.groups[name] = Group(cylinders, boxes, points, centre, radius)

    def frames(self, q) -> dict[str, tuple[np.ndarray, np.ndarray]]:
        """Rotation and origin (m, base frame) of every group for joint angles `q` (rad)."""
        rots, origins = link_frames(self._arm, q)
        still = (np.eye(3), np.array([0, 0, self._arm.shoulder_height]))
        return dict.fromkeys(FIXED, still) | dict(
            zip(MOVING, zip(rots, origins), strict=True)
        )

    def clearance(self, q) -> Clearance:
        """The tightest place of the pose `q` (rad)."""
        frames = self.frames(q)
        middle = {n: r @ self.groups[n].centre + o for n, (r, o) in frames.items()}
        best = Clearance(np.inf, "", "")
        for a in PAIRS:
            r, o = frames[a]
            # The floor needs no margin: the fingers have to get down to things lying on it.
            floor = float((self.groups[a].points @ r[2]).min() + o[2]) + self.margin_m
            if floor < best.distance_m:
                best = Clearance(floor, a, "Floor")
        # Closest spheres first: soon the rest is farther than what was found and needs no measuring.
        gaps = [
            (
                self._scale(a, b)
                * (
                    np.linalg.norm(middle[a] - middle[b])
                    - self.groups[a].radius
                    - self.groups[b].radius
                ),
                a,
                b,
            )
            for a, others in PAIRS.items()
            for b in others
        ]
        for gap, a, b in sorted(gaps):
            if gap >= best.distance_m:
                break
            # Both ways: a corner of either one can be what touches the other.
            scale = self._scale(a, b)
            for one, other in ((a, b), (b, a)):
                found = scale * self._nearest(
                    one, other, frames, best.distance_m / scale
                )
                if found < best.distance_m:
                    best = Clearance(found, a, b)
        return best

    def check_path(self, q_from, q_to) -> None:
        """Check the straight joint-space move from `q_from` to `q_to` (rad).

        A pose inside the margin is allowed as long as the arm is getting away from the obstacle.

        Raises:
            ValueError: something gets too close on the way.
        """
        q_from, q_to = np.asarray(q_from, float), np.asarray(q_to, float)
        way_m = float(np.abs(q_to - q_from) @ LEVER_M)
        before = self.clearance(q_from)
        for t in np.linspace(0, 1, int(np.ceil(way_m / PATH_STEP_M)) + 1)[1:]:
            now = self.clearance(q_from + t * (q_to - q_from))
            if self.blocks(before, now):
                raise ValueError(too_close(now))
            before = now

    def blocks(self, before: Clearance, now: Clearance) -> bool:
        """True if a step from `before` to `now` goes deeper into the margin."""
        return now.distance_m < min(self.margin_m, before.distance_m)

    def _scale(self, a: str, b: str) -> float:
        """1, or for the WRIST pair how many times its margin is smaller."""
        return self._wrist_scale if (a, b) == WRIST else 1.0

    def _nearest(self, one: str, other: str, frames: dict, limit: float) -> float:
        """Smallest distance from the points of `one` to the bodies of `other`, m, if below `limit`."""
        (r1, o1), (r2, o2), target = frames[one], frames[other], self.groups[other]
        p = self.groups[one].points @ (r1.T @ r2) + (o1 - o2) @ r2
        p = p[np.linalg.norm(p - target.centre, axis=1) - target.radius < limit]
        return float(target.distance(p).min()) if len(p) else np.inf
