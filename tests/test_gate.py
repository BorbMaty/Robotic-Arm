"""Tests for robotic_arm.gate: the known worst poses keep the margins of docs/simulation-report.md."""

import numpy as np
import pytest

from robotic_arm.gate import Gate, _search
from robotic_arm.loads import capacity

WORST_DEG = {  # found by `uv run python -m robotic_arm.gate`
    "J2": [-100, 0, 0, -5, -10, 88],
    "J3": [78, 68, -69, 83, -9, 85],
    "tipping": [-2, -1, 3, -59, 11, -71],
}


@pytest.mark.parametrize(("weight", "torque_sf"), [("expected", 2.0), ("heavy", 1.5)])
def test_worst_poses_keep_their_margin(weight, torque_sf) -> None:
    """Holding 0.5 kg: SF >= 2 with the CAD masses, >= 1.5 with 20 % more; no tipping, even with a sudden stop."""
    gate = Gate(weight)
    can = capacity(gate.cfg, gate.drives)
    for name, deg in WORST_DEG.items():
        q = np.radians(deg)
        assert gate.free(q), name
        found = gate.rate(q)
        assert np.all(found["hold"] * torque_sf <= can), name
        assert 1 / found["tip still"][0] > 2
        assert 1 / found["tip sudden"][0] > 1.4


def test_search_finds_the_known_worst() -> None:
    """A short search gets within 3 % of the worst J2 torque, and only keeps collision-free poses."""
    gate = Gate("expected")
    value, poses = _search(("expected", 0, 1500))["hold"]
    known = gate.rate(np.radians(WORST_DEG["J2"]))["hold"][1]
    assert value[1] == pytest.approx(known, rel=0.03)
    assert all(gate.free(q) for q in poses)
