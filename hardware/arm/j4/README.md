# J4: feasibility of a printed two-stage planetary, 2026-12-22

Envelope study with real tooth shapes. **Not ready to print.** Fallback: V1 cycloid (no CAD exists).
Part frame: z = J4 axis, 0 = motor mounting face, output at z = 48 (wrist x = -81.3); x = wrist Y, y = wrist Z.

- `J4P.iam`: gearbox. Turn it with the parameter `q_in` (motor angle).
- `J4P_Pose.iam`: gearbox, cable channel, J3, upper arm, J2 envelope and wrist blocks. Pose = `q3`, `q4`, `q5`.
  References J3 and wrist files: do not save those from here.
- `J4P_Params.ipt`: shared sizes. Every `chk_*` must be > 0, except `chk_asm` and `chk_ring`, which must be 0.
  `chk_board` is 0 by design: no spare height behind the encoder board.
- `J4P_Ribbon_*`: calculated cable shapes for 5 angles. They do **not** follow `q4`; show the one that fits the pose.
- Fixed numbers, not parametric: tooth profiles, radii and angles of the channel, encoder pocket and ledge, wrist blocks.
- Superseded, kept because nothing is deleted: `J4P_EncShaft.ipt`, `J4P_Loop_*`, `J4P_LoopV1_*`.

## Drive
Sun 18, planets 3 x 15, ring 48, module 1, 25 deg pressure angle, both stages: 3.667 x 3.667 = **13.44:1**.
One ring gear for both stages. Output on two 6808 (as in J1), planets on 4 mm steel dowels.
Body: dia 64 mm around the motor, dia 60 mm in front of it.

## Encoder: one gear pair, no spring
50 teeth on the output, 31 on the encoder gear, module 1: 1.613 encoder turns per J4 turn, 306 deg over +-95 deg, 54 deg to spare.
The gear runs in one 6800 (as in J3). The magnet sits in the end of the gear, the AS5600 is 1 mm behind it. Gear, bearing and
board share `J4P_EncMount`, which slides +-0.5 mm on two slots, screws from the rear. Set it at the tightest spot of a full J4 sweep.
Read positions after approaching from one side.

## Cable channel
17 single silicone wires, 28 AWG, 1.3 mm outside (**assumed**), side by side. One U-turn, ends on an arm on the roll part.
146 mm (+-2) between the clamps; from 152 mm on the ribbon snaps between two shapes near 80 deg. From the rear: J5 motor 4, J6 motor 4, servo 5 (2 plus, 2 minus, 1 signal), 4 mm gap with the
clamp screw, I2C 4. Guard outside dia 102.4 mm, from -112 to 94 deg. The wires must stand **6.5 mm bend radius in motion**.
`cable_ribbon.py` calculates the shape without friction, gravity or cable set. Test it on a mock-up first.

## Outline from the front (`img/j4p_front.png`)
96 mm wide (45 mm to the forearm plate side, 51 mm to the outside) and 102 mm high. The encoder gear reaches 57 mm from the axis,
at 125 deg. Length behind the output face: 85.6 mm.
