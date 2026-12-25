# Requirements

What the arm must do and the numbers every design step is sized against. **Signed off
by Mara, 2026-12-10; redesigned 2026-12-22 (P.Ö.T.Y.I., see the end).** Change a number here first, then redo the
sizing in `docs/mechanics.md`.

## Functions

| # | Function | Scope for the first build |
|---|----------|---------------------------|
| F1 | Pick and place | MG996R gripper on the tool flange |
| F2 | Swappable tools | Manual quick change on a printed tool flange. Tools: gripper, pen holder. Suction is dropped for now (Mara, 2026-12-10); the 3-pin flange connector leaves room to add it later |
| F3 | Teach / record-replay | Jog with the joystick (C039), store poses, replay them as a timed sequence |
| F4 | Camera vision | Webcam (C002) on a fixed stand looking at the table, not on the wrist. Finds objects and gives their table position for F1 |
| F5 | Touch control | 7" Waveshare IPS touchscreen (HDMI + USB touch) on the Pi: hold-to-move jog, stored poses, programmed sequences, a STOP button that is always visible |

Why the camera is on a stand: a wrist camera adds mass and a cable at the joint that is
already the weakest (J5), and a fixed camera needs one calibration instead of one per pose.

## Performance targets

| Item | Target | Why / note |
|------|--------|------------|
| Reach | >= 300 mm from the base axis to the grip point | Desk-sized workspace |
| Payload | 500 g object at the grip point, **tool not included** | The tool (<= 120 g) comes on top; `docs/mechanics.md` sizes both |
| Tool mass budget | <= 120 g per tool | The gripper sets the limit |
| Tool length | <= 100 mm from the **wrist centre** to the grip point | The concept model's flange is already ~80 mm out, so J6 must become much shorter (flat planetary). Open until the wrist layout exists |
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

## Redesign decisions (Mara, 2026-12-22)
Name: **P.Ö.T.Y.I.**, "Programozható Önműködő Tárgymozgató Ypszilon-tengelyű Izületekkel".
These replace the 2026-12-10 numbers below where they differ.
1. Payload 500 g (object only, tool on top). Links 110 + 100 mm, tool <= 100 mm.
2. No spring at the shoulder, not as a fallback either. If J2 is too weak in the test: higher
   ratio, stronger motor or less payload.
3. Links: a closed load-carrying spine with a cable channel, plus a removable half shell held by
   neodymium magnets. The magnets carry no load and stay clear of the AS5600 encoders.
4. The display gets its own tilted case outside the arm's sweep, not on the base lid (PSU vent).
5. Everything is designed and simulated before the first print.

## Slim arm (Mara, 2026-12-22, evening)
1. Slim UR3-like arm, J5 motor inside the forearm (`hardware/arm/slim_study/README.md`). Links about 90 + 191 mm, tool 100 mm,
   reach 381 mm. The spherical wrist stays. This replaces the 110 + 100 mm links above.
2. Gearboxes are printed, no bought ones; the type may differ per joint. Bearings, pins, electronics and cables are bought.
3. No springs in the encoder drives. J4 turns +-90 deg, with a hard stop at about +-95 deg.
4. Cables run in planned channels as flat ribbon. A second I2C multiplexer goes into the forearm.
5. Covers come last and stay light: J2 safety factor above 2 with expected weights.

## UR-type arm (Mara, 2026-12-25)
1. UR3 joint layout instead of the spherical wrist: J2, J3 and J4 parallel, J5 across them, J6 along the tool. Links 110 + 100 mm.
2. One flat box of 285 x 285 x 78 mm under the arm, J1 axis 30 mm in front of its middle. The PSU is at the back.
3. The wrist is offset, so tool length no longer counts from a wrist centre: the grip point is 86.5 mm from the J5 axis.
   Reach is 296 mm from the J2 axis, sideways offset 72 mm.
4. The encoder pockets may stick out of the cans.
5. Points 2 to 5 of the slim arm still apply, except the J4 range: joint limits are in `config/arm.toml`.

## Sign-off decisions (Mara, 2026-12-10)
1. Payload: 250 g object only, tool on top. This is what `docs/mechanics.md` already sized.
2. Camera on a fixed stand, not on the wrist.
3. Tool length <= 150 mm from the wrist centre (not 150 mm past the flange: that would put
   the grip point ~230 mm out and need ~49:1 at J2, ~27:1 at J5). Consequences: J4-J6 go
   to 20:1; J2 (45:1) and J3 (20:1) stay, with safety factor ~1.9 instead of 2 until the
   M2 test measures the real motor torque and efficiency.
