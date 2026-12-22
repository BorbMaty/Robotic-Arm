# Bill of materials

Source of truth for what is on hand: `Component_Inventory.xlsx` (IDs `Cxxx`).
This file maps those parts to arm roles and lists what still has to be bought.
Target: 6 stepper joints (spherical wrist) + gripper, 500 g payload at ~30 cm reach.
Every joint is a printed cycloidal drive; sizing and motor choice in `docs/mechanics.md`.

## From inventory

| Role | Part | ID | Notes |
|------|------|----|-------|
| Main supply | S-360-24 PSU, 24 V 15 A | C001 | Check the 115/230 V selector (wiring.md section 2) |
| Mains inlet | IEC C14 inlet, fuse + switch | C021 | Check fuse rating |
| Mains / PSU leads | Red/black power leads, spade jumper | C028, C029, C033 | Reuse as wired in the printer |
| J1 base, J2 shoulder motors | NEMA 17, 42BYGH439-B-20D x2, 39.1 mm body | C003 | Longest motor, so the strongest (2026-12-11). The printer's X/Y motors (0.99 A peak on Y). Torque assumed, to prove in the M2 test |
| J3 elbow, J4 forearm roll motors | NEMA 17, 42BYGH1603-B-20DN x2, 33.1 mm body | C004 | The printer's Z/Z2 motors (0.85 A peak). Torque assumed, to prove in the J3/J4 joint tests |
| J5 wrist pitch motor | NEMA 17 pancake, 42BYGH2303-B-22DP, 22.2 mm body | C005 | The printer's extruder motor (0.71 A peak there). Was the J2 motor until measured 2026-12-11. Needs >= 0.08 N*m usable; not measured (M1 test skipped 2026-12-14) |
| Stepper cables | 6-pin to 4-pin; 3 on hand: 55, 11, 7 cm (measured 2026-12-11). Plus 3x 1 m for the wrist (arrived 2026-12-20; connectors, shop and price not recorded) | C031, C032 (+1 not in the sheet) | 55 cm: one base-side joint (J1 or J2, check the run in CAD). 11 and 7 cm: too short for any joint run (drivers sit in the base) |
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
| 1      | NEMA 14, 35 x 35 x 26 mm, 1.8 deg, 5 mm shaft, ~140 g, usable torque >= 0.08 N*m, e.g. 14HS10-0404S (0.4 A) | J6 | Type accepted by Mara 2026-12-22. About 9 USD + shipping on omc-stepperonline.com; no Romanian shop found with this one. Don't order before the simulation gate |
| 1 set  | Closed GT2 belt 6 mm (~174 mm, exact length from the J5 CAD), pulleys 16 and 48 teeth | J5 | Accepted by Mara 2026-12-22. Pick the CAD length from what shops stock |
| 1      | Waveshare 7HP-CAPQLED, 7" 1024x600, HDMI + USB touch | Operator UI (F5). From the maker's STEP file (`7HP-CAPQLED-3D-Drawing.zip`): with ears 165 x 121.2 mm, board body 107 mm wide, holes 156.8 x 115.2 mm dia 3.3, glass 165 x 99.1 mm (1.45 mm off centre), window 155 x 86.8 mm (2 and 3.6 mm off centre), 15.1 mm thick. Check on the real one before the case is designed | **On hand** (2026-12-22) |
| 1      | MG996R servo, positional 180 deg, metal gears (not the 360 deg or the plastic gear version) | Gripper | Chosen by Mara 2026-12-23. Sigmanortec, 30.36 lei seen in a search result, https://sigmanortec.ro/en/servo-motor-mg996r-180-degrees-13kg . Measure body and holes before printing the gripper |
| ~6 m   | 6-core shielded alarm cable, 6x 0.22 mm2                                                       | Encoder wiring through the arm              | **New**. Changed 2026-12-10 from 4-core: three twisted pairs (SDA, SCL, 3.3 V each with GND), wiring.md section 8 |
| ~1 m   | thin, soft 4-core cable (or 4 silicone wires), 2 runs of ~0.5 m | I2C through J1 | **New** 2026-12-22, the alarm cable is too stiff to twist there (wiring.md section 8) |
| 0-24   | 4.7 kohm resistor                                                                              | I2C pull-ups, 2 per encoder                 | **New**, only for boards without pull-ups (wiring.md section 8)                                              |
| ~1.2 kg | PETG filament                                                                                 | Base enclosure (~1.2 kg if solid)           | **New**, if not enough on hand                                                                               |
| 2      | Inline blade fuse holder + 5 A fuses                                                           | 24 V branch protection                      | **New**                                                                                                      |
| -      | Wire, 0.75 mm2 (18 AWG), red + black, ~2 m each                                                | 24 V power                                  | **New** (if none at home)                                                                                    |
| 1 set  | J2 (J2v2): 2x 6810 (50x65x7), 2x 6801 (12x21x5), 2x 6803 (17x26x5), 21x 4x16 dowels, 8x 5x24 dowels, Ø4 steel rod >= 100 mm | J2 shoulder drive (M2) | Changed 2026-12-22 (accepted by Mara). Don't order before the simulation gate. Full list in `hardware/arm/j2/README.md`; screws may come from C014 |
| 1 set  | J1: 2x 6810 (50x65x7), 2x 6808 (40x52x7), 2x 6807 (35x47x7), 11x 5x18 dowels, 8x 4x22 dowels, Ø4 steel rod 85 mm | J1 base drive | Accepted by Mara 2026-12-22. Don't order before the simulation gate. Full list in `hardware/arm/j1/README.md` |
| 1 set  | J3: 2x 6809 (45x58x7), 2x 6802 (15x24x5), 2x 6800 (10x19x5), 11x 5x18 dowels, 8x 4x28 dowels, Ø4 steel rod 85 mm (177 mm + cuts with J2) | J3 elbow drive | Accepted by Mara 2026-12-22. Don't order before the simulation gate. Full list in `hardware/arm/j3/README.md` |
| 3 sets | Cycloid hardware for J4-J6: eccentric bearing, ring/output pins (steel dowels), output bearing | Cycloidal drives                            | **New**, replaces the belts and pulleys. Sizes and counts after the shoulder prototype (phase 3)             |
| ~10    | 608ZZ bearing                                                                                  | Joint pivots, cycloid input shafts          | **New**, final count after CAD                                                                               |
| 1      | Large bearing or slewing ring for the base                                                     | Carries the arm's weight and tipping moment | **New**, size after CAD                                                                                      |
| ~50    | M3 heat-set inserts                                                                            | Strong screw threads in printed parts       | **New**                                                                                                      |
| 0-2    | 90 deg USB-B adapter (male-female)                                                             | Pi to Uno A/B inside the base               | Changed 2026-12-10: 2 USB A-B cables on hand. Adapters only if their B plugs are straight                    |
| ~32    | M3 screws: 8x M3x10 self-tapping (lid), 8x M3x8 self-tapping (Unos), 4x M3x16 + nut (seam ribs), 6x M3x12 + nut (seam floor, J1 tile), 4x M3x16 + nut (fan), 2x M3x10 + nut (inlet) | Base enclosure (`hardware/base/`)           | **New**, check C014 first                                                                                    |
| 4      | M4x12 screw (no washer)                                                                        | PSU through the back wall                   | **New**. Max ~3 mm into the PSU case                                                                         |
| 4      | M2.5x6 self-tapping screw                                                                      | Pi 4 on its standoffs                       | **New**                                                                                                      |

