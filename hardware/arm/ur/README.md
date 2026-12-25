# UR3-type arm, detail design

Six joints in the layout of the UR3, 110 + 100 mm links, 500 g payload, on the flat box (`hardware/base_ur/`). Main plan since 2026-12-25.
**Nothing is printed. Motor torques, gear efficiencies and fits are assumed, not measured.** Open `U_Arm.iam`; all sizes are in `U_Params.ipt` (rule `DesignChecks`, result `chk_fail`,
0 now), the six angles in `U_Pose.ipt`.

![arm](img/arm_outside_reference_pose.png)

| Joint | Can, mm | Mass, kg | Ratio | Motor | SF at 0.70, masses x1.0 / x1.2 | Hard stops, deg | Software, deg | Sensor pocket sticks out |
|---|---|---|---|---|---|---|---|---|
| [J1](j1/README.md) | 100 x 125 | 1.38 | 11:1 | C003 | 382 deg/s2 at SF 2 | +-153 | +-148 | 0.4 mm |
| [J2](j2/README.md) | 85 x 126 | 1.16 | **72:1** | C003 | **2.35 / 2.06** | -36 to 188 | -31 to 175 (encoder seam, `config/arm.toml`) | 1.6 mm |
| [J3](j3/README.md) | 72 x 109 | 0.82 | 42:1 | C004 | 2.88 / 2.58 | +-117 | +-112 | 4.9 mm |
| [J4](j4/README.md) | 60 x 91 | 0.44 | 36:1 | C005 | 2.53 / 2.39 | -152 to 78 | -147 to 73 | 5.3 mm |
| [J5](j5/README.md) | 54 x 88 | 0.38 | 25:1 | NEMA 14 | 2.73 / 2.65 | +-110 | +-105 | 5.5 mm |
| [J6](j6/README.md) | 54 x 78 | 0.35 | 5:1 | NEMA 14 | 2.64 / 2.60 | +-112 | +-107 | 7.3 mm |

- Whole arm with gripper **4.64 kg**, printed parts counted solid. Reach 296 mm from the J2 axis to the grip point, shoulder 196 mm above the table.
- Tipping on the box: **2.71 still, 1.90 with a 5 N push** (limits 2.0 and 1.5).
- J2 with 66:1 instead: 2.15 / 1.89. 72:1 is confirmed by Mara (2026-12-25).
- 54 % of the poses inside the software limits are free; the arm meets itself in 39 %, the box in 18 %, the table in 8 %. All numbers: `results.txt`.

## Wires per joint

| Through | Wires | What they are | Layers x width | Between the ties | Inside bend |
|---|---|---|---|---|---|
| J1 | **33** | 24 motor (J1 to J6), 5 gripper, 4 I2C to multiplexer 1 | 3 x 14.3 mm | 278 mm | 9.3 mm |
| J2 | **35** | 20 motor (J2 to J6), 5 gripper, 4 I2C to multiplexer 2, 6 encoders of J2, J3, J4 | 3 x 15.6 mm | 156 mm | 6.8 mm |
| J3 | **23** | 12 motor (J4, J5, J6), 5 gripper, 4 I2C to multiplexer 2, 2 J4 encoder | 2 x 15.6 mm | 133 mm | 6.6 mm |
| J4 | **17** | 8 motor (J5, J6), 5 gripper, 4 I2C to multiplexer 2 | 2 x 11.7 mm | 105 mm | 6.6 mm |
| J5 | **13** | 4 motor (J6), 5 gripper, 4 J6 encoder | 2 x 9.1 mm | 99 mm | 6.55 mm |
| J6 | **5** | gripper servo: 2x 5 V, 2x GND, signal | 1 x 6.5 mm | 85 mm | 6.75 mm |

- The J1 motor itself turns with J1, the J2 motor with J2: that is why all six motors pass J1 (this includes the 4 extra motor wires).
- The encoders of J2, J3 and J4 send only SDA and SCL back (2 wires each). They take 3.3 V and GND from the I2C trunk at the nearest connector.
- 28 AWG silicone wire, 1.3 mm outside diameter, glued side by side into a flat ribbon. Diameter and the smallest bend (6.5 mm) are **assumed**.
- In every ribbon: motor wires at one edge, then the gripper, I2C at the other edge with GND beside SDA and beside SCL.
- Between the joints the wires lie in tubes and wall ducts (estimates: foot 50 mm, J1 can 170, upper arm 130, elbow and forearm 150, J5 can 45, J6 can 45). Cut each wire about 15 % longer.
- Connectors, all reachable with one cover off: behind the J1 motor (cap), in the upper arm tube, behind the elbow cap, beside the J5 motor (cap), under the J6 flange. The housings do not pass
  the windows: thread the wires first, then crimp.
