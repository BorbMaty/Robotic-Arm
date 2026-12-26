# J6 tool roll: 54 x 78 mm can, 5:1

`U6.iam`; turn it with `q_in` (motor angle). Sizes and fits: `../U_Params.ipt`. Frame of the parts: z = forward, x = left, y = up. The can stands on the J5 column, the flange turns. Motor angle = +5 x q6 about z.
**Nothing printed yet. Torques and efficiencies are assumed, not measured.** Calculated values: `../strength.py`, `../loads.py`. Screws, dowels and channels of all joints: `../README.md`.

![section](img/u6_section.png)

| | |
|---|---|
| Gearbox | planetary 12/18/48 module 0.75, one stage |
| SF holding 500 g, at efficiency 0.70 / 0.60 / 0.54 | **2.64 / 2.26 / 2.03** (masses +20 %: 2.60) |
| Range | hard stop +-112 deg, software +-107 |
| Encoder | module 0.7, 33 : 26 teeth, 284 deg of the sensor; pocket sticks out 7.3 mm, closed by the PodLid; magnet to chip 1.0 mm |
| Bearings | 2x 6804 (20 x 32 x 7), encoder 6800 |
| Mass, printed parts solid | 0.35 kg without the gripper |

Printed parts: Housing, Cap, MotorPlate, RingGear, Sun, 3x Planet1, Hub, Spacer 0.5 mm, OutPlate, 2x StopBlock, EncMount, EncShim, EncPinion, Flange, WireCover, PodLid. Nozzle, orientation and infill: `../export/print_list.json`.

## Assembly
1. The Housing is already on the J5 column (J5 README, step 6). Inserts: Hub 3. Pins: 3 of 4 x 10 in the Hub.
2. Output unit: Hub, 6804, Spacer, 6804, OutPlate with 3 dowels 3 x 12. Hold it together with the 3 M3x25 until the Flange goes on. StopBlocks with M3x8, encoder unit.
3. From the motor side: RingGear on its three keys, planets, motor with Sun (4 M3x8), 4 M3x8. Cap with 3 M3x6.
4. Lead the five gripper wires through the window of the Flange, lay them side by side at the inner edge and snap the **WireCover** in from the front: rigid side first (346 deg), then press the side with the slit until it clicks.
   Then the gripper on the Flange: 3 countersunk **M3x6**. The M3x8 of the slim arm are too long.
5. Ribbon, then the Flange: 3 dowels 3 x 10, 3 M3x25. PodLid with a drop of glue over the encoder.

- **Inserts and thread-forming screws:** M3 inserts only where a screw holds a link (hub, web ring, foot). The other M3 and the M2 screws cut their own thread in 2.5 and 1.6 mm holes: tighten by hand, about 0.4 N*m, not more than a few times.
- **Encoder mesh:** try the shim 0.2 / 0.4 / 0.6 mm (the model has 0.4) and take the one that turns without play and without pressure over the whole range.

## Cable
5 wires for the gripper servo, 1 layer, 6.5 mm wide, **85 mm between the ties**, inside bend 6.75 mm. Out through the flange to the plug window of the gripper.
Each end is held by one 2.5 mm tie: two notches in the can, a groove round the column. Crimp the connector housings **after** threading the wires.

![cable](img/u6_cables.png)

## WireCover
Purple snap-in cover for the window of the Flange, so that a finger or a loose part cannot reach the ribbon behind it. 17.8 x 19 x 2.5 mm, 0.5 g, PETG, 0.4 mm nozzle, front side up, no supports.

| fitted, gripper off | open |
|---|---|
| ![fitted](../img/j6_wirecover_fitted.png) | ![open](../img/j6_wirecover_open.png) |

- It leaves a strip 4.3 mm wide at the inner edge. The wires go in from the side, no connector has to pass. The edge they lie on is rounded: 1.0 mm in front, 0.5 mm at the back.
- **To take it off, the gripper has to come off first**: it lies over both sides of the cover. Then lift the cover with a small screwdriver in the notch at the rim.
- The Flange was changed for it: a 1 mm step along both side walls of the window (1.2 mm of flange stays behind it) and a V-groove in each. At the rim 2.0 mm of wall is left. An older print of the Flange does not fit.
- Smallest gaps in the CAD: 0.1 mm to the step it sits on, 0.2 mm to the gripper, 1.85 mm to the PodLid, 6.0 mm to the ribbon, over the whole range and with the ribbon in its three drawn positions.
- Snap, calculated: strain 1.8 % (0.6 mm travel), 2.4 % at most (0.8 mm), about 5 N to press in. E = 2000 MPa and friction 0.3 are assumed, the 0.2 mm side gap is an assumed fit. **Not printed, not tested.**
- Open slits that stay: 0.9 mm beside the snap and the 4 x 1.4 mm notch. A finger does not fit, a thin wire does.
- Free lines of sight to the ribbon, of 24 000: 53 without and 4 with the cover when the gripper is on; 264 and 38 when it is off (J5, J6 and gripper parts only, zero pose).
- The gripper wires bend twice inside 4 mm and pass the edge of the gripper window with 0.2 mm in the CAD. Round that edge by hand, and try it with the real wires.

## Checks
| Check | Result |
|---|---|
| Interference over a full tooth cycle and at both stops, with the ribbon in both end positions | only press fits and thread-forming screws |
| Controls: 3.5 deg past each stop, planet, disc and pinion turned out of mesh | all reported |
| Strength at full motor torque, MPa | tooth root 10 (limit 45), contact 23 (68), pin seats 12.7 (33), hard stop 2 MPa, bearing 133 N at 1 N*m |

## Open points
- The NEMA 14 is not bought; its sizes are shop data.
- Dowel, bearing and tooth fits are guesses until the test prints.
- Wire diameter 1.3 mm and the smallest bend of 6.5 mm are assumed: try the ribbon before printing the housing.

![exploded](img/u6_exploded.png)
