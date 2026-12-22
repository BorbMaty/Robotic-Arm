# Arm CAD

Top-down CAD for the 6-DOF arm. Design basis and sizing: `docs/mechanics.md`.
Status and handoff notes, as of 2026-11-30.

## Files
- `Arm_Skeleton.ipt`: layout only, no solid. User parameters + one sketch `sk_layout`
  (side view on the XZ plane, fully constrained).
- `Arm.iam`: top assembly. The skeleton is grounded at the origin; joint modules will be
  placed against it.

## Frame and parameters
- Origin at the base's bottom centre, Z up, arm reaching along +X at J1 = 0.
  The sketch's X axis points to world -X (Inventor's XZ plane is mirrored), so the arm is
  drawn towards sketch -X.

| Parameter | Value | Meaning |
|-----------|-------|---------|
| `L1` | 100 mm | base bottom to shoulder axis (guess until the J1/J2 modules exist) |
| `L2` | 130 mm | shoulder axis to elbow axis |
| `L3` | 120 mm | elbow axis to wrist centre |
| `L_tool` | 150 mm | wrist centre to grip point (signed-off maximum, 2026-12-10; `docs/requirements.md`) |
| `q2`, `q3`, `q5` | 0 deg | pose angles for checking reach and clearance |

- Pose angles: `q2` is the upper arm from horizontal, `q3` the forearm relative to the upper
  arm, `q5` the tool relative to the forearm. Positive lifts the link (counter-clockwise seen
  from -Y). All zero = arm straight out horizontally, the worst case for gravity torque.
  These are layout angles only; the firmware's joint zero comes from the joint encoders
  (zero offsets) and the limits are soft limits, both in config files.
- The angle dimensions are `90 deg + q2`, `90 deg - q3`, `90 deg - q5`, measured against the
  vertical base line and two 10 mm construction lines that sit perpendicular to the upper arm
  and forearm. Why: an angle dimension between two collinear lines (0 or 180 deg) does not solve.
- Checked: zero pose gives elbow (130, 100), wrist (250, 100), tip (400, 100) mm; q2 = 45,
  q3 = -90 gives elbow (91.9, 191.9) mm as expected. Re-checked 2026-12-10 with `L_tool` =
  150 mm: sketch still fully constrained; at q2 = 45, q3 = -90, q5 = -45 the tip is at
  (176.8, -42.9) mm, i.e. below the base's bottom face (layout only, no table modelled).

## J2v2 shoulder drive (60:1), 2026-12-22

`J2v2.iam` replaces the old `Cycloid_J2.iam`. Sizing: `docs/mechanics.md`, "J2 two-stage drive".
Design draft, nothing printed yet. **Ø110 mm x 109.7 mm, about 0.89 kg** (old: Ø144 x 108).
No spring and no provision for one.

**Different from the design input:** the gears are 13/39 teeth, not 18/54. The ratio is still 3:1,
but the motor sits 26 mm off the axis instead of 36 mm:

| Gears | Motor offset, mm | Motor corner at r, mm | Can diameter, mm |
|-------|------------------|-----------------------|------------------|
| 18/54 | 36 | 60.9 | 128.5 |
| 18/54, motor turned 45 deg | 36 | 65.9 | 138 |
| 14/42 | 28 | 53.5 | 113.6 |
| **13/39** | **26** | **51.7** | **110** |
| 12/36 | 24 | 49.9 | 106.3, but only 0.85 mm between motor and stalk |

13 teeth would be undercut, so both gears have a profile shift (+0.25 motor, -0.25 eccentric) and
0.9 addendum. Motor tooth tip 0.52 mm, contact ratio 1.39, root stress ~16 MPa (Lewis, Y = 0.30).

### Frame and files
Z = joint axis, output towards +z, z = 0 at the housing's rear face, motor at +X. Parts are modelled
in place, except the bearings, dowels and discs. The housing is grounded; everything else is
constrained.

| Part (`J2v2_*.ipt`) | z range, mm | Solid PETG | Print |
|---------------------|-------------|------------|-------|
| `Params`: all shared parameters, no solid | - | - | - |
| `Housing`: ring-pin seats, two 6810 seats, mount face | 0 to 35.5 | 92 g | rear down, ring support 12.5 mm high under the inner ledge |
| `Output`: hub, output-pin seats, front 6801 seat, 12 inserts | 12.5 to 40.3 | 53 g | rear down |
| `OutPlate`: clamps the 6810 inner rings, carries the upper arm | 35.5 to 40.5 | 11 g | flat |
| `Disc` x2: 20 lobes | 1 to 6, 7 to 12 | 23 g each | flat |
| `Eccentric` | -17.7 to 17.2 | 5 g | standing |
| `Spacer` | -0.5 to 1 | 0.2 g | flat |
| `GearEcc`, z 39 | -13 to -0.5 | 11 g | teeth down |
| `GearMotor`, z 13 | -17.6 to -0.5 | 3 g | teeth down |
| `MotorPlate`: motor mount, rear 6801 seat | -20 to 1.5 | 69 g | motor side down |
| `Can`: shell, back cover, encoder standoffs and pegs | -69.2 to -12.5 | 86 g | back cover down |
| `MagCup`: sleeve that centres the magnet on the stalk | -59.7 to -52.1 | 0.15 g | standing, 0.2 mm nozzle if possible |

Placeholders, not printed: `Nema17`, `AS5600`, `Magnet`, `Stalk`, `Brg6801`, `Brg6803`, `Brg6810`,
`Dowel_4x16`, `Dowel_5x24`.

Mass: 376 g printed (solid) + 280 g motor + ~132 g bearings + 63 g dowels + 9 g stalk + ~25 g screws
and inserts. Bearing and screw masses are typical values, not weighed.

### Parameters
Change a value **only in `J2v2_Params.ipt`**; every part and the assembly link to it. Each parameter
has a comment there. Names are the same as in the old parts where the meaning is the same.

| Parameter | Value | Meaning |
|-----------|-------|---------|
| `N_pins`, `R_ring`, `R_pin`, `E_ecc`, `c_mesh` | 21, 40, 2, 1.25, 0.15 mm | cycloid stage |
| `n_out`, `R_out`, `d_outpin`, `h_outseat` | 8, 20, 5, 12 mm | output pins |
| `z_mot`, `z_ecc`, `m_gear`, `x_shift`, `ha_gear`, `c_bl` | 13, 39, 1 mm, 0.25, 0.9, 0.1 mm | gears |
| `L_shaft`, `w_flat`, `h_nboss`, `d_nboss_m`, `nema_hole` | 19.5, 4.4, 1.9, 22, 31 mm | C003, measured 2026-12-22 |
| `d_shaft`, `c_shaft` | 5, 0.1 mm | nominal shaft (calipers read 4.8) and bore clearance |
| `c_tip`, `c_flat`, `t_mp` | 1.5, 2, 4.5 mm | shaft tip to disc 1; D-bore starts this far above the hub end; plastic under the motor screws |
| `w_pcb`, `t_pcb`, `h_chip`, `pcb_hole_dx`, `d_pcb_hole` | 23.3, 1.4, 1.6, 16, 3.7 mm | AS5600 board, measured 2026-12-22 (+-0.2). It is 23.3 x 22.3; the model uses 23.3 both ways |
| `d_mag`, `t_mag`, `d_cup_in`, `c_cup` | 4, 1.9, 4.1, 1 mm | magnet (measured 3.7 x 1.9), sleeve bore, space between rod and magnet |
| `gap_enc`, `tol_gap`, `h_so`, `c_board`, `L_rod` | 1, 0.4, 2.7, 3.5, 92 mm | magnet-to-chip gap and its tolerance, standoffs, motor to board, stalk |
| `q_in` (in `J2v2.iam`) | 0 deg | eccentric angle: turns the whole drive, for mesh checks |

The iLogic rule `J2v2_DesignChecks` in `J2v2.iam` writes `chk_*` parameters (`chk_fail` = 0 is a
pass) and shows an error if a clearance or the pin pressure is out of range.

### Design notes
- **Output bearings:** two 6810s, 14 mm apart. Their outer rings sit against a rib in the housing;
  the output plate pulls the inner rings together (0.3 mm gap, `c_preload`). Clamping removes the
  ball clearance.
- **Mount:** 6 M3 inserts on r 47 mm in the front face (z 17.5), every 60 deg from +X. The Ø72 barrel
  centres the bracket. The bracket needs a Ø72.4 hole and should be about 12 mm thick at most.
- **Upper arm:** 6 M3 through the output plate into the hub, on r 18 mm at 0, 60, ... deg. The other
  six (counterbored) hold the plate itself.
