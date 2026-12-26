# J5 wrist pitch, slim arm (variant A): 31.1:1, motor inside the forearm

`S5.iam`; turn it with `q_in` (motor angle, 31.11 = 80/18 x 7 times the cradle angle). Shared sizes and fits: `../S_Params.ipt`.
Part frame: origin on the wrist centre, x = forward, y = down, z = J5 axis. Calculated values: `../strength.py`, `../loads.py`; torques and efficiencies are assumed.

![assembled](img/j5_assembled.png)

| | |
|---|---|
| Gearbox | closed GT2 belt **200 mm** x 6 mm, 18:80, then planetary 12/30/72 module 0.75 |
| SF holding 500 g, at efficiency 0.70 / 0.60 / 0.54 | **2.92 / 2.50 / 2.25** at 0.60 N*m; with the older, more careful 0.71 N*m: 2.46 / 2.10 / 1.89 |
| Range | hard stop +-100 deg (proposal), software limit +-98 |
| Width | 48.5 mm on the gear side, 43.4 mm on the cable side (study 48.5 and 40) |
| **Elbow to wrist centre** | **200.2 mm** (study 191): room for the J4 screw heads, belt tension and motor. Reach from the base axis 390 mm |
| Mass | 0.39 kg |
| Gear side | 65 mm round (62 with the 180 mm belt), because the big pulley is 51 mm |
| Encoder | AS5600 straight on the J5 axis, no gears |

## Printed parts

| Part | Nozzle | Printer | Print orientation |
|---|---|---|---|
| Fork (tube, ring gear, bearing seat) | 0.4 | both | belt side down; supports in the motor tube only |
| Cradle | 0.4 | both | gear side down, 67 mm tall, brim; supports in the motor pocket only |
| Cover, IdlerArm, SensorCap | 0.4 | both | flat outer side down |
| **SunPulley, Planet 3x, Pulley18** | **0.2** | A1 mini | pulley down, sun up |

The Fork's ring teeth are module 0.75, tip about 0.6 mm: 0.4 mm is **borderline**. Print a short ring test first (`../test/`). A separate 0.2 mm ring would cost
about 2 mm more radius. The GT2 grooves are round approximations; compare with the real belt.

## Assembly
1. Inserts: 4 in the pads of the Fork.
2. Fork onto the J4 column: 3 dowels, 3 M3x30. The heads sit flush, the motor covers them.
3. Motor in from the front, then sideways until the shaft looks out. 4 M3x6, not tight yet. Pulley18 with retaining compound.
4. 6808 into the Fork from the belt side, retaining compound, two M3x5 set screws from outside, only lightly.
5. Cradle with 3 dowels 4x16 and one 4x10 in its middle, in through the bearing from the inside.
6. Tie the ribbon to the column of the Cradle, lay it round, put the IdlerArm with its 6800 over it, 4 M3x8.
7. Magnet, board, SensorCap.
8. Three Planet, SunPulley with a 6800, belt. Push the motor to the rear to tension it (0.7 mm of travel), tighten its 4 screws, Cover with 4 M3x8.

**Motor out:** cover, belt, J6 with its motor, turn the cradle, then the motor comes out to the front.

## Cable
11 wires, ribbon 8 mm wide, two layers, 101 mm between the ties, bend radius 6.85 mm (needs 6.5). It runs through the window of the fork, past the free side of
the motor, between the two pads into the chamber, and leaves through a groove in the cradle towards J6. Wire diameter and U-turn shape are assumed.

## Checks

| Check | Result |
|---|---|
| Interference, 23 parts, 28 positions over the travel and one tooth cycle | only press fits, thread-forming screws and the belt on its pulleys |
| Controls: planet 2 deg, sun 4 deg off, 3 deg past each stop | all reported |
| Ribbon at both ends and the middle | clear |
| Flex: motor 34 mm long and shaft 24 mm clear; shaft 19 mm, motor 2.6 mm closer to the axis, column Ø16 | alarm in `chk_fail`, as intended |
| Tooth root 28 (limit 45), contact 37, pin seat 19 (limit 33), hard stop 8 MPa, belt 14 N | at the motor limit |

## Open points
- **The NEMA 14 is not bought:** 35 x 35 x 26 mm, 5 mm shaft of 20 to 24 mm. Shop data for the 14HS10-0404S (shaft 20.5 mm, flat over the last 16.5 mm) passes; the pulley is held over 7 mm.
- **Belt:** changed 2026-12-23 from 180 mm to 200 mm, which is in stock. Slack-free centre distance 46.8 mm (calculated), modelled 47.1; the 0.7 mm of motor travel takes up tolerances. The belt is a plain stand-in without teeth.
- Only 1.45 mm between the motor and the swinging cradle.
- Belt play adds to the backlash; the sensor sits on the output and sees it.
- Motor temperature inside the tube is not proven.
