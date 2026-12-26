# UR3-type layout study, round 2, 2026-12-25

Mirrored, more compact wrist, and the arm 30 mm in front of the box centre. **Envelope shapes and section layouts, no finished parts.** Round 1 is kept in [v1/](v1/README.md).
Sources: CAD = this model, calc = `study.py` / `wrist.py` (output in `results_v2.txt`), est = estimate. **Motor torques (0.25 / 0.08 N*m) and efficiencies are assumed, not measured.**

Open `US_Arm.iam`. The pose is in `US_Pose.ipt`, all sizes are in `US_Params.ipt`. `chk_min` there is the smallest of all margins and must stay 0 or more.

![upright](img/v2_upright.png)

![new left, round 1 right](img/v2_against_round1.png)

## Result
- **Everything passes with the expected masses.** J2 has SF 2.13 at the old 66:1, only because the wrist is lighter.
- **With all masses 20 % up J2 is at 1.87.** A 72:1 J2 would give 2.32 and 2.04; it needs 7 mm discs and a can 2 mm longer.
- **The wrist cans are 17 to 42 % smaller in volume**, the reach is the same 296 mm.
- **30 mm forward fits and is the limit.** At 31 mm Uno A can no longer be lifted out past the foot. The arm then reaches 30 mm further past the front edge.
- 47 % of the grid poses are free, against 33 % in round 1.

| | Round 1 | Round 2 |
|---|---|---|
| J1 | 100 x 133 mm | 100 x 125 |
| J2, 66:1 | 85 x 134, SF **1.90** (masses +20 %: 1.66) | 85 x 126, SF **2.13** (1.87) |
| J3, 42:1 | 72 x 117, SF 2.44 (2.17) | 72 x 109, SF 2.82 (2.52) |
| J4 | 66 x 102, 42:1, SF 2.33 (2.17) | **60 x 91**, 36:1, SF 2.42 (2.28), 0.40 kg |
| J5 | 66 x 102, 42:1, SF 4.55 (4.41) | **54 x 88**, 25:1, SF 2.63 (2.54), 0.37 kg |
| J6, 5:1 | 58 x 82 | **54 x 78**, SF 2.80, 0.32 kg |
| d4 / d5 / d6 | 82 / 78 / 86.4 mm | 72.3 / 60.5 / 86.5 (J5 on the other side) |
| Moving with J2 / whole arm | 3.35 / 4.81 kg | 3.12 / 4.58 kg |
| Reach from J2 | 296 mm | 296 mm |

Lengths include the caps. J1 to J3 only lost 8 mm of empty cap: the rounding now lies over the motor. SF at efficiency 0.70; at 0.60 / 0.54: J2 1.83 / 1.64, J3 2.41 / 2.17, J4 2.08 / 1.87, J5 2.26 / 2.03.

## Arm forward (front = +X, the electronics side)

| Same wrist, box 285 x 285 | Centred | 30 mm forward |
|---|---|---|
| Tipping still / 5 N push (limits 2.0 / 1.5) | 3.39 / 2.32 | 2.62 / 1.85 |
| Straight down, grip point 30 mm high, past the front edge | 112 mm | **142 mm** |
| The same at the back | 112 mm | 82 mm |
| Straight down at 15 mm | not possible | 240 to 256 mm from J1, front only |
| Leaning back 20 deg, 15 mm high | 79 mm | 109 mm |
| Free poses, coarse grid | 47 % | 47 % |

20 mm: 2.95 / 2.06. 40 mm: 2.31 / 1.65, does not fit. 50 mm: 2.04 / 1.47, fails. With 20 % heavier arm 2.54 / 1.85.

What had to move:
- **Uno A stands on edge** at the front wall and slides up out of a bracket. Its trim pots face the wall: set the motor currents before it goes in.
- Lid fan at the front left, foot 144 instead of 150 mm across, front columns 3 mm closer, bridge wider between mains wall and foot.
- **The PSU terminals are now beside the foot and the bridge** and stay reachable. Their depth of 20 mm is an estimate. The mains wall is unchanged; its lid is 12 mm wider.
- Foot stiffness: 0.14 + 0.39 mm at 300 mm for 7 N*m (round 1: 0.12 + 0.60), 61 N per column screw.

![box open](img/v2_box_open.png)

![box from above](img/v2_box_open_top.png)

## Inside J4, J5, J6

![sections](img/v2_sections.png)

Real bearings, motors and gears: J4 two 6808, J5 two 6806, J6 two 6804; module 0.75. No parts overlap in the layout, and the volumes match the CAD bodies.
The J6 can front now swings past the forearm tube with 2 mm. That sets d4: 12 mm less would cost 9 points of free poses and gain nothing.

| Option (calc) | Diameter x length | SF | |
|---|---|---|---|
| **J4: C005, 36:1** | 60 x 91 | 2.42 | chosen: motor in stock |
| J4: NEMA 14, 36:1 | 54 x 95 | 2.42 | possible, one more motor to buy |
| J4: C005, 25:1 | 60 x 91 | 1.68 | fails |
| **J5: NEMA 14, 26 mm, 25:1** | 54 x 88 | 2.63 | chosen |
| J5: round 36 mm motor, 20 mm | 56 x 82 | 1.65 | fails; its ears make it wider |
| J5: flat NEMA 14, 20 mm | 54 x 82 | 0.94 | fails |
| J5: NEMA 11, 36:1 | 54 x 94 | 1.62 | fails |
| J5: one stage 7:1 | 65 x 78 | 0.74 | fails |
| **J6: NEMA 14, 26 mm, 5:1** | 54 x 78 | 2.80 | chosen; the smaller motors give 1.00 to 1.76 |

