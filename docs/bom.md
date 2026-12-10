# Bill of materials

Source of truth for what is on hand: `Component_Inventory.xlsx` (IDs `Cxxx`).
This file maps those parts to arm roles and lists what still has to be bought.
Target: 6 stepper joints (spherical wrist) + gripper, ~250 g payload at ~30 cm reach.
Every joint is a printed cycloidal drive; sizing and motor choice in `docs/mechanics.md`.

## From inventory

| Role | Part | ID | Notes |
|------|------|----|-------|
| Main supply | S-360-24 PSU, 24 V 15 A | C001 | Check the 115/230 V selector (wiring.md section 2) |
| Mains inlet | IEC C14 inlet, fuse + switch | C021 | Check fuse rating |
| Mains / PSU leads | Red/black power leads, spade jumper | C028, C029, C033 | Reuse as wired in the printer |
| J2 shoulder motor + spare | NEMA 17, 42BYGH439-B-20D x2, 39.1 mm body | C003 | Longest motor, so the strongest (2026-12-11). Torque to verify in M1 |
| J1 base, J3 elbow motors | NEMA 17, 42BYGH1603-B-20DN x2, 33.1 mm body | C004 | Torque to verify in M1 |
| J4 wrist motor (candidate) | NEMA 17 pancake, 42BYGH2303-B-22DP, 22.2 mm body | C005 | The printer's extruder motor (0.71 A peak there). Was the J2 motor until measured 2026-12-11. Use if M1 shows >= 0.08 N*m usable |
| Stepper cables | 6-pin to 4-pin; 3 on hand: 55, 11, 7 cm (measured 2026-12-11) | C031, C032 (+1 not in the sheet) | 55 cm: one base-side joint (J1 or J2, check the run in CAD). 11 and 7 cm: too short for any joint run (drivers sit in the base) |
| Driver cooling | 40 mm 24 V fan | C006 | One fan over both shields, powered behind fuse 1 |
| Host computer | Raspberry Pi 4, 8 GB | C016 | Runs kinematics + serial link |
| Pi power | Dedicated Pi USB-C supply | - | On hand (Mara, 2026-12-10). Not in the inventory sheet yet |
| Pi to Uno A/B | USB A to B cable x2 | - | On hand (Mara, 2026-12-10). Plug shape and length not recorded: a straight B plug needs a 90 deg adapter to fit the base |
| Joint controllers | Arduino Uno x2 | C019 | Uno A: base/shoulder/elbow, Uno B: wrist + servo |
| Bearings (maybe) | V-wheels x13, 5 mm bore | C012 | Small bearings inside, possibly reusable as joint bearings |
| Jog input (phase 5) | Joystick module | C039 | |
| Camera (later) | 1080p USB webcam | C002 | |
| Fasteners | Assorted screws | C014 | Sort M3/M4/M5 before designing around them |

## To buy

Still to buy. Ordered parts are in "Ordered" below; shops and prices in `parts_to_get.txt`.

