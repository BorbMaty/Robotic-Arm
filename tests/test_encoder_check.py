"""Tests for robotic_arm.encoder_check: register decoding with a fake encoder."""

import pytest

from robotic_arm.encoder_check import magnet_verdict, measure


def test_measure_decodes_the_registers() -> None:
    """Big-endian 12-bit values; the unused top bits are ignored."""
    registers = {0x0B: b"\x20", 0x0C: b"\xf4\x00", 0x1A: b"\x40", 0x1B: b"\x07\xd0"}
    angle, agc, magnitude, verdict = measure(lambda reg, n: registers[reg][:n])
    assert (angle, agc, magnitude, verdict) == (90.0, 64, 2000, "JÓ")


@pytest.mark.parametrize(
    ("status", "agc", "start"),
    [
        (0x00, 128, "NINCS"),
        (0x30, 128, "TÚL GYENGE"),
        (0x28, 0, "TÚL ERŐS"),
        (0x20, 120, "jó, de a gyenge"),
        (0x20, 5, "jó, de az erős"),
    ],
)
def test_magnet_verdict(status, agc, start) -> None:
    """Each warning bit, and the zones near both ends of the gain range."""
    assert magnet_verdict(status, agc).startswith(start)
