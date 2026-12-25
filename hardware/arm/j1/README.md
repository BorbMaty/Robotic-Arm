# J1 base drive, turntable and shoulder bracket (10:1), 2026-12-22

Common frame and Inventor notes: `../README.md`.

`J1.iam`. Sizing: `docs/mechanics.md`. Design draft, nothing printed yet. **Ø152 mm pedestal,
shoulder axis 161 mm above the table, about 1.35 kg**, of which ~0.32 kg turns. No spring.

## Layout and why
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

## Frame and files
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
| `Bracket`: shoulder bracket | 30 to 154 | 159 g | J2 side down |

Placeholders: `Nema17`, `AS5600`, `Magnet`, `Stalk`, `Brg6807`, `Brg6808`, `Brg6810`, `RingPin_5x18`,
`OutPin_4x22`.

Mass: 710 g printed (solid) + 280 g motor + ~230 g bearings + 48 g dowels + 8 g stalk + ~50 g screws and
inserts. Bearing and screw masses are typical values.

## Parameters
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
| `y_rib`, `d_J2pocket`, `x_corner` | -7, 8, 27 mm | bracket: front face of the thick upright, screw-head pockets, front corner |
| `z_mux`, `y_mux1`, `y_mux2` | 51, -23, -12 mm | insert holes for the multiplexer tray |
| `t_tile`, `c_table` | 6, 1 mm | tile thickness, motor back to the table |
| `q_in` (in `J1.iam`) | 0 deg | eccentric angle, turns the drive |

The iLogic rule `J1_DesignChecks` writes `chk_*` (`chk_fail` = 0 is a pass) and shows an error if a
clearance, the disc phase or the pin pressure is out of range.

## Base bearing: two 6810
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

## Cables
**The I2C multiplexer (PCA9548) sits on the turntable** (Mara, 2026-12-22). J1's own encoder stays in the
stand, so two thin cables cross J1 instead of five: one from the Pi up to the multiplexer, one from the
multiplexer back down to J1's encoder. Each has four wires (3.3 V, GND, SDA, SCL).

Assumed: 5 motor cables Ø4.5, 2 thin cables Ø5, 1 servo cable Ø4 = 131 mm2 in a 478 mm2 passage, 27 % full.
1. From the notch in the box's front wall (Y 40 to 76), down behind the pedestal, through the window beside it.
2. Tie them to the long bridge on the stand's floor (**fixed strain relief**). The J1 encoder cable ends here.
3. Bend up, over the encoder cap, half on each side of the stalk bar, up through the liner.
4. Bend towards the back of the bracket (at least 20 mm radius) into the slot in its base plate.
5. Tie them to the two slits at the end of the slot (**moving strain relief**). Leave 10 mm of slack.
6. The two thin cables turn from there to the multiplexer, right beside the slot.

Between the ties each cable is about 180 mm long and twists +-150 deg along it. That is fine for soft
stranded wire at low speed, but **tight for shielded alarm cable**: use thin, flexible cable through J1.
Feed the cables before crimping the connectors: a 4-pin JST-XH should fit past the bar, a 6-pin may not.

**Place for the multiplexer tray:** under the J2 can, on the bracket's -X side, with the board standing upright.
Free box in bracket coordinates: X -60 to -45, Y -70 to -28.5, Z 46 to 67, so 15 x 41 x 21 mm including
the tray's walls. Its flange (3 mm) screws to two M3 inserts in the side of the base plate (Y -23 and -12, Z 51).
The board is **not measured**, so the tray isn't drawn yet. If the board is too big, move the free box out in -X:
J3 passes 8.8 mm beside it at J2 = 190 deg.

## Shoulder bracket
- Holds J2v2 by its front face, 28 mm to the -Y side of the J1 axis; J2's motor points backwards.
  **J2's output face is 5 mm to the -Y side.**
- **Side offset 61 mm** (-5 mm + 21 mm J3 + 5 mm forearm plate + 40 mm J4 radius), confirmed by the wrist
  layout (`../wrist/README.md`). `config/arm.toml` has 71 mm, and 160 mm height against 161.1 mm here.
- **J2 range: -18 to +190 deg** at every J1 angle, for the J3 body and an assumed 64 mm wide, 8 mm thick upper
  arm. Below -18 deg that arm touches the bracket's base plate; J3 itself touches the housing at about -33 deg.
  Above 175 deg the soft limit applies. The forearm and wrist need their own limits.
- **Hard stops at +-169 deg:** a lug under the bracket meets the peg on the housing.

### Stiffening (2026-12-22)
The upright is now 21 mm thick instead of 12, which joins the two ribs into one solid ring around J2. The front corner of the
base plate is filled. All six J2v2 screws sit in Ø8 pockets, so the 12 mm grip and the M3x16 screws stay the same
and a straight hex key reaches every one. 39 g more.

Gripper sag from the bracket alone, arm level, 500 g, estimates 20 % heavy, 5 N push down:

| | Before | Now |
|---|---|---|
| Forward tilt | 0.66 mm | 0.46 mm |
| Side tilt | 0.62 mm | 0.32 mm |
| **Sum** | **1.27 mm** | **0.78 mm** |
| Sum if the plate rests on its whole ring instead of only at the screws | 1.06 mm | 0.64 mm |
| Sum with the earlier, larger loads (scaled) | 1.55 mm | 0.93 mm |