- **Disc 2 is turned 45 deg, not 180 deg.** With 20 lobes, 180 deg would jam: the lobes need an odd
  multiple of 9 deg, the pin holes a multiple of 45 deg.
- **6801 instead of 6802 on the eccentric:** a 6803 (17 mm bore) must slide past the end journal
  onto a lobe offset by 1.25 mm, so the journal can be at most 14.5 mm.
- **Motor gear:** hub down to 0.5 mm above the boss, 17.1 mm on the shaft, 15.1 mm of it D-shaped.
  The flat must reach 15.1 mm back from the tip. A grub screw on the flat stops axial creep.
- **Encoder mount:** the board sits on four standoffs, 16 x 16 mm. Two opposite corners have Ø3.3 pegs
  that centre it, because M3 screws alone have 0.35 mm of play in the 3.7 mm holes. The other two
  take M3x5 button head screws, cut into Ø2.5 pilots. Either board orientation fits.
- **Magnet sleeve:** holds magnets of 3.7 to 4.0 mm, at most 0.2 mm off the sleeve's axis (0.25 mm
  off the stalk's). It slides +-1 mm on the rod, so the gap can be set at assembly. The can length
  did not change.

### Assembly order
1. Fit the inserts: housing 6 rear + 6 front, output hub 12, motor plate 3, motor gear 1.
2. Press the 21 ring pins into the housing from the rear, with a drop of retaining compound.
3. Press 6810 A into the housing from the rear. Press the 8 output pins and the front 6801 into the
   hub. Push the hub through 6810 A from the rear.
4. Fit 6810 B from the front, then the output plate with 6x M3x8, tightened crosswise.
5. Press a 6803 into each disc. Slide disc 1 onto the eccentric from the rear and disc 2 from the
   front, turned 45 deg (one pin hole). Mark both discs first.
6. Push the eccentric into the front 6801, turning it until the discs drop over the pins.
7. Add the spacer and the eccentric gear from the rear.
8. Press the stalk in from the front until its rear end is 57.1 mm behind the housing's rear face.
9. Press the rear 6801 into the motor plate. Screw the motor on (4x M3x8), fit the motor gear and
   tighten its grub screw on the flat. Motor plug towards +Y or -Y, never towards the can wall.
10. Fit the motor plate over the stalk, mesh the gears, 6x M3x12 from the rear.
11. Solder the wires straight to the board (it has no pins). Put it into the can: pegs in two corners,
    2x M3x5 button head in the others. Turn the soldered edge away from the motor (towards -X). Joints
    and wire bends may stick out at most 2.7 mm behind the board; on the chip side keep them clear of
    the motor. The can has no cable-tie point: fix the cable to the floor with a drop of hot glue
    between board and slot, so it can't pull on the joints.
12. Glue the magnet into the sleeve, 0.3 mm proud. Slide the sleeve on the rod and hold it with tape,
    so the clay in the next step can't push it back.
13. **Set the gap:** put a small ball of modelling clay on the chip, fit the can with its 3 screws,
    take it off and measure the clay with calipers. Move the sleeve and repeat until it is 1.0 mm
    (0.8 to 1.2 is fine), then fix the sleeve with a drop of glue.
14. Cables through the slot, can on with 3x M3x8 countersunk.

### Bought parts

| Qty | Part | Where |
|-----|------|-------|
| 2 | 6810 bearing (50 x 65 x 7) | output |
| 2 | 6801 bearing (12 x 21 x 5) | eccentric ends |
| 2 | 6803 bearing (17 x 26 x 5) | discs |
| 21 | 4 x 16 mm steel dowel | ring pins |
| 8 | 5 x 24 mm steel dowel | output pins |
| 1 | Ø4 mm steel rod, cut to 92 mm | stalk |
| 1 | AS5600 board + diametric magnet, about Ø4 x 2 (on hand) | encoder |
| 10 | M3x8 socket head | 4 motor, 6 output plate |
| 6 | M3x12 socket head | motor plate to housing |
| 3 | M3x8 countersunk | can |
| 1 | M3x5 grub screw | motor gear |
| 2 | M3x5 button head (ISO 7380, head at most 1.7 mm high) | encoder board |
| 28 | M3 heat-set insert, Ø4 hole, at most 5 mm long (motor gear: 4 mm) | see step 1 |
| - | retaining compound | ring pins, stalk, magnet, sleeve |

Bracket and upper-arm screws (6x M3 each) depend on those parts. No 6 mm balls or 6802s needed.

### Checks (2026-12-22)

| Check | Result |
|-------|--------|
| Interference, 51 parts | 30 overlaps, all intended press fits: 21 ring pins, 8 output pins, stalk |
| Gear mesh, one tooth pitch in 11 steps | no overlap, constant 0.094 mm flank gap |
| Cycloid mesh, 10 more eccentric angles up to 10 turns | no overlap |
| Control: gear or disc 2 deliberately out of phase | both reported as clashes |
| Motor corner to can / shaft tip to disc 1 | 0.92 / 1.5 mm |
| Magnet to chip | 1.0 mm; 0.6 to 1.4 after setting it (estimate) |
| Sleeve to chip / to motor | 1.3 / 1.85 mm |
| Board to motor / screw heads to motor / to sleeve | 3.1 / 1.85 / 5.5 mm (heads calculated, not modelled) |
| Motor screws M3x8 | 3.5 mm into the motor (window 3 to 4) |
| Output-pin seats at 10.5 / 4.82 N*m | 30.6 / 14.1 MPa (limit 33), a = 6 mm |
| Ring pins at 10.5 N*m, 55 % on one disc | 44 N per pin, seat 2.2 MPa, disc contact 65 MPa (Hertz) |
| Disc | lobe radius 4.8 mm, no undercut; 26.25 < 40 mm; webs 7.6 mm between holes, 3.1 mm to the bearing |
| Motor-gear D-bore at 0.25 N*m | 19 MPa |
| Mount at 10.5 N*m and 3.1 N*m tilt | 37 N shear and 22 N pull per screw |
| Flex: shaft 19 and 20, larger motor, thicker encoder board | no overlap, rule passes |
| Bed | largest part Ø110 mm, tallest 57 mm |

**Tilt play at the gripper** (0.31 m, estimate): close to zero while the 6810s stay clamped. If the
clamping relaxes, +-0.13 to +-0.51 mm from the ball clearance, plus +-0.44 mm for every 0.02 mm the
bearing seats are loose. Bending of the plastic is not included.

### Open points
- Fit-test prints first: D-bore ring at 4.8 / 4.9 / 5.0 / 5.1 mm with the 4.4 mm flat, 6810 / 6801 /
  6803 seats, 4 and 5 mm dowel seats (0.05 mm undersize), and a gear pair (0.52 mm tooth tips).
- Shaft length: a real shaft of 20.5 mm still clears disc 1 by 0.5 mm; at 21 mm it touches.
  Tolerating 21.5 mm needs `c_tip` = 2.5, which makes the drive 1 mm longer.
- **Print both gears with the 0.2 mm nozzle** (Mara has one). The 0.52 mm tooth tips are barely one
  line wide with a 0.4 mm nozzle.
- Don't skip setting the magnet gap. Unset, the measuring and printing errors can add up to about
  0.9 mm, which leaves almost no gap.
- Magnet strength: check on the bench that the AS5600 reports neither "too weak" nor "too strong".
  Sideways, magnet and chip can be off by about 0.65 mm in the worst case (sleeve 0.25, stalk bushing
  0.2, pegs 0.2). The datasheet allows about 0.25 mm, so check the angle error against a known
  angle.
- No cable-tie point in the can (J3 has one). Add it if `J2v2_Can.ipt` is changed again.
- Rear register on the motor plate is only 1.1 mm thick; print it slowly.
- Disc contact pressure is above PETG's plain yield strength at the motor limit (44 MPa when
  holding). Contact stress is less critical than bending, but check the lobes for wear in the M2 test.
- The motor runs in a closed PETG can. Check its temperature in the M2 test.
- `sk_disc` and both `sk_toothspace` sketches are not fully constrained (equation curves, as in the
  old parts); the curves follow the parameters. All other sketches are fully constrained.
- Not done: stress simulation, STL export, slicing, shoulder bracket, upper arm, placing in `Arm.iam`.

## J3 elbow drive (30:1), 2026-12-22

`J3.iam`, on the J2v2 pattern. Sizing: `docs/mechanics.md`. Design draft, nothing printed yet.
**Front Ø77 mm, offset rear can Ø72 mm, 104.8 mm long, about 0.61 kg** with solid prints
(budget 0.60, maximum 0.75). No spring and no provision for one.

Different from J2v2:
- The rear can is not centred on the joint. Its centre sits 20.4 mm towards the motor, which is the
  smallest circle around motor and board. A centred can would be Ø110 mm.
