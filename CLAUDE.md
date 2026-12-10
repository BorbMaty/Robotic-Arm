# robotic-arm - project context

## Purpose
Design and build a 5-DOF robotic arm + gripper from a salvaged Magician Max 3D printer.
Target ~250 g payload at ~40 cm reach. Mechanics designed from scratch (Inventor) and
3D printed; Mara wires following `docs/wiring.md`. No deadline; work goes in phases
(0 verify inventory, 1 bench electronics, 2 firmware, 3 mechanics, 4 host software,
5 integration).

## Stack
- Host: Python 3.12 on a Raspberry Pi 4, managed with uv (`uv.lock` committed). ruff + pytest.
- Firmware: Arduino C++ via PlatformIO, on 2x Arduino Uno + CNC Shield V3 + A4988.

## Architecture notes
- 24 V S-360-24 PSU -> 5 A fuse -> both shields. No E-stop (Mara's decision): the inlet's
  mains switch is the power stop, plus a software stop in firmware. XL4015 5 V buck for the MG996R gripper
  servo only; Pi has its own USB-C supply. Details: `docs/wiring.md`.
- Uno A: base, shoulder, elbow (X/Y/Z). Uno B: wrist pitch, wrist roll (X/Y) + servo on D11.
- `src/robotic_arm/` - host: kinematics, trajectory timing, serial link to both Unos.
  Boards are coordinated by sending equal-duration moves; step generation stays on the Unos.
- `firmware/joint_controller/` - currently the phase-1 jog test; becomes the joint controller.
- Planned reductions (first pass, to verify in CAD): shoulder ~25:1, elbow ~10:1,
  base ~10:1, wrist 3-5:1. Wrist motors sit near the elbow/base and drive the wrist by belt.
- Parts: `Component_Inventory.xlsx` (on hand), `docs/bom.md` (roles + to buy).
- Keep hardware calibration (steps/mm, joint limits, homing offsets) in config files,
  not in code. SI units; non-SI values carry the unit in the name (`angle_deg`, `pitch_mm`).

## Commands
- `uv run pytest` - tests
- `uv run ruff format .` / `uv run ruff check .` - format and lint
- `uv run robotic-arm` - entry point

## Conventions
Follow ~/Work/Claude/preferences/ (git-workflow.md, code-style.md, docs-style.md).
