# Requirements

What the arm must do and the numbers every design step is sized against. **Signed off
by Mara, 2026-12-10.** Change a number here first, then redo the
sizing in `docs/mechanics.md`.

## Functions

| # | Function | Scope for the first build |
|---|----------|---------------------------|
| F1 | Pick and place | MG996R gripper on the tool flange |
| F2 | Swappable tools | Manual quick change on a printed tool flange. Tools: gripper, pen holder. Suction is dropped for now (Mara, 2026-12-10); the 3-pin flange connector leaves room to add it later |
| F3 | Teach / record-replay | Jog with the joystick (C039), store poses, replay them as a timed sequence |
| F4 | Camera vision | Webcam (C002) on a fixed stand looking at the table, not on the wrist. Finds objects and gives their table position for F1 |

Why the camera is on a stand: a wrist camera adds mass and a cable at the joint that is
already the weakest (J5), and a fixed camera needs one calibration instead of one per pose.

## Performance targets

| Item | Target | Why / note |
|------|--------|------------|
| Reach | >= 300 mm from the base axis to the grip point | Desk-sized workspace |
| Payload | 250 g object at the grip point, **tool not included** | The tool (<= 120 g) comes on top; `docs/mechanics.md` sizes both |
| Tool mass budget | <= 120 g per tool | The gripper sets the limit |
| Tool length | <= 150 mm from the **wrist centre** to the grip point | The flange sits ~80 mm past the wrist centre (J6 drive + motor, concept model), so ~70 mm is left past the flange. Needs J4/J5 at 20:1 |
| Repeatability | +-2 mm | Printed cycloid backlash dominates; measure on the J2 prototype |
| Absolute accuracy | +-5 mm (+-3 mm with camera correction) | Needed for F4 picks |
| Tool speed | 50 mm/s typical, 100 mm/s max | From the joint speeds in `docs/mechanics.md` (1/8 step, 4 kHz) |
| Joint range | J1 +-150 deg; J2-J6 from CAD, set as soft limits in config | Fully folded poses collide (concept model) |
| Duty | Bench use, minutes at a time | Steppers hold current while idle; drivers need the fan |

## Tool flange (F2)
- Mechanical: printed plate with 2 locating dowels and one thumb screw (or a bayonet), so a
  tool goes back to the same place within the repeatability target.
- Electrical: one 3-pin connector (5 V, GND, signal) at the flange, wired to Uno B pin A3.
  Enough for the servo gripper; a pump or solenoid tool would need a driver on another pin.
- Tool identity is set in software (the active tool's length and mass come from config).

## Teach / record-replay (F3)
- Joystick X/Y + button on Uno B's free analog pins (A0-A2 on the CNC shield header; A3 is
  the gripper servo). Check that the shield's Abort/Hold/Resume labels on A0-A2 are unused by
  our firmware.
- Jog per joint first; Cartesian jog once the IK works.
- Poses stored on the Pi as a file of joint angles in a human-readable format.

## Constraints
- Budget: **800 lei** in total for bought parts (Mara, 2026-12-10; raised from ~300 lei).
  Spent and remaining: `docs/bom.md` ("Ordered"). Purchases still go in two waves and reuse
  donor parts.
- Print volume 256 x 256 x 256 mm; printed parts <= ~240 mm.
- Power: S-360-24 (24 V, 15 A), 5 A fuse per branch; MG996R on the XL4015 5 V; Pi on its own supply.
- Control: Pi 4 host + 2x Uno with CNC Shield V3 + A4988 (kept from the earlier plan).
- No E-stop: the inlet's mains switch is the power stop, plus a software stop.
- Joint feedback: an AS5600 absolute encoder at each joint output, read by the Pi through a
  TCA9548A-type multiplexer (a PCA9548 was bought; `docs/wiring.md` section 8). No limit
  switches, no homing run.

## Sign-off decisions (Mara, 2026-12-10)
1. Payload: 250 g object only, tool on top. This is what `docs/mechanics.md` already sized.
2. Camera on a fixed stand, not on the wrist.
3. Tool length <= 150 mm from the wrist centre (not 150 mm past the flange: that would put
   the grip point ~230 mm out and need ~49:1 at J2, ~27:1 at J5). Consequences: J4-J6 go
   to 20:1; J2 (45:1) and J3 (20:1) stay, with safety factor ~1.9 instead of 2 until the
   M2 test measures the real motor torque and efficiency.