- Lighter bearings: 6809 / 6802 / 6800 instead of 6810 / 6803 / 6801. Reusing the J2v2 sizes would
  add about 28 g of bearings (estimate) and larger seats.
- 7 mm discs instead of 5 mm, to lower the contact pressure.

### Frame and files
Same frame as J2v2: Z = joint axis, output towards +z, z = 0 at the housing's rear face, motor at +X.

| Part (`J3_*.ipt`) | z range, mm | Solid PETG | Print |
|-------------------|-------------|------------|-------|
| `Params`: all shared parameters, no solid | - | - | - |
| `Housing`: ring-pin seats, two 6809 seats, mount face | 0 to 37.5 | 54.5 g | rear down |
| `Output`: hub, output-pin seats, front 6800 seat, 8 inserts | 16.5 to 41.3 | 30.6 g | rear down |
| `OutPlate`: clamps the 6809 inner rings, carries the forearm | 37.5 to 41.5 | 8.4 g | flat |
| `Disc` x2: 10 lobes | 1 to 8, 9 to 16 | 14.3 g each | flat |
| `Eccentric` | -18.3 to 21.2 | 4.6 g | standing |
| `Spacer` | -0.5 to 2 | 0.3 g | flat |
| `GearEcc`, z 39 | -13.6 to -0.5 | 8.8 g | teeth down, 0.2 mm nozzle |
| `GearMotor`, z 13 | -18.4 to -0.5 | 2.7 g | teeth down, 0.2 mm nozzle |
| `MotorPlate`: gear cup, motor mount, rear 6800 seat | -20.6 to 1.5 | 33.3 g | motor side down |
| `Can`: shell, back cover, encoder mount, cable-tie bridge | -63.3 to -20.6 | 29.3 g | back cover down |
| `MagCup`: magnet sleeve | -54.3 to -46.7 | 0.1 g | standing, 0.2 mm nozzle |

Placeholders, not printed: `Nema17`, `AS5600`, `Magnet`, `Stalk`, `Brg6800`, `Brg6802`, `Brg6809`,
`RingPin_5x18`, `OutPin_4x28`.

| Mass | g | Source |
|------|---|--------|
| Printed parts, solid | 201 | CAD, 1.27 g/cm3 |
| Motor C004 | 218 | measured |
| Bearings: 2x 6809, 2x 6802, 2x 6800 | ~105 | typical values |
| Dowels: 11 ring pins 31, 8 output pins 22 | 53 | calculated, steel |
| Stalk | 8 | calculated, steel |
| Screws, inserts, board, magnet | ~25 | estimate |
| **Total** | **~610** | |

### Parameters
Change a value **only in `J3_Params.ipt`**. Names mean the same as in J2v2. Main differences:

| Parameter | Value | Meaning |
|-----------|-------|---------|
| `N_pins`, `R_ring`, `R_pin`, `E_ecc`, `t_disc` | 11, 30, 2.5, 1.5, 7 mm | cycloid stage |
| `n_out`, `R_out`, `d_outpin`, `h_outseat` | 8, 18, 4, 12 mm | output pins |
| `ang_d2` | 90 deg | disc 2 phase, see below |
| `L_shaft`, `h_nboss`, `d_nboss_m`, `w_flat`, `L_motor` | 20.1, 1.7, 21.8, 4.4, 33.1 mm | C004, measured 2026-12-22 on one of the two motors |
| `d_shaft`, `nema_hole` | 5, 31 mm | nominal (calipers read 4.8); standard spacing, not measured |
| `t_mp` | 4 mm | M3x8 reaches 4 mm into the motor (window 3 to 4.8) |
| `d_dd`, `w_dd` | 11.6, 10.1 mm | double-D between eccentric and gear; `d_dd` is limited by the 6802 that slides over it |
| `x_can`, `r_can` | 20.4, 36.0 mm | rear can centre and radius, both derived |
| `q_in` (in `J3.iam`) | 0 deg | eccentric angle, turns the drive |

The iLogic rule `J3_DesignChecks` in `J3.iam` writes the `chk_*` parameters (`chk_fail` = 0 is a
pass) and shows an error if a clearance, the disc phase or the pin pressure is out of range.

### Design notes
- **Disc 2 is turned 90 deg.** With 10 lobes the phase must be 18 + 36k deg, and it must also be a
  multiple of the output-pin pitch. That works with 4, 8 or 12 pins, never with 5, 6 or 10.
- **Shaft length:** 1.5 mm from the tip to disc 1. A motor with a shaft up to 1 mm longer still
  clears by 0.5 mm; one 1 mm shorter only loses engagement. After changing `L_shaft` itself, 19.1 to
  21.1 mm passes every check with the same 85 mm stalk.
- **Motor gear:** 17.9 mm on the shaft, 15.9 mm of it D-shaped. The gear (Ø15.3) passes the plate's
  Ø16 hole, so gear and grub screw go on before the motor is mounted.
- **Output plate:** 8 M3 on r 17.75 mm. The four at 45, 135, ... deg are counterbored 2 mm deep and hold
  the plate: use **button heads**, a socket head would stick out. The four at 0, 90, ... deg are for
  the forearm.
- **Encoder:** same mount and magnet sleeve as J2v2. Wires are soldered straight to the board: turn
  that edge towards -Y. Room for the joints is 2.7 mm behind the board and 3.5 mm on the chip side
  where the motor overlaps it. A bridge on the can floor (at y = -19) takes a cable tie up to 2.5 mm
  high and 4 mm wide, so a pull on the cable doesn't reach the joints. The cable slot is next to it.

### Links, sides and cables

| Face | z, mm | Fits |
|------|-------|------|
| Mount face, upper arm | 20.5 | 6 M3 inserts on r 35 mm at +-16.4, +-81.8, +-147.3 deg from +X; the Ø63 barrel centres the plate (Ø63.4 hole), plate about 8 mm thick |
| Output face, forearm | 41.5 | 4 M3 on r 17.75 mm |

- **Sides:** the J2 and J3 bodies sit on the same side of the upper-arm plate, with J3's mount face in
  the plane of J2's output face, so the plate is flat. The forearm and J4 are on the other side.
- **Motor direction:** square to the upper arm (up at the zero pose). Pointing at J2, it collides.
- **Clearance to the J2 can: 16.5 mm**, measured in CAD at 110 mm. Both housings are round or fixed to
  the upper arm, so it doesn't change with the J2 or J3 angle.
