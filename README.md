# P.Ö.T.Y.I. (robotic-arm)

A 6-DOF, UR3-like robotic arm with a gripper, built from a salvaged Magician Max
3D printer: its steppers, drivers and electronics are reused, the mechanics are designed from
scratch in Inventor and 3D printed. Target: 500 g payload at ~30 cm reach.

**Status (2026-12-25):** the UR-type arm is a CAD draft, not printed yet. The software runs against a simulated arm;
nothing drives the real motors from the UI yet, and the gripper servo has no firmware.

![Touchscreen UI with the arm in 3D](docs/img/ui.png)

Order of work: `docs/roadmap.md`. Signed-off requirements: `docs/requirements.md`.

## Architecture
- **Host:** Raspberry Pi 4, Python 3.12. Kinematics (closed-form FK/IK), trajectory timing and
  the serial link to both boards. Joint angles come from an AS5600 absolute encoder at each
  joint output, read over I2C through a TCA9548A mux. No limit switches, no homing.
- **Firmware:** 2x Arduino Uno + CNC Shield V3 + A4988. Uno A drives J1-J3, Uno B drives
  J4-J6 and the MG996R gripper servo. The host keeps them in step by sending equal-duration
  moves; step generation stays on the Unos.
- **Mechanics:** UR3 joint layout with round joint "cans" on one flat box: `hardware/arm/ur/README.md` (ratios, masses, safety
  factors, open points). Every drive is printed. `docs/mechanics.md` has the summary; the rest of it describes an earlier arm.
- **Simulation:** one Python controller owns motion, limits and STOP. The touchscreen page (three.js) and the Unity
  scene both read its state, so they show the same movement.
- **Power:** 24 V S-360-24 PSU -> 5 A fuse -> both shields; XL4015 5 V buck for the servo.
  The mains inlet switch is the power stop. Details: `docs/wiring.md`, `docs/psu.md`.

## Layout
- `src/robotic_arm/` - host package: `kinematics`, `motion`, `encoders`, `loads`, `analysis` (Jacobian, singularity, torque), `config`, simulators, touch UI (`controller`, `ui`, `web/`), serial link to the Unos (`link`)
- `config/` - `arm.toml`: hardware calibration (link lengths, drive ratios, joint limits, encoder offsets); `loads.toml`: masses and motor torques
- `simulation/` - Unity scene of the arm, box and display from the original CAD (`simulation/README.md`)
- `firmware/joint_controller/` - PlatformIO project: jog test and joint controller (`firmware/README.md`)
- `hardware/` - Inventor models: `arm/ur/` (current arm, one folder per joint), `base_ur/` (flat electronics box),
  `display_case/`, `test_rig/` (M1 torque drum). Kept as reference: the other folders in `arm/`, `base/`, `base_slim/`, `archive/`.
- `docs/` - wiring, PSU, BOM, mechanics, roadmap, the formulas behind the arm (`kinematics.md`); LaTeX guides in `assembly/base/`,
  `tests/m1_torque/` and `wiring_hu/` (Hungarian), build with `latexmk -pdf`
- `tests/` - pytest suite
- `docs/bom.md` - parts, their roles and what to buy (`Component_Inventory.xlsx`, the list of parts on hand, is kept locally, not in the repo)

## Run
```sh
uv sync
uv run python -m robotic_arm.sim          # animated arm tracing a square with the real IK
uv run python -m robotic_arm.teleop_sim   # interactive: joint and pose sliders
uv run python -m robotic_arm.ui           # touchscreen UI on the simulated arm: http://127.0.0.1:8000
uv run python -m robotic_arm.loads        # joint torques and tipping per weight scenario
uv run python -m robotic_arm.gate         # worst case over all collision-free poses, see docs/simulation-report.md
```
The 3D view of the touchscreen UI needs `uv run python simulation/tools/web_model.py` once, and again after a CAD export
(`simulation/README.md`); without it the page works, only the picture is missing.
On the Pi, copy `src/robotic_arm/web/model.json` and `model.bin` from the PC: the script needs the CAD export, which is not in git.

**Collisions and workspace:** `config/collision.toml` holds simple bodies around the CAD parts; jogs brake before contact and
programs are checked before they start. After a change there or in `config/arm.toml`, run `uv run python -m robotic_arm.workspace`
to update the workspace map of the page.

**Unity:** start the UI, open `simulation/` in Unity 6000.6.3f1 and press Play: the arm follows the page. The first time,
and after a CAD change, rebuild the scene as described in `simulation/README.md`.

**STOP** on the page stops at one tap; hold it for 1 s to release. It is a software stop only, the mains switch cuts the power.

`uv run robotic-arm` is a placeholder until the control loop exists.

## Test and lint
```sh
uv run pytest
uv run ruff format --check .
uv run ruff check .
```
