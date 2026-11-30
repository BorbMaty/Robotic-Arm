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
| `L_tool` | 60 mm | wrist centre to grip point |
| `q2`, `q3`, `q5` | 0 deg | pose angles for checking reach and clearance |

- Pose angles: `q2` is the upper arm from horizontal, `q3` the forearm relative to the upper
  arm, `q5` the tool relative to the forearm. Positive lifts the link (counter-clockwise seen
  from -Y). All zero = arm straight out horizontally, the worst case for gravity torque.
  These are layout angles only; the firmware's joint zero and limits come from homing and
  live in config files.
- The angle dimensions are `90 deg + q2`, `90 deg - q3`, `90 deg - q5`, measured against the
  vertical base line and two 10 mm construction lines that sit perpendicular to the upper arm
  and forearm. Why: an angle dimension between two collinear lines (0 or 180 deg) does not solve.
- Checked: zero pose gives elbow (130, 100), wrist (250, 100), tip (310, 100) mm; q2 = 45,
  q3 = -90 gives elbow (91.9, 191.9) mm as expected.

## J2 shoulder cycloid drive (45:1), modelled 2026-11-30

`Cycloid_J2.iam`: the drive on its own, in the joint frame (Z = joint axis, z = 0 at the
motor face / housing bottom). Housing, cap and output are modelled in place and grounded at
the origin; the other parts are grounded at the offsets below.

| Part | File | z range, mm | Print |
|------|------|-------------|-------|
| Housing: back plate, wall, 46 ring-pin seats, lower race half, NEMA 17 mount | `Cycloid_J2_Housing.ipt` | 0-24 | back plate down |
| Race cap: upper race half, 6x M3 | `Cycloid_J2_Cap.ipt` | 24-29 | top face down (groove up) |
| Output flange: inner race, 8 output-pin seats, 6x M3 inserts for the upper arm | `Cycloid_J2_Output.ipt` | 19-29 | either face down |
| Cycloid disc x2 (second one turned 180 deg) | `Cycloid_J2_Disc.ipt` | 7.5-12.5, 13.5-18.5 | flat |
| Double eccentric on the motor shaft | `Cycloid_J2_Eccentric.ipt` | 6.5-24 | collar down |
| Dowel 3 x 16 (placeholder for interference checks) | `Dowel_3x16.ipt` | - | buy |

Key parameters (each part repeats the ones it uses; change them in every file together,
as with the PSU cap): `N_pins` 46, `R_ring` 60, `R_pin` 1.5, `E_ecc` 0.9, `c_mesh` 0.15,
`R_out` 35, `n_out` 8, `R_ball` 62, `d_ball` 6, `z_ball` 24, `z_flange` 19, `R_house` 72.

Design notes:
- The disc's lobe profile is an equation curve (standard cycloid disc equations) in
  `sk_disc`, computed for a pin radius of `R_pin + c_mesh`. That offset gives 0.15 mm mesh
  clearance for print tolerance; with zero clearance the disc touches every pin.
- The housing wall clears the pins (`R_ring + R_pin + c_wall` = 61.7 mm), not just the lobes
  (which reach `R_ring + E_ecc` = 60.3 mm). The ring pins are held only by their 4 mm seats in
  the back plate: watch them for loosening on the prototype.
- Disc 2 is turned 180 deg: with 45 lobes that puts a valley at 180 deg, where the second
  eccentric lobe pushes it.
- Output bearing is printed: two race halves (housing + cap) and a groove in the flange,
  filled with 6 mm steel balls. Balls go in with the flange in place, then the cap goes on.
- Disc output holes are `d_outpin + 2 * E_ecc + c_fit` = 5.0 mm, so a 3 mm pin orbits inside.

Checks done:
- Interference analysis of `Cycloid_J2.iam`: only the intended press fits (pins in Ø2.95 seats).
- Every feature checked by its volume change against a hand calculation.
- Disc profile vs the analytic curve: 0.01 mm in CAD; 0.015 mm in the STL exported at "High"
  resolution. The default (Medium) STL export sags 0.077 mm, half the mesh clearance:
  always export the disc at High.
- All parts fit the 256 mm bed (largest: housing/cap, Ø144 mm).
- Sketch status: all fully constrained, except `sk_disc` and `sk_dowel`, which Inventor reports
  as under-constrained (equation curve; circle merged onto the projected origin). Their geometry
  follows the parameters (checked by changing `R_ring` and `d_collar`).

Hardware for one J2 drive (add to `docs/bom.md` when the purchases are frozen):

| Qty | Part | Where |
|-----|------|-------|
| 2 | 6803 bearing (17 x 26 x 5) | eccentric lobes in the discs |
| 61 | 6 mm steel ball | printed output race (full ring: 61 x 6 mm on a 389.6 mm circle) |
| 54 | 3 x 16 mm steel dowel | 46 ring pins + 8 output pins |
| 4 | M3 x 8 socket head | motor to housing, heads in the 3.5 mm counterbores |
| 6 | M3 x 10 + 6 heat-set inserts | race cap to housing |
| 6 | M3 heat-set inserts | upper arm to output flange |

## Next
- [ ] Measure the real motor shaft length (assumed 24 mm, so the eccentric ends flush) and
  the 6803 fit; print and test the J2 drive (load, backlash, efficiency, pin seats).
- [ ] Shoulder bracket (housing to base) and upper-arm mount, then place the drive in `Arm.iam`.
- [ ] Work points/axes at each joint in the skeleton, once a module needs to constrain to one.

## Tooling notes
Same Inventor MCP setup as `hardware/psu_cap/README.md` ("Tooling notes"). Additionally:
`Sketch.ConstraintStatus` 51713 = fully constrained, 51714 = under-constrained (checked on
Inventor 2027.1 against a free line).
