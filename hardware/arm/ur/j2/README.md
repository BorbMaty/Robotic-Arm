# J2 shoulder: 85 x 126 mm can, 72:1

`U2.iam`; turn it with `q_in` (motor angle). Sizes and fits: `../U_Params.ipt`. Frame of the parts: z = to the arm's right, x = forward, y = up. The can is the lower half of the upper arm, the column stands on J1. Motor angle = +72 x q2 about z.
**Nothing printed yet. Torques and efficiencies are assumed, not measured.** Calculated values: `../strength.py`, `../loads.py`. Screws, dowels and channels of all joints: `../README.md`.

![section](img/u2_section.png)

| | |
|---|---|
| Gearbox | planetary 15/15/45 module 1 (4:1), then cycloid with 18 lobes, 19 ring pins 5 x 20, eccentricity 1.4 mm, two discs of 7 mm |
| SF holding 500 g, at efficiency 0.70 / 0.60 / 0.54 | **2.35 / 2.01 / 1.81** (masses +20 %: 2.06 / 1.77 / 1.59). With 66:1 (18/15/48): 2.15 / 1.85 / 1.66, and 1.89 with +20 % |
| Range | hard stop -36 to 188 deg, software -31 to 183 (`config/arm.toml` stops at 175) |
| Encoder | module 0.7, 53 : 34 teeth, 349 deg of the sensor; pocket sticks out 1.6 mm; magnet to chip 1.0 mm |
| Bearings | 2x 6811 (55 x 72 x 9), eccentric 2x 6801 and 2x 6803, encoder 6800 |
| Mass, printed parts solid | 1.16 kg with the lower half of the upper arm |

Printed parts: Housing, Cap, MotorPlate, WebRing, Sun, 3x Planet, Carrier, Eccentric, 2x Disc, Hub, Spacer 0.5 mm, OutPlate, 2x StopBlock, EncMount, EncShim, EncPinion, GapRing. Nozzle, orientation and infill: `../export/print_list.json`.

## Assembly
1. Inserts: Hub 6, WebRing 4 at the rear and 4 at the side. Press the 19 ring pins into the Housing with retaining compound.
2. Output unit on the bench: 8 output pins and a 6801 in the Hub, 6811, Spacer, 6811, OutPlate with 3 dowels 5 x 16 and 6 M3x8 countersunk. Push it in from the column side.
3. Two StopBlocks, one M3x10 each. Encoder unit through the window: 4 M2x4, shim, 2 M3x6.
4. Join J2 to J1 (J1 README, step 4) before the gears go in.
5. From the motor side: Disc with 6803, Eccentric, second Disc turned by **90 deg**, WebRing with its 6801, 4 M3x10 from outside.
6. Carrier with 3 pins 4 x 10 and the planets on the hexagon of the Eccentric.
7. Motor on the MotorPlate with 4 M3x8, Sun on the shaft, 4 M3x8 socket heads from the motor side. Cap with 3 M3x6.

- **Inserts and thread-forming screws:** M3 inserts only where a screw holds a link (hub, web ring, foot). The other M3 and the M2 screws cut their own thread in 2.5 and 1.6 mm holes: tighten by hand, about 0.4 N*m, not more than a few times.
- **Encoder mesh:** try the shim 0.2 / 0.4 / 0.6 mm (the model has 0.4) and take the one that turns without play and without pressure over the whole range.

## Cable
35 wires, 3 layers, 15.6 mm wide, **156 mm between the ties**, inside bend 6.8 mm. Out of the chamber straight into the upper arm; four motor wires come back through a groove. The connectors lie in the tube.
Each end is held by one 2.5 mm tie: two notches in the can, a groove round the column. Crimp the connector housings **after** threading the wires.

![cable](img/u2_cables.png)

## Checks
| Check | Result |
|---|---|
| Interference over a full tooth cycle and at both stops, with the ribbon in both end positions | only press fits and thread-forming screws |
| Controls: 3.5 deg past each stop, planet, disc and pinion turned out of mesh | all reported |
| Strength at full motor torque, MPa | **lobe contact 64.2 (limit 68), output pin seats 32.1 (limit 33)**, tooth root 13 (45), hard stop 19 MPa (33), bearing 842 N at 8 N*m |

## Open points
- **The ratio 72:1 was the coordinator's recommendation, not yet confirmed by Mara.** 66:1 fails the +20 % mass case (1.89).
- Lobe contact and pin seats are close to their limits: look at discs and seats after the load test. Print and test this joint first.
- Dowel, bearing and tooth fits are guesses until the test prints.
- Wire diameter 1.3 mm and the smallest bend of 6.5 mm are assumed: try the ribbon before printing the housing.

![exploded](img/u2_exploded.png)