- **Side offset:** 21 mm (J3 output in front of J2's output face) + 5 mm forearm plate + 40 mm J4 radius
  = **66 mm from J2's output face** to the arm plane. The last two are assumptions. `config/arm.toml`
  has 71 mm from the J1 axis: that holds if J2's output face ends up 5 mm past the J1 axis.
- **Space for J4** (C004, 33.1 mm body, 218 g, budget 0.49 kg), 30 mm past the J3 axis: it is free in
  front of z = 46.5 mm (output face + 5 mm plate). A Ø80 mm drive there clears the upper-arm plate by
  18 mm at every elbow angle, because it moves in a plane in front of J2, J3 and the plate.
- **J4-J6 cables:** loop around the Ø63 barrel, in the 13 mm gap between an 8 mm upper-arm plate and
  the forearm plate. +-150 deg needs about 100 mm of slack at r 38 mm.
- **Link magnets:** keep them at the links. The encoder is 78 mm behind the mount face, at the far end.

### Assembly order
1. Inserts: housing 4 rear + 6 front, hub 8, motor plate 1 (ear), can 2, motor gear 1.
2. Press the 11 ring pins into the housing from the rear, with a drop of retaining compound.
3. Press the first 6809 into the housing from the rear. Press the 8 output pins and the front 6800
   into the hub, then push the hub through the 6809 from the rear.
4. Second 6809 from the front, output plate with 4x M3x8 button head, tightened crosswise.
5. Press a 6802 into the middle of each disc (1 mm in from both faces, no stop: use a drop of retaining
   compound). Slide disc 1 onto the eccentric from the rear and disc 2 from the front, turned
   90 deg. Mark both discs first.
6. Push the eccentric into the front 6800, turning it until the discs drop over the pins.
7. Spacer and eccentric gear from the rear.
8. Press the stalk in from the front until its rear end is 51.7 mm behind the housing's rear face. Its
   front end is then 8 mm below the output face, so use a Ø3.8 mm drift.
9. Motor gear onto the motor, hub 0.5 mm above the boss, grub screw on the flat. Press the rear 6800 into
   the motor plate. Motor onto the plate, 4x M3x8, cable towards -Y.
10. Motor plate over the stalk, mesh the gears, 4x M3x12 from the rear.
11. Solder the wires to the board. Board onto the pegs, 2x M3x5 button head, cable through the slot
    and tied to the bridge.
12. Magnet, sleeve and gap (1.0 mm, 0.8 to 1.2 is fine) as in J2v2, steps 12 and 13.
13. Can: 2x M3x8 from the front beside the gear cup, 1x M3x8 through the rear ear.

### Bought parts

| Qty | Part | Where |
|-----|------|-------|
| 2 | 6809 bearing (45 x 58 x 7) | output |
| 2 | 6802 bearing (15 x 24 x 5) | discs |
| 2 | 6800 bearing (10 x 19 x 5) | eccentric ends |
| 11 | 5 x 18 mm steel dowel | ring pins |
| 8 | 4 x 28 mm steel dowel | output pins |
| 1 | Ø4 mm steel rod, cut to 85 mm | stalk (J2v2 and J3 together: 177 mm + cuts) |
| 1 | AS5600 board + magnet (on hand) | encoder |
| 7 | M3x8 socket head | 4 motor, 3 can |
| 4 | M3x8 button head (ISO 7380) | output plate |
| 4 | M3x12 socket head | motor plate to housing |
| 2 | M3x5 button head | encoder board |
| 1 | M3x5 grub screw | motor gear |
| 22 | M3 heat-set insert, Ø4 hole, at most 5 mm long (motor gear: 4 mm) | see step 1 |
| 1 | cable tie, at most 3.5 mm wide | encoder cable |

### Checks (2026-12-22)

| Check | Result |
|-------|--------|
| Interference, 41 parts | 20 overlaps, all intended press fits: 11 ring pins, 8 output pins, stalk |
| Gear mesh, one tooth pitch in 11 steps | no overlap, constant 0.094 mm flank gap |
| Cycloid mesh, more eccentric angles up to 10 turns | no overlap |
| Control: gear or disc 2 deliberately out of phase | both reported as clashes |
| Motor corner to can / shaft tip to disc 1 | 0.7 / 1.5 mm |
| Motor gear to motor plate / housing | 1.0 / 0.5 mm |
| Magnet to chip | 1.0 mm; 0.6 to 1.4 after setting it (estimate) |
| Sleeve to motor / board to motor | 1.85 / 3.1 mm |
| Output-pin seats at 5.25 / 2.05 N*m | 24.3 / 9.5 MPa (limit 33), a = 8 mm |
| Disc contact (Hertz), 55 % on one disc, 5.25 / 2.05 N*m | 60.6 / 37.9 MPa (J2: 65 / 44) |
| Double-D at the motor limit (0.75 N*m) | 13 MPa |
| Mount screws at 5.25 N*m | 25 N shear per screw |
| Flex: shaft +-1 mm, larger motor, 6 mm discs | no overlap, rule passes |
| Flex: 6 output pins, short stalk, thick motor plate, Ø12 double-D | rule fails, as it should |
| Bed | largest part 95 x 77 mm, tallest 43 mm |

In the model the motor shaft doesn't turn with its gear, so the shaft/D-bore overlap that causes at
other angles was ignored in the mesh checks. At angle 0 the gap is 0.05 mm all round.

### Open points
- Disc contact is 14 % below J2's while holding, not more. The next step (3 mm pins, 1.75 mm
  eccentricity) would gain a few MPa and cost about 12 g of steel plus a redesign of the eccentric.
- Fit tests first: 6809 / 6802 / 6800 seats, 5 and 4 mm dowel seats, D-bore, gear pair.
- The housing's 6809 barrel wall is 2.5 mm and the can wall 1.2 mm: three perimeters at least, no gaps.
- Hole spacing of the C004 (31 mm) and which board edge has the solder pads are not measured.
- The motor runs in a closed PETG can: check its temperature.
- `sk_disc` and both `sk_toothspace` sketches are not fully constrained (equation curves); all others are.
- Not done: screws and wires in the model, stress simulation, STL export, slicing, upper arm, forearm,
  J4, shoulder bracket (it could reach into the 16.5 mm between the cans), placing in `Arm.iam`.

## J1 base drive, turntable and shoulder bracket (10:1), 2026-12-22

`J1.iam`. Sizing: `docs/mechanics.md`. Design draft, nothing printed yet. **Ø152 mm pedestal,
shoulder axis 161 mm above the table, about 1.3 kg**, of which ~0.28 kg turns. No spring.

### Layout and why
- **Cables go through the middle.** A Ø25 mm passage runs through the whole drive. An outside service loop
  (flat spiral) needs about 0.7 m of extra length per cable and a tray around the drive that the tile has
  no room for; through the middle it takes about 0.2 m.
- **1:1 gears (46/46, module 1) + the 10-lobe cycloid idea of J3.** The passage needs the motor off the axis, so a
  gear pair is needed anyway, and 1:1 keeps 10:1. 46 teeth is the smallest that fits around the passage.
  The J3 disc itself is too small (its eccentric bore is 6 mm), so the discs are new.
- **Encoder still on the axis.** A Ø4 stalk hangs from a bar in the liner, in the middle of the passage, down
  to the AS5600 on the stand's floor. The cables pass beside it. A cap keeps them off the magnet.
- **The liner turns with the output**, so the cables never touch the eccentric, which turns 10x faster.
- **Motor in the open:** six windows in the stand, no closed can.

### Frame and files
Z = joint axis, z = 0 at the housing's lower face, motor at +X of the housing. On the tile this +X points to
the base's **-Y**, which puts the six M4 on the tile's existing circle. Table at z = -60.1.
`J1_Bracket.ipt` has its own X = arm direction, Y = left; it stands at 90 deg in the assembly at J1 = 0.

| Part (`J1_*.ipt`) | z range, mm | Solid PETG | Print |
|-------------------|-------------|------------|-------|
| `Params`: all shared parameters, no solid | - | - | - |
| `Stand`: floor, windows, encoder mount, cable-tie bridges | -54.1 to -18.5 | 100 g | floor down |
| `MotorPlate`: gear cup, motor mount, lower 6807 seat | -20 to 1.5 | 99 g | motor side down |
| `Housing`: ring-pin seats, two 6810 seats, stop peg | 0 to 44.5 | 173 g | flange down, ring support under the inner ledge |
| `Output`: turntable hub, output-pin seats, upper 6807 seat | 16.5 to 44.2 | 58 g | flange down |
| `Liner`: cable tube, stalk bar | -19.5 to 44.1 | 13 g | head down |
| `Disc` x2: 10 lobes | 1 to 8, 9 to 16 | 26 g each | flat |
| `Eccentric` | -17.7 to 23.2 | 22 g | standing |
| `Spacer` | -0.5 to 1 | 0.6 g | flat |
| `GearEcc` / `GearMotor`, z 46 | -11 / -17.6 to -0.5 | 7 / 18 g | teeth down, 0.2 mm nozzle |
| `EncCap` / `MagCup` | -51.9 to -32.5 | 5 / 0.2 g | cap: open side down, its cone is 42 deg flat, slow or with support |
| `Bracket`: shoulder bracket | 30 to 154 | 120 g | J2 side down |

Placeholders: `Nema17`, `AS5600`, `Magnet`, `Stalk`, `Brg6807`, `Brg6808`, `Brg6810`, `RingPin_5x18`,
`OutPin_4x22`.

Mass: 670 g printed (solid) + 280 g motor + ~230 g bearings + 48 g dowels + 8 g stalk + ~50 g screws and
inserts. Bearing and screw masses are typical values.

### Parameters
Change a value **only in `J1_Params.ipt`**. Names as in J2v2 and J3. Main ones:

| Parameter | Value | Meaning |
|-----------|-------|---------|
| `N_pins`, `R_ring`, `R_pin`, `E_ecc`, `t_disc` | 11, 44, 2.5, 1.5, 7 mm | cycloid stage |
| `n_out`, `R_out`, `d_outpin`, `h_outseat`, `ang_d2` | 8, 32, 4, 7 mm, 90 deg | output pins, disc 2 phase |
| `r_pass`, `t_liner` | 12.5, 1.5 mm | cable passage |
| `z_mot`, `a_gear` | 46, 46 mm | gears, motor offset |
| `L_shaft`, `h_nboss`, `d_nboss_m`, `w_flat`, `L_motor` | 19.5, 1.9, 22, 4.4, 39.1 mm | C003, measured |
| `z_sh`, `H_sh` | 101, 161.1 mm | J2 axis above z = 0 / above the table, both derived |
| `y_mount`, `t_up`, `t_base`, `x_up` | -28, 12, 12, 44 mm | bracket: J2 mount face, thicknesses, half width |
| `t_tile`, `c_table` | 6, 1 mm | tile thickness, motor back to the table |
| `q_in` (in `J1.iam`) | 0 deg | eccentric angle, turns the drive |

