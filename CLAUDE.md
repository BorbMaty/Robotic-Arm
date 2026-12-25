# robotic-arm (P.Ö.T.Y.I.) - project context

## Purpose
Design and build a 6-DOF robotic arm (UR3 layout) + gripper from a salvaged Magician Max
3D printer. Target 500 g payload at ~30 cm reach (redesign 2026-12-22). Mechanics designed from scratch (Inventor) and
3D printed; Mara wires following `docs/wiring.md`. No deadline; work goes in phases
(0 verify inventory, 1 bench electronics, 2 firmware, 3 mechanics, 4 host software,
5 integration).

## Stack
- Host: Python 3.12 on a Raspberry Pi 4, managed with uv (`uv.lock` committed). ruff + pytest.
- Firmware: Arduino C++ via PlatformIO, on 2x Arduino Uno + CNC Shield V3 + A4988.

## Architecture notes
- **Switched to the UR-type arm on 2026-12-25** (Mara): `hardware/arm/ur/`, layout study in `hardware/arm/ur_study/`, top of
  `docs/roadmap.md`. J2, J3, J4 are parallel, the wrist is offset (no wrist centre), J5 and J6 use a NEMA 14 each, no belt. Ratios 11 / 72 /
  42 / 36 / 25 / 5, links 110 + 100 mm, one flat 285 x 285 x 78 mm box (`hardware/base_ur/`, in design). Two I2C multiplexers (J1, J5).
  The slim arm (`hardware/arm/slim/`, `base_slim/`) and the drive, link, base and encoder notes below are older; where they differ, the UR arm wins.
- 24 V S-360-24 PSU -> 5 A fuse -> both shields. No E-stop (Mara's decision): the inlet's
  mains switch is the power stop, plus a software stop in firmware. XL4015 5 V buck for the MG996R gripper
  servo only; Pi has its own USB-C supply. Details: `docs/wiring.md`.
- Base (`hardware/base/`): printed box behind the arm holds the PSU, Pi, both Unos, XL4015,
  driver fan and the inlet (LCD power meter dropped 2026-12-11); internal wall separates the mains bay. J1 tile
  in front. One master part (`Base_Master.ipt`), printable halves are derived from it.
- Uno A: J1 base, J2 shoulder, J3 elbow (X/Y/Z). Uno B: J4 wrist lift, J5 wrist turn,
  J6 tool roll (X/Y/Z) + gripper servo on A3. J2-J4 axes are parallel, so the inverse kinematics has a
  closed-form solution (`docs/kinematics.md`). Singular at J5 = +-90 deg, elbow straight, wrist beside the base axis.
- `src/robotic_arm/` - host: kinematics, trajectory timing, serial link to both Unos.
  Boards are coordinated by sending equal-duration moves; step generation stays on the Unos.
- `firmware/joint_controller/` - phase-1 jog test (`-e jog`) and the joint controller (`-e uno_a`,
  `-e uno_b`). Protocol: `firmware/README.md`; Pi side: `link.py`. The Uno makes the speed ramp.
- Every joint uses a 3D-printed single-stage cycloidal drive, motor at the joint (no belts,
  except one closed GT2 belt inside J5, Mara 2026-12-22: `hardware/arm/wrist/README.md`).
  Exceptions since 2026-12-22: J2 and J3 get a 3:1 gear pair before the cycloid, J6 is a flat
  planetary. Ratios: base 10:1, shoulder 60:1 (3 x 20), elbow 30:1 (3 x 10), J4 10:1, J5 30:1,
  J6 5:1. Links 110 + 100 mm, tool <= 100 mm from the wrist centre. No spring (Mara).
  Wrist motors are light (NEMA 17 pancake / NEMA 14). Sizing: `docs/mechanics.md`.
  Motors: J1 and J2 = C003 (39 mm), J3 and J4 = C004 (33 mm; J4 sits beside the elbow),
  J5 = C005 pancake (22 mm), J6 to buy. Torques are assumed, not measured (M1 test
  skipped 2026-12-14); C003 is proven in M2. No datasheets exist.
- Parts: `Component_Inventory.xlsx` (on hand), `docs/bom.md` (roles + to buy).
- Joint feedback: AS5600 absolute encoder at each joint output, read by the Pi via a TCA9548A
  mux (`docs/wiring.md` section 8). No limit switches or homing. Plan frozen 2026-12-10.
- Links: closed load-carrying spine + removable half shell on magnets (no load on the magnets).
- Operator UI: 7" Waveshare touchscreen on the Pi (HDMI + USB), own case beside the base.
- Look: UR3-style, round joint "cans" + tubular links (Mara, 2026-12-10). Every can uses a hollow-centre drive: motor off-axis behind the back plate,
  printed gear pair (3:1 at J2/J3) to a hollow eccentric, magnet on a stalk from the output through the
  eccentric, AS5600 under the back cover.
- Keep hardware calibration (steps/mm, joint limits, encoder zero offsets) in config files,
  not in code. SI units; non-SI values carry the unit in the name (`angle_deg`, `pitch_mm`).

## Commands
- `uv run pytest` - tests
- `uv run ruff format .` / `uv run ruff check .` - format and lint
- `uv run robotic-arm` - entry point

## Conventions
Follow ~/Work/Claude/preferences/ (git-workflow.md, code-style.md, docs-style.md).
