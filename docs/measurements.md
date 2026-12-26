# Measurement guide

Everything to measure before the sizing in `docs/mechanics.md` is redone and more parts are
printed. Fill in the **Measured** column, or send the values by ID ("W1 = 285").
Values already known are listed at the end: don't measure those again.

## Why weights come first

The shoulder (J2) carries everything after it. A finished J2-style drive weighs about 1.25 kg
if printed solid (`docs/assembly/j2/`), but the sizing assumes only 0.45 kg for the elbow drive.
If the elbow really weighs 1.25 kg, the J2 safety factor drops from 1.93 to about 1.5, before
the wrist drives get heavier too. Weight counts more the further out it sits: 100 g extra at
the wrist costs J2 about twice as much as 100 g at the elbow.

## Tools and rules

- **Kitchen scale**, 1 g steps. For parts under ~20 g, weigh several together and divide.
- **Calipers**, 0.1 mm or better. Close them and set zero first (zero checked 2026-12-22: 0.0).
- **Tape measure** for cables and the desk. **Multimeter** for E1 only.
- Take each caliper reading 3 times and write the middle one. Write mm and g.
- Mains cord **unplugged** for anything on the PSU or inlet, and wait 1 min after unplugging.
- "Assumed" is what the design uses now. A different value is useful, not a mistake.

## 1. Weights (do these first)

| ID | What | How | Assumed | Measured |
|----|------|-----|---------|----------|
| W1 | Motor C004 (J3, J4) | one motor, no cable | ~300 g | 218 g |
| W2 | Motor C005 (pancake, J5) | no cable | part of the 250 g J5 budget | 129 g |
| W3 | One 1 m stepper cable | whole cable, both plugs | not counted | |
| W4 | One AS5600 board + magnet | weigh all 6, divide by 6 | not counted | |
| W5 | PSU (C001) | disconnected | 800 g | |
| W6 | Electronics together: Pi 4, both Unos with shields, drivers and heatsinks, XL4015, multiplexer, fan, inlet | all in one bag | 550 g incl. wiring | |
| W7 | Heaviest object the arm should lift | the real object | 500 g max | |

## 2. Motors (C003, C004, C005)

Stand the motor on its back, shaft up. The **mounting face** is the flat front with the 4 screw
holes. The **boss** is the round raised ring around the shaft.

| ID | What | Assumed (C003) | C003 | C004 | C005 |
|----|------|----------------|------|------|------|
| M1 | Shaft length: mounting face to shaft tip (depth rod of the calipers) | 24 mm | **19.5 mm** (58.6 - 39.1, calipers, 2026-12-22) | 20.1 mm (53.2 - 33.1; both motors 53.2 long) | 22.3 mm (44.5 - 22.2) |
| M2 | Shaft diameter, on the round part | 5 mm | 4.8 mm; design for 5.0 (standard) until a fit test decides | 4.8 mm; design for 5.0, as C003 | 4.8 mm; design for 5.0, as C003 |
| M3 | Shaft across the flat (flat to the opposite side) | 4.5 mm | 4.4 mm | 4.4 mm | 4.3 mm |
| M4 | Length of the flat, from the tip | at least 13 mm | 19.8 mm, likely measured to the face; only 17.6 mm of shaft stands above the boss | the whole shaft (18.4 mm above the boss) | the whole shaft (20.1 mm above the boss) |
| M5 | Boss diameter | 22 mm | 22 mm | 21.8 mm | 21.7 mm |
| M6 | Boss height above the face | 2 mm | 1.9 mm (41.0 - 39.1) | 1.7 mm (34.8 - 33.1) | 2.2 mm (24.4 - 22.2) |
| M7 | Body width (square side) | 42.3 mm | | | 42.1 mm |
| M8 | Screw hole spacing, centre to centre along one side | 31 mm | 31 mm (28.4 inner, 34.3 outer edges: mean 31.35, standard is 31) | | |
| M9 | Screw hole depth | - | 4.5 mm | 5.3 mm | ~4 mm |
| M10 | How far the plug socket sticks out of the side | 5 mm | | | |

- **M8:** measure from the left edge of one hole to the left edge of the next. That equals
  centre to centre.
