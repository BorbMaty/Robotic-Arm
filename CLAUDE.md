# robotic-arm - project context

## Purpose
Design and build a fully fledged robotic arm from a salvaged 3D printer (reusing its
steppers, drivers, rails, PSU and controller where possible).

## Stack
- Host: Python 3.12, managed with uv (`uv.lock` committed). ruff + pytest.
- Firmware: microcontroller code in `firmware/`. Platform not decided yet
  (MicroPython / Arduino / reflashed printer board).

## Architecture notes
- `src/robotic_arm/` - host package: kinematics, trajectory planning, serial link to firmware.
- `firmware/` - low-level motor control, endstops, safety limits.
- Hardware inventory lives in `Component_Inventory.xlsx`.
- Keep hardware calibration (steps/mm, joint limits, homing offsets) in config files,
  not in code. SI units; non-SI values carry the unit in the name (`angle_deg`, `pitch_mm`).

## Commands
- `uv run pytest` - tests
- `uv run ruff format .` / `uv run ruff check .` - format and lint
- `uv run robotic-arm` - entry point

## Conventions
Follow ~/Work/Claude/preferences/ (git-workflow.md, code-style.md, docs-style.md).
