# J5 wrist turn: 54 x 88 mm can, 25:1

`U5.iam`; turn it with `q_in` (motor angle). Sizes and fits: `../U_Params.ipt`. Frame of the parts: z = up, x = forward. The can hangs on the J4 column, its own column carries the J6 can. Motor angle = +25 x q5 about z.
**Nothing printed yet. Torques and efficiencies are assumed, not measured.** Calculated values: `../strength.py`, `../loads.py`. Screws, dowels and channels of all joints: `../README.md`.

![section](img/u5_section.png)

| | |
|---|---|
| Gearbox | planetary 12/18/48 module 0.75, twice (5 x 5) |
| SF holding 500 g, at efficiency 0.70 / 0.60 / 0.54 | **2.73 / 2.34 / 2.10** (masses +20 %: 2.65) |
| Range | hard stop **+-110 deg** (was 112), software +-105 |
| Encoder | module 0.7, 30 : 24 teeth, 275 deg of the sensor; pocket sticks out 5.5 mm; magnet to chip 1.0 mm |
| Bearings | 2x 6806 (30 x 42 x 7), encoder 6800 |
| Mass, printed parts solid | 0.38 kg |

Printed parts: Housing, Cap, MotorPlate, RingGear, Sun, 3x Planet1, Carrier1, 3x Planet2, Hub, Spacer 0.5 mm, OutPlate, StopBlock, StopBlockB, EncMount, EncShim, EncPinion, GapRing. Nozzle, orientation and infill: `../export/print_list.json`.

## Assembly
1. The Housing is already on the J4 column (J4 README, step 5). **Cut the motor shaft to 16 mm.**
2. Pins: 3 of 4 x 20 in the Hub, 3 of 4 x 10 in Carrier1. M4 nut into the back of the Hub.
3. Output unit: Hub, 6806, Spacer, 6806, OutPlate with 3 dowels 4 x 8. The M4 holds it together later; until then use any M4 screw. StopBlock and StopBlockB (**not the same part**), M3x8 each. Encoder unit.
4. From the motor side: Planet2, RingGear with 3 M3x8, Carrier1 with Planet1, motor with Sun (4 M3x8), 4 M3x8.
5. Multiplexer 2 flat on the motor with foam tape, wires soldered flat, set to **0x71 before it goes in**. Cap with 2 M3x6.
6. Ribbon and GapRing. **J6 housing now, still empty:** one M4x40 countersunk from inside the J6 can, about 0.6 N*m, onto the two keys of the column.

- **Inserts and thread-forming screws:** M3 inserts only where a screw holds a link (hub, web ring, foot). The other M3 and the M2 screws cut their own thread in 2.5 and 1.6 mm holes: tighten by hand, about 0.4 N*m, not more than a few times.
- **Encoder mesh:** try the shim 0.2 / 0.4 / 0.6 mm (the model has 0.4) and take the one that turns without play and without pressure over the whole range.

## Cable
13 wires, 2 layers, 9.1 mm wide, **99 mm between the ties**, inside bend 6.55 mm (needs 6.5). The connectors lie beside the motor.
Each end is held by one 2.5 mm tie: two notches in the can, a groove round the column. Crimp the connector housings **after** threading the wires.

![cable](img/u5_cables.png)

## Checks
| Check | Result |
|---|---|
| Interference over a full tooth cycle and at both stops, with the ribbon in both end positions | only press fits and thread-forming screws |
| Controls: 3.5 deg past each stop, planet, disc and pinion turned out of mesh | all reported |
| Strength at full motor torque, MPa | tooth root 32.9 (limit 45), contact 41.4 (68), keys at the column end 27.2 (33), nut on the plastic at 800 N 29 MPa (33), bearing 187 N |

## Open points
- **Multiplexer 2 has 0.8 mm to spare in length and 0.3 mm at its corners**, with an assumed board of 31 x 21 x 4 mm. A bigger board must go into the elbow, which adds 2 wires over J4.
- The NEMA 14 is not bought; its sizes are shop data.
- Dowel, bearing and tooth fits are guesses until the test prints.
- Wire diameter 1.3 mm and the smallest bend of 6.5 mm are assumed: try the ribbon before printing the housing.

![exploded](img/u5_exploded.png)
