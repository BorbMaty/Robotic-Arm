# Roadmap

## UR-type arm (decided 2026-12-25, current plan)
Mara chose the UR3 layout: three parallel lift joints and an offset wrist, standing on one flat 285 x 285 x 78 mm box.
Design: `hardware/arm/ur/` (detail), `hardware/arm/ur_study/README.md` (why these sizes). It replaces the slim arm below, whose files stay as reference.
Why: the heavy J2 and J3 motors sit closer to the shoulder, so J2 has a safety factor of 2.35 instead of 2.06 and the arm tips later.

- [x] Layout study: lengths, ratios, box size, arm 30 mm in front of the box centre.
- [x] Detail design of all six joints with encoders, cable channels and both multiplexers (CAD).
- [x] Software: kinematics, loads, collisions, reach map, tests (`docs/kinematics.md`, `docs/simulation-report.md`).
- [x] Box in detail (`hardware/base_ur/`): mains barrier, mounts, cables and air (CAD, calculated).
- [ ] Mara checks the mains wiring of the box before it is energised.
- [ ] Measure before ordering or printing: parts marked "assumed" in the READMEs, `docs/measurements.md`.
- [ ] Order: `docs/bom.md`. Two NEMA 14 now (J5 and J6), no belt.
- [ ] Print the fit tests, then the J2 drive only, and do the **J2 load test** (10.7 N*m, `docs/simulation-report.md`).
- [ ] The other joints, cable test of one joint chamber, then the whole arm.
- [ ] At assembly: gap between the J6 can and the J4 can (2 mm in the CAD).

## Slim arm (decided 2026-12-22, replaced 2026-12-25)
Mara chose the slim, UR3-like arm with the J5 motor inside the forearm: `hardware/arm/slim_study/README.md` (variant A).
It replaces the J1-J3 drives and the wrist layout accepted earlier the same day; those files stay as reference.
Everything below this section describes the arm before the switch, unless it says otherwise.

- [ ] J3 at 42:1 in dia 72 mm: does it fit? At 36:1 the safety factor is only 2.04.
- [ ] Encoder accuracy at J1-J3: the geared encoders add an estimated 1.2-2.7 mm at the gripper from J2 alone, the target is +-2 mm.
- [ ] Price list for all bought parts, against the 800 lei budget.
- [ ] Detail design joint by joint, J2 first, with cable channel, clamps and connectors in each joint.
- [ ] New lengths and ratios in `config/`, sizing in `docs/mechanics.md`, wiring for the second multiplexer (0x71).
- [ ] Links, light covers, display case, full assembly.
- [ ] Simulation gate in Unity, arm on the floor first (Mara, 2026-12-24; the desk comes later), also at 60 % drive efficiency.
- [ ] Print only then: J2 stage under load and one cable chamber first.

## Redesign 2026-12-22 (P.Ö.T.Y.I., current order of work)
Smaller 500 g arm, `docs/requirements.md` ("Redesign decisions"). This list replaces the order of
M2, M5 and M6 below; their open checks still apply.

**Stopped 2026-12-22. Continue here:** J4 drive in detail (10:1, C004), then J5, J6 and gripper.
- J4 starting points: drum 80 mm, output face 81 mm behind the wrist centre, motor 30 mm off the axis. The
  encoder board only fits behind the motor, on a long stalk as in J3. Settle the cables first: +-90 deg is
  enough for every tool direction. Bearing load at the output about 1.5 N*m, 2.4 with a 5 N push (estimate).
- J5: a 174-176 mm belt is needed; the 158 mm one in stock at Caxtool is too short for 16/48 teeth.
- Decision for Mara: turntable screws. A 20 N downward bump leaves a factor of only 1.2 at an assumed 400 N per
  M3 insert. Pull-test one insert; below ~650 N use longer inserts or M4 at the two screws under the upright.
- Mara measures: multiplexer board (size, holes), display (model number, size, holes, plugs), a known 5 mm part
  to check the calipers (all shafts read 4.8). Encoder bench test on the Pi (`encoder_check.py`).
- Later: refresh the tile's sheet in `Base_Drawings.idw`, draw the multiplexer tray, stress analysis of the
  bracket (loads in `hardware/arm/j1/README.md`).

- [x] Requirements, sizing and load simulation for the new arm (`docs/mechanics.md`).
- [ ] Measurements by Mara (`docs/measurements.md`), C003 shaft length first.
- [x] CAD J2 (`J2v2.iam`): 110 mm can, design accepted by Mara 2026-12-22. The encoder mount
  fits the measured board. Solder wires straight to the board, no pin header (at most 2.7 mm at
  the back). Before printing: bench test of the 3.7 mm magnet (strength, angle error when up to 0.65 mm off-centre).
