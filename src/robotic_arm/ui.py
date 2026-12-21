"""Touchscreen UI server: serves the page and passes its commands to the controller.

Run: `uv run python -m robotic_arm.ui`, then open http://127.0.0.1:8000. On the Pi the same
address opens full screen on the 7" display. Only this machine can reach it: there is no
login, and whoever reaches it can move the arm.
"""

import json
import logging
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import numpy as np

from robotic_arm.config import DEFAULT_CONFIG
from robotic_arm.controller import Controller
from robotic_arm.kinematics import load_arm
from robotic_arm.motion import load_drives

PAGE = Path(__file__).with_name("ui.html")
# User data, not calibration, so it stays out of git (.gitignore).
STORE = DEFAULT_CONFIG.with_name("poses.json")
HOST, PORT = "127.0.0.1", 8000
TICK_S = 0.02
MAX_BODY = 10_000  # bytes; the longest real command is a short list of pose names
START_DEG = (0, 60, -90, 0, -60, 0)  # upper arm up, tool pointing down
log = logging.getLogger(__name__)


def run_command(controller: Controller, path: str, body: dict) -> dict:
    """Run one POST command.

    Returns:
        Extra data for the reply (the name of a saved pose or sequence).
    Raises:
        LookupError: unknown command, pose or field.
        TypeError, ValueError: the controller refused it.
    """
    match path:
        case "/jog":
            controller.jog(body["axis"], body["sign"])
        case "/jog/end":
            controller.end_jog()
        case "/play":
            controller.play(body["name"])
        case "/stop":
            controller.stop()
        case "/release":
            controller.release()
        case "/pose":
            return {"name": controller.save_pose()}
        case "/sequence":
            return {"name": controller.save_sequence(body["names"])}
        case "/delete":
            controller.delete(body["name"])
        case _:
            raise LookupError(f"unknown command {path}")
    return {}


def make_server(controller: Controller, port: int = PORT) -> ThreadingHTTPServer:
    """HTTP server for one controller, not started yet. Port 0 picks a free port."""

    class Handler(BaseHTTPRequestHandler):
        """GET / (page), GET /state, POST commands with a JSON body."""

        def do_GET(self) -> None:
            if not self._local():
                return
            if self.path == "/":
                self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            elif self.path == "/state":
                self._json(200, controller.state())
            else:
                self._json(404, {"error": "not found"})

        def do_POST(self) -> None:
            if not self._local():
                return
            # Another web page can't send this type without a permission check it would
            # fail, so a random site open in the browser can't move the arm.
            if self.headers.get("Content-Type") != "application/json":
                self._json(415, {"error": "JSON only"})
                return
            try:
                length = int(self.headers.get("Content-Length", 0))
                if not 0 <= length <= MAX_BODY:
                    raise ValueError("bad length")
                body = json.loads(self.rfile.read(length) or b"{}")
                if not isinstance(body, dict):
                    raise TypeError("the body must be an object")
                self._json(200, run_command(controller, self.path, body))
            except LookupError as e:
                self._json(404, {"error": f"not found: {e}"})
            except (TypeError, ValueError) as e:
                self._json(409, {"error": str(e)})
            except OSError as e:  # disk full, no write permission
                log.exception("saving failed")
                self._json(500, {"error": f"saving failed: {e}"})

        def _local(self) -> bool:
            """Refuse requests under another host name (DNS rebinding)."""
            host = self.headers.get("Host", "").rsplit(":", 1)[0]
            if host in ("127.0.0.1", "localhost"):
                return True
            self._json(403, {"error": "local use only"})
            return False

        def _json(self, status: int, data: dict) -> None:
            self._send(status, json.dumps(data).encode(), "application/json")

        def _send(self, status: int, data: bytes, kind: str) -> None:
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args) -> None:
            """No line per request: the page asks for the state ten times a second."""

    server = ThreadingHTTPServer((HOST, port), Handler)
    server.daemon_threads = True
    return server


def _run_motion(controller: Controller) -> None:
    """Tick the controller forever with the time that really passed."""
    last = time.monotonic()
    while True:
        time.sleep(TICK_S)
        now = time.monotonic()
        # Capped so a paused computer doesn't make the arm jump.
        controller.tick(min(now - last, 0.1))
        last = now


def main() -> None:
    """Start the simulated arm and serve the UI until Ctrl+C."""
    logging.basicConfig(level=logging.INFO)
    q = np.radians(START_DEG)
    controller = Controller(load_arm(), load_drives(), STORE, q)
    threading.Thread(target=_run_motion, args=(controller,), daemon=True).start()
    server = make_server(controller)
    log.info("UI (simulated arm): http://%s:%d", HOST, server.server_port)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