**No smaller motor is good enough**, so J5 and J6 keep the 35 x 35 x 26 mm NEMA 14 (e.g. 14HS10-0404S). Usable torque of bought motors = 57 % of the holding torque, assumed:
0.14 N*m [14HS10-0404S](https://www.omc-stepperonline.com/hybrid-stepper-motor/nema-14-bipolar-18deg-14ncm-20ozin-04a-12v-35x35x26mm-4-wires-14hs10-0404s.html) (seen in a search result, page not readable),
0.088 [LDO 36STH20](https://www.bondtech.se/downloads/TDS/HT-LDO-36STH20-1004AHG(XH)-RevA.pdf) (data sheet), 0.05 [flat NEMA 14](https://www.oyostepper.com/goods-21-Nema-14-Stepper-Motor-Bipolar-09-deg-5Ncm-708ozin-05A-5V-35x35x20mm-4-Wires.html) (search result),
0.06 [NEMA 11](https://oyostepper.com/goods-7-Nema-11-Stepper-Motor-Bipolar-18-deg-6Ncm-85ozin-067A-38V-28x28x31mm-4-Wires.html).

Strength at the motor limit: tooth root at most 33 of 45 MPa, contact 41 of 68, pin seats 13 of 33. The length now comes from motor, bearing pair and cable chamber; fewer gear stages are not possible.

## What limits J1 to J3

| Joint | Limited by | Possible |
|---|---|---|
| J1 | cable chamber and encoder, not the gears (contact 32 of 68) | about dia 90. 6 mm shorter with a C004, which is free now |
| J2 | lobe contact 66 of 68 MPa in the 85 mm can | **no smaller diameter** |
| J3 | gear ring; the drive has reserve now | dia 66 at 36:1, module 0.9: SF 2.41 (2.16), root 40 of 45 |

None applied. **72:1 for J2** (15/15/45 x 18): fails with 6 mm discs (contact 69), passes with 7 mm (64; pin seats 32 of 33). 73:1 with 20 lobes fails at the pin seats.

## Cables (calc; 1.3 mm wire and 6.5 mm bend radius assumed)

| Joint | Wires | Ribbon | Bend radius | Duct |
|---|---|---|---|---|
| J1 | 37 (4 more, the motor turns along) | **4 layers, 13.0 mm**; 3 layers do not fit | 7.3 | 14.3 x 6.1 mm, 56 % full; new |
| J4 | 19 | 2 layers, 13.0 | 6.8 | 14.3 x 3, 59 % |
| J5 | 13 | 2 layers, 9.1 | 6.8 | 10 x 3, 58 % |
| J6 | 6 | 1 layer, 7.8 | 7.0 | 8.8 x 2, 45 % |

J4 needs a small hood where the wires go from the forearm past the bearing seat into the chamber; not drawn.

## Collision check
314 496 poses, J1 all the way round: 47 % free, 47 % hit the arm itself, 18 % the box, 5 % the table (a pose can count twice).

| Joint | Free band | Pose |
|---|---|---|
| J2 | -25 to 189 | arm stretched |
| J3 | -126 to 124 | upper arm up |
| J4 | -180 to 105; -142 to **6** with the gripper sideways | arm at 45 deg |
| J5 | whole turn with the gripper flat; -180 to **31** with J6 at 90 | arm at 45 deg |
| J6 | whole turn | arm at 45 deg |

- Four control poses collide as they must. 15 poses agree with Inventor's own check, among them one that is free at the front and in the box at the back.
- Flex in CAD: arm 31 mm forward, C005 corner 28 mm and J4 can 56 mm raise the alarm; 40 mm forward also clashes.
- Links that only touch count as free. Cables, a held object and poses between the steps are not checked.

![wrist](img/v2_wrist.png)

## Link table for the inverse kinematics (modified DH, Craig)

| i | alpha i-1 | a i-1, mm | d i, mm | theta i |
|---|---|---|---|---|
| 1 | 0 | 0 | 196 | q1 |
| 2 | 90 | 0 | 0 | q2 |
| 3 | 0 | 110 | 0 | q3 |
| 4 | 0 | 100 | 72.3 | q4 |
| 5 | -90 | 0 | 60.5 | q5 + 90 |
| 6 | 90 | 0 | 86.5 | q6 |

## Options, not applied

| Arm, 500 g | J2 SF (masses +20 %) at 66:1 | Reach | Tipping |
|---|---|---|---|
| **110 + 100** | 2.13 (1.87) | 296 | 2.62 / 1.85 |
| 120 + 110 | 1.97 (1.72) | 316 | 2.25 / 1.62 |
| 130 + 120 | 1.83 (1.60) | 336 | 1.97 / 1.43, fails |

## Files
- `shapes.py` sizes and shapes, `wrist.py` inside of the wrist, options, J1 to J3, cables; `study.py` the rest (about 9 minutes, `--quick` leaves out the grid); `label.py` names on the section picture.
- `cad/build.py`: run in the Inventor MCP session after `base.py` and `sd.py` of `../slim/cad`.
- `US_Arm.iam`, `US_S4` to `US_S6` section layouts, `US_Sections.iam`, `US_CompareV1.iam`, `v1/` round 1 with its own CAD copy. `US_Compare.iam` (next to the slim arm) still has the round 1 camera.
