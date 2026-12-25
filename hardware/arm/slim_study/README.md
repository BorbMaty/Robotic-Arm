# Slim arm layout study, 2026-12-22

> **Replaced 2026-12-25 by the UR-type arm** (`hardware/arm/ur/`). Kept as reference. `slim_loads.py` and `j5_options.py` need the `robotic_arm` package
> of commit `ef03561`: the present one calculates the new arm.

UR3-like alternative to today's arm. **Space and load study with envelope shapes, not a drive design.** Nothing here
changes `j1/`, `j2/`, `j3/`, `wrist/` or `base/`; Mara decides on a switch. Number sources: CAD = this model, calc = the scripts,
est = estimate or typical value. Motor torques (0.25 / 0.08 N*m) and efficiencies are assumed, not measured.

![same camera, scale and colours](img/compare_fair_iso.png)

Slim arm (J5 variant A) in front, today's arm behind, each beside a 66 x 115 mm can. Today's arm is shown without its J1-J3 cables.
Other views: `compare_fair_top`; `compare_*` (first slim version, straight and bent); `j5_*` (J5 variants); `slim_inside`
(covers off: motors black, gears ivory, bearings grey, cables orange, sensors blue).

## Result
- **J2 gate: Ø85 mm passes, with the same reserve as today's Ø110 J2.** Ø80 fails on contact pressure.
- **Width 151 mm (variant A) or 165 mm (J5 on the side) instead of 227 mm (CAD).** The drives get thinner, not shorter. Most of the width comes
  from the layout: the forearm grows sideways out of the J3 can, so forearm, J2 and J3 share the space over the base axis.
- **J5 no longer has to stick out:** variant A reaches 16.5 mm past the forearm tube instead of 63 mm, for 34 mm more forearm.

## Layouts compared (`layouts.py`; estimated masses, eta 0.70, 500 g)

| Layout | Reach, mm | J2 needs, N*m | J3 needs, N*m | Width | Software |
|---|---|---|---|---|---|
| Today | 310 | 4.5 | 1.6 | 227 (CAD) | as is |
| Slim drives in today's arrangement | 310 | 4.5 | 1.6 | hardly changes: J2 is as long as before | as is |
| **a: spherical wrist, forearm out of the J3 can** | 347 | 5.2 | 3.0 | **165 (CAD)** | as is, new numbers in `arm.toml` |
| b: UR3 offset wrist, three similar joints | 357 | 5.6 | 3.0 | about 170 (est) | new inverse kinematics |

**a** is modelled: less torque than b, side offset 0, and the closed-form solution keeps working (`kinematics.py` with the new lengths:
forward and inverse agree on about 550 random poses for each forearm length). b would look more like a UR3 at the wrist.

## Joints (diameters include the cable guard; bumps are sensor pockets)

| Joint | Today: Ø x length, mm | Slim: Ø x length, mm | Slim gearbox | Ratio |
|---|---|---|---|---|
| J1 | 152 x about 110 | **100** x 123, foot 150 | cycloid, motor on the axis | 11 |
| J2 | 110 x 110, cable loop outside | **85** x 127, bump to radius 43.5 | planetary 18/15/48 + 18-lobe cycloid | 66 |
| J3 | 77 x 105, cable loop outside | **72** x 109, bump to radius 41.5 | two planetary stages 12/30/72 + 12/24/60 | 42 |
| J4 | 64, guard 102, x 86 | **64**, collar 72, x 90, bump to radius 41.5 | two planetary stages 12/18/48 | 25 |
| J5 | 64 x 42 + motor and belt | see below | see below | 25 / 29.75 |
| J6 | as in `wrist/` | 42 x 31 + motor | flat planetary | 5 |

| Holding, 500 g, arm level (calc); SF at 0.70 / 0.60 / 0.54 | Today | Slim, J5 on the side | Slim, variant A |
|---|---|---|---|
| J2 needs, N*m | 4.43 | 5.00 | 5.16 |
| **J2 SF** | 2.37 / 2.03 / 1.83 | **2.31 / 1.98 / 1.78** | **2.24 / 1.92 / 1.73** |
| J2 SF, all masses +20 % | - | 2.06 / 1.77 / 1.59 | 2.00 / 1.71 / 1.54 |
| J3 needs, N*m | 1.62 | 2.87 | 3.09 |
| **J3 SF** | 3.24 / 2.78 / 2.50 | **2.19 / 1.88 / 1.69** | **2.04 / 1.75 / 1.57** |
| J3 SF, all masses +20 % | - | 2.00 / 1.71 / 1.54 | 1.85 / 1.59 / 1.43 |
| J4 SF (needs 0.57) | - | 2.44 / 2.09 / 1.88 | same |
| Reach from the base axis, mm | 310 | 347 | 381 |
| Tipping, still / pushed 5 N | 2.78 / 1.86 | 2.71 / 1.81 | 2.44 / 1.60 |
| Mass without base box and payload | about 4.4 kg (est) | about 4.1 kg | about 4.0 kg |
| Width / height, arm level (CAD), mm | 227 / 218 | 165 / 214 | 151 / 214 |

