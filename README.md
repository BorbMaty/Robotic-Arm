# robotic-arm

A fully fledged robotic arm designed from a salvaged 3D printer: its steppers, drivers,
rails and electronics are reused for the arm's joints.

## Layout
- `src/robotic_arm/` - host-side Python (kinematics, control, communication with firmware)
- `firmware/` - microcontroller code (platform TBD, see `firmware/README.md`)
- `tests/` - pytest suite
- `Component_Inventory.xlsx` - parts salvaged from the printer

## Run
```sh
uv sync
uv run robotic-arm
```

## Test and lint
```sh
uv run pytest
uv run ruff format --check .
uv run ruff check .
```