- [x] CAD J3 (`J3.iam`): design accepted by Mara 2026-12-22, with its own lighter bearings and about
  0.61 kg (budget 0.60). Disc contact pressure (38 MPa holding, 61 at the motor limit) stays as it
  is: check the discs for wear in the J2 load test.
- [x] CAD J1 (`J1.iam`): design accepted by Mara 2026-12-22. Shoulder 161 mm, cables through the middle,
  I2C multiplexer on the turntable, J2 down to -18 deg.
- [ ] After J4: put the real shoulder height (161.1 mm), side offset (61 mm so far) and joint limits into
  `config/arm.toml`.
- [x] Stiffer J1 shoulder bracket: gripper sag from it 0.78 mm (was 1.27), 39 g more. Opening for the J1
  motor in the base tile, place for the multiplexer on the bracket (2026-12-22).
- [x] Wrist layout (`WristLayout.iam`), accepted by Mara 2026-12-22: 100 mm of tool length fits with 9 mm
  to spare. J6 motor (NEMA 14) on the wrist centre, J5 behind it with a 3:1 belt and a 10:1 cycloid.
- [ ] CAD J4, then J5 (needs the C005 shaft, >= 18 mm), J6 and gripper. J4 and J5 are 0.08 and 0.14 kg over
  budget by estimate: put the real masses into `config/loads.toml`.
- [ ] Software: self-collision check, because the gripper can reach the arm when the elbow bends past 75 deg.
- [ ] CAD links (spine + magnetic half shell) and display case, then the full assembly.
- [x] Parallel: Pi-Uno protocol, ramp on every stop, stop when the connection drops
  (`firmware/README.md`, `link.py`, 2026-12-22). Tested on the PC only: still to do on the bench
  are the step timing, the highest step rate and a real cable pull.
- [x] Parallel: touchscreen UI against the simulated arm (jog, poses, sequences, STOP):
  `robotic_arm.ui`, 2026-12-22. Before it drives the real arm: send the moves over serial, ramp
  down before the table and the edge of the reach too (today an X/Y/Z jog stops there at once),
  gripper control, full-screen start on the Pi.
- [ ] Simulation gate with CAD masses: torque SF >= 2 expected and >= 1.5 heavy, tipping,
  collisions, joint ranges; stress analysis run by Mara in Inventor. Simulated 2026-12-24
  (`docs/simulation-report.md`): passes with the assumed 70 % drive efficiency; open: the stress
  analysis, the new gripper, and the efficiency itself (J2 load test).
- [ ] Only then print: fit tests, J2, J2 load test, then the other joints.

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
M0 sign-off --> M1 bench electronics --> M2 J2 prototype test (motor + drive)
            --> re-run sizing --> M6 remaining joints --> M7 integration
