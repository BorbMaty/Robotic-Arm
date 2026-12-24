# Simulation report before printing (2026-12-24)

Slim arm with the CAD masses and the present V gripper, 0.5 kg payload, standing free on the floor.
Rebuild:
- `uv run python -m robotic_arm.gate`: loads, tipping, safe payload
- `uv run python -m robotic_arm.gate config/loads_parallel_gripper.toml`: the same with the planned gripper
- `uv run python -m robotic_arm.workspace`: reach
- `uv run python simulation/tools/check_bodies.py`: collision bodies against the CAD (needs the CAD export)

## Result

**The arm passes on paper, but only if the printed drives reach the assumed 70 % efficiency.** At 60 % the shoulder (J2)
and elbow (J3) drop below the target. Neither the efficiency nor the motor torques have been measured, so the J2 load test decides.

| Question | Result | Target | Pass |
|---|---|---|---|
| J2 / J3 holding, CAD masses, 70 % | SF 2.11 / 2.20 | 2 | yes |
| J2 / J3 holding, 20 % heavier, 70 % | SF 1.87 / 1.98 | 1.5 | yes |
| J2 / J3 holding, CAD masses, 60 % | SF 1.81 / 1.88 | 2 | **no** |
| J2 / J3 holding, 20 % heavier, 60 % | SF 1.60 / 1.70 | 1.5 | yes |
| Tipping, worst pose, still | 2.31 (2.16 heavier) | 2 | yes |
| Tipping with the normal 0.3 s ramp | 2.21 (2.06) | 1.5 | yes |
| Tipping with a 5 N push down | 1.56 (1.52) | 1.5 | yes |
| Tipping in a 0.05 s stop | 1.58 (1.52) | above 1: never used, see finding 1 | yes |
| Collisions | all 62 contacts in 300 random poses found | none missed | yes |

SF = torque the joint can give / torque it needs. Below 1 the motor slips. The tipping targets 2 and 1.5 are those of the base box
(`hardware/base_slim/checks.py`).

## What to measure

**J2 load test:** the worst holding torque is 5.5 N*m at J2 and 3.3 N*m at J3. So on the bench J2 should hold **11 N*m**
and J3 **6.7 N*m** (SF 2). With 20 % heavier parts, SF 1.5 needs 9.3 and 5.6 N*m. Less than 8.2 N*m at J2 means SF below
1.5 even with the CAD masses. Example: 11 N*m is 3.7 kg on a 0.30 m lever.

Safe payload by efficiency (largest mass that keeps SF 2 / SF 1.5 on every joint, holding still):

| Efficiency | CAD masses | 20 % heavier |
|---|---|---|
| 70 % | 0.58 / 0.82 kg | 0.39 / 0.79 kg |
| 60 % | 0.36 / 0.68 kg | 0.18 / 0.61 kg |
| 54 % | 0.23 / 0.60 kg | 0.05 / 0.44 kg |

## With the parallel gripper (calculated, no CAD yet)

The planned gripper opens 83 mm in parallel and weighs 117 g by calculation, 36 g more than the present one (81 g). Same search,
0.5 kg payload at 100 mm, its centre of mass estimated 77 mm in front of the wrist centre and 12 mm to the side:

| | J2 | J3 | Tipping, still / push / 0.05 s stop |
|---|---|---|---|
| CAD masses, 70 % | SF 2.06 | 2.13 | 2.25 / 1.52 / 1.53 |
| CAD masses, 60 % | **1.76** | **1.83** | same |
| 20 % heavier, 70 % | 1.82 | 1.91 | 2.09 / **1.49** / 1.47 |
| 20 % heavier, 60 % | 1.56 | 1.64 | same |

With parts 20 % heavier, a 5 N push gives 1.49, just below the 1.5 target: weigh the printed parts and the box before deciding on more box weight.
Otherwise 0.5 kg still passes at 70 %; the payload that keeps SF 2 falls from 0.58 to 0.54 kg (at 60 %: from 0.36 to 0.33 kg). The J2 load test
should then reach 11.3 N*m. Two limits of the gripper itself: if one jaw is blocked and the servo stalls, the gear teeth and
the idler pin seat are overloaded (66 of 45 MPa, 43 of 33 MPa), and a 78 mm cylinder lying across the jaws does not fit in front of the servo.
Reach and collisions with this gripper are not simulated: they need its CAD.

## Findings

1. **J1 slips in a very sudden stop** (0.05 s from top speed: SF 0.62, 0.57 heavier). The normal 0.3 s ramp has SF 3.75, and
   `link.py` always uses it. The firmware would accept 50 ms (`MIN_RAMP_MS`), so nobody should send ramps under about 0.15 s.
2. **A 5 N sideways push at full reach can turn J1** (SF 0.98). The output encoder sees it, but the arm has to react.
3. **Picking up from the floor works in a ring of about 19 to 28 cm** from the J1 axis with the tool straight down, to about
   100 deg on each side. Tilted, the grip point reaches about 38 cm.
4. **The elbow folds to about -104 and +94 deg, not 114:** the forearm comes too close to the shoulder. The 8 mm margin
   for print errors and play is a choice (`config/collision.toml`). With the arm low, the floor or box stops it sooner.
5. **The arm can't reach the display** where it stands in the model (412 mm away, the arm reaches 397 mm).

## Method

- Loads: 24 000 random poses per weight scenario inside the joint limits, colliding ones dropped, the worst ones refined with small
  random steps. A second run with other random numbers gave the same torques and tipping factors within 0.01.
- Torques: gravity plus inertia of point masses (`docs/kinematics.md`). Speeding up, stopping and pushes are added in the worst direction,
  so those rows are upper bounds.
- Reach: 2 cm grid, inverse kinematics, then the collision check. A point counts if the arm fits there; the way to it is
  checked by the controller before each program.
- Collisions: cylinders and boxes around every CAD part, compared with the real CAD surfaces. A contact is
  less than 4 mm between CAD surfaces, for the pairs in `collision.PAIRS`. 0 missed of 62 still allows a miss rate of about 5 % (95 % confidence).

## Not covered

- Strength and bending of the printed parts: the stress analysis in Inventor is still to do.
- Real motor torque and drive efficiency (assumed 0.25 / 0.08 N*m and 70 %), play and wear.
- Reach and collisions of the new parallel gripper; rerun everything when its CAD is final.
- Anything that drives the Unos without the UI's controller (`link.py`, `motion.move_to_pose`): it has no collision check yet.
- Cables, a held object and contacts inside the wrist in the collision check.
- What the arm does when the power is cut: the drives may turn backwards and let it sink. Try it in the J2 load test.
- Speed of the collision check on the Raspberry Pi (3 to 5 ms of a 20 ms tick on the PC).