Shoulder height 171 mm (today 161). J1 still needs a ramp for every stop (SF 0.79 in a sudden stop, today 0.65).
Speed without ramp, J1..J6: 49, 8, 13, 22, 18, 108 deg/s (today 54, 9, 18, 54, 18, 108).
Bearings / dowels: about 25 / 70 for six joints; today 21 / 73 for J1-J4 alone.

## J2 gate (`gate.py`)
Load used: 5.22 N*m (first estimate, above both variants in the table).

| J2 | Slim Ø85, 66:1 | Today Ø110, same formulas |
|---|---|---|
| Lobe contact at the motor limit | 66 MPa | 67 MPa |
| Lobe contact at the needed torque | 45 MPa | about 44 MPa |
| Output-pin seats at the motor limit (limit 33) | 30 MPa | 31 MPa |
| Force on a ring pin / radial load on a disc bearing | 53 N / 252 N | 44 N / - |

- **Ø80:** 71 MPa at 66:1. 59:1 gives 68 MPa but only SF 1.97. **Ø85 is the smallest step tried that passes** (steps of 5 mm).
- The contact pressure is around PETG's yield, exactly as in today's J2. The open question about disc wear is the same.
- 66:1 needs the 6811 output bearing: with a 6810 the pin seats reach 34 MPa.
- **All-planetary J2** (5 x 4 x 4 = 80:1) also fits: SF 2.68, 42 MPa contact, but three stages of tooth play. Backup if the discs wear.
- **J3:** a 37:1 cycloid in Ø72 works too (SF 2.15, 62 MPa). The planetary has 40 MPa and fewer parts, so it is chosen.

## J5: how to stop it sticking out (`j5_options.py`)

![top view, variant A above, present version below](img/j5_both_top.png)

| | Present: motor on the J5 axis | **A: motor across, belt (modelled)** | B: flat motor on the side (calculated only) |
|---|---|---|---|
| Past the forearm tube (Ø64), motor / other side | 63 / 8 mm | **16.5 / 8 mm** | about 41 / 8 mm |
| Elbow to wrist centre / reach | 157 / 347 mm | 191 / 381 mm | 161 / 351 mm |
| Motor J5 / J4 | NEMA 14 / C005 | NEMA 14 / C005 | C005 / NEMA 14 |
| Gearbox | 5 x 5 = 25:1 | belt 16:68 + planetary 12/30/72 = 29.75:1 | 6 x 5 = 30:1 |
| Mass of the J5 group | 0.42 kg | 0.36 kg | 0.33 kg (est) |
| J5 SF at 0.71 N*m, eta 0.70 / 0.60 | 1.97 / 1.69 | **2.35 / 2.01** | 2.37 / 2.03 |
| J2 SF, eta 0.70 / 0.60 | 2.31 / 1.98 | 2.24 / 1.92 | 2.38 / 2.04 |
| J3 SF, eta 0.70 / 0.60 | 2.19 / 1.88 | 2.04 / 1.75 | 2.25 / 1.93 |
| J5 range (CAD) | +-100 deg | +-100 deg | not modelled, +-100 expected |

- **Why a NEMA 14 and not the C005 lying across:** it is 35 mm wide instead of 42.3. With the C005 the forearm would grow by 43 mm instead of 34,
  and J3 would drop to 1.96.
- **No free space for the motor today:** the space behind the wrist is needed for the J6 motor to swing (26 mm radius). That is why A gets longer.
- **Belt:** closed GT2, 180 mm (90 teeth), 6 mm wide, pulleys 16 and 68, centre distance 45 mm. 137 deg of wrap on the small pulley, 16 N pull. There is only
  1.25 mm between motor and J6 swing, so tensioning needs a slot towards the J4 side and 1 to 2 mm more length. Not modelled.
- **Cables in A:** the flat ribbon leaves J4's hollow middle, passes the motor on the free side (24 mm of space) and goes into the same spiral at J5.
- **J3 was the weak point of A** at 36:1. With 42:1 it has 2.38 / 2.04, see below. The J3 values in the tables above are still for 36:1.

## Settled 2026-12-22: J3 at 42:1 (`j3_gears.py`, `Slim_J3_Check.iam`)
**It fits in Ø72 with real teeth**, in the same length and with the same motor and bearings as the 36:1 version.