The iLogic rule `J1_DesignChecks` writes `chk_*` (`chk_fail` = 0 is a pass) and shows an error if a
clearance, the disc phase or the pin pressure is out of range.

### Base bearing: two 6810
Arm level, 500 g, heavy weights (`config/loads.toml`), J2 0.89 kg, J3 0.61 kg, side offset 61 mm, 5 N
push down at the gripper:

| Part | Weight, N | Forward, mm | Side, mm | Forward moment, N*m | Side moment, N*m |
|------|-----------|-------------|----------|---------------------|------------------|
| J2 drive | 8.7 | 0 | -61 | 0 | -0.53 |
| Upper arm | 2.0 | 55 | 61 | 0.11 | 0.12 |
| J3 drive | 6.0 | 110 | 61 | 0.66 | 0.37 |
| Forearm + cables | 2.9 | 160 | 61 | 0.47 | 0.18 |
| J4 drive | 5.8 | 140 | 61 | 0.81 | 0.35 |
| J5 drive | 3.1 | 210 | 96 | 0.66 | 0.30 |
| J6 drive | 3.1 | 267 | 61 | 0.84 | 0.19 |
| Gripper | 1.2 | 280 | 61 | 0.33 | 0.07 |
| Payload + push | 9.9 | 310 | 81 | 3.07 | 0.80 |
| **Sum** (+ 2.5 N turntable) | **45** | | | **6.94** | **1.85** |

**45 N down, 7.2 N*m tilt.** The two ball rows are 12 mm apart, so each sees about 600 N. The static rating of
a 6810 is about 6 kN (typical value, not from a datasheet here).

- Outer rings against a rib, inner rings pulled together by the bracket (0.3 mm gap), as in J2v2. The cycloid
  and the motor shaft carry no tilt.
- **Tilt play at 310 mm** (estimate, scaled from J2v2): close to zero while clamped. If the clamping
  relaxes, +-0.15 to +-0.6 mm, plus +-0.5 mm for every 0.02 mm the seats are loose.
- **Printed ball race instead:** saves two bearings, but its groove clearance gave about +-1.3 mm at the
  gripper on the old J2 (`docs/load-review.md`), and it wears. 6810s are already on the J2v2 list.

### Cables
Assumed: 5 motor cables Ø4.5, 5 encoder cables Ø5, 1 servo cable Ø4 = 190 mm2 in a 478 mm2 passage, 40 % full.
1. From the notch in the box's front wall (Y 40 to 76), down behind the pedestal, through the window beside it.
2. Tie them to the long bridge on the stand's floor (**fixed strain relief**).
3. Bend up, over the encoder cap, half on each side of the stalk bar, up through the liner.
4. Bend towards the back of the bracket (at least 20 mm radius) into the slot in its base plate.
5. Tie them to the two slits at the end of the slot (**moving strain relief**). Leave 10 mm of slack.

Between the ties each cable is about 180 mm long and twists +-150 deg along it. That is fine for soft
stranded wire at low speed, but **tight for shielded alarm cable**: use thin, flexible cable through J1.
Feed the cables before crimping the connectors: a 4-pin JST-XH should fit past the bar, a 6-pin may not.
Moving the I2C multiplexer onto the turntable would replace five encoder cables with one.

### Shoulder bracket
- Holds J2v2 by its front face, 28 mm to the -Y side of the J1 axis; J2's motor points backwards.
  **J2's output face is 5 mm to the -Y side.**
- **Side offset 61 mm** (-5 mm + 21 mm J3 + 5 mm forearm plate + 40 mm J4 radius; the last two are
  assumptions). `config/arm.toml` has 71 mm, and 160 mm height against 161.1 mm here.
- **J2 range: -18 to +190 deg** at every J1 angle, for the J3 body and an assumed 64 mm wide, 8 mm thick upper
  arm. Below -18 deg that arm touches the bracket's base plate; J3 itself touches the housing at about -33 deg.
  Above 175 deg the soft limit applies. The forearm and wrist need their own limits.
- **Strength** (own voxel calculation, 1 mm cells, E = 2 000 MPa, load as in the table): stress at most 5 MPa, the
  gripper sinks 1.3 to 1.6 mm. This is steady elastic sag, not play. The bracket is 12 mm thick because 10 mm
  gave 2.0 to 2.4 mm.
- **Hard stops at +-169 deg:** a lug under the bracket meets the peg on the housing.

### Changes needed on the base (`hardware/base`, not edited)
- Tile: opening 44.5 x 44.5 mm centred at X = 0, Y = -46 for the motor, which ends 1 mm above the table.
- Tile: keep the 6x M4 on PCD 130, countersink them from below (M4x12, head flush).
- The dummy's Ø150 J1 envelope becomes Ø152. Optional: a lower cable notch, level with the stand's window.

### Assembly order
1. Inserts: hub 6 (M3), stand 6 (M3, top) + 6 (M4, bottom), motor gear 1 (M3).
2. Ring pins into the housing. First 6810 from below, hub with its 8 output pins and the upper 6807 through it,
   second 6810 from the top.
3. 6808 into each disc. Disc 1 onto the eccentric from below, disc 2 from the top, turned 90 deg. Eccentric into
   the hub, turning it until the discs drop over the pins.
4. Turn this unit upside down. Spacer and eccentric gear onto the eccentric.
5. Lower 6807 into the motor plate. Motor on with 4x M3x8, then its gear, grub screw through the Ø5 hole in
   the cup wall (1.5 mm key, at least 60 mm long). Lay the plate on the housing, meshing the gears.
6. Encoder board (wires soldered) and cap into the stand. Tile under the stand, 6x M4x12 from below.
7. Drive onto the stand, motor through both openings, 6x M3x30 from the top of the flange.
8. Press the stalk into the liner, 1.6 mm below its top face. Sleeve and magnet on. Set the 1.0 mm gap with clay
   as in J2v2 step 13: the liner goes in and out from the top, the sleeve fits through the cap.
9. Cables through the liner and the stand's window, liner in (key in its notch).
10. Bracket with 6x M3x12, tightened crosswise: this clamps the 6810s. Then J2v2 from behind with 6x M3x16.

### Bought parts

| Qty | Part | Where |
|-----|------|-------|
| 2 | 6810 bearing (50 x 65 x 7), as J2v2 | turntable |
| 2 | 6808 bearing (40 x 52 x 7) | discs |
| 2 | 6807 bearing (35 x 47 x 7) | eccentric ends |
| 11 | 5 x 18 mm steel dowel, as J3 | ring pins |
| 8 | 4 x 22 mm steel dowel | output pins |
| 1 | Ø4 mm steel rod, cut to 85 mm, as J3 | stalk |
| 1 | AS5600 board + magnet (on hand) | encoder |
| 6 / 6 / 6 / 4 | M3x30 / M3x16 / M3x12 / M3x8 socket head | flange / J2v2 / turntable / motor |
| 6 | M4x12 countersunk | tile |
| 4 | M3x5 button head | 2 board, 2 encoder cap |
| 1 | M3x5 grub screw | motor gear |
| 13 + 6 | M3 inserts + M4 inserts (Ø5.6 hole) | see step 1 |

### Checks (2026-12-22)

| Check | Result |
|-------|--------|
| Interference, 43 parts | 20 intended press fits, plus the motor shaft in its gear (see below) |
| Gear and cycloid mesh, 18 angles incl. +-150 deg at the joint | no overlap, gear gap constant 0.094 mm |
| Control: gear or disc 2 deliberately out of phase | both reported as clashes |
| Shaft tip to disc 1 / motor to passage liner | 1.5 / 10.9 mm |
| Magnet to chip / sleeve to cap | 1.0 (0.6 to 1.4 after setting, estimate) / 0.2 mm |
| Output-pin seats at 1.75 N*m | 10.6 MPa (limit 33) |
| Disc contact (Hertz), 55 % on one disc, 1.75 N*m | 33 MPa |
| J2 can to housing / to box lid, J1 +-170 deg | 1.5 / 28 mm |
| J3 or upper arm to box lid, J1 +-150 deg, J2 -18 to 175 deg | at least 10 mm |
| J3 to bracket at J2 -18 to 190 deg / J3 to J2 | 18.5 / 16.5 mm |
| Tipping, J1 real / config values: heavy | 2.84 / 2.60; with 5 N push 1.99 / 1.86 |
| Tipping, J1 real / config values: expected | 3.21 / 2.78; with 5 N push 2.14 / 1.86 |
| Flex: shaft 18.5 and 20.5, larger motor, higher board | no overlap, rule passes |
| Flex: 6 output pins, Ø37 double-D, thick motor plate, short stalk | rule fails, as it should |
| Bed | largest part Ø152 mm, tallest 124 mm |

