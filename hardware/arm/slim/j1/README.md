# J1 base, slim arm: Ø100, foot Ø150, 126 mm high, 11:1

`S1.iam`; turn it with `q_in` (motor angle, -11 x q1). Shared sizes and fits: `../S_Params.ipt`. Part frame: arm axes, origin on the shoulder axis.
Calculated values: `../strength.py`, `../loads.py`; torques and efficiencies are assumed.

![section](img/j1_section.png)

| | |
|---|---|
| Gearbox | cycloid with 11 lobes, 12 ring pins Ø5, eccentricity 1.9; motor straight on the eccentric |
| Torque | 1.92 N*m at efficiency 0.70. Holding needs nothing (vertical axis); accelerating is the limit: at most 339 deg/s2 with SF 2 |
| Range | hard stop +-153 deg, software limit +-150 |
| Mass | 1.17 kg, 0.27 kg of it turns |
| Encoder | 58/51 teeth module 0.6, 348 deg of the sensor used: unambiguous, 12 deg to spare |
| **Shoulder height** | **174.4 mm** (study 171.1): the ribbon had to go above the encoder, because it needs almost the full turn |

## Printed parts

| Part | Nozzle | Printer | Print orientation |
|---|---|---|---|
| Foot | 0.4 | both (Ø150) | foot down |
| MotorPlate, Hub, OutPlate, Turret, Spacer | 0.4 | both | flat side down; OutPlate with the plate down |
| Housing | 0.4 | both | motor side down. The step under the lower bearing needs a small support ring; it is not a bearing seat |
| Disc, 2x the same part | 0.4 | both | flat, lobes with 8.7 mm radius or more |
| Eccentric | 0.4 | both | standing, brim |
| EncMount, EncShim | 0.4 | both | flat |
| **EncPinion** | **0.2** | A1 mini | gear face down |

OutPlate also carries 58 teeth of module 0.6. One 0.4 mm line per tooth tip; if they come out ragged, print it with 0.2. Group: Disc 2x + Housing.

## Assembly
1. Inserts: Housing 6 at the bottom, Hub 6, Turret 6.
2. 12 ring pins 5x22 into the Housing from below.
3. Output unit: 6 output pins 5x26, a 6801 and 3 dowels into the Hub, then 6810, Spacer, 6810, OutPlate (3 M3x8 countersunk, thread-forming).
4. Push it in from the top. The two M3x20 from the side are **bearing lock and hard stop in one**. A drop of retaining compound on the upper bearing.
5. Motor on the MotorPlate (4 M3x8 countersunk), 6801 into the plate, Eccentric on the shaft with the first Disc (6803), second Disc **turned 180 deg**.
6. Push this unit into the Housing from below, 2 M3x10 countersunk, then the Foot with 6 M3x20 from below. **The motor comes out this way**; the arm has to lie down for it.
7. EncMount through the window. Ribbon in, end tied at the wall and at the column.
8. Turret: 3 dowels, 6 M3x40. Then J2 on top with its six foot screws.
9. Foot to the base box: 8 M3 countersunk on r 67. The box design (`hardware/base/`) has to be adapted, **not done here**.

## Cable
33 wires in three layers, 14.3 mm high. From the base box into the foot, up through a closed 22 x 4.8 mm duct in the wall, one U-turn above the encoder,
up through the turret behind J2. There the wires for J2 to J6 run along the outside of the J2 foot web into the J2 window; the first multiplexer goes on the
other side of the foot. **These wires outside the ribbon and the multiplexer are planned, not modelled.** Smallest bend about 11 mm (needs 6.5). Wire diameter and U-turn shape are assumed.

## Checks

| Check | Result |
|---|---|
| Interference, 28 parts, 26 positions over the full travel and 22 over the disc cycle | only press fits and thread-forming screws |
| Controls: disc 3 deg, pinion 2 deg off, 3 deg past each stop | all reported |
| Ribbon at -150, 0, 150 deg | clear |
| Flex: motor +1 and shaft +1 mm clear; shaft +2, column Ø42, chamber 1 mm lower | alarm in `chk_fail`, as intended |
| Lobe contact 32 MPa (limit 68), hard stop 18 (limit 33), bearings 730 N at 8 N*m tilt | at the motor limit |

## Open points
- **Backlash is the weak point:** with the accepted fits about +-0.6 deg (4 mm at the gripper), and no gravity holds J1 to one side. After the fit test print
  the discs with a smaller `c_mesh` and `c_fit`. The motor limit is low, so tighter discs cost little.
- Motor temperature: three windows in the foot, not proven.
- The sensor flange stands about 4 mm out of the Ø100 at its corners.
- Hard stop: a proposal.