Parallel, any time after M0:  M3 base print | M4 firmware | M5 host software
```
Why M2 comes before the other joints: the motor torque (assumed 0.25 N*m) and the printed cycloid
(efficiency 0.7, 60:1 at up to 10.5 N*m) are the two numbers the whole arm is sized on. If either
is wrong, J1, J3 and the wrist get redesigned, so don't design them in detail before then.

## Milestones

### M0: sign-off and inventory (now)
- [x] Sign off the three open points in `docs/requirements.md` (2026-12-10: payload 250 g
  object only, camera on a stand, tool <= 150 mm from the wrist centre; wrist goes to 20:1).
- [x] Motors C003/C004/C005 (2026-12-11): no datasheets online; body lengths 39.1 / 33.1 /
  22.2 mm, so J2 moves to C003 and C005 (pancake, ex-extruder) becomes the J4 candidate
  (`docs/bom.md`). Current from the printer firmware, `docs/wiring.md` section 6.
- [ ] Caliper-check the C003 shaft (24 mm +-1 measured by ruler; > 24.3 mm needs `L_shaft`
  raised, `hardware/archive/cycloid_j2/README.md`), and measure its centring boss and D-flat length.
- [x] Measure donor stepper cables (2026-12-11): 55, 11, 7 cm; only the 55 cm one reaches a joint.
- [ ] Sort the screws (C014) into M3/M4/M5.
- [ ] Order **purchase wave 1** (below). Partly ordered 2026-12-10: A4988 x7, jumper
  caps, CNC Shield V3 x2, XL4015, PCA9548 multiplexer (`docs/bom.md`, "Ordered");
  AS5600 x6 on 2026-12-11. The 2026-12-10 orders arrived 2026-12-14; AS5600 not yet.
  On hand, not needed: Pi supply, 2 USB A-B cables. LCD power meter dropped
  2026-12-11 (no replacement; multimeter for checks). Shops and prices: `parts_to_get.txt`.
- [x] Set the budget: 800 lei (`docs/requirements.md`).
- Exit: requirements signed, wave 1 ordered.

### M1: bench electronics (phase 1)
- [ ] Shields + A4988s per `docs/wiring.md` (check the shield capacitor rating, set
  Vref per motor current).
- [ ] 24 V side + XL4015, first power-up checks.
- [ ] Jog every driver slot with the phase-1 firmware.
- [x] Motor torque test **skipped** (Mara, 2026-12-14: the motors are considered strong enough).
  The first runs were discarded because the drum slipped on the shaft. The sizing keeps the
  assumed 0.25 N*m (C003, C004) and 0.08 N*m (C005), **not measured**. C003 is proven
  in the M2 test; C004 and C005 stay unproven until their own joints are tested. If numbers are
  needed later: `docs/tests/m1_torque/m1_nyomatek_teszt.tex`, drum in `hardware/test_rig/`.
- [ ] Encoders on the bench: Pi + PCA9548 + one AS5600 with a magnet on a motor shaft;
  read the angle on all 6 channels. Check each board's pull-ups and tie DIR
  (`docs/wiring.md` section 8), and that one magnet turn sweeps 0-360 deg once.
- [ ] Power-up with one motor holding: multimeter shows 24 V +- 0.5 V at both shields and
  the XL4015 input (`docs/wiring.md` section 3).
- Exit: all 6 slots jog; encoder angle readable.

### M2: J2 shoulder prototype (phase 3, first joint)
- [ ] Measure the real motor shaft length and the 6803 fit; adjust `Cycloid_J2`.
- [x] Redesign J2 as a hollow-centre can (chosen 2026-12-10, replaces the outboard cheek):
  motor off-axis behind the back plate, 1:1 printed gear pair to a hollow eccentric, magnet
  on a stalk fixed to the output, AS5600 under the back cover. Cycloid disc and ring pins
  stay. This is the pattern for every joint (UR3-style look).
- [ ] Print the J2 drive (disc STL at High resolution) and assemble.
- [ ] Test: holding torque against the 9.6 N*m target (2 x the 4.8 N*m needed), backlash at the output (read it with
  the J2 encoder vs the commanded steps), lifting
  torque at the output (motor and drive efficiency together: the motor torque was not measured
  on its own, so record I_max and speed), backdriving when power is cut, pin-seat loosening.
- [ ] Heat: after 10-15 min holding at the chosen I_max (the A4988 has no hold-current
  reduction), measure the can and motor-plate temperature (IR or thermocouple): keep it
  under ~60 C, PETG softens at ~75 C.
- [ ] Re-run `docs/mechanics.md` sizing with the measured J2 output torque.
- Exit: J2 carries 9.6 N*m, or a decision: higher ratio, stronger motor or less payload (no spring).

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
- [x] Serial protocol Pi <-> Uno (move with joint targets + duration, stop, status).
- [ ] Timer-based step generator; measure the max step rate (target >= 10 kHz, 1/8 step).
- [ ] Startup without homing: the Pi reads the absolute encoder angles and sends them to the
  Unos as their start positions. Soft limits and calibration from config, not code.
- [x] Software stop.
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
- [ ] J3 elbow drive (30:1), upper arm and forearm links.
- [ ] Pick the J6 motor (usable torque >= 0.08 N*m). J1 uses the second C003, J4 the second C004, J5 the C005
  (not measured, M1). Measure the motor cable runs in CAD (the J3 motor
  sits at the elbow, past the J1 service loop: 50 cm is likely too short), then order
  **purchase wave 2**.
- [ ] Wrist drives (J4 10:1, J5 30:1, J6 planetary 5:1), tool flange, gripper (<= 120 g, grip
  point <= 100 mm from the wrist centre).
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
| 1 | M0 | Ordered: A4988 x7, CNC Shield x2, jumper caps, XL4015, PCA9548, AS5600 x6. Still to buy: fuse holders + fuses, 18 AWG wire, 90 deg USB-B adapters (only if needed), 6-core encoder cable, J2 hardware (`docs/bom.md`, not before the simulation gate), M3 heat-set inserts, base screws, PETG if short |
| 2 | M6 | Wrist motors (2-3), stepper cables, 608ZZ bearings, base bearing / slewing ring, MG996R, cycloid hardware for J1, J3-J6 |

Prices for the rest of wave 1 (web search, 2026-12-10, to verify): `parts_to_get.txt`.
Record each order in `docs/bom.md` ("Ordered").