- Clamps: one 2.5 mm tie at each end of every ribbon, plus tie bridges in the foot and in the elbow.

![cables](img/arm_cables_left.png)

## Encoders
Every joint has one AS5600 on a small pinion that runs on the column gear, both module 0.7. **The chip turns faster than the joint**, so the software must divide by the ratio:

`q = sign * n_pinion / n_column * (reading - reading at q = 0)`, with the difference taken in -180...180 deg **before** the division.

| Joint | Column : pinion | Chip deg per joint deg | Chip turn over the hard range | Sign (DIR pin on GND) | Multiplexer | Channel |
|---|---|---|---|---|---|---|
| J1 | 50 : 44 | 1.1364 | 348 deg | - | 1 (0x70) | 0 |
| J2 | 53 : 34 | 1.5588 | 349 deg | + | 1 (0x70) | 1 |
| J3 | 45 : 33 | 1.3636 | 319 deg | - | 1 (0x70) | 2 |
| J4 | 34 : 28 | 1.2143 | 279 deg | - | 1 (0x70) | 3 |
| J5 | 30 : 24 | 1.2500 | 275 deg | - | 2 (0x71) | 4 |
| J6 | 33 : 26 | 1.2692 | 284 deg | - | 2 (0x71) | 5 |

- The chip never turns a full 360 deg between the hard stops, so every reading stays absolute: no homing.
- **The -180...180 deg step only works round the middle of the range.** J2 is not symmetric about 0 (middle 76 deg), nor is J4 (middle -37). Store the reading at the **middle**, take the
  difference to that, then add 76 or -37 deg.
- The signs follow from the geometry and the datasheet's "clockwise counts up". **Check each one on the bench.**
- Magnet to chip 1.0 mm. The board has four M2x4 screws, its mount slides in from outside with two M3x6. No springs: a shim of 0.2, 0.4 or 0.6 mm sets the play.

## Multiplexers
Two PCA9548 boards. Channel number = joint number minus 1.

- **Multiplexer 1, address 0x70, in the J1 can** in front of the motor, on a tray. Behind the cap, three screws. Channels 0 to 3 as above, **channel 7 = trunk to multiplexer 2**.
- **Multiplexer 2, address 0x71, in the J5 can**, flat on the motor. It serves J5 and J6, so only one I2C cable passes J2, J3 and J4. Solder A0 to 3.3 V before it goes in.
- To read J1 to J4: write `1 << (joint - 1)` to 0x70. To read J5 and J6: write `0x80` to 0x70, then `0x10` or `0x20` to 0x71. So 0x71 answers only while channel 7 is on, and
  the two never drive an encoder at the same time.
- **The board size 31 x 21 x 4 mm is assumed** (`docs/measurements.md` B3). At J5 only 0.8 mm is spare. Measure the board on hand before printing the J5 housing.

I2C, worst way (Pi to J6 encoder), all estimated: 0.8 m to multiplexer 1, 0.85 m to multiplexer 2, 0.2 m to the encoder. At 100 pF/m plus 60 pF for chips and boards about **245 pF** (limit 400).
Pull-ups in parallel: Pi 1.8 kohm and 10 kohm each on both multiplexers, the trunk and the channel give 1.05 kohm, 2.8 mA (limit 3 mA). Rise time 0.22 us, allowed 1 us at 100 kHz.
**Use 100 kHz or slower, and 10 kohm per channel, not 4.7:** with 4.7 kohm on trunk and channel the chips would have to sink 3.4 mA.

## Parts to have ready

Bearings (2RS or ZZ)

| 6810 | 6811 | 6809 | 6808 | 6806 | 6804 | 6800 | 6801 | 6803 |
|---|---|---|---|---|---|---|---|---|
| 2 | 2 | 2 | 2 | 2 | 2 | 6 | 4 | 4 |

Steel dowels, diameter x length in mm

| Size | Count | Where |
|---|---|---|
| 3 x 10 / 3 x 12 | 3 / 3 | J6 flange / J6 output |
| 4 x 8 | 6 | J4 to J5 (3), J5 output (3) |
| 4 x 10 | 15 | planet pins, 3 in each of J2 to J6 |
| 4 x 14 | 3 | J4 output |
| 4 x 20 | 3 | J5 planets 2 |
| 5 x 10 / 5 x 16 | 9 / 9 | J1, J2, J3: to the next link / output |
| 5 x 20 | 19 | J2 ring |
| 5 x 22 | 12 | J1 ring |
| 5 x 24 | 3 | J4 planets 2 |
| 5 x 26 | 6 | J1 output |
| 5 x 28 | 8 | J2 output |
| 5 x 30 | 3 | J3 planets 2 |

