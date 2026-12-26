"""Serial link from the Pi to the two Unos (protocol: firmware/README.md).

Uno A turns J1-J3, Uno B J4-J6. A move goes to both with the same duration and ramp, so all
six joints start and stop together, apart from the few ms between the two messages.
"""

import time
from typing import Protocol

import numpy as np
import serial
from serial.tools import list_ports

from robotic_arm.motion import Move

BAUD = 115200
PROTOCOL_VERSION = 1
REPLY_TIMEOUT_S = (
    0.1  # a reply takes ~5 ms at 115200 baud; the rest is USB delay margin
)
# Opening the port resets an Uno, and its bootloader then waits before starting the firmware.
BOOT_TIMEOUT_S = 4.0
RAMP_S = 0.3  # same as start_time_s in config/loads.toml, where every joint has torque to spare
MAX_MOVE_S = 120.0  # MAX_MOVE_MS in protocol.h


class LinkError(RuntimeError):
    """An Uno is missing, silent, or refused a command."""


class Port(Protocol):
    """The part of `serial.Serial` used here, so tests can use a simulated Uno."""

    def write(self, data: bytes, /) -> int | None: ...
    def readline(self) -> bytes: ...
    def reset_input_buffer(self) -> None: ...
    def close(self) -> None: ...


def with_checksum(text: str) -> str:
    """Add "*HH": the XOR of all characters, so a corrupted number is never obeyed."""
    total = 0
    for c in text.encode("ascii"):
        total ^= c
    return f"{text}*{total:02X}"


def request(port: Port, command: str) -> list[str]:
    """Send one command and return the words after "ok".

    Raises:
        LinkError: the port failed, no reply, a damaged reply, or an "err" reply.
    """
    try:
        # Drop a late reply to an earlier command, or it would be taken for this one's.
        port.reset_input_buffer()
        port.write(with_checksum(command).encode("ascii") + b"\n")
        raw = port.readline()
    except Exception as e:
        # Not only SerialException: on Linux pyserial lets termios.error through when the cable is
        # pulled, and an error that isn't a LinkError would keep `stop` from the other board.
        raise LinkError(f"{command!r}: {e}") from e
    reply = raw.decode("ascii", errors="replace").strip()
    text = reply.rpartition("*")[0]
    if not raw.endswith(b"\n") or not text.isascii() or with_checksum(text) != reply:
        raise LinkError(f"{command!r}: no valid reply (got {raw!r})")
    status, *words = text.split()
    if status != "ok":
        raise LinkError(f"{command!r} refused: {text}")
    return words


