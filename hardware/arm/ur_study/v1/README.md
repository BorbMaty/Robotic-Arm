# UR3-type layout study, 2026-12-25

The arm with the joint placement and look of a UR3, standing on a flat electronics box. **Envelope shapes only, no drive design.** Nothing outside this folder
was changed; Mara decides on the shape before any detail work. Number sources: CAD = this model, calc = `study.py`, est = estimate or guess.
**Motor torques (0.25 / 0.08 N*m) and efficiencies are assumed, not measured.**

Open `US_Arm.iam`. The pose is in `US_Pose.ipt` (`q1` to `q6`, zero = arm level), all sizes are in `US_Params.ipt`; its rule `DesignChecks` counts failed checks in `chk_fail` (0 now).

![upright](../img/upright.png)

![level](../img/arm_level.png)

![bent](../img/arm_bent.png)

## Result
- **J2 misses the limit: SF 1.90 instead of 2.0** at 110 + 100 mm, 500 g, efficiency 0.70, expected masses. With all masses 20 % up it is 1.66. J3, J4 and J5 pass.
- **The box works at 285 x 285 x 78 mm**, with about 1 mm to spare in several places. Tipping 2.51 still, 1.76 with a 5 N push (limits 2.0 / 1.5).
- **The arm stands in its own way.** 62 % of the grid poses hit the arm itself, mostly the J5 and J6 cans against the J3 can. J4 stops at about +22 to +40 deg one way.
  Turning the wrist to the other side of the forearm would fix much of this, see "Options".
- **Straight down, the gripper does not get lower than about 25 mm (grip point) beside the box:** the J5 cap touches the box edge first. Leaning back by 20 deg it reaches the table.
- Reach is 296 mm from the J2 axis to the grip point, not the 340 mm of the first estimate: the wrist is 44 mm shorter than assumed there.

## Sizes

| Joint | Diameter x length, mm | Ratio, motor | Source and room inside |
|---|---|---|---|
| J1 | 100 x 125, foot 150 x 35 | 11:1, C003 | CAD length of the present drive, **turned upside down**: motor at the top, output in the foot |
| J2 | 85 x 126 | 66:1, C003 | CAD, present drive |
| J3 | 72 x 109 | 42:1, C004 | CAD, present drive |
| J4 | 66 x 94 | 42:1, C005 | est: present J4 is 90 long with 25:1; 4 mm added for the larger ratio, ring gear module 0.75 |
| J5 | 66 x 94 | 42:1, NEMA 14 | est: J4 housing and gearbox; 67.8 + 26 mm motor leaves **0.2 mm** |
| J6 | 58 x 74 | 5:1, NEMA 14 | CAD positions of the present J6, moved back 13.6 mm; the can itself is est |

Domed caps add 8 mm. The small blocks on the cans are the AS5600 pockets; they stand 5 to 7 mm out, as in the present arm. Rings, caps and tubes are est.
The cable chambers are counted in the drive lengths taken from the present joints; for J4 and J5 this is an assumption. No cable is drawn in the arm.

| Offset | First estimate | This model |
|---|---|---|
| J4 to J6 axis (d5) | 70 | **78** |
| J1 axis to J5 axis, sideways (d4) | 70 | **82** |
| J5 axis to grip point (d6) | 130 | **86.4** |
| Shoulder above the box / above the table | - | 118 / **196** |

## Holding torque (calc, 500 g, 20 mm off the J6 axis)

| | J2 66:1 | J3 42:1 | J4 42:1 | J5 42:1 |
|---|---|---|---|---|
| Needed, N*m | **6.07** | 3.01 | 1.01 | 0.52 |
| SF at 0.70 / 0.60 / 0.54 | **1.90** / 1.63 / 1.47 | 2.44 / 2.09 / 1.88 | 2.33 / 2.00 / 1.80 | 4.55 / 3.90 / 3.51 |
| Needed, masses +20 % | 6.95 | 3.39 | 1.08 | 0.53 |
| SF, masses +20 % | **1.66** / 1.42 / 1.28 | 2.17 / 1.86 / 1.67 | 2.17 / 1.86 / 1.67 | 4.41 / 3.78 / 3.40 |
| Smallest ratio for SF 2 | 69 | 34 | 36 | 18 |

The first estimate had 5.44 for J2. The difference is wrist mass: J4, J5 and J6 come out at 0.51, 0.52 and 0.33 kg with their outputs (J1 to J3 and J6 from CAD masses,
J4 and J5 from the present J4 plus 40 g). Mass without box and payload 4.81 kg, of it 3.35 kg moves with J2; the present arm has 4.27 and 2.15.
J6 was not calculated again, its load is the same as today.