| Qty    | Part                                                                                           | Why                                         | Change vs parts_to_get.txt                                                                                   |
| ------ | ---------------------------------------------------------------------------------------------- | ------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| 2      | Stepper cable 6-pin to 4-pin, 50 cm or longer                                                  | Two of base, shoulder, elbow                | Donor cables measured: only the 55 cm one is usable. J3 likely needs longer (motor at the elbow): measure in CAD |
| 3      | Stepper cable, 1 m                                                                             | Wrist motors                                | Changed: 3 wrist axes. Match the new motors' connector                                                       |
| 2-3    | NEMA 17 pancake (~20-25 mm body) or NEMA 14                                                    | J5, J6 (+ J4 if C005 fails) wrist motors     | **New**: light motors, because they ride on the arm. Pick by usable torque >= 0.08 N*m (`docs/mechanics.md`) |
| 1      | MG996R servo                                                                                   | Gripper                                     | Same                                                                                                         |
| 6      | AS5600 magnetic encoder breakout + diametric magnet                                            | Absolute joint angle at each output         | **New** (2026-12-10). Replaces the 7 limit switches: no homing needed                                        |
| ~6 m   | 6-core shielded alarm cable, 6x 0.22 mm2                                                       | Encoder wiring through the arm              | **New**. Changed 2026-12-10 from 4-core: three twisted pairs (SDA, SCL, 3.3 V each with GND), wiring.md section 8 |
| 0-24   | 4.7 kohm resistor                                                                              | I2C pull-ups, 2 per encoder                 | **New**, only for boards without pull-ups (wiring.md section 8)                                              |
| ~1.2 kg | PETG filament                                                                                 | Base enclosure (~1.2 kg if solid)           | **New**, if not enough on hand                                                                               |
| 2      | Inline blade fuse holder + 5 A fuses                                                           | 24 V branch protection                      | **New**                                                                                                      |
| -      | Wire, 0.75 mm2 (18 AWG), red + black, ~2 m each                                                | 24 V power                                  | **New** (if none at home)                                                                                    |
| 1 set  | J2 prototype: 2x 6803, 2x 6802 (15x24x5), 61x 6 mm balls, 54x 3x16 dowels, Ø4 steel rod >= 100 mm | J2 hollow-centre can (M2)                   | **New** (2026-12-10). Full list in `hardware/arm/README.md`; screws may come from C014                       |
| 6 sets | Cycloid hardware per joint: eccentric bearing, ring/output pins (steel dowels), output bearing | Cycloidal drives                            | **New**, replaces the belts and pulleys. Sizes and counts after the shoulder prototype (phase 3)             |
| ~10    | 608ZZ bearing                                                                                  | Joint pivots, cycloid input shafts          | **New**, final count after CAD                                                                               |
| 1      | Large bearing or slewing ring for the base                                                     | Carries the arm's weight and tipping moment | **New**, size after CAD                                                                                      |
| ~50    | M3 heat-set inserts                                                                            | Strong screw threads in printed parts       | **New**                                                                                                      |
| 1      | DC power meter with LCD, 6.5-100 V, 0-20 A, built-in shunt (shows V, A, W, Wh)                 | 24 V stats on the base lid                  | **New**. Measure the panel cutout before printing (`meter_l`/`meter_w`)                                      |
| 0-2    | 90 deg USB-B adapter (male-female)                                                             | Pi to Uno A/B inside the base               | Changed 2026-12-10: 2 USB A-B cables on hand. Adapters only if their B plugs are straight                    |
| ~25    | M3 screws: 8x M3x10 self-tapping (lid), 8x M3x8 self-tapping (Unos), 7x M3x16 + nut (seam), 3x M3x12 + nut (J1 tile), 4x M3x16 + nut (fan) | Base enclosure (`hardware/base/`)           | **New**, check C014 first                                                                                    |
| 2      | M4x12 screw                                                                                    | PSU to the mains wall                       | **New**. Max ~3 mm into the PSU case                                                                         |
| 4      | M2.5x6 self-tapping screw                                                                      | Pi 4 on its standoffs                       | **New**                                                                                                      |

## Ordered

| Date | Part | Qty | Shop | Price |
|------|------|-----|------|-------|
| 2026-12-10 | A4988 driver 2A + heatsink | 7 | Ardushop | 12.58 lei each, 88.06 |
| 2026-12-10 | Jumper caps 2.54 mm | 20 | Ardushop | 0.44 lei each, 8.80 |
| | Ardushop shipping | | | 15.73 |
| 2026-12-10 | CNC Shield V3 for Uno | 2 | shop 2 | 13.53 lei each, 27.06 |
| 2026-12-10 | XL4015 step-down 5-36 V, 5 A, with display | 1 | shop 2 | 23.38 |
| 2026-12-10 | I2C multiplexer, 8 ch, PCA9548 | 1 | shop 2 | 7.44 |
| | shop 2 shipping | | | 18.65 |

**Spent so far: 189.02 lei** (112.49 + 76.53, incl. VAT and shipping) of the 800 lei
budget: **610.98 lei left**.

Ardushop only has the CNC Shield V4, which is for the Nano and doesn't fit the Uno stacks
in the base, so the V3 shields come from another shop. The multiplexer is a PCA9548, not
a TCA9548A. They use the same addresses (0x70-0x77) and the same channel-select byte, so
the docs and code written for the TCA9548A apply unchanged.

Record each new order here with its price and shipping.
