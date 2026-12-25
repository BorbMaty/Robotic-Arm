# Hand-over of the UR3-type arm

models ready
stl and print_list.json ready (final orientation 2026-12-25, housings now stand on the cap end): export/stl (109 files, 133 pieces with the gripper), export/print_list.json
step ready: export/step/parts (100 files), export/step/U1..U6.stp, U_Arm.stp
gripper stl ready: 9 SG_ files (10 pieces, Follower twice) added to export/stl and print_list.json; STEP in export/step/gripper, display_case and box_LAYOUT_NOT_FINAL

The arm's CAD files are saved and final. Nothing is printed. **Torques, efficiencies and fits are assumed, not measured.** Tables of wires, screws, dowels and bearings: `README.md`.

## Geometry, zero pose, frame at the shoulder point (J1 axis, 196 mm above the table), X forward, Y left, Z up

| | Point, mm | Turns about | Ratio | Hard stops, deg | Soft, deg |
|---|---|---|---|---|---|
| J1 | 0, 0, 0 | +Z | 11 | -153 / 153 | -148 / 148 |
| J2 | 0, 0, 0 | -Y | 72 | -36 / 188 | -31 / 183 (the software stops at 175) |
| J3 | 110, 0, 0 | -Y | 42 | -117 / 117 | -112 / 112 |
| J4 | 210, 0, 0 | -Y | 36 | -152 / 78 | -147 / 73 |
| J5 | 210, -72.3, 0 | +Z | 25 | -110 / 110 | -105 / 105 |
| J6 | 210, -72.3, 60.5 | +X | 5 | -112 / 112 | -107 / 107 |
| Grip point | 296.5, -72.3, 60.5 | | | | |

Upper arm 110, forearm 100, wrist sideways -72.3, J4 to J6 axis 60.5, J5 axis to grip point 86.5 mm. Reach from the J2 axis 296 mm.

## Encoders and multiplexers

| Joint | Column : pinion | Sign | Middle of the range | Multiplexer, channel |
|---|---|---|---|---|
| J1 | 50 : 44 | - | 0 deg | 0x70, 0 |
| J2 | 53 : 34 | + | 76 deg | 0x70, 1 |
| J3 | 45 : 33 | - | 0 deg | 0x70, 2 |
| J4 | 34 : 28 | - | -37 deg | 0x70, 3 |
| J5 | 30 : 24 | - | 0 deg | 0x71, 4 |
| J6 | 33 : 26 | - | 0 deg | 0x71, 5 |

0x71 is reached through channel 7 of 0x70. The +-180 deg step has to be taken round the middle of the range. The signs come from the geometry: check each one on the bench.

## Values changed since the earlier results.txt
- J5: hard +-110, soft +-105 (before 112 and 107). The ribbon would touch the encoder mount.
- Whole arm 4.64 kg (4.61), moving with J2 3.12 kg (3.10).
- SF of J2 at 0.70: 2.35, with masses +20 % 2.06 (2.36 and 2.07). J3 to J6 unchanged within 0.01.
- Tipping: 2.71 still, 1.90 pushed (1.89).

## Open points
- **72:1 at J2 was the coordinator's recommendation, not yet confirmed by Mara.** With 66:1: 2.15, and 1.89 with masses +20 %, which misses the limit of 2.0.
- The multiplexer board size is assumed; J5 has only 0.8 mm to spare. Measure it before printing the J5 housing.
- The two NEMA 14 motors are not bought, their sizes are shop data.
- Shafts to cut: J4 motor to 18.3 mm, J5 motor to 16 mm.
- Test prints first: dowel, bearing and tooth fits, and the 35-wire ribbon in the J2 chamber.
- Elbow cable: 1 free line of sight in 24 000, in the running gap. The control run passed (5704 lines with the cap off).
- Heat of the motors in the closed cans is not calculated.

texts final
