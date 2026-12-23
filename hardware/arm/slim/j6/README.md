# J6 tool roll, tool flange and gripper, slim arm: 5:1

`S6.iam`; turn it with `q_in` (motor angle, 5 x q6), open the gripper with `q_grip` (0 to 40 deg). Shared sizes and fits: `../S_Params.ipt`.
Part frame: z = J6 axis from the wrist centre, x = down, y = J5 axis. Calculated values: `../strength.py`; torques and efficiencies are assumed.

![assembled](img/j6_assembled.png)

| | |
|---|---|
| Gearbox | flat planetary 12/18/48 module 0.75 |
| Size | body Ø42, cable collar Ø57, sensor pocket to 36 mm from the axis |
| Range | **hard stop +-95 deg, software limit +-90 (proposal, see below)** |
| Tool face / grip point / finger tips | 61.3 / 100 / 106 mm from the wrist centre |
| Mass | 0.36 kg, of it about 80 g tool (limit 120 g) |
| Gripper | MG996R turns finger A, a 24-tooth gear pair moves finger B; 40 deg opens about 39 mm at the grip point |
| Encoder | 36/28 teeth module 0.7, 244 deg of the sensor used |

**Why +-95 deg:** the sensor and the cable loop share one 11 mm high ring. More range needs them one behind the other, about 6 mm more length, and the tool limit is
100 mm. For the two-finger gripper +-90 deg covers every direction, because it looks the same after half a turn. A tool with one fixed direction would lose some poses.

## Printed parts

| Part | Nozzle | Printer | Print orientation |
|---|---|---|---|
| Body (ring gear, bearing seats, chamber) | 0.4 | both | tool side down, support under the collar step |
| MotorPlate, Hub, OutPlate, ToolFlange, Spacer, EncMount, EncShim | 0.4 | both | flat side down |
| GripBase, FingerA, FingerB | 0.4 | both | flange down; fingers with the gear down, support under the blade |
| **Sun, Planet 3x, EncPinion** | **0.2** | A1 mini | flat, all on one plate |

Ring teeth are module 0.75, as in the J5 Fork: 0.4 mm is borderline, see the test piece. The sun has 1.1 mm of wall around the shaft: check it in the first print.

## Assembly
1. Inserts: Hub 3, ToolFlange 3.
2. Hub with 3 dowels 4x10 into the Body from the rear, then from the front 6804, Spacer, 6804, OutPlate with 3 dowels 4x10.
   Two M3x8 set screws from the side lock the bearing and are the hard stop.
3. EncMount through the pocket, shim as in J2. Ribbon in, both ends tied, wires through the duct on the cable side.
4. ToolFlange with 3 M3x25: they go through the column into the Hub and also clamp the bearings.
5. Motor on the MotorPlate (4 M3x8 countersunk), Sun on the shaft, into the Cradle of J5.
6. Three Planet onto the pins, Body over the Cradle, **4 M3x10 through Body, Cradle and MotorPlate**. The same 4 screws release the motor.
7. Tool change: 3 M3x8 in the GripBase; its rim centres it on the flange. Servo plug through the window.

## Cable
3 servo wires plus 3 spare for another tool. Ribbon 5.2 mm wide, two layers, 107 mm between the ties, bend radius 6.5 mm, **exactly the limit**.
Wire diameter and U-turn shape are assumed.

## Checks

| Check | Result |
|---|---|
| Interference, 31 parts, 22 positions of the motor turn and 12 over the travel | only press fits and thread-forming screws |
| Gripper 0 to 40 deg, 8 positions | clear; at 45 deg the fingers touch the frame |
| Controls: planet and pinion 2.5 deg off, 3.5 deg past each stop | all reported |
| Ribbon at both ends and the middle | clear |
| Flex: shaft 24 mm clear; shaft 30, column Ø22, wider planets | alarm in `chk_fail`, as intended |
| Tooth root 10 (limit 45), contact 23, pin seat 13 (limit 33) | at the motor limit |
| Gripper: 0.47 N*m for 500 g, friction 0.4 and a reserve of 1.5 (assumed) | MG996R at 5 V about 0.9 (typical, not measured) |

## Open points
- **Servo sizes are typical values, not measured.** Measure the MG996R before printing GripBase and FingerA.
- The gripper is a first, simple version: the fingers turn, so they are parallel only when closed. Rubber pads are not modelled.
- The motor is the same NEMA 14 as J5, not bought. Its first 4 mm of shaft are round (shop data), so the sun has a round relief there; the flat may start at most 5 mm from the motor face.
