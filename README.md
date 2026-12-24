# P.Ö.T.Y.I. (robotic-arm)

A 6-DOF robotic arm with a spherical wrist and a gripper, built from a salvaged Magician Max
3D printer: its steppers, drivers and electronics are reused, the mechanics are designed from
scratch in Inventor and 3D printed. Target: 500 g payload at ~30 cm reach.

Status and order of work: `docs/roadmap.md`. Signed-off requirements: `docs/requirements.md`.

## Architecture
- **Host:** Raspberry Pi 4, Python 3.12. Kinematics (closed-form FK/IK), trajectory timing and
  the serial link to both boards. Joint angles come from an AS5600 absolute encoder at each
  joint output, read over I2C through a TCA9548A mux. No limit switches, no homing.
- **Firmware:** 2x Arduino Uno + CNC Shield V3 + A4988. Uno A drives J1-J3, Uno B drives
  J4-J6 and the MG996R gripper servo. The host keeps them in step by sending equal-duration
  moves; step generation stays on the Unos.
- **Mechanics:** every joint is a printed cycloidal drive (J2/J3 with a 3:1 gear stage in front, J6 planetary) inside a round "can"
  (UR3-style look), motor off-axis with a hollow centre for the encoder magnet.
  Sizing and ratios: `docs/mechanics.md`.
- **Power:** 24 V S-360-24 PSU -> 5 A fuse -> both shields; XL4015 5 V buck for the servo.
  The mains inlet switch is the power stop. Details: `docs/wiring.md`, `docs/psu.md`.

## Layout
- `src/robotic_arm/` - host package: `kinematics`, `motion`, `encoders`, `config`, simulators, touch UI (`controller`, `ui`), serial link to the Unos (`link`)
- `config/arm.toml` - hardware calibration (link lengths, drive ratios, joint limits, encoder offsets)
- `firmware/joint_controller/` - PlatformIO project: jog test and joint controller (`firmware/README.md`)
- `hardware/` - Inventor models and STLs: `arm/` (one folder per joint: `j1/`, `j2/`, `j3/`),
  `base/` (electronics enclosure), `test_rig/` (M1 torque drum), `archive/` (superseded CAD). Each has a README.
- `docs/` - wiring, PSU, BOM, mechanics, roadmap; LaTeX guides in `assembly/base/`,
  `tests/m1_torque/` and `wiring_hu/` (Hungarian), build with `latexmk -pdf`
- `tests/` - pytest suite
- `Component_Inventory.xlsx` - parts on hand; `docs/bom.md` - roles and what to buy

## Run
```sh
uv sync
uv run python -m robotic_arm.sim          # animated arm tracing a square with the real IK
uv run python -m robotic_arm.teleop_sim   # interactive: joint and pose sliders
uv run python -m robotic_arm.ui           # touchscreen UI on the simulated arm: http://127.0.0.1:8000
uv run python -m robotic_arm.loads        # joint torques and tipping per weight scenario
```
The 3D view of the touchscreen UI needs `uv run python simulation/tools/web_model.py` once, and again after a CAD export
(`simulation/README.md`); without it the page works, only the picture is missing.
On the Pi, copy `src/robotic_arm/web/model.json` and `model.bin` from the PC: the script needs the CAD export, which is not in git.

`uv run robotic-arm` is a placeholder until the control loop exists.

## Test and lint
```sh
uv run pytest
uv run ruff format --check .
uv run ruff check .
```