Screws, with 5 % spare to add

| Screw | Count | Where |
|---|---|---|
| M2x4 pan head | 24 | encoder boards, 4 each |
| M3x6 countersunk | 43 | J1 5, J2 5, J3 16 (elbow and tubes), J4 5, J5 4, J6 5, gripper 3 |
| M3x8 countersunk | 65 | J1 9, J2 10, J3 11, J4 12, J5 13, J6 10 |
| M3x10 countersunk | 20 | J1 3, J2 6, J3 7, J4 4 |
| M3x20 / M3x30 countersunk | 2 / 3 | J1 stop blocks / J4 to J5 |
| M4x40 countersunk + M4 nut | 1 + 1 | J5 to J6 |
| M3x8 socket head | 4 | J2 motor plate |
| M3x10 socket head | 8 | foot, from below |
| M3x25 / M3x35 / M3x45 socket head | 3 / 9 / 6 | J6 / J2 (6) and J3 (3) / J1 |
| M3 heat-set insert, 4 mm hole, up to 5.5 mm long | 37 | hubs 21, J2 web ring 8, foot 8 |

Screws and dowels were counted in the CAD meshes. The gripper has its own list: `../slim/gripper_parallel/README.md`.
Also: 2x NEMA 14 35 x 35 x 26 mm (e.g. 14HS10-0404S), a second PCA9548, 6 AS5600 with 4 x 2 mm diametral magnets, 28 AWG silicone wire, about 20 cable ties of 2.5 mm, retaining compound.

## Order of assembly
From the tool towards the box it does not work: every column is screwed on from inside the next can, which must still be empty.
J1 can empty -> J2 column -> J1 gears. J3 onto J2 through the tube, elbow onto the J3 column, J4 onto the forearm. J5 can empty -> onto J4 -> J5 gears. J6 can empty -> onto J5 -> J6 gears.
Test every drive alone on the bench first: the output unit goes in as one piece.

## Checks done on the CAD

| Check | Result |
|---|---|
| Interference in every joint over one tooth cycle and at both stops, ribbon in both end positions | only press fits and thread-forming screws |
| Controls (3.5 deg past the stops, gears and discs turned) | all found |
| Interference between the links, 20 poses | matches the calculation; it found every clash that the CAD found |
| Strength, `strength.py` | all inside the limits; closest: J2 pin seats 32.1 of 33 MPa, J2 lobes 64.2 of 68 |
| J6 with the WireCover: full range, both stops, ribbon in three positions; cover moved 0.7 mm as control | no clash; control found |
| Cable seen from outside, `visible.py` | elbow cable hidden: 1 free line, 5704 with the cap off (control); the other cables are listed below |
| Meshes for Unity and the web page | volumes, box, gripper and a bent pose agree with the CAD |
| STEP read back, STL closed and compared with the CAD | 131 and 109 files, no difference |

Free lines of sight per cable, out of 24 000, zero pose, without the gripper. Only the elbow cable has a limit (5):

| Joint | Wires | Ribbon | Other |
|---|---|---|---|
| J1 | 1 | 30, through the sensor window | foot wires 4326, they go down into the box |
| J2 | 1 | 1 | |
| J3 | 3 | 0 | elbow cable 1, in the 0.6 mm running gap |
| J4 | 5 | 3 | |
| J5 | 1 | 3 | |
| J6 | 57 | 259, at the flange side | tool wires 3145, they leave through the flange on purpose. All three **before** the WireCover, see below |

## Open points
- The window in the J6 flange is now closed by the snap-in **WireCover** ([J6](j6/README.md)). Print it together with the changed Flange and try the snap before anything else is fitted there.
- Measure the multiplexer board. Buy the NEMA 14 only after comparing its drawing with `U_Params.ipt` (26 mm long, shaft up to 24 mm).
- Test prints before the large parts: dowel, bearing and tooth fits (`FIT` rows in `cad/params.py`), a ribbon of 35 wires in the J2 chamber.
- J4 can turn only up to about 6 deg upwards while the gripper points sideways; J5 only to 31 deg with J6 at 90. The collision check must stay on.
- Heat of the motors in closed cans is not calculated.

## Rebuild
In the Inventor MCP session, in this order from `cad/`: base, sd, params, joint, j2, j3, j1, wrist, links, arm; then export_unity and export_print. After that `print_files.py`, `strength.py`, `loads.py`.
