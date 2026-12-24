"""Tests for simulation/tools/web_model.py on simple shapes (the CAD meshes are not in git)."""

import importlib.util
from pathlib import Path

import numpy as np
import pytest

from robotic_arm.kinematics import load_arm

PATH = Path(__file__).resolve().parents[1] / "simulation/tools/web_model.py"
spec = importlib.util.spec_from_file_location("web_model", PATH)
web_model = importlib.util.module_from_spec(spec)
spec.loader.exec_module(web_model)


def cube(half_mm: float) -> tuple[np.ndarray, np.ndarray]:
    """Corners and normals of a cube's 12 triangles, both (12, 3, 3)."""
    points, normals = [], []
    for axis in range(3):
        for side in (-1, 1):
            u, v = np.eye(3)[(axis + 1) % 3], np.eye(3)[(axis + 2) % 3]
            n = side * np.eye(3)[axis]
            a, b, c, d = (
                n + s * u + t * v for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))
            )
            points += [[a, b, c], [a, c, d]]
            normals += [[n] * 3] * 2
    return np.array(points) * half_mm, np.array(normals)


def test_hidden_inner_cube_is_dropped_and_the_outer_one_kept() -> None:
    """A closed housing hides what is inside it."""
    seen = web_model.visible(np.concatenate([cube(20)[0], cube(5)[0]]))
    assert seen[:12].all() and not seen[12:].any()


def test_simplify_keeps_size_and_sharp_edges() -> None:
    """Same corners, and every normal still points straight out of its face."""
    points, normals, triangles = web_model.simplify(*cube(20))
    assert len(triangles) == 12 and len(points) == 24
    np.testing.assert_allclose([points.min(0), points.max(0)], [[-20] * 3, [20] * 3])
    np.testing.assert_allclose(np.abs(normals).max(1), 1)


def test_check_refuses_lost_jaws_and_a_wrong_size() -> None:
    """A renamed jaw or a changed arm stops the script instead of drawing it wrong."""
    arm, corners = load_arm(), cube(20)[0].reshape(-1, 3)
    reach = (arm.upper_arm + arm.forearm + arm.tool) * 1000
    export = {"bbox_mm": [-20] * 3 + [20] * 3, "origin_m": [0, 0, arm.shoulder_height]}
    export["grip_mm"] = [reach, 0, 0]
    export["gripper"] = {"moves": [{"node": "JawA"}, {"node": "JawB"}]}
    both = {"J6", "JawA", "JawB"}
    web_model.check(export, arm, corners, both)
    with pytest.raises(ValueError, match="JawB"):
        web_model.check(export, arm, corners, both - {"JawB"})
    with pytest.raises(ValueError, match="grip point"):
        web_model.check(export | {"grip_mm": [reach + 1, 0, 0]}, arm, corners, both)
    with pytest.raises(ValueError, match="mesh size"):
        web_model.check(export, arm, corners * 1.1, both)