- **M1 on C003 is 19.5 mm, not the 24 mm read off a ruler on 2026-12-11.** Total length minus
  body length. The J2 design must use 19.5: check that the motor gear still grips enough shaft.
- **M4 on C003** below 13 mm means the motor gear needs a change.

## 3. Encoder board and magnet (AS5600)

Look at the side with the chip, plug pins at the bottom. One board is enough if all 6 look the same.

| ID | What | Assumed | Measured |
|----|------|---------|----------|
| A1 | Board width x height | 23 x 23 mm | 23.3 x 22.3 mm |
| A2 | Board thickness | 1.6 mm | 1.4 mm |
| A3 | Top of the chip above the board | 1.5 mm | 1.6 mm (3.0 with the board, minus 1.4) |
| A4 | Hole spacing, left-right | 18 mm | 16 mm both ways (inner edges 12.2 / 12.4, outer 19.8 / 19.7) |
| A5 | Chip centre to the hole line, up-down | 9 mm | 8 mm (chip centred, holes 16 mm apart) |
| A6 | Hole diameter | fits M2 | ~3.7 mm from the same readings, so M3 screws |
| A7 | Is the chip in the exact centre of the board? If not, offset left-right and up-down | centred | centred, by eye |
| A8 | Height of pins or connector, and on which side | - | none: the pins are not soldered on. Solder the wires straight to the board, at most 2.7 mm high at the back |
| A9 | Magnet diameter x thickness | 6 x 2.5 mm | 3.7 x 1.9 mm (probably 4 x 2 nominal) |

A3 and A9 set the magnet-to-chip gap. The magnets on hand are smaller than assumed, so their field
fades faster: plan a **1.0 mm** gap instead of 1.5. The chip needs 30-90 mT (AS5600 datasheet).
Estimate for a neodymium magnet (Br 1.0-1.2 T): ~70-84 mT at 1 mm from the magnet, ~29-34 mT at
2 mm, and the sensing element sits a little below the chip's surface. Check on the bench: the
AS5600 reports a magnet that is too weak or too strong.

## 4. Electronics in the base

| ID | What | Assumed | Measured |
|----|------|---------|----------|
| B1 | Uno + shield + drivers + heatsinks: bottom of the Uno board to the highest point | 45 mm | 34.4 mm (Mara, 2026-12-24) |
| B2 | XL4015: length x width x height, hole spacing, hole diameter | 66 x 39 mm (slim box) | 60.1 x 36.8 x 13 mm, holes 50.2 x 27.4 mm (Mara, 2026-12-24); hole diameter not measured |
| B3 | Multiplexer (PCA9548): length x width x height, hole spacing | no mount yet | |
| B4 | Fan C006: width, thickness, hole spacing | 40 mm, 10 mm, 32 mm | 10 mm thick, holes 32 mm apart, label DB4010L24H (Mara, 2026-12-24) |
| B5 | USB-B plugs (Uno end): straight or angled? If angled, which way? | angled | |
| B6 | USB-B plug: how far it sticks out of the Uno, up to where the cable can bend | 38 mm | 32 mm (Mara, 2026-12-24) |
| B7 | Pi with its USB plugs and USB-C power plug in: total length x width x height | - | |

## 5. Cables and space

| ID | What | Why | Measured |
|----|------|-----|----------|
| C1 | 1 m stepper cables: real length, wire count, plug type at each end | must fit the wrist motors | |
| C2 | Largest plug on those cables: width x height | the J2 cable slot is 8 x 14 mm | |
| C3 | Thickness of one stepper cable (its bundle of wires) | motor and encoder cables share one route | |
| C4 | Free desk area: width x depth, and free height above | base is 435 x 285 mm; the arm reaches ~41 cm around J1 | 1200 x 600 mm, height adjustable 700-1300 mm; planned as empty for now (Mara, 2026-12-24). The arm starts on the floor, in the simulation and for real. Free height above: not given |
| C5 | Size of the W7 object where the gripper holds it | gripper opening | thickest object: 78 mm (Mara, 2026-12-24) |

## 6. Screws (C014)

Sort by thread, then length without the head (countersunk: with the head). Only these matter:

