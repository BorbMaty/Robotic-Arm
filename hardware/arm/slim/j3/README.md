# J3 elbow, slim arm: Ø72 x 109 mm, 42:1

`S3.iam`; turn it with `q_in` (motor angle, 42 x q3). Shared sizes and fits: `../S_Params.ipt`. Part frame: x = forearm, y = down, z = elbow axis.
The housing belongs to the forearm, the output to the upper link. Calculated values: `../strength.py`, `../loads.py`; torques and efficiencies are assumed.

![section](img/j3_section.png)

| | |
|---|---|
| Gearbox | two planetary stages: 12/30/72 module 0.85, then 12/24/60 module 1 (`slim_study/j3_gears.py`) |
| SF holding 500 g, at efficiency 0.70 / 0.60 / 0.54 | **2.21 / 1.89 / 1.70** (masses +20 %: 1.98 / 1.70 / 1.53) |
| Range | hard stop +-117 deg, software limit +-115 |
| Mass | 0.65 kg |
| Encoder | 44/34 teeth module 0.7, 303 deg of the sensor used |

## Printed parts

| Part | Nozzle | Printer | Print orientation |
|---|---|---|---|
| Housing | 0.4 | both | rear face down |
| GearCup (motor wall + ring 1), Ring2 | 0.4 | both | wall / collar down, teeth up. Ring tooth tips are about 0.7 mm or more; if the mesh feels rough, repeat with 0.2 |
| **Sun, Planet1 3x, Planet2 3x, Carrier1 (with sun 2), EncPinion** | **0.2** | A1 mini | flat side down |
| Hub, OutPlate, Can, StopBlock 2x, EncMount, Spacer, EncShim | 0.4 | both | flat side down |

**Test print first: both suns.** Their tooth tips are only 0.33 mm (Sun) and 0.41 mm (Carrier1) wide, the lower limit even for the 0.2 nozzle.
Print as one group: all 0.2 parts of this table on one plate.

## Assembly
1. Inserts: Hub 6, Housing 5 in the saddle face.
2. Output unit: 3 dowels 5x30 and 3 dowels 5x16 into the Hub, then 6809, Spacer, 6809, OutPlate with 3 M3x8 countersunk.
3. Push it in from the front. Two StopBlocks (M3x10) and two M3x8 set screws.
4. Put the three Planet2 into Ring2 **from its front**, push Ring2 and planets together from the rear over the pins. 5 M3x10 from the outside.
   Ring2 must be a separate part: the stage 1 planets do not fit through its teeth.
5. Carrier1 with 3 dowels 4x10 and Planet1 3x.
6. Motor in the GearCup (4 M3x8 countersunk), Sun on the shaft, cup in from the rear, 3 M3x8. **The motor comes out this way too.**
7. Can, 3 M3x6. The motor and J4 wires run through the duct in the saddle.
8. EncMount through the window, shim as in J2.
9. Link: 3 dowels, 3 M3x35 from inside the link.

## Cable
21 wires in two layers, 14.3 mm wide, 154 mm between the ties. Smallest bend 7.9 mm (needs 6.5). In from the link beside the column,
out through the window on top of the barrel, next to J4. Same ties as J2. Wire diameter and U-turn shape are assumed.

## Checks

| Check | Result |
|---|---|
| Interference, 36 parts | only press fits and thread-forming screws |
| Mesh: 22 motor angles plus the range ends | no overlap |
| Controls: each stage and the pinion 2 deg off, 3 deg past each stop | all reported |
| Ribbon at both ends and the middle | clear |
| Flex: shaft +1, motor +1, stage 2 +0.4 mm | clear |
| Flex that must fail: thinner cup, shorter dowel, thicker column | alarm in `chk_fail` |
| Tooth root 38 (limit 45), contact 45, pin seats 30 (limit 33), hard stop 25 MPa | at the motor limit, good efficiency |

## Open points
- The rim of ring 1 is 2.2 mm inside a 2.2 mm shell: the two only work together. Glue is an option if it creaks.
- Backlash with these fits is about +-0.7 deg if the load changes side.
- Motor temperature in the can is not proven. Hard stop: a proposal, as in J2.