class ArmLink:
    """Both Unos as one six-axis arm. Positions are microsteps, J1..J6.

    Args:
        board_a, board_b: open ports of the two Unos.
    """

    def __init__(self, board_a: Port, board_b: Port) -> None:
        self._boards = (board_a, board_b)

    def set_position(self, steps) -> None:
        """Tell the Unos where the joints are (from the encoders). Needed before any move
        after a power-up and after `enable(False)`."""
        self._both(self._per_board("P", steps))

    def enable(self, on: bool) -> None:
        """Switch the motor current on or off. Off lets go of the arm: it can fall."""
        self._both([f"E {int(on)}"] * 2)

    def start(self, move: Move) -> float:
        """Start a planned move and return its duration, s. Doesn't wait for the end.

        The ramps make it one `RAMP_S` longer than `move.duration_s`, so the top speed stays
        the planned one. Call `positions` at least every 0.5 s meanwhile: an Uno that hears
        nothing stops.

        Raises:
            LinkError: the arm isn't where the plan starts (nothing is sent), or a board refused or
                didn't answer (both are then told to stop).
            ValueError: the move takes too long.
        """
        duration_s = max(move.duration_s + RAMP_S, 2 * RAMP_S)
        if duration_s > MAX_MOVE_S:
            raise ValueError(
                f"the move takes {duration_s:.0f} s (max {MAX_MOVE_S:.0f})"
            )
        moving, now = self.positions()
        if moving:
            raise LinkError("the arm is still moving")
        if not np.array_equal(now, move.start):
            raise LinkError(
                f"the move was planned from {move.start.tolist()}, but the arm is at"
                f" {now.tolist()}; plan it again"
            )
        if not np.any(move.steps):
            return 0.0
        # Rounded up, so rounding can't push the speed over the limit.
        times = f" {int(np.ceil(duration_s * 1000))} {round(RAMP_S * 1000)}"
        self._both([c + times for c in self._per_board("M", now + move.steps)])
        return duration_s

    def stop(self) -> None:
        """Ramp both boards down. Tries both even if one doesn't answer.

        Raises:
            LinkError: at least one board didn't confirm. It stops by itself after 0.5 s of
                silence if it still runs.
        """
        errors = []
        for board in self._boards:
            try:
                request(board, "S")
            except LinkError as e:
                errors.append(str(e))
        if errors:
            raise LinkError("; ".join(errors))

    def positions(self) -> tuple[bool, np.ndarray]:
        """Whether anything moves, and the six counted positions.

        Raises:
            LinkError: no answer, or a board that doesn't know its position (it was reset).
        """
        moving, steps = False, []
        for name, board in zip("AB", self._boards, strict=True):
            words = request(board, "?")
            if words[2] != "1":
                raise LinkError(
                    f"Uno {name} doesn't know its position; call set_position"
                )
            moving |= words[0] == "1"
            steps += [int(w) for w in words[3:]]
        return moving, np.array(steps, dtype=np.int64)

    def close(self) -> None:
        """Close both ports."""
        for board in self._boards:
            board.close()

    @staticmethod
    def _per_board(command: str, steps) -> list[str]:
        """The same command for each board with its three numbers."""
        n = [int(s) for s in steps]
        if len(n) != 6:
            raise ValueError(f"six positions needed, got {len(n)}")
        return [f"{command} {a} {b} {c}" for a, b, c in (n[:3], n[3:])]

    def _both(self, commands: list[str]) -> None:
        """Send one command to each board; if one fails, stop both and raise."""
        try:
            for board, command in zip(self._boards, commands, strict=True):
                request(board, command)
        except LinkError as e:
            try:
                self.stop()
            except LinkError as also:
                raise LinkError(f"{e}; stopping failed too: {also}") from e
            raise


def identify(port: Port, timeout_s: float = BOOT_TIMEOUT_S) -> str:
    """Wait for the Uno to start and return its letter, "A" or "B".

    Raises:
        LinkError: no answer in time, or another protocol version.
    """
    end = time.monotonic() + timeout_s
    while True:
        try:
            letter, version = request(port, "V")
            break
        except (LinkError, ValueError) as e:
            if time.monotonic() > end:
                raise LinkError(f"no joint controller answered: {e}") from e
    if int(version) != PROTOCOL_VERSION:
        raise LinkError(
            f"Uno {letter} speaks protocol {version}, not {PROTOCOL_VERSION}"
        )
    return letter


def connect(names: tuple[str, str] | None = None) -> ArmLink:
    """Open both Unos and find out which is which.

    Opening a port resets the Uno and switches its motors off, so the arm must be parked.

    Args:
        names: the two port names; by default the only two USB serial ports.
    Raises:
        LinkError: not exactly two ports, a port that can't be opened, or not one A and one B.
    """
    if names is None:
        names = tuple(p.device for p in list_ports.comports() if p.vid is not None)
    if len(names) != 2:
        raise LinkError(f"two USB serial ports needed, found {list(names)}")
    ports: dict[str, serial.Serial] = {}
    opened: list[serial.Serial] = []
    try:
        for name in names:
            port = serial.Serial(
                name, BAUD, timeout=REPLY_TIMEOUT_S, write_timeout=REPLY_TIMEOUT_S
            )
            opened.append(port)
            ports[identify(port)] = port
        if set(ports) != {"A", "B"}:
            raise LinkError(f"need one Uno A and one Uno B, found {sorted(ports)}")
    except (serial.SerialException, LinkError) as e:
        for port in opened:
            port.close()
        raise LinkError(str(e)) from e
    return ArmLink(ports["A"], ports["B"])
