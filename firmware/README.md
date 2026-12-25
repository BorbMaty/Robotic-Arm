# Firmware

Arduino C++ for the two Arduino Unos with CNC Shield V3 + A4988 drivers, built with
[PlatformIO](https://platformio.org) (a command-line build that runs the same way every time,
on Windows and the Pi).
MicroPython is not an option because it doesn't run on the Uno's ATmega328P.

`joint_controller/` holds two programs (one PlatformIO project):
- `jog`: the **phase-1 jog test** for one shield, driven by hand (`src/jog_test.cpp`).
- `uno_a` / `uno_b`: the **joint controller**, driven by the Pi (`src/controller.cpp`). The
  letter is the only difference: it tells the Pi which Uno is on which USB port. Soft limits
  stay on the Pi, which also sends the start positions from the joint encoders (no homing,
  `docs/wiring.md` section 8).

## Setup (once)
```sh
uv tool install platformio
```

## Jog test
Wire one motor first, following `docs/wiring.md` (sections 1-7). Then:
```sh
cd firmware/joint_controller
pio run -e jog -t upload   # build + flash the Uno on USB (always give -e)
pio device monitor         # serial console, 115200 baud
```
In the monitor: `e` (enable), `+ 3200` (one revolution forward), `- 3200` (one back),
`v 800` (slower), `a y` (test the Y slot), `a xyz` (turn all three
motors together), `d` (disable). Sending any line while the motor
moves stops it, and that line then runs as the next command, so `d` stops the motor and also
makes it go limp.

## Joint controller
Flash each Uno with its own program, **one Uno on USB at a time**:
```sh
pio run -e uno_a -t upload    # J1-J3
pio run -e uno_b -t upload    # J4-J6
```
The Pi side is `src/robotic_arm/link.py`. **Not run on real motors yet:** the logic is tested on
the PC (`tests/test_firmware.py` compiles the same code), the step timing on the Uno is not.

Text lines, one reply per line. Every line ends with `*` and the XOR of the characters before it
as two hex digits, so a number damaged by motor noise is refused instead of obeyed.

| Line | Meaning | Reply |
|------|---------|-------|
| `V` | who are you | `ok A 1` (board, protocol version) |
| `?` | status | `ok moving enabled position_known x y z` |
| `P x y z` | the joints are at these microsteps | `ok` |
| `E 1` / `E 0` | motor current on / off; off forgets the position | `ok` |
| `M x y z ms ramp_ms` | go to these microsteps, total time and one ramp in ms | `ok`, the move has started |
| `S` | ramp down now | `ok` |

Refusals: `err checksum`, `syntax`, `moving`, `disabled`, `position unknown`, `too fast`.

- **Ramp:** constant acceleration, on the Uno. All axes stay in proportion, also during a stop.
- **Silence:** no valid line for 0.5 s while moving = ramp down. The motors stay powered, because
  switching them off would drop the arm.
- **Reset:** opening the serial port resets an Uno and switches its motors off, so park the arm
  first. It then refuses to move until it gets `E 1` and `P`.
- Timer 2 makes the steps (10 kHz tick, at most 4000 steps/s); timer 1 stays free for the servo.