## Options (calc, none applied)

| Change | J2 SF at 0.70, masses x1.0 / x1.2 | Reach from J2, mm | Tipping still / pushed |
|---|---|---|---|
| **As modelled: 110 + 100, 500 g** | 1.90 / 1.66 | 296 | 2.51 / 1.76 |
| 100 + 100 mm | 2.00 / 1.74 | 286 | 2.74 / 1.90 |
| 100 + 90 mm | 2.07 / 1.81 | 276 | 2.97 / 2.04 |
| J2 at 72:1 | 2.08 / 1.81 | 296 | same |
| J2 at 72:1 and J5 100 g lighter | 2.15 / - | 296 | - |
| Payload 410 g | 2.0 / - | 296 | - |
| 130 + 120 mm, for the 340 mm reach | 1.64 / 1.43 | 336 | **1.87 / 1.36** |

- 72:1 needs a new first stage in J2. Its lobe contact is at 66 of 68 MPa today and would rise with the ratio at the motor limit: **not checked, may not fit.**
- J5 has far more torque than it needs. A smaller J5 with about 28:1 would be lighter; the 100 g are a guess.

**Wrist on the other side** (J4 turned round, so J5, J6 and the gripper sit away from the upper arm). Same lengths, same torques. Calculated only, not in the CAD:

| | As modelled (like the UR3) | Mirrored |
|---|---|---|
| Free poses in the grid | 33 % | **47 %** |
| J4 range, arm at 45 deg, gripper forward | -180 to 40 | -180 to 102 |
| J3 range, upper arm up | -121 to 99 | -121 to 121 |
| Tipping still / pushed | 2.51 / 1.76 | 2.94 / 2.06 |

Against it: it no longer looks quite like the reference, and the J2 bearing gets more side tilt (not calculated).

## Box

![open](../img/box_open.png)

![open, from above](../img/box_open_top.png)

- **Rear half:** PSU, fan and exhaust as in the older flat box, inlet at the arm's left. **Front half:** Pi at the right, Uno A at the front, Uno B at the left, XL4015 standing on edge, fuses, fan in the lid.
- **The foot stands on a 10 mm bridge plate** on four columns and two rear posts, not on the lids. Five lids come off without touching the arm. All boards, USB plugs and fuses lie outside the foot.
- **Columns down to the floor are not enough.** A plain 3 mm floor would bend by more than 100 mm at the gripper. The model has two full-height ribs beside the foot that take the moment to the front wall:
  about 0.6 mm at 300 mm for 7 N*m, plus 0.1 mm from the columns (rough hand formula).
- Nothing overlaps in CAD. Tightest: PSU to bridge 6.7 mm (6 wanted), bridge to fan opening 1.2 mm, room behind the USB plugs 13.5 to 15.8 mm (13 wanted).
  At 270 x 270 mm the plugs, the Pi and the XL4015 no longer fit.
- **Mains:** a full-height wall separates PSU and inlet from the electronics, and the mains bay has its own lid. Still to do as in `base_slim`: the gate in the 24 V opening, the barrier across the PSU top
  under bridge and lid, and the probe test. **This study does not show that the box is safe.**
- **The PSU terminals lie partly under the foot.** Wire them before the foot goes on.
- The tray is wider than the 256 mm bed: at least **four pieces**, with seams through the loaded floor. All other parts fit in one piece.
- One 40 mm fan has to cool two Unos that stand apart. The lid openings let solder and small parts fall in.
- Not placed: hole for the touch USB cable, cable clamps. The SD card is reachable only with a lid off.

| Heat (hand estimate as in `base_slim`, PSU fan not running) | PSU case | Under the bridge | Electronics air |
|---|---|---|---|
| 100 W, room 25 C | 52 | 41 | 32 |
| 100 W, room 30 C | 57 | 46 | 37 |
| 150 W, room 30 C | 67 | **53** (limit 55) | 37 |

| Box size | 240 | 256 | 270 | **285** | 300 |
|---|---|---|---|---|---|
| Tipping still / pushed | 1.65 / 1.19 | 1.92 / 1.37 | 2.19 / 1.55 | **2.51 / 1.76** | 2.86 / 1.99 |

## Reach beside the box (calc, collision free, gripper open)

| Gripper | Grip point above the table | From the J1 axis, J1 at 0 deg | Past the box edge, J1 at 0 / 45 deg |
|---|---|---|---|
| straight down | 15 or 20 mm | not possible | - |
| straight down | 30 mm | 191 to 284 mm | up to 129 / 108 mm |
| straight down | 50 mm | 191 to 291 mm | up to 137 / 113 mm |
| leaning back 20 deg | 15 mm | 183 to 254 mm | up to 98 / 86 mm |
| leaning back 40 deg | 15 mm | 180 to 220 mm | up to 61 mm / not possible |

