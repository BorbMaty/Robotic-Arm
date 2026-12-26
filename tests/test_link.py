"""Tests for robotic_arm.link with fake ports; tests/test_firmware.py runs it against the C++ code."""

import numpy as np
import pytest

from robotic_arm.kinematics import load_arm
from robotic_arm.link import ArmLink, LinkError, with_checksum
from robotic_arm.motion import load_drives, plan_move

ARM, DRIVES = load_arm(), load_drives()


class FakePort:
    """An Uno that stands still at `steps` and confirms everything. `error`: raised on every use."""

    def __init__(self, steps=(0, 0, 0), error: Exception | None = None) -> None:
        self.steps, self.error, self.sent = steps, error, []

    def reset_input_buffer(self) -> None:
        if self.error:
            raise self.error

    def write(self, data: bytes) -> None:
        self.sent.append(data.decode().split("*")[0])

    def readline(self) -> bytes:
        text = "ok"
        if self.sent[-1] == "?":
            text += " 0 1 1 " + " ".join(str(n) for n in self.steps)
        return with_checksum(text).encode() + b"\n"

    def close(self) -> None: ...


@pytest.mark.parametrize("target_deg", [90, 0])
def test_move_from_an_outdated_pose_is_refused(target_deg) -> None:
    """Regression (maiev-review): J1 stands at 100 deg after a STOP, the plan starts at 0. The
    steps were added to the real position, which sent J1 to 190 deg, past its hard stop."""
    at = int(np.radians(100) * DRIVES.steps_per_rad[0])
    a, b = FakePort((at, 0, 0)), FakePort()
    q_to = np.radians([target_deg, 0, 0, 0, 0, 0])
    with pytest.raises(LinkError, match="plan it again"):
        ArmLink(a, b).start(plan_move(ARM, DRIVES, np.zeros(6), q_to))
    assert a.sent == b.sent == ["?"]


@pytest.mark.parametrize("dead", [0, 1])
def test_stop_reaches_the_other_board_whatever_the_first_raises(dead) -> None:
    """Regression (maiev-review): on Linux a pulled cable raises termios.error, which is neither
    a SerialException nor an OSError, and the second board never got its stop."""
    ports = [FakePort(), FakePort()]
    ports[dead].error = Exception("(5, 'Input/output error')")
    with pytest.raises(LinkError, match="Input/output"):
        ArmLink(*ports).stop()
    assert ports[1 - dead].sent == ["S"]
