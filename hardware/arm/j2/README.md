# J2v2 shoulder drive (60:1), 2026-12-22

Common frame and Inventor notes: `../README.md`.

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

## Frame and files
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

## Parameters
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

## Design notes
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

## Assembly order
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

## Bought parts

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

## Checks (2026-12-22)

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

## Open points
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
