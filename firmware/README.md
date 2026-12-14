# Firmware

Arduino C++ for the two Arduino Unos with CNC Shield V3 + A4988 drivers, built with
[PlatformIO](https://platformio.org) (a command-line build that runs the same way every time,
on Windows and the Pi).
MicroPython is not an option because it doesn't run on the Uno's ATmega328P.

- `joint_controller/` - currently the **phase-1 jog test** for one shield. Phase 2 turns it
  into the multi-joint controller: a serial protocol, soft limits and start positions sent
  by the Pi from the joint encoders (no homing, `docs/wiring.md` section 8).

## Setup (once)
```sh
uv tool install platformio
```

## Jog test
Wire one motor first, following `docs/wiring.md` (sections 1-7). Then:
```sh
cd firmware/joint_controller
pio run -t upload          # build + flash the Uno on USB
pio device monitor         # serial console, 115200 baud
```
In the monitor: `e` (enable), `+ 3200` (one revolution forward), `- 3200` (one back),
`v 800` (slower), `a y` (test the Y slot), `a xyz` (turn all three
motors together), `d` (disable). Sending any line while the motor
moves stops it, and that line then runs as the next command, so `d` stops the motor and also
makes it go limp.