| | Stage 1 | Stage 2 |
|---|---|---|
| Teeth sun / planet / ring, module | 12 / 30 / 72, 0.85 | 12 / 24 / 60, 1.0 |
| Face width | 6.5 mm | 15 mm |
| Root stress sun / planet at the motor limit | 20 / 14 MPa | 37 / 32 MPa |
| Contact / pin seat (limit 33) | 31 / 29 MPa | 45 / 27 MPa |
| Ring rim inside the 2 mm shell | 2.5 mm | 2.9 mm |

- The 7:1 stage goes first: in the last stage the thicker module 1 teeth carry the load. Values are for efficiency 0.88 per stage, two of three planets carrying
  and the whole load at the tooth tip. When only holding the arm they are 38 % of this.
- **No undercut:** at 25 deg the limit is 10.1 teeth. A profile shift of 0.15 thickens the sun root; without it the root stress was 47 MPa, around PETG's yield.
- The pin seats are 14 mm deep (12 mm gave 34 MPa). Sun tooth tips are only 0.33 and 0.41 mm wide: 0.2 mm nozzle.
- Mesh in CAD: 30 positions over 4 output teeth and more, no interference. Controls: stage 2 planet turned 0.9 deg and stage 1 planet 1.5 deg clash.

| Variant A, J3 needs 3.09 N*m | 0.70 / 0.60 / 0.54 | Masses +20 % |
|---|---|---|
| 36:1 | 2.04 / 1.75 / 1.57 | 1.85 / 1.59 / 1.43 |
| **42:1** | **2.38 / 2.04 / 1.84** | **2.16 / 1.85 / 1.67** |
| 49:1 (7 x 7), also fits, not chosen | 2.78 / 2.38 / 2.14 | 2.52 / 2.16 / 1.95 |

49:1 loads the last sun more and drops J3 to 11 deg/s without a ramp (42:1: 12.9).

## Settled 2026-12-22: encoders and backlash at J1-J3 (`accuracy.py`)
All values +- at the grip point, 381 mm reach. The clearances behind them are the fits of the finished J1-J3 designs
(disc profile 0.15 mm, output holes 0.2 mm, teeth 0.1 mm). Real prints can be tighter or looser; the first test prints decide.

| Encoder reading (calc from assumed play) | J1 | J2 | J3 | Together |
|---|---|---|---|---|
| a gear pair, read from any direction | 1.7 mm | 1.4 mm | 1.2 mm | 2.5 mm |
| **a gear pair, always read from the same side** | **0.7** | **0.5** | **0.5** | **1.0** |
| b magnet on the joint axis | not possible | 0.5, with a strap around the link | not possible | - |
| c clamped GT2 strip | not possible | 0.6 | 0.6 | - |
| d gear 5 mm larger, any direction | 1.4 | 1.2 | 1.0 | 2.1 |

| Gearbox play | J1 | J2 | J3 | Together |
|---|---|---|---|---|
| Load changes side | 4.2 mm | 4.1 mm | 3.8 mm | 7.0 mm |
| Load stays on one side (10 % left, assumed) | 0.4 | 0.4 | 0.4 | 0.7 |

- **What the encoder error does:** it shifts the start position, once, for the whole session, and it sets how finely the arrival check can see. Between those two
  the motor steps count, so it does not grow during a move.
- **What gearbox play does:** the grip point can move freely by that much, whatever the encoder says. The encoder sits on the output, so it sees the play after
  a move and the Pi can correct it, but it can't hold the arm against a push.
- **Budget J1-J3: about +-1.2 mm** when every joint always arrives from the same side. **If J1 is pushed through its play: +-4.4 mm**, over the target.
  J1 has no gravity to hold it, so it needs tighter discs than 0.15 mm: a third of the play brings it to about +-1.5 mm. The wrist comes on top.
- **Gravity helps the gearbox, not the encoder pinion** (nothing loads that one). It fails at **J1** (vertical axis), at J2 within +-4 deg and J3 within +-7 deg of
  their balance point, and when the tool is pushed up harder than the arm hangs down.
- **b:** the motor fills the axis on one side, the output on the other. A fixed pin would have to pass through the motor or through the turning stages.
  Only an outside strap around the link would work, and only J2 has the 42 deg of free angle for it.
- **c:** the clamp runs into the pulley at about +-85 to 90 deg; +-110 to +-150 is needed. It also is no better than a gear pair read from one side.

**Recommendation: keep the gear pair and always arrive from the same side.** At power-on each joint moves about 1 deg in its plus direction before the encoder is read;
J1 ends every move from the same side. A table per joint removes the repeatable part (gear run-out, sensor curve). No extra parts. This needs a change in the
Pi software. If a print test shows more than 0.1 deg left, use the strap at J2.

## Cables
Flat ribbon of single silicone wires, 28 AWG, 1.3 mm (est). At J1 to J4 it lies in a closed ring chamber beside the output,
makes one U-turn and rolls along when the joint turns. **No hollow joint is needed, and nothing hangs outside at J1 to J5.**

