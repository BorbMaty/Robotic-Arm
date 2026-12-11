# Roadmap

Order of work from today (2026-12-10) to a working arm. No deadline. Each milestone ends with
an **exit check**: don't start what depends on it until the check passes. Milestones map to the
phases in `CLAUDE.md` (0 inventory, 1 bench electronics, 2 firmware, 3 mechanics, 4 host
software, 5 integration).

## Where we are
- Done: mains side wired and documented (`docs/psu.md`); phase-1 jog firmware; requirements
  draft; joint sizing; J2 cycloid drive modelled and redesigned as a hollow-centre can;
  concept model; base enclosure modelled (`hardware/base/`), tipping checked; wave 1 partly
  ordered (292.02 lei, `docs/bom.md`).
- Requirements signed off 2026-12-10.
- Waiting on Mara: the inlet fuse rating (C021).
- Not done: nothing has moved yet. Motor torques, cycloid efficiency and printed backlash are
  all **assumed**, and every later design depends on them.

## Critical path
```
M0 sign-off --> M1 bench electronics + motor torque --> M2 J2 prototype test
            --> re-run sizing --> M6 remaining joints --> M7 integration
Parallel, any time after M0:  M3 base print | M4 firmware | M5 host software
```
Why M1 and M2 come first: the motor torque (assumed 0.25 N*m) and the printed cycloid
(efficiency 0.7, 45:1 at ~7.5 N*m) are the two numbers the whole arm is sized on. If either
is wrong, J1, J3 and the wrist get redesigned, so don't design them in detail before then.

## Milestones

### M0: sign-off and inventory (now)
- [x] Sign off the three open points in `docs/requirements.md` (2026-12-10: payload 250 g
  object only, camera on a stand, tool <= 150 mm from the wrist centre; wrist goes to 20:1).
- [x] Motors C003/C004/C005 (2026-12-11): no datasheets online; body lengths 39.1 / 33.1 /
  22.2 mm, so J2 moves to C003 and C005 (pancake, ex-extruder) becomes the J4 candidate
  (`docs/bom.md`). Current from the printer firmware, `docs/wiring.md` section 6.
- [ ] Caliper-check the C003 shaft (24 mm +-1 measured by ruler; > 24.3 mm needs `L_shaft`
  raised, `hardware/arm/README.md`), and measure its centring boss and D-flat length.
- [x] Measure donor stepper cables (2026-12-11): 55, 11, 7 cm; only the 55 cm one reaches a joint.
- [ ] Sort the screws (C014) into M3/M4/M5.
- [ ] Order **purchase wave 1** (below). Partly ordered 2026-12-10: A4988 x7, jumper
  caps, CNC Shield V3 x2, XL4015, PCA9548 multiplexer (`docs/bom.md`, "Ordered");
  AS5600 x6 on 2026-12-11.
  On hand, not needed: Pi supply, 2 USB A-B cables. LCD power meter dropped
  2026-12-11 (no replacement; multimeter for checks). Shops and prices: `parts_to_get.txt`.
- [x] Set the budget: 800 lei (`docs/requirements.md`).
- Exit: requirements signed, wave 1 ordered.

### M1: bench electronics and motor torque (phase 1)
- [ ] Shields + A4988s per `docs/wiring.md` (check the shield capacitor rating, set
  Vref per motor current).
- [ ] 24 V side + XL4015, first power-up checks.
- [ ] Jog every driver slot with the phase-1 firmware.
- [ ] Measure usable torque of C003, C004 and C005: a drum on the shaft lifting a known
  mass, at the step rate the joints will use. Procedure (Hungarian):
  `docs/tests/m1_torque/m1_nyomatek_teszt.tex`, drum: `hardware/test_rig/`. Write the result into `docs/mechanics.md`.
  C003 and C004 need >= 0.25 N*m (J2, J1/J3 sizing), C005 >= 0.08 N*m (wrist). Record the
  I_max used: torque scales with current, and the 0.25 N*m assumption is for a motor at
  its rated current, which the A4988 (capped at 1.2 A) may not reach. A miss at 1.2 A means
  "not enough current", not necessarily "weak motor".
- [ ] Encoders on the bench: Pi + PCA9548 + one AS5600 with a magnet on a motor shaft;
  read the angle on all 6 channels. Check each board's pull-ups and tie DIR
  (`docs/wiring.md` section 8), and that one magnet turn sweeps 0-360 deg once.
- [ ] Power-up with one motor holding: multimeter shows 24 V +- 0.5 V at both shields and
  the XL4015 input (`docs/wiring.md` section 3).
- Exit: all 6 slots jog; measured torque for C003, C004 and C005; encoder angle readable.

### M2: J2 shoulder prototype (phase 3, first joint)
- [ ] Measure the real motor shaft length and the 6803 fit; adjust `Cycloid_J2`.
- [x] Redesign J2 as a hollow-centre can (chosen 2026-12-10, replaces the outboard cheek):
  motor off-axis behind the back plate, 1:1 printed gear pair to a hollow eccentric, magnet
  on a stalk fixed to the output, AS5600 under the back cover. Cycloid disc and ring pins
  stay. This is the pattern for every joint (UR3-style look).
- [ ] Print the J2 drive (disc STL at High resolution) and assemble.
- [ ] Test: holding torque against the 7.5 N*m target, backlash at the output (read it with
  the J2 encoder vs the commanded steps), efficiency
  (output vs input torque), backdriving when power is cut, pin-seat loosening.
- [ ] Heat: after 10-15 min holding at the chosen I_max (the A4988 has no hold-current
  reduction), measure the can and motor-plate temperature (IR or thermocouple): keep it
  under ~60 C, PETG softens at ~75 C.
