# J4 forearm roll, slim arm: Ø64 x 90 mm, collar Ø68, 25:1

`S4.iam`; turn it with `q_in` (motor angle, 25 x q4). Shared sizes and fits: `../S_Params.ipt`. Part frame: z = forearm axis from the elbow, x = down, y = shoulder axis.
Calculated values: `../strength.py`, `../loads.py`; torques and efficiencies are assumed.

![section](img/j4_section.png)

| | |
|---|---|
| Gearbox | two equal planetary stages 12/18/48 module 1 in one ring gear |
| SF holding 500 g 20 mm off the axis, at efficiency 0.70 / 0.60 / 0.54 | **2.34 / 2.01 / 1.81** |
| Range | hard stop +-95 deg (confirmed by Mara), software limit +-90 |
| Mass | 0.46 kg |
| Encoder | 38/29 teeth module 0.7, 249 deg of the sensor used; its mount reaches 37.6 mm from the axis |

## Printed parts

| Part | Nozzle | Printer | Print orientation |
|---|---|---|---|
| RearTube, WireHood | 0.4 | both | rear wall down; hood on its top face |
| MotorPlate | 0.4 | both | flat |
| Body (ring gear, bearing seats, cable chamber) | 0.4 | both | motor side down. Support only in the sensor window, not in the teeth or seats |
| Hub, OutPlate, Spacer, EncMount, EncShim | 0.4 | both | flat side down |
| **Sun, Planet1 3x, Planet2 3x, Carrier1 (with sun 2), EncPinion** | **0.2** | A1 mini | flat side down, all on one plate |

Ring teeth are module 1 and wide enough for 0.4. OutPlate carries 38 sensor teeth: as in J2, repeat with 0.2 if ragged. The sun tips are thin, as in J3: test print.

## Assembly
1. Inserts: Hub 3.
2. RearTube onto the J3 saddle, 5 M3x8 from inside. This has to come first, the motor covers these screws.
3. Motor on the MotorPlate (4 M3x8 countersunk), Sun on the shaft. Pull the wires through beside the motor, slide the plate in from the front, 4 M3x6.
   The plate is a separate part because the screw heads do not pass the ring teeth.
4. Body on the bench: from the front three Planet1 with Carrier1 (3 dowels 4x10), then the Hub with 3 dowels 5x26, the Planet2 and the first 6808, Spacer, second 6808.
5. Two M3x10 at the collar are bearing lock and hard stop in one. OutPlate with 3 dowels 5x16 and 3 M3x8.
6. EncMount through the window, shim as in J2.
7. Body into the RearTube, turning the wrist slightly until the Sun finds the planets. 4 M3x6. **Motor out: these 4 screws, then the 4 of the plate.**
8. The J5 fork: 3 dowels 5x12, 3 M3x30 from inside the fork, before the J5 motor goes in.

## Cable
19 wires. From the J3 window under the WireHood (2 screws) into the RearTube, past the motor, through a 13 x 3 mm duct in the body wall, one U-turn in the
collar, and with the column through a window into the fork. Ribbon 14.3 mm wide, two layers, 132 mm between the ties, bend radius about 8.6 mm (needs 6.5).
**One tie goes round the whole column**, so no hole weakens it. Wire diameter and U-turn shape are assumed.

## Checks

| Check | Result |
|---|---|
| Interference, 34 parts, 22 positions over a full motor turn and more, 12 over the travel | only press fits and thread-forming screws |
| Controls: a planet of each stage and the pinion 2 deg off, 3.5 deg past each stop | all reported |
| Ribbon at both ends and the middle | clear |
| Flex: motor +1, shaft +1 mm clear; shaft 26, column Ø24, dowel 23 mm, stop 140 deg | alarm in `chk_fail`, as intended |
| Tooth root 14 (limit 45), contact 28, pin seats 9.5 (limit 33), hard stop 15 MPa | at the motor limit |

## Open points
- The motor sits in a closed tube with three windows, directly in the forearm. **Temperature not proven.** The motor plate is PETG, which softens near 80 deg C.
- The column (Ø22) is the thinnest place of the forearm: 365 N on one screw at 4 N*m, limit 500. Watch it in the load test.
- The second multiplexer is planned beside the J5 motor, not modelled.
