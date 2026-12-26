# Simulation report before printing (2026-12-25)

UR-type arm (`hardware/arm/ur/`) with its CAD masses and the parallel gripper (CAD, 117.6 g, opens 83 mm), 0.5 kg payload, on the flat
285 x 285 mm box, standing free on the floor. The report on the slim arm is in the git history (2026-12-24).
Rebuild:
- `uv run python -m robotic_arm.gate`: loads, tipping, safe payload
- `uv run python -m robotic_arm.workspace`: reach
- `uv run python simulation/tools/check_bodies.py`: collision bodies against the CAD (needs the CAD export)

## Result

**The arm passes on paper, now also at 60 % drive efficiency with the CAD masses.** Neither the efficiency nor the motor torques have
been measured, so the J2 load test still decides.

| Question | Result | Target | Pass |
|---|---|---|---|
| J2 / J3 / J4 holding, CAD masses, 70 % | SF 2.35 / 2.89 / 2.55 | 2 | yes |
| J2 / J3 / J4 holding, 20 % heavier, 70 % | SF 2.06 / 2.59 / 2.42 | 1.5 | yes |
| J2 / J3 / J4 holding, CAD masses, 60 % | SF 2.02 / 2.47 / 2.19 | 2 | yes, J2 barely |
| J2 / J3 / J4 holding, 20 % heavier, 60 % | SF 1.77 / 2.22 / 2.08 | 1.5 | yes |
| Tipping, worst pose, still | 2.73 (2.63 heavier) | 2 | yes |
| Tipping with the normal 0.3 s ramp | 2.56 (2.47) | 1.5, as for the push | yes |
| Tipping with a 5 N push down | 1.91 (1.90) | 1.5 | yes |
| Tipping in a 0.05 s stop | 1.82 (1.76) | above 1: never used, see finding 1 | yes |

SF = torque the joint can give / torque it needs. Below 1 the motor slips. J5 and J6 have at least 2.7 when holding. The box in the
tipping rows is 1.19 kg of print (slicer), a PSU of 0.95 kg and 0.40 kg of other electronics (both estimated).

Two programs agree: `hardware/arm/ur/loads.py` has its own code and every single CAD part, and gives J2 2.35 and tipping 2.71 / 1.90.

## What to measure

**J2 load test:** the worst holding torque is 5.36 N*m at J2 and 2.55 N*m at J3. So on the bench J2 should hold **10.7 N*m** and J3
**5.1 N*m** (SF 2). With 20 % heavier parts, SF 1.5 needs 9.1 and 4.3 N*m. Less than 8.0 N*m at J2 means SF below 1.5 even with the CAD
masses. Example: 10.7 N*m is 3.6 kg on a 0.30 m lever.

Safe payload by efficiency (largest mass that keeps SF 2 / SF 1.5 on every joint, holding still):

| Efficiency | CAD masses | 20 % heavier |
|---|---|---|
| 70 % | 0.69 / 0.95 kg | 0.56 / 0.95 kg |
| 60 % | 0.51 / 0.82 kg | 0.28 / 0.78 kg |
| 54 % | 0.35 / 0.72 kg | 0.11 / 0.62 kg |

## The gripper

- **Blocked jaw, open:** if only one jaw is blocked and the servo stalls (about 0.9 N*m), the gear teeth and the idler pin seat are
  overloaded (66 of 45 MPa, 43 of 33 MPa). Limiting the servo travel does not help then, only its torque: 0.56 N*m is needed for 0.5 kg,
  about 0.61 N*m is the limit of the teeth.
- **The grip point moves:** 86.5 mm from the J5 axis at half stroke, 8 mm less closed and fully open. The controller, the reach map and the
  loads use 86.5 mm, so X/Y/Z is up to 8 mm off along the tool.
- A 78 mm cylinder fits standing upright, not lying across the jaws.

## Findings

1. **J1 slips in a very sudden stop** (0.05 s from top speed: SF 0.64, 0.57 heavier). The normal 0.3 s ramp has SF 3.84, and
   `link.py` always uses it. The firmware would accept 50 ms (`MIN_RAMP_MS`), so nobody should send ramps under about 0.15 s.
2. **A 5 N sideways push at full reach leaves J1 a factor of only 1.13.** If it slips, the output encoder sees it, but the arm has to react.
3. **Picking up with the tool straight down works 18 to 27 cm from the J1 axis** at 5 cm height (20 to 26 cm at 3 cm), over the front and both
   sides. Lower or closer the box is in the way: J1 stands 11 cm behind its front edge. Tilted, the grip point reaches about 33 cm.
4. **About half of all joint combinations are free** (random poses, 8 mm margin). Most of the others are the gripper against the J4 can:
   the short wrist can fold back onto itself. The controller refuses them.
5. **The display is out of reach**, with about 4 cm of room. A held object can still touch it: the check does not know what the gripper holds.
6. **J6 passes the J4 can and the forearm with 2 mm by design.** The check keeps 1 mm there instead of 8 (`wrist_margin_mm`). It holds only if the
   printed wrist keeps the CAD sizes, so check this gap at assembly, before the motors run.

## Method

- Loads: 24 000 random poses per weight scenario inside the joint limits, colliding ones dropped, the worst ones refined with small
  random steps. A second run with other random numbers gave the same torques and tipping factors within 0.01.
- Torques: gravity plus inertia of point masses (`docs/kinematics.md`). Speeding up, stopping and pushes are added in the worst direction,
  so those rows are upper bounds.
- Reach: 2 cm grid, inverse kinematics, then the collision check. A point counts if the arm fits there; the way to it is
  checked by the controller before each program.
- Collisions: cylinders and boxes around every CAD part. In 500 random poses the check found all 209 collisions that the separate check of the
  layout study finds (`hardware/arm/ur_study/study.py`); that one was compared with the clashes Inventor reports.
  Against the CAD surfaces themselves: 160 random poses, 48 contacts, none missed. That still allows a miss rate of about 6 % (95 % confidence).

## Not covered

- Strength and bending of the printed parts: the stress analysis in Inventor is still to do.
- Real motor torque and drive efficiency (assumed 0.25 / 0.08 N*m and 70 %), play and wear.
- The gripper takes the same space in the collision check for every opening, as if it were open: a closed one stops a little early.
- Anything that drives the Unos without the UI's controller (`link.py`, `motion.move_to_pose`): it has no collision check yet.
- Cables, a held object and contacts inside the wrist in the collision check.
- What the arm does when the power is cut: the drives may turn backwards and let it sink. Try it in the J2 load test.
- Speed of the collision check on the Raspberry Pi (3 to 5 ms of a 20 ms tick on the PC). A program is refused if checking all its
  legs takes over 15 s (`CHECK_TIMEOUT_S`); about 0.2 s per long leg on the PC.
