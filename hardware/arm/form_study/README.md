# Form study: how the arm could look, 2026-12-22

Space and looks study with simple shapes. **Not a drive design, nothing here is ready to print.**
Frame and wrist arrangement: `../wrist/README.md`. J1, J2v2, J3 and the wrist blocks are the existing files, referenced.

- `Arm_FormStudy.iam`: whole arm. Pose = assembly parameters `q2` to `q6`. Design views `J4 V1` and `J4 V2` switch the variant.
- `FormStudy_Params.ipt`: all shared sizes, linked to the wrist and J3 parameters. `chk_*` must stay above 0, except `chk_shaft`
  (below 0 = the shaft reaches the front of disc 2) and `chk_side_v1` (below 0 today: V1 fails).
- `cable_loop.py`: calculates the cable shapes (`loops.json`). The `FS_Loop_*` parts are swept from it and **do not follow
  the parameters or `q4`**: show the loop that belongs to the pose, and rerun the script after changing a cable or drum size.
- **Closing Inventor: answer No to saving `J1.iam` and `J2v2.iam`.** Opening this assembly marks them as changed.

## J4 variants

| | V1: motor 30 mm off axis | V2: motor on the axis |
|---|---|---|
| Drive body | dia 80 mm plus bump, 60 mm to the outside | dia 77 mm, smooth |
| With cable loop and cover | 76 mm radius | **54.6 mm radius** (16 mm over the drum, on about 2/3 of the way round) |
| Length | 100 mm (estimate) | 95 mm drive, 100 mm with the cable cover |
| Drive mass, solid (estimate) | about 0.62 kg | about 0.62 kg |
| Cable cover + cap (CAD) | 101 g | 65 g |
| J4 = 90 deg | cable hits the upper-arm cover | clear |

**V2 fits.** Stack from the motor face: 4 mm plate, 1 mm gap, two 7 mm discs 1 mm apart, so disc 2 ends at 20.0 mm. The C004
shaft is 20.1 mm long. The 6802 in disc 2 ends at 19 mm. The motor bearings carry the rear of the eccentric, a 6800 in the
output hub the front. The motor screws must be countersunk, there is no room for heads.

**V2 encoder:** ring gear on the output plate (122 teeth, module 0.5), 12-tooth pinion on a 3 mm shaft beside the motor, second
12-tooth pinion, 72-tooth gear with the magnet behind the motor. The encoder turns 1.69 times as far as J4: 322 deg over
+-95 deg, 38 deg to spare. Software divides by 1.694. Gear play adds an estimated 0.5 deg to the reading.

## J4 cable loop
Assumed, not measured: five cables in a 13 mm sleeve, at least 25 mm bend radius.
- Both clamps at the same angle does not work in one layer: the two ends would lie on top of each other at J4 = 0. Here the
  fixed clamp is at -87 deg (bottom) and the moving clamp at +38 deg, which also leads the cable over the J5 motor.
- 218 mm between the clamps, about 340 mm from the J3 side to the fork.

| J4, deg | 90 | 45 | 0 | -45 | -90 |
|---|---|---|---|---|---|
| Smallest bend radius, mm (calculated) | 22.3 | 34.6 | 32.8 | 25.7 | 23.3 |

The ends are slightly below 25 mm. The model ignores friction, gravity and twist.

## Checks in CAD
- V2 with loop: no overlap at J4 = -90, -45, 0, 45, 90, each with J5 = -105, 0, 105 and with J3 = -150 to 150 (7 angles).
  Control: a loop at the wrong J4 angle was reported as a clash.
- Smallest gaps: cable to roll plate 0.3 mm, to J5 motor 0.6 mm, to cover 1.0 mm. Too tight for a real cable.

## Covers and J2
Covers that load J2, without the upper arm's own: 187 g with V2 (J3 62, J4 65, J5 41, disc and gripper 19).
J2 safety factor (calculated from estimated masses): **2.33 to 2.22**; everything but the covers 20 % heavier: 2.09 to 2.00.

## Open points
- Bench test the cable loop before J4 is designed in detail.
- J3 loop: a 13 mm sleeve in the 13 mm gap has no clearance and jams. It is not modelled, the gap is left open here.
- Not designed: cover fixings, vents, ring-pin seats and screws in V2, ring gear on the output plate, clamps.
- The J3 and J4 motors sit behind two walls: check the temperature.
- The rounded rims need support, or a chamfer on the bed side.