- [ ] Re-run `docs/mechanics.md` sizing with the measured motor torque and efficiency.
- Exit: J2 carries 7.5 N*m, or a decision: spring balance, stronger motor, or two stages.

### M3: base enclosure print (parallel)
- [ ] **PSU 115/230 V switch:** it is on the PSU side face that bolts against the M4 pad
  (`docs/psu.md`). Check it isn't covered or pressed by the pad; if it is, recess the pad
  before printing `Base_Tray_L`. Pushed to 115 V, the PSU dies at the next power-up.
- [x] LCD meter dropped 2026-12-11: cutout removed from Lid_R.
- [ ] Measure: PSU fan position, PSU side vents, Uno stack height (with
  the bought shields + A4988 heatsinks).
- [ ] Check the USB B plugs on the 2 cables on hand: straight plugs need 90 deg adapters;
  angled ones must point the way `Base_Electronics_Dummy` assumes.
- [ ] Update `Base_Master` with the measurements, then refresh `Base_Drawings` (last
  refreshed 2026-12-11, after the meter was dropped).
- [ ] PETG on hand: ~1.2 kg if printed solid.
- [ ] Print `Base_Tray_R` as a fit check, then the rest.
- [ ] Move the electronics in; run the power-up checks again in the box.
- Exit: electronics run closed in the base; the drivers stay cool during a 10 min jog.

### M4: joint controller firmware (phase 2, parallel)
- [ ] Serial protocol Pi <-> Uno (move with joint targets + duration, stop, status).
- [ ] Timer-based step generator; measure the max step rate (target >= 10 kHz, 1/8 step).
- [ ] Startup without homing: the Pi reads the absolute encoder angles and sends them to the
  Unos as their start positions. Soft limits and calibration from config, not code.
- [ ] Software stop.
- Exit: the Pi moves 3 motors on each Uno in equal-duration moves that finish together.

### M5: host software (phase 4, parallel, needs no hardware)
- [x] Forward + inverse kinematics (Pieper, with the ~71 mm side offset), pytest against
  known poses (`src/robotic_arm/kinematics.py`, geometry in `config/arm.toml`, 2026-12-11).
- [x] Trajectory timing (equal-duration moves split across the two Unos): `motion.py`,
  2026-12-11. Constant speed for now; add the ramp once M4 decides who shapes it.
- [ ] Encoder reader (I2C via the PCA9548 multiplexer) + check after each move that the joints arrived
  (catches missed steps). Done without hardware (2026-12-11): counts -> angles and the
  arrival check (`encoders.py`). Left: the I2C read, on the Pi.
- [ ] Serial link + config files (steps/rad, limits, encoder zero offsets, tool length/mass).
  Config done (2026-12-11): `[drives]` and `[encoders]` in `config/arm.toml`; tool mass
  waits for a user. Left: the serial link, after M4 fixes the protocol.
- [x] Simulated arm (FK plot) so this runs before the hardware exists
  (`uv run python -m robotic_arm.sim`; interactive: `robotic_arm.teleop_sim`, 2026-12-11).
- Exit: `uv run pytest` green; a Cartesian target gives joint moves in simulation.

### M6: remaining joints and links (phase 3)
Starts after M2's exit. CAD by the `gazlowe-cad` agent.
- [ ] J1 base drive (10:1) + base bearing + J2-J6 cable service loop; final J1 bolt circle
  on the tile.
- [ ] J3 elbow drive (20:1), upper arm and forearm links.
- [ ] Pick the wrist motors (usable torque >= 0.08 N*m at the 20:1 wrist ratio).
  Decide whether J4 uses C005 (from its M1 torque). Measure the motor cable runs in CAD (the J3 motor
  sits at the elbow, past the J1 service loop: 50 cm is likely too short), then order
  **purchase wave 2**.
- [ ] Wrist drive (one 20:1 design for J4-J6), tool flange, gripper (<= 120 g, grip point
  <= 150 mm from the wrist centre).
- [ ] Every joint as a hollow-centre can like J2 (encoder inside); links as printed tubes
  (UR3-style). Cable route for 6 encoder cables (6-core each) + motor wires.
- Exit: every joint moves by hand without binding; the arm's mass is within the
  `docs/mechanics.md` estimates.

### M7: integration (phase 5)
- [ ] Assemble, wire with service loops, set each encoder's zero offset in config.
- [ ] Measure repeatability (+-2 mm) and accuracy (+-5 mm).
- [ ] F1 pick and place -> F3 teach/replay with the joystick -> F2 pen tool -> F4 camera.
- [ ] Redo the tipping check with weighed parts.
- Exit: the arm meets the targets in `docs/requirements.md`.

## Purchase waves
Budget 800 lei in total (`docs/requirements.md`), 292.02 spent by 2026-12-11. Still two
waves, because wave 2 depends on the J2 test.

| Wave | When | What (`docs/bom.md`) |
|------|------|----------------------|
| 1 | M0 | Ordered: A4988 x7, CNC Shield x2, jumper caps, XL4015, PCA9548, AS5600 x6. Still to buy: fuse holders + fuses, 18 AWG wire, 90 deg USB-B adapters (only if needed), 6-core encoder cable, J2 hardware (6803 x2, 6802 x2, 6 mm balls x61, 3x16 dowels x54, Ø4 rod), M3 heat-set inserts, base screws, PETG if short |
| 2 | M6 | Wrist motors (2-3), stepper cables, 608ZZ bearings, base bearing / slewing ring, MG996R, cycloid hardware for J1, J3-J6 |

Prices for the rest of wave 1 (web search, 2026-12-10, to verify): `parts_to_get.txt`.
Record each order in `docs/bom.md` ("Ordered").
