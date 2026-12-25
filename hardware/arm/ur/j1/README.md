# J1 base turn: 100 x 125 mm can, 11:1

`U1.iam`; turn it with `q_in` (motor angle). Sizes and fits: `../U_Params.ipt`. Frame of the parts: z = down, x = forward. The can with the motor turns, the column stands on the foot. Motor angle = -11 x q1 about z.
**Nothing printed yet. Torques and efficiencies are assumed, not measured.** Calculated values: `../strength.py`, `../loads.py`. Screws, dowels and channels of all joints: `../README.md`.

![section](img/u1_section.png)

| | |
|---|---|
| Gearbox | cycloid, 11 lobes, 12 ring pins 5 x 22, eccentricity 1.9 mm, two discs of 6 mm set at 180 deg |
| SF holding 500 g, at efficiency 0.70 / 0.60 / 0.54 | no gravity load; at most **382 deg/s2** at SF 2 with the arm stretched (inertia 0.144 kg*m2) |
| Range | hard stop +-153 deg, software +-148 |
| Encoder | module 0.7, 50 : 44 teeth, 348 deg of the sensor over the hard range; pocket sticks out 0.4 mm; magnet to chip 1.0 mm |
| Bearings | 2x 6810 (50 x 65 x 7), eccentric 2x 6801 and 2x 6803, encoder 6800 |
| Mass, printed parts solid | 1.38 kg with foot (143 g) and motor |

Printed parts: Housing, Cap, MotorPlate, Eccentric, 2x Disc, Hub, Spacer 4 mm, OutPlate, 2x StopBlock, EncMount, EncShim, EncPinion, MuxTray, GapRing, Foot. Nozzle, orientation and infill: `../export/print_list.json`.

## Assembly
1. Inserts: Hub 6, Foot 8. Press the 12 ring pins into the Housing with retaining compound.
2. Output unit on the bench: 6 output pins and a 6801 in the Hub, 6810, Spacer, 6810, OutPlate with 3 dowels 5 x 16 and 3 M3x8 countersunk. Push it into the Housing from the foot side.
3. Two StopBlocks, one M3x20 each. Encoder unit through the window: 6800, pinion, magnet, board with 4 M2x4, then shim and 2 M3x6.
4. **J2 now, while J1 is still empty:** 3 dowels 5 x 10, then 6 M3x35 from inside the J1 can into the J2 hub.
5. From the motor side: Disc with 6803, Eccentric, second Disc turned by **180 deg**. Turn the Eccentric until the pins find their holes.
6. Motor with 4 M3x8 on the MotorPlate (6801 already in it), MuxTray with 2 M3x8, 3 M3x10 from outside.
7. Ribbon: tie the fixed end to the chamber wall and the turning end to the column, then press in the GapRing.
8. Foot: 3 dowels 5 x 10, 6 M3x45 from below. Foot on the bridge of the box: 8 M3x10 from below, through the bridge.
9. Multiplexer 1 in its tray, connectors round the back of the motor, Cap with 3 M3x6.

- **Inserts and thread-forming screws:** M3 inserts only where a screw holds a link (hub, web ring, foot). The other M3 and the M2 screws cut their own thread in 2.5 and 1.6 mm holes: tighten by hand, about 0.4 N*m, not more than a few times.
- **Encoder mesh:** try the shim 0.2 / 0.4 / 0.6 mm (the model has 0.4) and take the one that turns without play and without pressure over the whole range.

## Cable
33 wires, 3 layers, 14.3 mm wide, **278 mm between the ties**, inside bend 9.3 mm. From the foot along the column, one U-turn in the chamber, down a duct in the wall to the back of the motor. The connectors to J2 lie there, open after three cap screws.
Each end is held by one 2.5 mm tie: two notches in the can, a groove round the column. Crimp the connector housings **after** threading the wires.

![cable](img/u1_cables.png)

## Checks
| Check | Result |
|---|---|
| Interference over a full tooth cycle and at both stops, with the ribbon in both end positions | only press fits and thread-forming screws |
| Controls: 3.5 deg past each stop, planet, disc and pinion turned out of mesh | all reported |
| Strength at full motor torque, MPa | lobe contact 32 (limit 68), pin seats 7 (33), hard stop 9 MPa (33), bearing 727 N at 8 N*m |

## Open points
- Multiplexer board size is assumed, see the main README.
- Through the sensor window a small part of the ribbon can be seen from close by (about 0.1 % of all lines of sight). Nothing can touch it.
- Dowel, bearing and tooth fits are guesses until the test prints.
- Wire diameter 1.3 mm and the smallest bend of 6.5 mm are assumed: try the ribbon before printing the housing.

![exploded](img/u1_exploded.png)
