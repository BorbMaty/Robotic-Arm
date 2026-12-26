# J4 wrist lift: 60 x 91 mm can, 36:1

`U4.iam`; turn it with `q_in` (motor angle). Sizes and fits: `../U_Params.ipt`. Frame of the parts: z = to the arm's right, x = forward, y = up. The can is the front half of the forearm, the column carries the J5 can. Motor angle = +36 x q4 about z.
**Nothing printed yet. Torques and efficiencies are assumed, not measured.** Calculated values: `../strength.py`, `../loads.py`. Screws, dowels and channels of all joints: `../README.md`.

![section](img/u4_section.png)

| | |
|---|---|
| Gearbox | planetary 12/24/60 module 0.75, twice (6 x 6) |
| SF holding 500 g, at efficiency 0.70 / 0.60 / 0.54 | **2.53 / 2.16 / 1.95** (masses +20 %: 2.39) |
| Range | hard stop -152 to 78 deg, software -147 to 73 |
| Encoder | module 0.7, 34 : 28 teeth, 279 deg of the sensor; pocket sticks out 5.3 mm; magnet to chip 1.0 mm |
| Bearings | 2x 6808 (40 x 52 x 7), encoder 6800 |
| Mass, printed parts solid | 0.44 kg |

Printed parts: Housing, Cap, MotorPlate, RingGear, Sun, 3x Planet1, Carrier1, 3x Planet2, Hub, Spacer 0.5 mm, OutPlate, 2x StopBlock, EncMount, EncShim, EncPinion, GapRing. Nozzle, orientation and infill: `../export/print_list.json`.

## Assembly
1. **Cut the shaft of the C005 to 18.3 mm**, else the rim of the second sun is too thin. File it round, wrap the motor so that no chips get in.
2. Inserts: Hub 3. Pins: 3 of 5 x 24 in the Hub, 3 of 4 x 10 in Carrier1.
3. Output unit: Hub, 6808, Spacer, 6808, OutPlate with 3 dowels 4 x 14 and 3 M3x8. StopBlocks with M3x8, encoder unit (4 M2x4, shim, 2 M3x6).
4. From the motor side: Planet2, RingGear with 4 M3x10, Carrier1 with Planet1, motor with Sun (4 M3x8), 3 M3x8. Cap with 3 M3x6.
5. Ribbon and GapRing. **J5 housing now, still empty:** 3 dowels 4 x 8, 3 M3x30 countersunk from inside the J5 can.

- **Inserts and thread-forming screws:** M3 inserts only where a screw holds a link (hub, web ring, foot). The other M3 and the M2 screws cut their own thread in 2.5 and 1.6 mm holes: tighten by hand, about 0.4 N*m, not more than a few times.
- **Encoder mesh:** try the shim 0.2 / 0.4 / 0.6 mm (the model has 0.4) and take the one that turns without play and without pressure over the whole range.

## Cable
17 wires, 2 layers, 11.7 mm wide, **105 mm between the ties**, inside bend 6.6 mm. In from the forearm tube past the bearing, out through a slot beside the column into the wall duct of J5.
Each end is held by one 2.5 mm tie: two notches in the can, a groove round the column. Crimp the connector housings **after** threading the wires.

![cable](img/u4_cables.png)

## Checks
| Check | Result |
|---|---|
| Interference over a full tooth cycle and at both stops, with the ribbon in both end positions | only press fits and thread-forming screws |
| Controls: 3.5 deg past each stop, planet, disc and pinion turned out of mesh | all reported |
| Strength at full motor torque, MPa | tooth root 35.3 (limit 45, second sun), contact 38.5 (68), pin seats 12.7 (33), hard stop 7 MPa, bearing 307 N at 2.3 N*m |

## Open points
- Range +-115 deg around -37 deg: the ribbon would touch the encoder mount further out.
- Dowel, bearing and tooth fits are guesses until the test prints.
- Wire diameter 1.3 mm and the smallest bend of 6.5 mm are assumed: try the ribbon before printing the housing.

![exploded](img/u4_exploded.png)