## Collision check (calc and CAD)
78 624 poses: 33 % free, 62 % hit the arm itself, 19 % the box, 7 % the table (a pose can count twice). The shares depend on the grid; use them only to compare layouts.

| Joint | Free band | In which pose | Drive limit |
|---|---|---|---|
| J1 | any angle | box is square around the axis | +-150 (present cable chamber) |
| J2 | -23 to 192 | arm stretched | -20 to 200 (present) |
| J3 | -121 to 99; +-113 with the wrist straight | upper arm up | +-115 (present) |
| J4 | -180 to 40; to 22 with the gripper sideways | arm at 45 deg | not designed; the stop has to sit off centre |
| J5 | whole turn with the open gripper lying flat (J6 at 0); -40 to 120 with J6 at 90 | arm at 45 deg | not designed |
| J6 | whole turn | arm at 45 deg | +-95 (present) |

- **Controls** that must collide do: elbow at 170 deg, arm straight down, gripper turned into the forearm, gripper pushed into the box.
- **12 poses compared with Inventor's own interference check:** same verdict each time, link positions equal to 0.0001 mm.
- **Flex in CAD:** arm 120 + 110 mm, J3 can 76 mm, box 300 mm stay clean. Upper arm 80 mm, box 270 mm, PSU 52 mm high raise the alarm; an Uno stack of 62 mm clashes.
- Links that only touch count as free. A held object, cables and poses between the grid steps are not checked.

## Link table for the inverse kinematics (modified DH, Craig)

| i | alpha i-1 | a i-1, mm | d i, mm | theta i |
|---|---|---|---|---|
| 1 | 0 | 0 | 196 | q1 |
| 2 | 90 | 0 | 0 | q2 |
| 3 | 0 | 110 | 0 | q3 |
| 4 | 0 | 100 | -82 | q4 |
| 5 | -90 | 0 | 78 | q5 + 90 |
| 6 | 90 | 0 | 86.4 | q6 |

Same grip point and tool direction as the model in 200 random poses. d4 is negative because the arm is built to the left (+Y). J2, J3 and J4 are parallel, so there is a closed solution,
but not the present one: **the software needs a new inverse kinematics**.

## Next to the present arm

![compare](../img/compare.png)

Same scale, both level; grey is the present slim arm on its two-storey box. It reaches 390 mm; this one 296 mm.

**Against the UR3 picture:** same order of joints, step back at the elbow, cans, caps and rings. It looks much stockier: the drives are nearly as thick as on a real UR3, the links less than half as long,
so only about 30 mm of tube shows between the cans. The J1 head is taller, and the sensor pockets break the smooth cans. The model is the mirror image: the shoulder sits on the left.

## What can be kept

| Part | |
|---|---|
| J2, J3 | gearbox, motor, bearings and encoder as they are; new link side and housing shell |
| J1 | gearbox and bearings; upside down, so new foot, head and cable way. The motor now turns with the head: 4 more wires through J1, room not checked |
| J6 and gripper | gearbox, flange, gripper; new can |
| J4 | planet stage idea, NEMA 17 pancake; new gearbox and housing |
| J5 fork, belt, both links, two-storey box | not needed any more |

## Decisions for Mara
1. **J2:** shorter arm (100 + 100), 72:1 if it fits, less payload, or accept 1.90?
2. **Wrist side:** like the UR3, or mirrored for more free poses and better tipping?
3. **Reach:** is 296 mm enough? More length fails J2 and, from about 130 + 120 mm, tipping.
4. **Box:** four-piece tray with ribs, and PSU terminals under the foot: acceptable?
5. Stay with the present slim arm, which reaches further with less load on J2, or go on with this shape?

## Files
- `shapes.py`: the one table of sizes and shapes. `study.py`: all calculations; `results.txt` is its last output. `uv run python hardware/arm/ur_study/study.py`, about 5 minutes; `--quick` leaves out the grids.
- `cad/build.py`: run it in the Inventor MCP session after `base.py` and `sd.py` of `../slim/cad`: `build_all()`, `arm_asm()`, `check_cad(D)`, `pictures(D)`. Rebuilt once from the scripts, no differences.
  After changing a size in `US_Params.ipt` by hand, change it in `shapes.py` too: `study.py` does not read the CAD file.
- `US_Arm.iam` arm with box, `US_Compare.iam` both arms (only refers to the slim files), `US_L*` links, `US_B_*` box, `US_E_*` stand-ins for the electronics, `cad_check.json` poses checked in CAD.