## Ordered

| Date | Part | Qty | Shop | Price | Status |
|------|------|-----|------|-------|--------|
| 2026-12-10 | A4988 driver 2A + heatsink | 7 | Ardushop | 12.58 lei each, 88.06 | Arrived 2026-12-14 |
| 2026-12-10 | Jumper caps 2.54 mm | 20 | Ardushop | 0.44 lei each, 8.80 | Arrived 2026-12-14 |
| | Ardushop shipping | | | 15.73 | |
| 2026-12-10 | CNC Shield V3 for Uno | 2 | shop 2 | 13.53 lei each, 27.06 | Arrived 2026-12-14 |
| 2026-12-10 | XL4015 step-down 5-36 V, 5 A, with display | 1 | shop 2 | 23.38 | Arrived 2026-12-14 |
| 2026-12-10 | I2C multiplexer, 8 ch, PCA9548 | 1 | shop 2 | 7.44 | Arrived 2026-12-14 |
| | shop 2 shipping | | | 18.65 | |
| 2026-12-11 | AS5600 encoder breakout + magnet (3.3 V, 23x23 mm) | 6 | Sigmanortec | 14.12 lei each, 84.72 | Arrived 2026-12-20 |
| | Sigmanortec shipping | | | 18.28 | |

**Spent so far: 292.02 lei** (112.49 + 76.53 + 103.00, incl. VAT and shipping) of the 800 lei
budget: **507.98 lei left**.

Ardushop only has the CNC Shield V4, which is for the Nano and doesn't fit the Uno stacks
in the base, so the V3 shields come from another shop. The multiplexer is a PCA9548, not
a TCA9548A. They use the same addresses (0x70-0x77) and the same channel-select byte, so
the docs and code written for the TCA9548A apply unchanged.

Record each new order here with its price and shipping.
