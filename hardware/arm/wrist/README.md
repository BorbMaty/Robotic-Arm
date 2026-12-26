# Wrist layout study (J4, J5, J6, tool), 2026-12-22

Common frame and Inventor notes: `../README.md`. Sizing: `docs/mechanics.md`.

`WristLayout.iam` holds simple envelope blocks on the real J3 output face. **It is a space study, not a
drive design**: drive lengths, printed masses, the J6 motor and the servo are estimates.

**Result: 100 mm from the wrist centre to the grip point fits, with 9 mm to spare** for a 30 mm object.
The shortest that fits is about 91 mm.

## Frame
Origin = wrist centre, X = forward along the J4 axis, Y = away from J3 (outside), Z = up. J3 axis at x = -100,
J3 output face at y = -45. Pose angles are `q3`, `q4`, `q5`, `q6` in the assembly; all zero = arm straight.

## Arrangements compared
Safety factors: 500 g held, side offset 61 mm, estimated masses; second value with the estimates 20 % higher.

| | A: J5 motor beside the fork | **B: J5 motor behind the wrist, belt (recommended)** | C: J6 in front of J5 |
|---|---|---|---|
| Tool length | 100 mm | **100 mm** | 151 mm |
| Reaches out sideways from the J4 axis | ~118 mm | **66 mm** | ~32 mm |
| J5 support | two-sided | **two-sided** | one-sided |
| J4 / J5 / J6 drive, kg (budget 0.49 / 0.25 / 0.25) | 0.57 / 0.46 / 0.28 | **0.57 / 0.39 / 0.28** | 0.57 / 0.37 / 0.28 |
| SF J2 | 2.24 / 2.11 | **2.35 / 2.22** | 2.15 / 2.04 |
| SF J5 | 2.88 / 2.85 | **2.88 / 2.85** | 1.63 / 1.59 |
| J5 range | not modelled | **+-110 deg, use +-105** | not modelled |
| Cables | past the long motor side | **through the open fork, loop at the idler** | past the drive |
| J5 encoder | in the drive (stalk) | **on the idler shaft, no stalk** | in the drive (stalk) |
| Main risk | swing radius, heavy on one side | **belt to buy, 42 mm long J5 drive is tight** | J4 and J5 below SF 2 |

Only B is modelled in CAD; A and C are calculated from the same block sizes.

## Arrangement B
- **J6 motor sits on the wrist centre**, inside a cradle between the fork legs. That is what saves the length.
- **J5:** C005 lies 54 mm behind the wrist centre. A GT2 belt 16:48 teeth (3:1) drives a 10:1 cycloid in the
  Ø64 x 42 mm can on one leg. Closed belt, about 174 mm; make the motor holes slotted, +-1.5 mm.
- **J4:** Ø80 mm drum, its motor offset 30 mm outwards, ends 81 mm behind the J3 axis.
- **J6 encoder** is beside the drive on a 1:1 gear pair, because the output's own axis is taken by the motor at the
  back and the tool at the front. The gear play adds to the reading (estimate: under 1 deg).

| Along X from the wrist centre | mm |
|-------------------------------|----|
| J6 motor, 26 mm | -17 to 9 |
| Planetary 5:1 with output bearings (estimate) | 9 to 40 |
| Quick-change plate (estimate) | 40 to 48 |
| MG996R across the tool (typical size) | 48 to 67.7 |
| Fingers to the grip point | 67.7 to 100 |

- **Side offset stays 61 mm** from the J1 axis: -5 (J2 face) + 21 (J3) + 5 (forearm plate) + 40 (J4 radius).
- **Forearm plate:** turn the J3 output pattern 45 deg, or its front screw head sticks out past the J4 face.

## What a longer tool costs (arrangement B, 500 g)

| Tool, mm | 90 | 100 | 110 | 120 |
|----------|----|-----|-----|-----|
| SF J2 | 2.39 | 2.35 | 2.32 | 2.29 |
| SF J5 | 3.22 | 2.88 | 2.61 | 2.39 |

## Joint ranges in CAD
Every pose with an interference check. A real drive with cables will lose a few degrees.

- **J5** +-110 deg (at 115 the J6 encoder touches the idler arm). **J6** has no stop in the blocks; cables set its limit.
- **J4** clear to +-130 deg with the elbow between -90 and 90 deg, +-115 deg at +-150 deg. **+-90 deg is enough** for every tool direction,
  because J5 bends both ways. That keeps the cable loop short.
- **Elbow (J3):** free up to +-75 deg. At 90 deg and more the gripper can hit J2, J3 or the upper arm when it is
  turned towards them; the limits then depend on J4 and J5, so the software needs a collision check, not one fixed limit.
- Not checked: the table, the base box and J1.

## J6 motor to buy
- **NEMA 14, 35 x 35 mm (up to 36.5), body 26 mm** (34 mm still fits, with 1 mm to spare), about 0.14 kg.
- Usable torque at least 0.08 N*m: SF 2.85 holding, 1.4 with a 5 N push. 0.05 N*m would give 1.75 holding.
- 5 mm shaft, 1.8 deg, current within the A4988's reach.
- Example: 14HS10-0404S, 0.14 N*m holding, 0.4 A, 35 x 35 x 26 mm, 140 g (shop page; usable torque not proven).
  Pololu 1207 has the same size but only about 0.065 N*m, too weak.

## Parameters and check rule
Change values only in `WristLayout_Params.ipt`; motor and J3 face sizes come from `../j3/J3_Params.ipt`. The iLogic rule
`WristLayout_DesignChecks` writes `chk_*` (`chk_fail` = 0 is a pass, -1 means the rule itself broke). It fails, as it
should, with a 17 mm C005 shaft, a 90 mm tool and a 42 mm planetary.

## Open points
- C005 shaft: needs at least 18 mm (20 assumed). Servo size and all drive lengths: not measured or designed.
- J4 and J5 drives are 0.08 and 0.14 kg over budget by estimate. The safety factors above already include that.
- The 42 mm J5 can and the 31 mm planetary are the two sizes most likely to grow in the detail design.
