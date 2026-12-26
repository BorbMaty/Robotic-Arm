"""Tests for robotic_arm.ui: the HTTP layer over a real local socket."""

import http.client
import json
import threading

import numpy as np
import pytest

from robotic_arm.controller import Controller
from robotic_arm.kinematics import load_arm
from robotic_arm.motion import load_drives
from robotic_arm.ui import START_DEG, make_server


@pytest.fixture
def server(tmp_path):
    """A running server on a free port, stopped after the test."""
    ctl = Controller(
        load_arm(), load_drives(), tmp_path / "poses.json", np.radians(START_DEG)
    )
    srv = make_server(ctl, port=0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield srv
    srv.shutdown()
    srv.server_close()


def ask(server, method: str, path: str, body=None, **headers) -> tuple[int, bytes]:
    """One request; returns (status, body)."""
    conn = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
    headers = {"Content-Type": "application/json"} | {
        k.replace("_", "-"): v for k, v in headers.items()
    }
    conn.request(method, path, None if body is None else json.dumps(body), headers)
    r = conn.getresponse()
    result = r.status, r.read()
    conn.close()
    return result


def test_page_state_and_commands(server) -> None:
    """The page loads, and a saved pose and STOP show up in the state."""
    status, page = ask(server, "GET", "/")
    assert status == 200 and b"STOP" in page
    assert ask(server, "POST", "/pose", {}) == (200, b'{"name": "P1"}')
    assert ask(server, "POST", "/grip", {"open": True})[0] == 200
    assert ask(server, "POST", "/stop", {})[0] == 200
    state = json.loads(ask(server, "GET", "/state")[1])
    assert state["poses"] == ["P1"] and state["stopped"]
    assert ask(server, "POST", "/jog", {"axis": "j1", "sign": 1})[0] == 409


def test_second_server_on_the_port_is_refused(server, tmp_path) -> None:
    """Two controllers on one port: STOP could reach the wrong one."""
    other = Controller(
        load_arm(), load_drives(), tmp_path / "other.json", np.radians(START_DEG)
    )
    with pytest.raises(OSError):
        make_server(other, port=server.server_port)


def test_page_can_tell_that_the_map_is_current(server) -> None:
    """The page hides the workspace map if these two differ."""
    wanted = json.loads(ask(server, "GET", "/workspace/hash")[1])["config"]
    assert json.loads(ask(server, "GET", "/web/workspace.json")[1])["config"] == wanted


def test_3d_files_are_served_and_nothing_else(server) -> None:
    """The page's imports resolve; a path that climbs out of the folder doesn't."""
    for name in ("arm3d.js", "three.module.js", "three.core.js", "OrbitControls.js"):
        assert ask(server, "GET", f"/web/{name}")[0] == 200
    assert ask(server, "GET", "/web/../ui.py")[0] == 404


@pytest.mark.parametrize(
    ("path", "body", "status"),
    [
        ("/nope", {}, 404),
        ("/jog", {}, 404),  # missing field
        ("/jog", {"axis": "j9", "sign": 1}, 409),
        ("/jog", {"axis": ["j1"], "sign": 1}, 409),
        ("/grip", {}, 404),
        ("/speed", {"fraction": True}, 409),
        ("/pose", {"name": 5}, 409),
        ("/rename", {"old": "P9", "new": "x"}, 404),
        ("/grip", {"open": "yes"}, 409),
        ("/play", {"name": "P9"}, 404),
        ("/sequence", {"names": []}, 409),
        ("/stop", [], 409),  # not an object
    ],
)
def test_bad_commands_get_an_error(server, path, body, status) -> None:
    """Bad input is answered with an error, and the server keeps running."""
    assert ask(server, "POST", path, body)[0] == status
    assert ask(server, "GET", "/state")[0] == 200


def test_analysis_describes_the_current_pose(server) -> None:
    """The formula panel gets the Jacobian and torques of the pose the arm is in."""
    status, body = ask(server, "GET", "/analysis")
    data = json.loads(body)
    assert status == 200 and data["angles_deg"] == list(START_DEG)
    assert len(data["jacobian"]) == 36 and data["singular"] == ""


def test_other_web_pages_cannot_move_the_arm(server) -> None:
    """A form post from another site, or a foreign host name, is refused."""
    assert ask(server, "POST", "/pose", {}, Content_Type="text/plain")[0] == 415
    assert ask(server, "GET", "/state", Host="evil.example")[0] == 403
