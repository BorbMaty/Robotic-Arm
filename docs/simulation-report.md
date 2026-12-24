# Simulation report before printing (2026-12-24)

Slim arm with the CAD masses and the parallel gripper (CAD, 117.6 g, opens 83 mm), 0.5 kg payload, standing free on the floor.
Rebuild:
- `uv run python -m robotic_arm.gate`: loads, tipping, safe payload
- `uv run python -m robotic_arm.gate config/loads_old_gripper.toml`: the same with the old gripper, which opened in a V
- `uv run python -m robotic_arm.workspace`: reach
- `uv run python simulation/tools/check_bodies.py`: collision bodies against the CAD (needs the CAD export)

## Result

**The arm passes on paper, but only if the printed drives reach the assumed 70 % efficiency.** At 60 % the shoulder (J2)
and elbow (J3) drop below the target. Neither the efficiency nor the motor torques have been measured, so the J2 load test decides.

| Question | Result | Target | Pass |
|---|---|---|---|
| J2 / J3 holding, CAD masses, 70 % | SF 2.06 / 2.14 | 2 | yes |
| J2 / J3 holding, 20 % heavier, 70 % | SF 1.82 / 1.92 | 1.5 | yes |
| J2 / J3 holding, CAD masses, 60 % | SF 1.77 / 1.83 | 2 | **no** |
| J2 / J3 holding, 20 % heavier, 60 % | SF 1.56 / 1.64 | 1.5 | yes |
| Tipping, worst pose, still | 2.25 (2.09 heavier) | 2 | yes |
| Tipping with the normal 0.3 s ramp | 2.14 (1.99) | 1.5, as for the push | yes |
| Tipping with a 5 N push down | 1.52 (**1.49** heavier) | 1.5 for the CAD masses | yes, barely |
| Tipping in a 0.05 s stop | 1.54 (1.48) | above 1: never used, see finding 1 | yes |
| Collisions | all 66 contacts in 300 random poses found | none missed | yes |

SF = torque the joint can give / torque it needs. Below 1 the motor slips. The tipping targets 2 and 1.5 are those of the base box
(`hardware/base_slim/checks.py`).

## What to measure

**J2 load test:** the worst holding torque is 5.6 N*m at J2 and 3.4 N*m at J3. So on the bench J2 should hold **11.3 N*m**
and J3 **6.9 N*m** (SF 2). With 20 % heavier parts, SF 1.5 needs 9.5 and 5.8 N*m. Less than 8.4 N*m at J2 means SF below
1.5 even with the CAD masses. Example: 11.3 N*m is 3.8 kg on a 0.30 m lever.

Safe payload by efficiency (largest mass that keeps SF 2 / SF 1.5 on every joint, holding still):

| Efficiency | CAD masses | 20 % heavier |
|---|---|---|
| 70 % | 0.54 / 0.79 kg | 0.35 / 0.76 kg |
| 60 % | 0.33 / 0.66 kg | 0.14 / 0.57 kg |
| 54 % | 0.20 / 0.58 kg | 0.01 / 0.39 kg |

## The gripper

It is 36 g heavier than the old one, which opened in a V. The old one had J2 / J3 SF 2.11 / 2.20, tipping 2.31 still and 1.56 pushed.

- **Blocked jaw, open:** if only one jaw is blocked and the servo stalls (about 0.9 N*m), the gear teeth and the idler pin seat are
  overloaded (66 of 45 MPa, 43 of 33 MPa). Limiting the servo travel does not help then, only its torque: 0.56 N*m is needed for 0.5 kg,
  about 0.61 N*m is the limit of the teeth.
- **The grip point moves:** 100 mm from the wrist centre at half stroke, 92 mm closed and fully open. The controller, the reach map and the
  loads use 100 mm, so X/Y/Z is up to 8 mm off along the tool.
- A 78 mm cylinder fits standing upright, not lying across the jaws.

## Findings

1. **J1 slips in a very sudden stop** (0.05 s from top speed: SF 0.61, 0.55 heavier). The normal 0.3 s ramp has SF 3.64, and
   `link.py` always uses it. The firmware would accept 50 ms (`MIN_RAMP_MS`), so nobody should send ramps under about 0.15 s.
2. **A 5 N sideways push at full reach can turn J1** (SF 0.98). The output encoder sees it, but the arm has to react.
3. **Picking up from the floor works in a ring of about 19 to 28 cm** from the J1 axis with the tool straight down, to about
   100 deg on each side. Tilted, the grip point reaches about 38 cm. The jaw tips stand up to 11 mm in
   front of the grip point, so straight down the grip point stays at least 12 mm above the floor.
4. **The elbow folds to about -104 and +94 deg, not 114:** the forearm comes too close to the shoulder. The 8 mm margin
   for print errors and play is a choice (`config/collision.toml`). With the arm low, the floor or box stops it sooner.
5. **The display stands at the edge of the reach.** The check stops the arm before it, because the simplified bodies would meet; the
   real parts stay at least 12 mm apart. 2 cm farther away the display would never stop the arm.
6. **The gripper's flange screws pass the J6 encoder mount with only 0.2 mm of room.** The collision check does not see it (parts inside the
   wrist). Fix it before printing: `hardware/arm/slim/gripper_parallel/README.md`, "Open points".

## Method

- Loads: 24 000 random poses per weight scenario inside the joint limits, colliding ones dropped, the worst ones refined with small
  random steps. A second run with other random numbers gave the same torques and tipping factors within 0.01.
- Torques: gravity plus inertia of point masses (`docs/kinematics.md`). Speeding up, stopping and pushes are added in the worst direction,
  so those rows are upper bounds.
- Reach: 2 cm grid, inverse kinematics, then the collision check. A point counts if the arm fits there; the way to it is
  checked by the controller before each program.
- Collisions: cylinders and boxes around every CAD part, compared with the real CAD surfaces. A contact is
  less than 4 mm between CAD surfaces, for the pairs in `collision.PAIRS`. 0 missed of 66 still allows a miss rate of about 5 % (95 % confidence).

## Not covered

- Strength and bending of the printed parts: the stress analysis in Inventor is still to do.
- Real motor torque and drive efficiency (assumed 0.25 / 0.08 N*m and 70 %), play and wear.
- The gripper takes the same space in the collision check for every opening, as if it were open: a closed one stops a little early.
- Anything that drives the Unos without the UI's controller (`link.py`, `motion.move_to_pose`): it has no collision check yet.
- Cables, a held object and contacts inside the wrist in the collision check.
- What the arm does when the power is cut: the drives may turn backwards and let it sink. Try it in the J2 load test.
- Speed of the collision check on the Raspberry Pi (3 to 5 ms of a 20 ms tick on the PC). A program is refused if checking all its
  legs takes over 15 s (`CHECK_TIMEOUT_S`); about 0.2 s per long leg on the PC.
