# J2 shoulder, slim arm: Ø85 x 126 mm, 66:1

`S2.iam`; turn it with `q_in` (motor angle, 66 x q2). Shared sizes and fits: `../S_Params.ipt`. Part frame: x = forward, y = down, z = shoulder axis.
Calculated values: `../strength.py`, `../loads.py`. Torques and efficiencies are assumed, not measured.

![section](img/j2_section.png)

| | |
|---|---|
| Gearbox | planetary 18/15/48 module 1, then cycloid with 18 lobes, 19 ring pins Ø5, eccentricity 1.4 |
| SF holding 500 g, arm level, at efficiency 0.70 / 0.60 / 0.54 | **2.13 / 1.83 / 1.65** (masses +20 %: 1.89 / 1.62 / 1.46) |
| Range | hard stop -22 to 202 deg, software limit -20 to 200 |
| Mass | see `../masses.json`; the joint with the upper link is 1.24 kg |
| Encoder | 56/37 teeth module 0.7, AS5600 1.0 mm in front of the magnet, 339 deg of the sensor used over the whole range |

## Printed parts

| Part | Nozzle | Printer | Print orientation |
|---|---|---|---|
| Housing | 0.4 | both | rear face down; sensor flats and cable window need no supports in the seats |
| WebRing (ring gear) | 0.4 | both | web down, teeth up. Module 1 ring teeth are 0.75 mm or more wide at the tip, two 0.4 mm lines |
| Disc, 2x the same part | 0.4 | both | flat. The lobes are smooth curves of 3.5 mm radius or more, so the nozzle size does not limit them |
| MotorPlate, Hub, OutPlate, Can | 0.4 | both | flat side down; OutPlate with the plate down |
| Spacer 0.5 mm, EncShim 0.2 / 0.4 / 0.6 mm | 0.4 | both | flat |
| StopBlock 2x, EncMount | 0.4 | both | flat |
| **Sun, Planet 3x, EncPinion** | **0.2** | A1 mini | teeth upright. The pinion's gear face goes down |
| Carrier, Eccentric | 0.4 | both | carrier flat; eccentric standing with a brim (29 mm tall) |
| Link, LinkCover | 0.4 | both (169 mm long, just fits the mini) | floor down |

OutPlate carries the 56 encoder teeth (module 0.7): tips are about 0.45 mm wide, **one 0.4 mm line**. Good enough for a sensor gear without load; if they
come out ragged, print this part with 0.2. Print as one group, same printer and filament: Disc 2x + Housing; Sun + Planet 3x.

## Assembly
1. Inserts: WebRing 4 at the rear and 7 at the side, Hub 12.
2. Press the 19 ring pins into the Housing from the rear, retaining compound.
3. Output unit on the bench: 8 output pins and a 6801 into the Hub, then 6811, Spacer, 6811, OutPlate with 6 M3x8 countersunk, tightened crosswise.
4. Push the unit in from the front until the first 6811 sits on the rib. Two StopBlocks (4 M3x10) and two M3x8 set screws hold the bearings.
5. From the rear: Disc with 6803, Eccentric, second Disc with 6803 **turned 90 deg against the first**. Turn the Eccentric until they drop over the pins.
6. WebRing with its 6801, 4 M3x10 from the outside.
7. Carrier with 3 pins and planets onto the hexagon of the Eccentric.
8. Motor on the MotorPlate (4 M3x8 countersunk), Sun on the shaft, 4 M3x8 from the rear. **The motor comes out this way too**, with the arm in place.
9. Can, 3 M3x10. Motor cable through the slot at the bottom.
10. EncMount (6800, pinion, magnet, board) through the window at the bottom. Choose the shim that meshes without play over the whole range. Do this before step 11.
11. The foot: 6 M3x10 from above into the turret, an L-key fits beside the barrel. So J2 comes off as one unit.
12. Link: 3 dowels, then 6 M3x40 from inside the link. Cover: 6 M3x8 countersunk.

## Cable
Flat ribbon, 25 wires in two layers, 17 mm wide. 181 mm between the two ties; in at the bottom of the barrel, one U-turn, out through a window in the link floor.
Smallest bend 8.1 mm (needs 6.5). Each end is held by one 2.5 mm cable tie through notches, no extra part. The plug pair sits in the hollow link
(room for 32 x 12 x 12 mm, held by two tie bridges). Wire diameter 1.3 mm and the U-turn shape are **assumed**; try it before printing the housing.

## Checks

| Check | Result |
|---|---|
| Interference, 43 parts, all positions below | only press fits and thread-forming screws |
| Mesh: 22 motor angles over one eccentric turn, plus the range ends | no overlap |
| Controls: disc 2 deg, planet 4 deg, pinion 2 deg off; arm 3 deg past each stop | all reported |
| Ribbon at both ends and the middle | clear |
| Flex: motor +1, shaft +1 and -1, discs +0.3 mm | clear |
| Flex that must fail: shaft +4, column Ø42, thicker web, stop at 118 deg | alarm in `chk_fail` |
| Tooth root 11, lobe contact 66 (limit 68), output pin seats 28 (limit 33), hard stop 21 MPa | at the motor limit |

## Open points
- **Lobe contact is at the limit**, as in the old J2. Watch the discs for wear in the load test.
- Backlash with these fits is about +-0.6 deg if the load changes side (`slim_study/accuracy.py`). Gravity hides it in most poses.
- The motor sits in a can with 11 slots and a slotted rear wall. **Its temperature is not proven.**
- Hard stop: a proposal. Without it the ribbon tears about 10 deg further on. Driving into it at full motor torque stays within the limits.
- The set screws in front of the second 6811 only stop it sliding out.
