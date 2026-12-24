"""Tests for robotic_arm.workspace: single points, and that the stored map is up to date."""

import json

import numpy as np
import pytest

from robotic_arm.workspace import CELL_M, OUT, Checker, config_hash, grid


@pytest.fixture(scope="module")
def checker() -> Checker:
    """Arm and bodies from the config."""
    return Checker()


@pytest.mark.parametrize(
    ("point", "reached"),
    [
        ((0.24, 0, 0.05), True),
        ((0, 0.24, 0.05), True),  # beside the arm
        ((0.12, 0, 0.05), False),  # too close: the elbow can't fold that far
        ((0.33, 0, 0.05), False),  # too far for a tool pointing down
        ((-0.24, 0, 0.05), False),  # inside the box
    ],
)
def test_tool_down_reach(checker, point, reached) -> None:
    """The ring in front and beside the arm, not the box behind it."""
    assert checker.reaches(np.array(point), -90) is reached


def test_tilting_reaches_farther(checker) -> None:
    """33 cm ahead works with a level tool."""
    assert checker.reaches(np.array([0.33, 0, 0.15]), 0)


def test_stored_map_is_up_to_date(checker) -> None:
    """Fails after a config change until `uv run python -m robotic_arm.workspace` is run."""
    data = json.loads(OUT.read_text(encoding="utf-8"))
    assert data["config"] == config_hash()
    stored = {tuple(p) for p in np.reshape(data["down"], (-1, 3)).tolist()}
    points = grid(0.39)
    for p in points[np.random.default_rng(0).choice(len(points), 200, replace=False)]:
        key = tuple(np.round(p * 1000).astype(int).tolist())
        assert (key in stored) == checker.reaches(p, -90), p
    assert data["cell_mm"] == CELL_M * 1000
