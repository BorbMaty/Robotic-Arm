"""Tests for robotic_arm.collision: known poses, paths, and the bodies against the CAD."""

import importlib.util
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
import pytest

from robotic_arm.collision import FIXED, PAIRS, Bodies
from robotic_arm.controller import GRIP_OPEN_DEG
from robotic_arm.kinematics import link_points, load_arm, rot_z

ARM = load_arm()
BODIES = Bodies(ARM)
START = np.radians([0, 60, -90, 0, -60, 0])
PATH = Path(__file__).resolve().parents[1] / "simulation/tools/web_model.py"


@pytest.mark.parametrize(
    ("q_deg", "other"),
    [
        ([0, 135, 115, 0, 90, 0], "Box"),  # found with the CAD: gripper hits the base
        ([150, 45, -90, 0, -45, 0], "Box"),
        ([0, 90, 114, 0, 0, 0], "J1"),  # 2.8 mm left in the CAD
        ([0, 30, -90, 0, 0, 0], "Floor"),
    ],
)
def test_known_collisions(q_deg, other) -> None:
    """Every kind of obstacle is found."""
    c = BODIES.clearance(np.radians(q_deg))
    assert c.distance_m < BODIES.margin_m and c.b == other


@pytest.mark.parametrize(
    "q_deg", [[0, 60, -90, 0, -60, 0], [0, 90, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0]]
)
def test_free_poses(q_deg) -> None:
    """No false alarm in the start pose, stretched up and level."""
    c = BODIES.clearance(np.radians(q_deg))
    assert c.distance_m > BODIES.margin_m, c


def test_frames_match_the_kinematics() -> None:
    """The grip point carried by the gripper's frame is the one the controller moves."""
    for q in np.random.default_rng(0).uniform(ARM.q_min, ARM.q_max, (20, 6)):
        r, o = BODIES.frames(q)["J6"]
        np.testing.assert_allclose(r @ [ARM.tool, 0, 0] + o, link_points(ARM, q)[-1])


def test_path_through_the_box_is_refused_although_both_ends_are_free() -> None:
    """Bent over backwards, the gripper swings from one side of the box to the other."""
    a, b = np.radians([[85, 120, 90, 0, 60, 0], [-85, 120, 90, 0, 60, 0]])
    assert BODIES.clearance(a).distance_m > BODIES.margin_m
    assert BODIES.clearance(b).distance_m > BODIES.margin_m
    with pytest.raises(ValueError, match="too close"):
        BODIES.check_path(a, b)


def test_a_way_out_of_the_margin_is_allowed() -> None:
    """The arm can't get stuck: away from the box works, deeper into it doesn't."""
    free, near, deep = np.radians([[x, 60, -90, 0, -60, 0] for x in (100, 119, 125)])
    assert BODIES.clearance(near).distance_m < BODIES.margin_m
    BODIES.check_path(near, free)
    with pytest.raises(ValueError, match="too close"):
        BODIES.check_path(near, deep)


def test_no_cad_part_sticks_out_of_the_bodies() -> None:
    """Every corner of the CAD is inside a body of its link, or of a neighbour that hides it.
    The fingers are checked closed and open."""
    if not (PATH.parents[1] / "Assets/Models/Arm/arm.json").exists():
        pytest.skip("CAD meshes are not in git, run export_unity.py")
    spec = importlib.util.spec_from_file_location("web_model", PATH)
    web = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(web)
    frames = BODIES.frames(np.zeros(6))
    corners = defaultdict(list)
    origin = np.array([0, 0, ARM.shoulder_height])
    for name in ("Arm", "Box", "Display"):
        folder = web.MODELS / name
        data = json.loads((folder / f"{name.lower()}.json").read_text(encoding="utf-8"))
        for part in data["parts"]:
            m = np.array(part["matrix"]).reshape(4, 4)
            local = web.read_obj(folder / part["obj"])[0].reshape(-1, 3)
            turns = [0.0]
            if part["path"] in ("S6/FingerA", "S6/FingerB"):
                turns.append(
                    GRIP_OPEN_DEG if part["path"].endswith("A") else -GRIP_OPEN_DEG
                )
            for turn in turns:
                r = rot_z(np.radians(turn)) @ m[:3, :3]
                p = (local @ r.T + m[:3, 3]) / 1000 + data["origin_m"]
                corners[f"J{part['after_joint']}" if name == "Arm" else name].append(
                    (part["path"], p)
                )
    neighbours = {f"J{i}": [f"J{i - 1}", f"J{i}", f"J{i + 1}"] for i in range(7)}
    np.testing.assert_allclose(frames["J0"][1], origin)
    for link, parts in corners.items():
        names = [n for n in neighbours.get(link, [link]) if n in BODIES.groups]
        names += ["Forearm"] if "J3" in names else []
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