| ID | Screw | Needed (J2 + base) | On hand |
|----|-------|--------------------|---------|
| S1 | M3 x 8 | 4 | |
| S2 | M3 x 10 | 6 + 2 | |
| S3 | M3 x 12 | 3 + 6 | |
| S4 | M3 x 16 | 8 | |
| S5 | M3 x 20 | 3 | |
| S6 | M4 x 12 | 4 | |
| S7 | M3 nuts | 16 | |
| S8 | Self-tapping: M3 x 8 / M3 x 10 / M2.5 x 6 / M2 x 5 | 8 / 8 / 4 / 2 | |

The thread's outer diameter tells the size: about 2.9 mm = M3, about 3.9 mm = M4.

## 7. Read, don't measure

| ID | What | Expected | Value |
|----|------|----------|-------|
| E1 | AS5600 board, unpowered: resistance SDA to VCC and SCL to VCC | up to 10 kohm; none or higher means adding 4.7 kohm | |
| E2 | A4988 sense resistors, marking on the two small parts by the chip | R100, R068 or R050 | |
| E3 | Voltage printed on the shield's large capacitor | 35 V or more; 25 V must be replaced | |
| E4 | Rating of the fuse in the inlet drawer | T4A to T5A, 250 V | |
| E5 | Input current at 230 V on the PSU label | ~4 A | |

## 8. Printed parts: weight from the slicer

No printing needed. Load each STL, choose PETG and the walls and infill you will really use,
slice, and read the grams. If an STL is missing, export it from Inventor.

| ID | Part | Solid | Slicer |
|----|------|-------|--------|
| P1 | J2 Housing | 212 g | |
| P2 | J2 Cap | 22 g | |
| P3 | J2 Output | 142 g | |
| P4 | J2 Disc, one (two needed) | 64 g | |
| P5 | J2 Eccentric + Spacer + both gears | ~28 g | |
| P6 | J2 MotorPlate | 129 g | |
| P7 | J2 Can | 153 g | |
| P8 | Base: all five parts together | ~1350 g (tipping check used 560 g) | |

Infill and walls used: ______

## 9. Parts not bought yet

Write down the shop or datasheet value before ordering, then weigh the part when it arrives.

| ID | Part | Note down | Assumed |
|----|------|-----------|---------|
| N1 | Wrist motors (J5, J6, maybe J4) | weight, body length, shaft diameter and length, holding torque, rated current | at least 0.08 N*m usable |
| N2 | MG996R servo | weight, body size, hole spacing | 55 g |
| N3 | 6-core encoder cable | outer diameter, weight per metre | not counted |
| N4 | 6802, 6803 and 608 bearings | inner x outer x width, weight | 15x24x5, 17x26x5, 8x22x7 mm |
| N5 | Base bearing | inner x outer x height, weight, load rating | not chosen |

## 10. What can't be known before building

- **Drive efficiency (0.7 assumed), backlash and heat in the closed can.** These need a real
  drive. That is the purpose of the J2 prototype (`docs/roadmap.md`, M2): build that one
  drive, test it, and only then the other joints.
- **Motor torque (0.25 N*m assumed).** The M1 drum test was skipped on 2026-12-14 after the drum
  slipped. M2 then measures motor and drive together. Repeating M1 is the only way to know the
  torque earlier.
- **Weight of J1, J3 and the wrist drives.** They aren't designed yet. Until then they are
  estimated from the J2 slicer weights and the motor weights above.

## What the numbers are for

| Calculation | Needs |
|-------------|-------|
| Torque, gear ratio and safety factor per joint | W1-W4, W7, P1-P7, N1-N3 |
| New pass mark for the J2 test | same |
| Tipping of the base | W1-W7, P1-P8 |
| J2 model corrections before printing | M1-M10 (C003), A1-A9 |
| J1, J3, J4 drive design | M1-M10 (all three), N4, N5 |
| Base model corrections before printing | B1-B7 |
| Cable lengths and slots | C1-C3, N3 |
| Final shopping list | S1-S8, E1, E3, E4 |

## Already known (don't repeat)

- C003: 280 g (Mara, 2026-12-22; was 300 g). Body lengths: C003 39.1 mm, C004 33.1 mm, C005 22.2 mm.
- PSU size, M4 holes, fan position and vents; inlet cutout and screw holes (`docs/psu.md`).
- Donor stepper cables: 55, 11 and 7 cm.
- Uno and Pi 4 mounting holes: standard patterns, already in the base model.