| Joint | Wires | Layers | Room / needed for a 6.5 mm bend, mm | Range the chamber allows (calc) |
|---|---|---|---|---|
| J1 | 33 | 3 | 25 / 20.8 | +-150 deg |
| J2 | 25 | 2 | 19.5 / 18.2 | 220 deg |
| J3 | 21 | 2 | 19 / 18.2 | +-115 deg |
| J4 | 19 | 2 | 19 / 18.2 | +-90 deg |
| J5 | 13 | 2 | flat spiral on the open side | +-100 deg |
| J6 | 5 (servo) | - | short open loop to the gripper, **not modelled** | about +-150 deg |

- **Multiplexers:** one on the turret, the second as a bare board beside the J4 motor, not after J4. It then serves J3 to J6; J5 and J6 share
  3.3 V and GND, so J4 carries 19 wires. A normal module with pins does not fit there.
- Not modelled: connectors (space seen in the hollow upper link and behind the J3 cap), clamps, motor leads of J5.
- The ribbons are drawn in one position. Their movement is only calculated, unlike the J4 channel in `../j4/`.

## Ranges and checks (CAD)
- Both variants straight: no interference. Controls that must clash do: J5 at 110 deg (650 mm3), J3 at 125 deg (70 mm3).
- **J3 +-120 deg by shape, +-115 deg by cable.** With the upper arm level the forearm hits the pedestal from 75 to 90 deg downwards, depending on the
  wrist. Today the forearm passes beside it. The software needs its collision check.
- **Tool straight down, 30 mm above the table, distance from the base axis:** present version 130 to 240 mm, A 160 to 265 mm (checked every 10 / 15 mm; the
  closest step needs J3 beyond 115 deg).
- Flexed: motor lengths +-1 mm and upper arm 110 mm stay clean. Forearm 152 mm and upper arm 75 mm clash, and `chk_swing` / `chk_J2J3` go negative.
- Tight: J6 cradle to fork 0.3 to 0.5 mm (needs 1 mm), J6 cradle to the J5 motor in A 1.3 mm, J2 to J3 7 mm when folded.
- Not checked: base box, poses between the steps, held objects.

## To buy for the slim arm, variant A (quantities only; check the inventory first)

| Qty | Part | Where |
|---|---|---|
| 2 / 2 / 2 / 2 / 1 / 2 | 6810 / 6811 / 6809 / 6808 / 6806 / 6804 bearing | outputs J1 / J2 / J3 / J4 / J5 / J6 (J5 on the side: 2x 6806) |
| 5 | 6803 bearing | discs J1 and J2, J2 centre wall |
| 3 | 6801 bearing | eccentric ends |
| 5 | 6800 bearing | encoder gears J1-J4, J5 idler |
| about 41 | Ø5 dowel, 15 to 30 mm | ring and output pins, J3 planets (3x 5 x 30) |
| about 26 | Ø4 dowel, 10 to 22 mm | J1 output pins, planets |
| 2 | NEMA 14, 35 x 35 x 26 mm, shaft at least 21 mm, usable torque at least 0.08 N*m | J5 and J6 (one more than today) |
| 1 | closed GT2 belt, 180 mm, 6 mm wide | J5, variant A only |
| 1 | PCA9548 board, thin, without pins | forearm |
| about 45 m | silicone wire 28 AWG | six joints (est) |
| 15 to 25 per joint | M3 screws and inserts | est |

One C004 is left over. The Ø4 stalks are no longer needed.

## What is lost, and risks
- **Encoders at J1 to J3 are no longer on the axis.** They get a gear pair like J4: see the accuracy budget above:
  about +-1.2 mm for J1-J3 when always arriving from one side.
- J3 has less reserve and less range. J4 turns slower.
- The finished J1, J2 and J3 designs would be redrawn. From J4 the first planetary stage (18/15/48) can be reused, in J2.
- Every motor sits in a mostly closed PETG can; heat is not calculated.
- No joint is detailed: fixing, assembly order and splitting of the hollow parts for printing are open.

**Test before a switch:** 1. the J2 stage in Ø85 with a weight on a lever, 2. one cable chamber turned a few thousand times.

## Files
- `Slim_Params.ipt`: shared sizes and `chk_*` values; `Slim_J5A_Params.ipt`: the same for variant A. No alarm rule yet. Cable paths and some small
  details are plain numbers.
- `Slim_Arm.iam`: `q1` to `q6`, lift positive. Design views **`J5_side`** and **`J5_inside`** switch the J5 variant; both sets of parts are always in the file,
  so check interference per variant.
- `Slim_Compare.iam`, `Slim_Variants.iam`: display scenes only, parts placed by hand.
- `layouts.py`, `gate.py`, `slim_loads.py`, `j5_options.py`: `uv run python hardware/arm/slim_study/<name>.py`. `cad_masses*.json`: volumes and centres from CAD.
