# J3 elbow drive (30:1), 2026-12-22

Common frame and Inventor notes: `../README.md`.

`J3.iam`, on the J2v2 pattern. Sizing: `docs/mechanics.md`. Design draft, nothing printed yet.
**Front Ø77 mm, offset rear can Ø72 mm, 104.8 mm long, about 0.61 kg** with solid prints
(budget 0.60, maximum 0.75). No spring and no provision for one.

Different from J2v2:
- The rear can is not centred on the joint. Its centre sits 20.4 mm towards the motor, which is the
  smallest circle around motor and board. A centred can would be Ø110 mm.
- Lighter bearings: 6809 / 6802 / 6800 instead of 6810 / 6803 / 6801. Reusing the J2v2 sizes would
  add about 28 g of bearings (estimate) and larger seats.
- 7 mm discs instead of 5 mm, to lower the contact pressure.

## Frame and files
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

## Parameters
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

## Design notes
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

## Links, sides and cables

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

## Assembly order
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

## Bought parts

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

## Checks (2026-12-22)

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

## Open points
- Disc contact is 14 % below J2's while holding, not more. The next step (3 mm pins, 1.75 mm
  eccentricity) would gain a few MPa and cost about 12 g of steel plus a redesign of the eccentric.
- Fit tests first: 6809 / 6802 / 6800 seats, 5 and 4 mm dowel seats, D-bore, gear pair.
- The housing's 6809 barrel wall is 2.5 mm and the can wall 1.2 mm: three perimeters at least, no gaps.
- Hole spacing of the C004 (31 mm) and which board edge has the solder pads are not measured.
- The motor runs in a closed PETG can: check its temperature.
- `sk_disc` and both `sk_toothspace` sketches are not fully constrained (equation curves); all others are.
- Not done: screws and wires in the model, stress simulation, STL export, slicing, upper arm, forearm,
  J4, shoulder bracket (it could reach into the 16.5 mm between the cans), placing in `Arm.iam`.