The motor shaft doesn't turn with its gear in the model, so that overlap is ignored; the gap is set by the
same 0.1 mm bore clearance as in J2v2 and J3.

### Open points
- Fit tests: 6810 / 6808 / 6807 seats, dowel seats, D-bore, gear pair.
- The J2 can clears the housing by only 1.5 mm: check it with the printed parts, and raise `c_J2` if needed.
- Two J2v2 screws sit 0.25 mm from the bracket's ribs: use a long hex key from the front.
- Cable diameters, the feel of the twisted bundle and the connectors' fit are not tested.
- The 1:1 gears and a 1.7 N*m stop load were not checked against a fall or a crash.
- `sk_disc` and both `sk_toothspace` sketches are not fully constrained (equation curves); all others are.
- Not done: cables and screws in the model, STL export, slicing, placing in `Arm.iam`.

## J2 shoulder cycloid drive (45:1): hollow-centre can, redesigned 2026-12-10

> **Old J2, kept for reference. Don't print it.** Replaced on 2026-12-22 by the J2v2 drive above (60:1,
> Ø110 mm). `Arm.iam`, the skeleton and the concept model still use the old dimensions; the arm is now
> 110 / 100 / 100 mm (`docs/mechanics.md`).

Replaces the 2026-11-30 layout (eccentric on the motor shaft, motor on the axis; see git
history). The cycloid stage is unchanged. The motor now sits off-axis behind the housing and
drives a hollow eccentric through a 1:1 gear pair, which leaves the axis free for a stalk that
carries the AS5600 magnet from the output back to the encoder board under the back cover.

`Cycloid_J2.iam`: the drive on its own. The printed parts are grounded at fixed positions, the
same as before. Since 2026-12-11 the four placeholders are constrained to the geometry that
places them, so they follow parameter changes: NEMA 17 to the motor plate's back face and
Ø22.5 boss recess, stalk front end flush with the spigot face, magnet on the stalk's rear end,
AS5600 board on the can's standoffs.

**Frame (unchanged):** Z = joint axis, output towards +z, **z = 0 at the housing's back face**
(the old motor face). The new gear stage, motor and can are at z < 0. The motor sits at
+X (`a_gear` = 36 mm). The whole can runs from z = -74 (back cover) to z = 29 (output face),
plus the Ø12 spigot to z = 34.

| Part | File | z range, mm | Print (PETG) |
|------|------|-------------|--------------|
| Housing: back plate, wall, 46 ring-pin seats, lower race half, 6802 seat, shaft-tip pocket, 3 back inserts | `Cycloid_J2_Housing.ipt` | 0 to 24 | back plate down |
| Race cap (unchanged) | `Cycloid_J2_Cap.ipt` | 24 to 29 | top face down |
| Output flange: inner race, 8 output-pin seats, 6 arm inserts, 6802 seat, stalk press hole, Ø12 spigot | `Cycloid_J2_Output.ipt` | 19 to 34 | bottom face (z 19) down; the seat roof is a Ø20/Ø24 bridge |
| Cycloid disc x2 (unchanged; second one turned 180 deg) | `Cycloid_J2_Disc.ipt` | 7.5 to 12.5, 13.5 to 18.5 | flat |
| Hollow eccentric: Ø15 journals, 2 lobes, Ø8 bore, 2 dog slots at the rear | `Cycloid_J2_Eccentric.ipt` | -14.5 to 24 | standing, dog end down |
| Spacer ring 15.2/17 x 1.5 (rear 6802 to disc-1 bearing) | `Cycloid_J2_Spacer.ipt` | 6 to 7.5 | flat |
| Gear on the eccentric, m1 z36, 2 dog tabs | `Cycloid_J2_GearEcc.ipt` | -14.5 to -1 | tooth face (z -1) down |
| Gear on the motor, m1 z36, D-bore (flat in the tooth zone only) | `Cycloid_J2_GearMotor.ipt` | -17.5 to -1, at x = 36 | tooth face down |
| Motor plate: cup with a 5 mm floor, NEMA 17 mount, stalk bushing, 6 bosses | `Cycloid_J2_MotorPlate.ipt` | -20 to 0 | floor down |
| Can: shell + back cover, AS5600 standoffs, cable slot | `Cycloid_J2_Can.ipt` | -74 to -20 | floor (back cover) down |
| Placeholders, not printed: 6802 x2, Ø4 stalk rod, magnet, AS5600 board, NEMA 17, dowel | `Cycloid_J2_Bearing6802/Stalk/Magnet/AS5600/Nema17.ipt`, `Dowel_3x16.ipt` | 1 to 6 and 19 to 24; -61 to 34; -63.5 to -61; -68.1 to -65; motor face -20, body to -59.1, shaft tip +4 | buy |

STLs (High resolution, git-ignored) are exported next to each printed part.

### Parameters
Each part repeats the parameters it uses (change them in every file together). The cycloid
set is unchanged: `N_pins` 46, `R_ring` 60, `R_pin` 1.5, `E_ecc` 0.9, `c_mesh` 0.15,
`R_out` 35, `n_out` 8, `R_ball` 62, `d_ball` 6, `z_ball` 24, `z_flange` 19, `R_house` 72.

New in this redesign:

| Parameter | Value | Meaning |
|-----------|-------|---------|
| `d_brg2`, `D_brg2`, `B_brg2`, `da_brg2` | 15, 24, 5, 17 mm | 6802 bore, OD, width, inner-ring abutment (NSK 6802 datasheet) |
| `d_lip` | 20 mm | lip bore behind the rear 6802 and relief above the front one (NSK Da max 22) |
| `d_jour`, `d_bore` | 15, 8 mm | eccentric journal and bore (min. wall 3.5 mm at the journal, 3.6 mm at the lobes) |
| `t_spacer` | 1.5 mm | spacer between the rear 6802 and the disc-1 6803 |
| `w_dog`, `L_dog` | 4, 5 mm | dog slots in the eccentric; the gear's tabs are `w_dog - 2 * c_slide` wide |
| `m_gear`, `z_gear`, `alpha_gear`, `c_bl` | 1 mm, 36, 20 deg, 0.1 mm | gear module, teeth, pressure angle, tooth thinning per gear at the pitch circle |
| `a_gear` | `m_gear * z_gear` = 36 mm | motor offset = centre distance = pitch diameter |
| `w_gear`, `c_gear_ax` | 8, 1 mm | gear width and gap to the back plate (gears at z -9 to -1) |
| `L_shaft`, `t_skin`, `c_tip` | 24, 1.5, 0.5 mm | motor shaft length from the mounting face (C003, measured 2026-12-11, ±1 mm, not caliper-checked), skin under the shaft-tip pocket, tip clearance; they set the motor face `z_mface` = -20 |
| `t_mp`, `c_hub` | 5, 0.5 mm | motor plate floor, gap from the gear hubs to the plate / motor boss |
| `L_motor`, `c_mback`, `t_floor` | 39.1, 11.9, 3 mm | motor body length (C003 Shengyang 42BYGH439-B-20D, measured 2026-12-11), gap behind it, back-cover thickness; they set the can length. `c_mback` went from 3 to 11.9 mm with the shorter motor so the can floor stays at z -71: the encoder stack (`L_rod` 95, magnet, AS5600 at `h_so` 2.9 mm) sets the floor, not the motor. Can unchanged (54 mm, 120.5 cm³) |
| `d_rod`, `c_press`, `c_slide` | 4, 0.1, 0.2 mm | stalk rod; press hole Ø3.9 in the flange, bushing Ø4.4 in the motor plate |
| `d_spigot`, `h_spigot` | 12, 5 mm | spigot on the output face: extra rod grip and a centring spigot for the upper arm |
| `L_rod` | 95 mm | stalk length (cut from bought rod); from the spigot face to the magnet |
| `d_mag`, `t_mag`, `gap_enc` | 6, 2.5, 1.5 mm | magnet and magnet-to-chip gap |
| `w_pcb`, `t_pcb`, `h_chip`, `pcb_hole_dx`, `pcb_hole_y` | 23, 1.6, 1.5, 18, 9 mm | AS5600 board placeholder, **all to verify** on the bought board |
| `r_canbolt`, `ang_mpbolt`, `ang_canbolt` | 67 mm, 30 deg, 90 deg | 3 motor-plate bolts (30 + 120k deg) and 3 can bolts (90 + 120k deg) |

Derived: the standoff height `h_so` (2.9 mm) follows from `L_rod`, `t_mag`, `gap_enc`,
`h_chip`, `t_pcb` and the floor position, so changing the rod or the board keeps the gap.

