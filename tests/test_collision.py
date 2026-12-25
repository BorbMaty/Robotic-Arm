"""Tests for robotic_arm.collision: known poses, paths, and the bodies against the CAD."""

import importlib.util
import json
from collections import defaultdict
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from robotic_arm.collision import FIXED, LEVER_M, MOVING, PAIRS, WRIST, Bodies
from robotic_arm.controller import GRIP_OPEN_DEG, opening_mm
from robotic_arm.kinematics import joint_axes, link_points, load_arm

ARM = load_arm()
BODIES = Bodies(ARM)
PATH = Path(__file__).resolve().parents[1] / "simulation/tools/web_model.py"


@pytest.mark.parametrize(
    ("q_deg", "other"),
    [
        # The first four were found by the independent check of the CAD layout too (hardware/arm/ur_study/study.py).
        ([0, 60, -60, 0, 100, 60], "J3"),  # gripper turned into the J4 can
        ([1, -15, 97, 62, -3, -96], "J1"),
        ([-20, 152, 75, 58, -11, 49], "J0"),
        ([147, 19, -54, -131, -51, 56], "Box"),
        ([0, -20, -40, -50, 0, 0], "Floor"),
    ],
)
def test_known_collisions(q_deg, other) -> None:
    """Every kind of obstacle is found."""
    c = BODIES.clearance(np.radians(q_deg))
    assert c.distance_m < BODIES.margin_m and c.b == other


def test_the_display_is_out_of_reach_but_checked() -> None:
    """It stands about 4 cm outside the reach. Moved 15 cm closer, the check finds it."""
    q = np.radians([-105, 0, -20, -30, 20, 0])
    near = Bodies(ARM)
    g = near.groups["Display"]
    shift = np.array([0, 0.15, 0])
    near.groups["Display"] = replace(
        g,
        boxes=g.boxes + np.tile(shift, 2),
        points=g.points + shift,
        centre=g.centre + shift,
    )
    assert BODIES.clearance(q).distance_m > BODIES.margin_m
    assert near.clearance(q).b == "Display"


@pytest.mark.parametrize(
    "q_deg", [[0, 60, -90, -60, 0, 0], [0, 90, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0]]
)
def test_free_poses(q_deg) -> None:
    """No false alarm in the start pose, stretched up and level."""
    c = BODIES.clearance(np.radians(q_deg))
    assert c.distance_m > BODIES.margin_m, c


def test_the_wrist_pair_keeps_its_own_margin() -> None:
    """J6's can passes the J4 can 2 mm away by design: free, but its 1 mm margin is still watched."""
    c = BODIES.clearance(np.zeros(6))
    assert (c.a, c.b) == WRIST
    assert BODIES.margin_m < c.distance_m < 2.1 * BODIES.margin_m
    hit = BODIES.clearance(np.radians([97, 53, 11, -141, 53, 8]))
    assert (hit.a, hit.b) == WRIST and hit.distance_m < 0


def test_frames_match_the_kinematics() -> None:
    """The grip point carried by the gripper's frame is the one the controller moves."""
    for q in np.random.default_rng(0).uniform(ARM.q_min, ARM.q_max, (20, 6)):
        r, o = BODIES.frames(q)["J6"]
        np.testing.assert_allclose(r @ [ARM.tool, 0, 0] + o, link_points(ARM, q)[-1])


def test_path_through_the_box_is_refused_although_both_ends_are_free() -> None:
    """With the gripper low, a corner of the box is in the way from the front to the left side."""
    a, b = np.radians([[x, 20, -90, -20, 0, 0] for x in (0, 100)])
    assert BODIES.clearance(a).distance_m > BODIES.margin_m
    assert BODIES.clearance(b).distance_m > BODIES.margin_m
    with pytest.raises(ValueError, match="too close"):
        BODIES.check_path(a, b)


def test_a_way_out_of_the_margin_is_allowed() -> None:
    """The arm can't get stuck: away from the box works, deeper into it doesn't."""
    free, near, deep = np.radians([[x, 20, -90, -20, 0, 0] for x in (30, 54, 60)])
    assert BODIES.clearance(near).distance_m < BODIES.margin_m
    BODIES.check_path(near, free)
    with pytest.raises(ValueError, match="too close"):
        BODIES.check_path(near, deep)


