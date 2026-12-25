"""Bench check for one AS5600 encoder wired straight to the Pi: angle and magnet strength.

Run on the Pi: `python3 encoder_check.py`. The file works on its own and needs nothing
installed. Wiring: VCC to pin 1 (3.3 V), SDA to pin 3, SCL to pin 5, GND to pin 6, DIR to pin 9.

Registers are from the AS5600 datasheet, "Register Description".
"""

import os
import time
from collections.abc import Callable

BUS = "/dev/i2c-1"  # the Pi's I2C pins 3 and 5
ADDRESS = 0x36  # fixed in the chip
I2C_SLAVE = 0x0703  # ioctl that picks the device to talk to (linux/i2c-dev.h)
STATUS, RAW_ANGLE, AGC, MAGNITUDE = 0x0B, 0x0C, 0x1A, 0x1B
AGC_MAX = 128  # gain range at 3.3 V supply (255 at 5 V)

Read = Callable[[int, int], bytes]  # (register, number of bytes) -> bytes


def open_bus() -> Read:
    """Open the encoder and return a function that reads its registers.

    Raises:
        OSError: I2C is off, or no permission.
    """
    import fcntl  # Linux only; imported here so the tests run on Windows too

    fd = os.open(BUS, os.O_RDWR)
    fcntl.ioctl(fd, I2C_SLAVE, ADDRESS)

    def read(register: int, count: int) -> bytes:
        """Set the register pointer, then read from there."""
        os.write(fd, bytes([register]))
        return os.read(fd, count)

    return read


def magnet_verdict(status: int, agc: int) -> str:
    """What the chip says about the magnet.

    Args:
        status: STATUS register. Bit 5 = magnet found, 4 = too weak, 3 = too strong.
        agc: gain the chip chose, 0..AGC_MAX. High = weak field; the middle is ideal.
    """
    if not status & 0x20:
        return "NINCS MÁGNES"
    if status & 0x10:
        return "TÚL GYENGE, vidd közelebb"
    if status & 0x08:
        return "TÚL ERŐS, vidd távolabb"
    if agc > 0.85 * AGC_MAX:
        return "jó, de a gyenge határ közelében"
    if agc < 0.15 * AGC_MAX:
        return "jó, de az erős határ közelében"
    return "JÓ"


def measure(read: Read) -> tuple[float, int, int, str]:
    """One reading: angle in deg, gain, field magnitude (chip units), verdict."""
    angle = int.from_bytes(read(RAW_ANGLE, 2), "big") & 0x0FFF  # 12 bits per turn
    agc = read(AGC, 1)[0]
    magnitude = int.from_bytes(read(MAGNITUDE, 2), "big") & 0x0FFF
    verdict = magnet_verdict(read(STATUS, 1)[0], agc)
    return angle * 360 / 4096, agc, magnitude, verdict


def main() -> None:
    """Print a reading five times a second until Ctrl+C."""
    try:
        read = open_bus()
    except FileNotFoundError:
        raise SystemExit(
            "Az I2C nincs bekapcsolva: sudo raspi-config, Interface Options, I2C, "
            "majd újraindítás."
        ) from None
    except PermissionError:
        raise SystemExit("Nincs jogosultság, próbáld sudo-val.") from None
    print("Kilépés: Ctrl+C")
    try:
        while True:
            try:
                angle, agc, magnitude, verdict = measure(read)
                line = (
                    f"szög {angle:6.1f}°  erősítés {agc:3d}/{AGC_MAX}"
                    f"  tér {magnitude:4d}  mágnes: {verdict}"
                )
            except OSError:
                line = "Nem válaszol az enkóder: ellenőrizd a vezetékeket"
            print(f"\r{line:<90}", end="", flush=True)
            time.sleep(0.2)
    except KeyboardInterrupt:
        print()


if __name__ == "__main__":
    main()
