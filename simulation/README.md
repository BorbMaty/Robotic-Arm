# Unity simulation of P.Ö.T.Y.I.

The UR-type arm, its base box and the display on an empty floor, with the original CAD parts. Unity 6000.6.3f1, URP.
Unity shows the look, the motion and close parts in red. Collisions, reach, torque and tipping are calculated in Python: `docs/simulation-report.md`.

## Use
1. `uv run python -m robotic_arm.ui`, then open http://127.0.0.1:8000 in the browser.
2. Open `simulation/` in Unity Hub, open `Assets/Scenes/Sim.unity`, press Play. The scene is not in git: on a fresh clone do "Rebuild" below first.
3. Jog the arm in the browser: Unity follows. In Unity: drag turns the view, the wheel zooms, R shows everything again, F hides the formulas.
   Parts that got too close to each other turn red, as on the page (`config/collision.toml`).

Unity only shows the arm. Limits, speed and STOP stay in the Python controller, the code that will drive the real arm.
If the controller isn't running, the screen says NOT CONNECTED and the arm keeps its last pose.

## Rebuild after a CAD change
The scene is generated: hand edits to it are lost.
1. Run the mesh export of `hardware/arm/ur/cad/` in the Inventor MCP session (writes `Assets/Models_UR/`, not in git).
   Until the box is designed, `uv run python simulation/tools/ur_box_block.py` writes a plain block of the same size for it.
   The display comes from the earlier export: `Models/Display` copied to `Models_UR/Display`.
2. `uv run python simulation/tools/fk_poses.py` (reference poses from the Python kinematics).
3. In Unity: menu **Potyi > Rebuild scene**. Or with the editor closed, from `simulation/`:
   `Unity.exe -batchmode -quit -projectPath . -executeMethod SimSetup.Run -logFile Logs/setup.log`
4. `uv run python simulation/tools/web_model.py` makes the smaller model of the touchscreen page (`src/robotic_arm/web/`, not in git).

It stops with an error if the size or place of the meshes is more than 0.5 mm off the CAD, or if a joint
position is more than 0.1 mm off the Python kinematics. Pictures go to `Logs/Previews/`.

## Axes
Robot: X forward, Y left, Z up, right-handed. Unity: Z forward, X right, Y up, left-handed.
All conversion is in `Assets/Scripts/RobotFrame.cs`.