### Design notes
- **Eccentric bearings:** the eccentric no longer rides on the motor shaft. It runs in two
  6802s: one in the back plate (seated from the inside against a 1 mm lip) and one in the
  output flange's centre (seated from below against the flange). The front one turns with the
  output, so it only sees the eccentric's speed relative to the output (46/45 of input speed).
  Same bearing both ends: one part number to buy.
- **Axial location:** rear 6802 inner ring, spacer, disc-1 6803 inner ring, separator (on the
  eccentric), disc-2 6803 inner ring, then 0.5 mm float to the front 6802 inner ring. The
  eccentric can move 0.5 mm forward and is held backwards by the lip.
- **Why the rear end has no collar:** both 6803s must slide on from the ends (disc 1 from the
  rear, disc 2 from the front). A 17 mm bore offset by 0.9 mm only passes over a coaxial
  diameter of at most 15.2 mm, so both ends are Ø15 journals and the collar became the loose
  spacer. The old eccentric (Ø20 collar and Ø20 separator) could not be assembled with disc 1.
- **Gear drive:** the gear slides onto the eccentric's rear end; two tabs in two slots carry the
  torque. Its axial position: tabs on the slot bottoms (forward), motor plate 0.5 mm behind.
  The motor gear's hub reaches down to 0.5 mm above the motor boss, so it cannot slide off
  the shaft. Its D-flat is only in the 8 mm tooth zone, so a 13 mm shaft flat is enough.
- **Involute teeth:** each tooth space is two involute equation curves (parameter `t` in deg,
  from `u_min` = 1 deg to clear the base-circle cusp) + radial lines to the root circle + two
  arcs, cut and patterned 36x. The motor gear's spaces are turned half a pitch (`ang_t0`) so a
  tooth meets the eccentric gear's space at the line of centres. No root fillet. `r_f` < `r_b`
  holds only for z < 42 at 20 deg: re-check if the tooth count goes up.
- **Motor orientation:** square sides along X/Y (not diagonal), so the farthest corner is at
  r = 60.9 mm, not 66. Wire connector side not modelled (see the checks below).
- **Stalk:** Ø4 rod pressed into a Ø3.9 hole through the flange centre and the spigot
  (9.5 mm grip), plus a drop of retaining compound. Press fit rather than a set screw because
  the rod carries no torque (nothing touches it), and a radial set screw would need a boss
  where the upper arm mounts. Its rear end runs in a Ø4.4 bushing hole in the motor plate,
  which keeps the magnet centred within 0.2 mm (the 95 mm rod would otherwise amplify any
  press-fit tilt). The rod turns at output speed, so the plastic bushing sees almost no wear.
- **Can:** the motor plate cup closes the gear stage and carries the motor. The can (shell +
  back cover in one print) closes the rest. Can bolts go down Ø6.5 counterbore tubes from the
  back cover, so M3 x 12 screws work. You need a long 2.5 mm hex key (≥ 50 mm reach).
- **Cable exit:** 8 x 14 mm slot in the back cover at x = -40 (opposite the motor) for the
  motor and encoder wires. Placeholder until the shoulder bracket and J1 cable route exist.

### Assembly order
1. Housing: press the 46 ring pins, fit the heat-set inserts (6 cap from the front, 3 on the
   back face), press the rear 6802 into the back-plate seat from the inside.
2. Press a 6803 into each disc. Slide disc 1 onto lobe 1 from the **rear** end and disc 2
   (turned 180 deg) onto lobe 2 from the **front** end. Put the spacer over the rear end.
3. Push the eccentric's rear end through the rear 6802 from the inside, turning it until the
   discs drop onto the ring pins.
4. Output flange: press the 8 output pins, press the front 6802 into the centre seat from
   below. Lower it onto the front journal and the discs. Fit the balls, then the race cap
   (6x M3 x 10), as before.
5. Press the stalk rod in from the front through the spigot. **Set its depth now:** the rod's
   rear end must sit 41.0 mm behind the motor plate's back face once fitted, i.e. 61.0 mm
   behind the housing's back face (z = -61).
6. From the back: slide the eccentric gear over the rod onto the eccentric (tabs into slots).
7. Motor gear onto the motor shaft (flat to flat, hub towards the motor). Motor onto the
   motor plate with 4x M3 x 8 (heads on the gear side).
8. Motor plate onto the housing: thread the rod through the centre bushing, mesh the gears,
   shaft tip into its pocket. 3x M3 x 20 from the back into the housing inserts.
9. Glue the magnet onto the rod end (diametric magnet, any rotation; the zero offset goes in
   config).
10. AS5600 board onto the can standoffs (2x M2 self-tapping), wires out through the slot.
    Plug the motor cable, slide the can over the motor, 3x M3 x 12 into the motor-plate
    inserts.

### Checks done (2026-12-10)
- Every new or changed feature checked by its volume change against a hand calculation
  (within 0.01 mm³). Exceptions: the gear tooth pattern, at -1047.41 vs -1047.40 mm³ from a
  numeric integral of the involute space; and the motor-gear hub extension, at +281.11 vs
  +278.01 mm³, where the difference is the old full-length D-flat growing with the hub (since
  replaced).
- Interference analysis of `Cycloid_J2.iam` (71 occurrences): 55 hits, all intended press fits.
  That's 46 ring pins in the housing, 8 output pins in the flange, and the stalk in its flange
  hole (5.894 mm³ = π/4 (4² - 3.9²) x 9.5 mm).
- Gear mesh: centre distance 36.000 mm = pitch diameter. The gears were turned 1:1 through a
  full tooth pitch (0 to 10 deg in 11 steps): no interference, with a constant 0.094 mm flank gap
  (= `c_bl` x cos 20 deg per side). Tip-to-root clearance 0.25 mm.
- Magnet-to-chip gap 1.500 mm, lateral offset 0 (both on the axis by construction).
- Motor corners at r 60.94 mm (inside the can's 69 mm inner wall and the 72 mm OD).
- Rotation (minimum distances): stalk to eccentric bore 2.0, stalk to eccentric gear 2.0,
  stalk to motor-plate bushing 0.2, eccentric to housing lip 2.5, eccentric to flange relief
  0.5, eccentric to motor plate 0.5, gears to back plate 1.0, gear hubs to motor plate / motor
  boss 0.5, motor gear bore to shaft 0.05, shaft tip to pocket 0.5, disc 2 to front 6802 0.5,
  motor to can 3.0, AS5600 board to motor 3.35, magnet to motor 11.85 mm.
- Sketches: all fully constrained except the two `sk_toothspace` sketches (equation curves,
  like `sk_disc`).
- All parts fit the 256 mm bed (largest: Ø144 mm; tallest: can, 54 mm).

### Checks done (2026-12-11, motor C003)
- Design checks: iLogic rule `J2_DesignChecks` in `Cycloid_J2.iam` (iLogic browser, Rules tab).
  It writes `chk_h_so`, `chk_tip`, `chk_motor_back` (mm) and `chk_fail` (0 = pass) to the
  assembly parameters. It shows an error dialog when `h_so`, the shaft-tip clearance or the
  motor back gap is <= 0, or when a parameter copied into several parts (`t_back`, `t_skin`,
  `c_tip`, `L_shaft`, `t_mp`, `L_motor`, `L_rod`, `t_mag`, `h_chip`, `t_pcb`) differs between
  them. The tip check uses the placeholder's `L_shaft` (as measured) against `z_mface` (as
  designed), so flex `Cycloid_J2_Nema17.ipt` `L_shaft` to test a shaft length.
  Current: `h_so` 2.9, tip 0.5, motor back gap 11.9 mm, 0 failures.
- Shaft range 23-25 mm (motor face at -20): gear-bore engagement 16.5 mm (-17.5 to -1) and
  D-flat / tooth zone 8 mm, both full at 23, 24 and 25. Tip-to-pocket clearance 1.5 / 0.5 mm
  at 23 / 24. At 25 the tip bottoms out: 9.31 mm³ interference with the housing (0.5 mm of
  D-shaft), and the check fails.
- Flexed: plate `L_shaft` 25 moves the motor to -21; `L_rod` 90 moves the stalk, magnet and
  board 5 mm forward (`h_so` 7.9). Both reverted.
- Interference analysis (71 occurrences): 55 hits, the same intended press fits as 2026-12-10.

### Hardware for one J2 drive