- **Loads** from the wrist layout: 42.5 N down, 6.28 N*m forward about the J2 axis, 2.30 N*m sideways about the mount
  face. The table above ("Base bearing") put J3 at 61 mm to the side; its body is really at -45 mm, so the
  side moment is smaller. The bearing load there stays on the safe side.
- **Method:** own voxel calculation, 1 mm cells, E = 2 000 MPa. Against a hand-calculated cantilever it gives 2.7 % too
  little bending and 0.5 % too little stress. Screw play and creep are not in it.
- **A second support at the back of J2 is not used:** the can has 1.5 mm of room above the housing and a thin wall.

| Load case | Highest stress | Tension across the layers | Highest pull on a turntable screw | Gripper moves |
|-----------|----------------|---------------------------|-----------------------------------|---------------|
| Working load | 3.6 MPa | 1.1 MPa | 156 N | 0.78 mm down |
| + 20 N down at the gripper | 7.1 MPa | 2.4 MPa | 322 N | 0.79 mm more |
| + 20 N sideways | 6.6 MPa | 1.4 MPa | 150 N | 1.12 mm sideways |

- **Layers:** printed J2 side down, so the layers lie in the upright. Assumed strength across layers 20 MPa (PETG,
  not tested): factor 8 in the worst case. A sharp corner can be locally higher than 1 mm cells show.
- **Turntable screws:** a M3 insert in PETG holds about 400 N (assumed, test it). That is a factor of 2.6 at the working
  load but only 1.2 in the 20 N downward bump. **This joint, not the plate, is now the weakest place.**
- **Pressure under the base plate:** about 9 MPa on the contact ring (6 screws at 400 N assumed, plus the tilt).

**For the Inventor stress analysis:** PETG E = 2 000 MPa, Poisson 0.38, density 1.27 g/cm3, yield 45 MPa (20 across the
layers). Fix the ring face at the bottom (z = 44.5). On the J2 mount face (y = -28), centred on the J2 axis: force 42.5 N in
-Z, moment 6.28 N*m about +Y, moment 2.30 N*m about -X. Bump cases: add 20 N in -Z with 6.2 N*m about +Y and
2.18 N*m about -X; or 20 N in +Y with 6.2 N*m about +Z.

## Base tile (`hardware/base`, done 2026-12-22)
- Opening 44.5 x 44.5 mm at X = 0, Y = -46 for the motor, which ends 1 mm above the table; 1.1 mm of room each side.
- 6x M4 on PCD 130, countersunk from below (M4x12, head flush).
- Still open there: the dummy's Ø150 J1 envelope should be Ø152. Optional: a lower cable notch, level with the stand's window.

## Assembly order
1. Inserts: hub 6 (M3), stand 6 (M3, top) + 6 (M4, bottom), motor gear 1 (M3), bracket 2 (M3, multiplexer tray).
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

## Bought parts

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
| 15 + 6 | M3 inserts + M4 inserts (Ø5.6 hole) | see step 1 |

## Checks (2026-12-22)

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
| J3 / upper arm (round end Ø84) to box lid, J1 +-150 deg, J2 -18 to 175 deg | 10.6 / 7.7 mm |
| J3 to bracket at J2 -18 to 190 deg / J3 to J2 | 18.5 / 16.5 mm |
| Upper arm (assumed) to bracket, J2 -18 to 190 deg | 1.7 mm at -18, else 2.0 mm |
| Multiplexer box to J2 can / J3 / upper arm / J1 housing | 1.4 / 8.8 / 4.5 / 9.7 mm |
| Tipping, J1 real / config values: heavy | 2.84 / 2.60; with 5 N push 1.99 / 1.86 |
| Tipping, J1 real / config values: expected | 3.21 / 2.78; with 5 N push 2.14 / 1.86 |
| Flex: shaft 18.5 and 20.5, larger motor, higher board | no overlap, rule passes |
| Flex: 6 output pins, Ø37 double-D, thick motor plate, short stalk | rule fails, as it should |
| Bed | largest part Ø152 mm, tallest 124 mm |

The motor shaft doesn't turn with its gear in the model, so that overlap is ignored; the gap is set by the
same 0.1 mm bore clearance as in J2v2 and J3.

## Open points
- Fit tests: 6810 / 6808 / 6807 seats, dowel seats, D-bore, gear pair.
- The J2 can clears the housing by only 1.5 mm: check it with the printed parts, and raise `c_J2` if needed.
- Bracket: pull-out test of an M3 insert, stress analysis in Inventor, and the tray once the multiplexer is measured.
- The bracket leaves 2 mm to the upper arm plate, so nothing on that plate may stick out towards J2.
- Cable diameters, the feel of the twisted bundle and the connectors' fit are not tested.
- The 1:1 gears and a 1.7 N*m stop load were not checked against a fall or a crash.
- `sk_disc` and both `sk_toothspace` sketches are not fully constrained (equation curves); all others are.
- Not done: cables and screws in the model, STL export, slicing, placing in `Arm.iam`.