def load_web_model():
    """The script that reads the CAD export; skips the test without one."""
    if not (PATH.parents[1] / "Assets/Models_UR/Arm/arm.json").exists():
        pytest.skip("CAD meshes are not in git, run export_unity.py")
    spec = importlib.util.spec_from_file_location("web_model", PATH)
    web = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(web)
    return web


def test_gripper_opens_as_in_the_cad() -> None:
    """The controller's own formula, from closed to open, against the moves in the export."""
    web = load_web_model()
    export = json.loads((web.MODELS / "Arm/arm.json").read_text(encoding="utf-8"))
    assert export["gripper"]["open_deg"] == pytest.approx(GRIP_OPEN_DEG, abs=0.01)
    a, b = (
        np.array(web.gripper_places(export, f"SG/Jaw{n}", np.zeros((1, 3))))[:, 0]
        for n in "AB"
    )
    want = [opening_mm(q) for q in np.linspace(0, GRIP_OPEN_DEG, len(a))]
    np.testing.assert_allclose(np.linalg.norm(a - b, axis=1), want, atol=0.05)


def test_no_cad_part_sticks_out_of_the_bodies() -> None:
    """Every corner of the CAD is inside a body of its link, or of a neighbour that hides it.
    The gripper is checked from closed to open."""
    web = load_web_model()
    frames = BODIES.frames(np.zeros(6))
    corners = defaultdict(list)
    origin = np.array([0, 0, ARM.shoulder_height])
    for name in ("Arm", "Box", "Display"):
        folder = web.MODELS / name
        data = json.loads((folder / f"{name.lower()}.json").read_text(encoding="utf-8"))
        for part in data["parts"]:
            m = np.array(part["matrix"]).reshape(4, 4)
            local = web.read_obj(folder / part["obj"])[0].reshape(-1, 3)
            p = local @ m[:3, :3].T + m[:3, 3]
            places = web.gripper_places(data, part["path"], p) if name == "Arm" else [p]
            link = f"J{part['after_joint']}" if name == "Arm" else name
            corners[link] += [
                (part["path"], x / 1000 + data["origin_m"]) for x in places
            ]
    neighbours = {f"J{i}": [f"J{i - 1}", f"J{i}", f"J{i + 1}"] for i in range(7)}
    neighbours["J0"].append("Box")  # the screws and wires of the foot go down into it
    neighbours["Box"] = ["Box", "J0"]  # and the arm cable goes up into the foot
    np.testing.assert_allclose(frames["J0"][1], origin)
    for link, parts in corners.items():
        names = [n for n in neighbours.get(link, [link]) if n in BODIES.groups]
        for path, p in parts:
            depth = np.min(
                [
                    BODIES.groups[n].distance((p - frames[n][1]) @ frames[n][0])
                    for n in names
                ],
                axis=0,
            )
            assert depth.max() < 0.0005, (
                f"{path} sticks out {depth.max() * 1000:.1f} mm"
            )


def test_pairs_name_existing_groups() -> None:
    """A typo would raise only in the pose that needs it."""
    assert set(PAIRS) | set(FIXED) | {"J1"} == set(BODIES.groups)


def test_no_body_is_farther_from_a_joint_than_the_path_check_assumes() -> None:
    """Too short a lever would make the steps along a path longer than PATH_STEP_M. Poses with the arm stretched and
    the wrist bent are the farthest for one of the joints each."""
    farthest = np.zeros(6)
    for q in np.random.default_rng(0).uniform(ARM.q_min, ARM.q_max, (300, 6)) * [
        [1, 1, 0.3, 1, 1, 1]
    ]:
        pivots, axes = joint_axes(ARM, q)
        frames = BODIES.frames(q)
        for joint in range(6):
            for name in MOVING[joint:]:
                r, o = frames[name]
                p = BODIES.groups[name].points @ r.T + o - pivots[joint]
                farthest[joint] = max(
                    farthest[joint],
                    np.linalg.norm(np.cross(p, axes[joint]), axis=1).max(),
                )
    assert np.all(farthest <= LEVER_M), farthest.round(3)