| Qty | Part | Where | Status |
|-----|------|-------|--------|
| 2 | 6803 bearing (17 x 26 x 5) | eccentric lobes in the discs | as before |
| 61 | 6 mm steel ball | printed output race | as before |
| 54 | 3 x 16 mm steel dowel | 46 ring pins + 8 output pins | as before |
| 6 | M3 x 10 + 6 heat-set inserts | race cap to housing | as before |
| 6 | M3 heat-set inserts | upper arm to output flange | as before |
| 4 | M3 x 8 socket head | motor to motor plate (was: to housing) | as before |
| 1 | AS5600 breakout + diametric magnet | encoder (purchase wave 1, `docs/wiring.md` 8) | as before |
| 2 | **6802 bearing (15 x 24 x 5), 2RS or ZZ** | eccentric: back plate + output flange | **to buy** |
| 1 | **Ø4 mm steel rod, ≥ 100 mm** (silver steel / precision shaft), cut to 95 mm | stalk | **to buy** |
| 1 | **Diametric magnet Ø6 x 2.5 mm** (only if the breakout comes without one) | stalk end | **to buy?** |
| 3 | **M3 x 20 socket head** + 3 heat-set inserts | motor plate to housing | **to buy** (or C014) |
| 3 | **M3 x 12 socket head** + 3 heat-set inserts | can to motor plate | **to buy** (or C014) |
| 2 | **M2 x 5 self-tapping** | AS5600 board to standoffs | **to buy** (or C014) |
| - | Retaining compound / epoxy | stalk in flange, magnet on rod | **to buy** |

To buy for J2 (summary): 2x 6802, 1x Ø4 rod ≥ 100 mm, magnet if not supplied, 3x M3 x 20,
3x M3 x 12, 6x extra M3 inserts, 2x M2 x 5 self-tapping, retaining compound.

### Open points (verify before printing)
- Motor is C003 (2026-12-11): body 39.1 mm and shaft 24 mm measured. The shaft was measured
  to ±1 mm only: **check it with calipers before printing**. A 25 mm shaft bottoms out in
  the housing pocket by 0.5 mm (tip clearance is only 0.5 mm at 24). If it measures over
  24.3 mm, raise `L_shaft` in every J2 part to the measured value (the motor plate, gear hubs
  and eccentric rear end follow `z_mface`) and run `J2_DesignChecks`. Still open on C003: the
  centring boss (Ø22 x 2 mm assumed) and the D-flat length (13 mm needed).
- The motor's connector side: it sticks out ~5 mm from one face. Turn the motor so it faces
  -Y or +Y (towards open space), not +X (towards the can wall).
- AS5600 board size, hole positions and chip height: measure the bought board and update
  `w_pcb`, `pcb_hole_dx`, `pcb_hole_y`, `h_chip` in `Cycloid_J2_Can.ipt` and `Cycloid_J2_AS5600.ipt`.
- Test prints (print a fit-test ring first): the 6802 seats (Ø24 nominal) and journals
  (Ø15 nominal), the rod press fit (Ø3.9), the motor-gear D-bore, the gear's dog tabs.
- Module-1 teeth are near the limit of a 0.4 mm nozzle (tip 0.65 mm thick): print a gear
  pair first and check that it runs smoothly. Fallback: m 1.5, z 24 (same 36 mm centres).
- Spacer wall 0.9 mm (OD limited to the 6802's 17 mm abutment, so it can't rub the seal).
- Printed mass rises by ~222 cm³ (motor plate 101.7 + can 120.5 cm³, solid). Redo the
  `docs/mechanics.md` mass sums.
- The upper arm needs a Ø12.4 recess for the spigot.

## Concept model (placeholder, 2026-12-01)

![Concept, pose q2 = 45, q3 = -90, q5 = -45](Arm_Concept.png)

`Arm_Concept.iam`: what the finished arm could look like, to judge proportions and packaging.
Only the J2 drive is real (`Cycloid_J2.iam`); everything else is a block or cylinder sized
for what it will hold (NEMA 17 / pancake motor + drive, MG996R gripper). Not for printing.

- Pose it with the assembly user parameters `q1`-`q6` (deg; same sign convention as the
  skeleton: +q2/q3/q5 lift, +q1 turns counter-clockwise seen from above, +q4/q6 right-hand
  about the link axis). Each joint is a flush + axis mate + angle constraint.
- Parts (`Concept_*.ipt`) are each modelled in their own joint frame: origin on the joint
  axis at the drive's output face, X along the link. The next joint is the work plane
  `pl_Jn` + work axis `ax_Jn`. Link lengths `L2`, `x_j4`, `x_wc` are part parameters, not
  linked to `Arm_Skeleton.ipt`.
- Checked: all 21 constraints healthy; no interference at zero pose and three working poses.
  Fully folded poses (q2 = 90, q3 = -160; q3 = q5 = -120) collide, so those need joint limits.

What the concept shows (to feed back into `docs/mechanics.md`):
- **Shoulder height:** the Ø144 mm J2 drive needs the shoulder axis at ~160 mm, not the
  100 mm `L1` guess.
- **Tool length:** J6 drive + motor (~80 mm) plus the gripper put the grip point ~165 mm past
  the wrist centre, not 60 mm. Redoing the `docs/mechanics.md` sums with only the payload
  (at 0.165 m) and gripper (at ~0.12 m) moved gives minimum ratios of ~47 for J2 (45 chosen),
  ~22 for J3 (20 chosen) and ~20 for J5 (10 chosen). **Resolved by the requirements sign-off
  (2026-12-10):** the grip point is at most 150 mm from the wrist centre (`L_tool` = 150 mm in
  the skeleton), the wrist J4-J6 go to 20:1 (one design), and J2 45:1 / J3 20:1 are kept at a
  safety factor of ~1.9 until the M2 test measures the motor torque and drive efficiency.
  The concept parts are not updated: their tool still reaches ~165 mm.
- **Side offset:** drives mount on the side of each link, so the wrist centre sits ~71 mm to
  the side of the base axis at zero pose. Inverse kinematics must include this offset.

## Next
- [x] C003 measured (2026-12-11): body 39.1 mm, shaft 24 mm (±1 mm).
- [ ] Measure the C003 shaft with calipers, its centring boss and connector side, the bought AS5600 board and
  the 6802/6803 fits; print the fit tests and a gear pair; then print and test the J2 drive
  (load, backlash with the encoder, efficiency, pin seats).
- [ ] Shoulder bracket (housing to base) and upper-arm mount (Ø12.4 spigot recess), then
  place the drive in `Arm.iam`.
- [ ] Work points/axes at each joint in the skeleton, once a module needs to constrain to one.

## Tooling notes
Same Inventor MCP setup as `hardware/psu_cap/README.md` ("Tooling notes"). Additionally:
`Sketch.ConstraintStatus` 51713 = fully constrained, 51714 = under-constrained (checked on
Inventor 2027.1 against a free line).

Learned on the J2 redesign (2026-12-10, Inventor 2027.1):
- `DimensionOrientationEnum`: kHorizontalDim = 19201, kVerticalDim = 19202, kAlignedDim =
  19203. Read enums from the type library instead of guessing
  (`app._oleobj_.GetTypeInfo().GetContainingTypeLib()`). A wrong orientation gives
  `kDriverLostHealth` (11780) on the sketch's feature, not an error.
- `SketchLine.StartSketchPoint` / `EndSketchPoint` (and on equation curves and arcs) come back as
  untyped COM objects: wrap them as
  `Dispatch(obj._oleobj_.Invoke(obj._oleobj_.GetIDsOfNames("StartSketchPoint"), 0, DISPATCH_PROPERTYGET, 1))`.
- `AddAsTwoPointCenteredRectangle` + `centrePoint.Merge(projectedOrigin)` gives a fully
  constrained centred rectangle. `AddCoincident` between those two points fails.
- Call `doc.Update()` after building a sketch and before `ExtrudeFeatures.Add`, or Add fails
  (work-plane offsets set by expression are not applied until the update).
- A join extrude with a through-all extent ends in `kDriverLostHealth`: use a distance.
- `CircularPatternFeatures.Add` failed on several features. `CreateDefinition` + `ComputeType
  = kIdenticalCompute` (47361) + `AddByDefinition` works.
- Equation curves: inside trig functions a unitless `t` is in **degrees**, so linear terms need
  `t * PI / 180 ul`. An involute starting exactly at t = 0 (cusp on the base circle) gives a
  closed profile that will not extrude: start at t = 1 deg. `SetEquation` on a constrained
  curve does not move its constrained points cleanly: rebuild the sketch instead.
- `psi` is a unit (pounds per square inch), so it cannot be a parameter name.
- STL translator option `Resolution`: 0 = High (0.003 mm sag on r 11), 1 = Medium (0.009),
  2 = Low, 3 = very coarse, 4 = custom (the default). Set it through
  `Invoke(..., DISPATCH_PROPERTYPUT, 0, "Resolution", 0)` on the NameValueMap.
- `MeasureTools.GetMinimumDistance` returns a tuple `(distance_cm, context)`.
- A document opened only as a reference (not visible) cannot `Activate()`; edit it without
  activating.
