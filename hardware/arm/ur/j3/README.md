# J3 elbow: 72 x 109 mm can, 42:1

`U3.iam`; turn it with `q_in` (motor angle). Sizes and fits: `../U_Params.ipt`. Frame of the parts: z = to the arm's right, x = forward, y = up. The can is the upper half of the upper arm, the column carries the elbow and forearm. Motor angle = +42 x q3 about z.
**Nothing printed yet. Torques and efficiencies are assumed, not measured.** Calculated values: `../strength.py`, `../loads.py`. Screws, dowels and channels of all joints: `../README.md`.

![section](img/u3_section.png)

| | |
|---|---|
| Gearbox | planetary 12/30/72 module 0.85 (7:1), then 12/24/60 module 1 (6:1), the gears of the slim arm |
| SF holding 500 g, at efficiency 0.70 / 0.60 / 0.54 | **2.88 / 2.47 / 2.22** (masses +20 %: 2.58) |
| Range | hard stop +-117 deg, software +-112 |
| Encoder | module 0.7, 45 : 33 teeth, 319 deg of the sensor; pocket sticks out 4.9 mm; magnet to chip 1.0 mm |
| Bearings | 2x 6809 (45 x 58 x 7), encoder 6800 |
| Mass, printed parts solid | 0.82 kg with elbow (82 g) and elbow cap (53 g) |

Printed parts: Housing, Cap, MotorPlate, RingGear, Sun, 3x Planet1, Carrier1, 3x Planet2, Hub, Spacer 0.5 mm, OutPlate, 2x StopBlock, EncMount, EncShim, EncPinion, GapRing, Elbow, ElbowCap, BandUp, BandFore. Nozzle, orientation and infill: `../export/print_list.json`.

## Assembly
1. Inserts: Hub 3. Pins: 3 of 5 x 30 in the Hub, 3 of 4 x 10 in Carrier1.
2. Output unit on the bench: Hub, 6809, Spacer, 6809, OutPlate with 3 dowels 5 x 16 and 3 M3x8. Push it in from the column side, 2 StopBlocks with M3x10, encoder unit (4 M2x4, shim, 2 M3x6).
3. From the motor side: 3 Planet2 on the pins, RingGear with 5 M3x10, Carrier1 with 3 Planet1, then the motor on its plate with the Sun (4 M3x8) and 4 M3x8 from outside. Cap with 3 M3x6.
4. Ribbon and GapRing, then the Elbow: 3 dowels 5 x 10, 3 M3x35 from inside the elbow.
5. Wires with one tie on the bridge beside the slot, then into the forearm tube. ElbowCap with 3 M3x6.
6. Push the tubes together: upper arm 4 M3x6, forearm 4 M3x6. Snap BandUp and BandFore over the screws.

- **Inserts and thread-forming screws:** M3 inserts only where a screw holds a link (hub, web ring, foot). The other M3 and the M2 screws cut their own thread in 2.5 and 1.6 mm holes: tighten by hand, about 0.4 N*m, not more than a few times.
- **Encoder mesh:** try the shim 0.2 / 0.4 / 0.6 mm (the model has 0.4) and take the one that turns without play and without pressure over the whole range.

## Cable
23 wires, 2 layers, 15.6 mm wide, **133 mm between the ties**, inside bend 6.6 mm. The way: slot in the elbow, tie bridge, forearm tube. The connectors to J4 lie behind the elbow cap.
Each end is held by one 2.5 mm tie: two notches in the can, a groove round the column. Crimp the connector housings **after** threading the wires.

![cable](img/u3_cables.png)

## Checks
| Check | Result |
|---|---|
| Interference over a full tooth cycle and at both stops, with the ribbon in both end positions | only press fits and thread-forming screws |
| Controls: 3.5 deg past each stop, planet, disc and pinion turned out of mesh | all reported |
| Strength at full motor torque, MPa | tooth root 39.7 (limit 45, second sun), contact 45 (68), pin seats 29.5 (33), hard stop 20 MPa (33), bearing 600 N at 4.5 N*m |

## Open points
- **The elbow gap is closed:** the forearm tube now goes on inwards under the saddle of the purple cap. The line of sight test (`../visible.py`) leaves 1 free line of 24 000 to the elbow cable, inside the 0.6 mm running gap of the joint. **The control run (elbow cap taken off, which must find free lines) is not finished.**
- Dowel, bearing and tooth fits are guesses until the test prints.
- Wire diameter 1.3 mm and the smallest bend of 6.5 mm are assumed: try the ribbon before printing the housing.

![exploded](img/u3_exploded.png)
