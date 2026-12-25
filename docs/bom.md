# Bill of materials

Source of truth for what is on hand: `Component_Inventory.xlsx` (IDs `Cxxx`). It and `parts_to_get.txt` are kept locally, not in the repo.
This file maps those parts to arm roles and lists what still has to be bought.
Target: 6 stepper joints (UR3 layout, 2026-12-25) + gripper, 500 g payload at ~30 cm reach.
Every gearbox is printed; sizes in `hardware/arm/ur/`. Prices: `docs/price-list.md`.

## From inventory

| Role | Part | ID | Notes |
|------|------|----|-------|
| Main supply | S-360-24 PSU, 24 V 15 A | C001 | Check the 115/230 V selector (wiring.md section 2) |
| Mains inlet | IEC C14 inlet, fuse + switch | C021 | Check fuse rating |
| Mains / PSU leads | Red/black power leads, spade jumper | C028, C029, C033 | Reuse as wired in the printer |
| J1 base, J2 shoulder motors | NEMA 17, 42BYGH439-B-20D x2, 39.1 mm body | C003 | Longest motor, so the strongest (2026-12-11). The printer's X/Y motors (0.99 A peak on Y). Torque assumed, to prove in the M2 test |
| J3 elbow motor | NEMA 17, 42BYGH1603-B-20DN, 33.1 mm body | C004 | The printer's Z motor (0.85 A peak). Torque assumed. Two on hand, the second one is a spare |
| J4 wrist lift motor | NEMA 17 pancake, 42BYGH2303-B-22DP, 22.2 mm body | C005 | The printer's extruder motor (0.71 A peak there). Needs >= 0.08 N*m usable; not measured. **Its shaft gets cut 4 mm shorter: only after the CAD is final, and measure twice** |
| Stepper cables | 6-pin to 4-pin; 3 on hand: 55, 11, 7 cm (measured 2026-12-11). Plus 3x 1 m for the wrist (arrived 2026-12-20; connectors, shop and price not recorded) | C031, C032 (+1 not in the sheet) | 55 cm: one base-side joint (J1 or J2, check the run in CAD). 11 and 7 cm: too short for any joint run (drivers sit in the base) |
| Driver cooling | 40 mm 24 V fan | C006 | One fan over both shields, powered behind fuse 1 |
| Host computer | Raspberry Pi 4, 2 GB | C017 | Runs kinematics + serial link + touchscreen UI. Chosen by Mara 2026-12-24; memory use not measured yet. Same board size as the 8 GB one (C016), which stays free as a fallback |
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
| ~45 m  | 28 AWG silicone wire, several colours | All wires through the arm, as flat ribbons | Up to 35 wires per joint. Replaces the alarm cable, the soft 4-core cable and the long stepper cables. Length estimated |
| 2      | NEMA 14, 35 x 35 x 26 mm, 1.8 deg, 5 mm shaft of 20 to 24 mm, ~140 g, usable torque >= 0.08 N*m, e.g. 14HS10-0404S (0.4 A) | J5 and J6 | About 9 USD each + shipping on omc-stepperonline.com; no Romanian shop found with this one. The J5 shaft gets cut to 16 mm |
| 1      | PCA9548 multiplexer, same as the first | Encoders of the wrist, in J5, address 0x71 | **New**. Measure the first one before the holders are printed (`docs/measurements.md` B3) |
| 1      | Waveshare 7HP-CAPQLED, 7" 1024x600, HDMI + USB touch | Operator UI (F5). From the maker's STEP file (`7HP-CAPQLED-3D-Drawing.zip`): with ears 165 x 124.4 mm, board body 107 mm wide, holes 156.8 x 115.2 mm dia 3.3, glass 165 x 99.1 mm (1.45 mm off centre), window 155 x 86.8 mm (2 and 3.6 mm off centre), 15.1 mm thick. Maker's sizes confirmed on the real one (Mara, 2026-12-24) | **On hand** (2026-12-22) |
| 1      | MG996R servo, positional 180 deg, metal gears (not the 360 deg or the plastic gear version) | Gripper | Chosen by Mara 2026-12-23. Sigmanortec, 30.36 lei seen in a search result, https://sigmanortec.ro/en/servo-motor-mg996r-180-degrees-13kg . Measure body and holes before printing the gripper |
| 0-12   | 10 kohm resistor | I2C pull-ups, 2 per encoder | **New**, only for boards without pull-ups. Not 4.7 kohm (wiring.md section 8) |
| 1.9 kg arm, 1.2 kg box | PETG filament | From the slicer. Arm and gripper: 1.73 kg white, 0.15 purple, 0.05 black (`hardware/arm/ur/PRINTING.md`). Box: 1.01 kg white, 0.19 purple (`hardware/base_ur/README.md`) | Buy only what is missing |
| 2      | Inline blade fuse holder + 5 A fuses                                                           | 24 V branch protection                      | **New**                                                                                                      |
| -      | Wire, 0.75 mm2 (18 AWG), red + black, ~2 m each                                                | 24 V power                                  | **New** (if none at home)                                                                                    |
| 26     | Bearings: 6x 6800 (10x19x5), 4x 6801 (12x21x5), 4x 6803 (17x26x5), 2x 6804 (20x32x7), 2x 6806 (30x42x7), 2x 6808 (40x52x7), 2x 6809 (45x58x7), 2x 6810 (50x65x7), 2x 6811 (55x72x9) | All six joints | Counted from the CAD, 2026-12-25. Replaces the sets per joint |
| 102 | Steel dowels, dia x length: 3x10 3, 3x12 3, 4x8 6, 4x10 15, 4x14 3, 4x20 3, 5x10 9, 5x16 9, 5x20 19, 5x22 12, 5x24 3, 5x26 6, 5x28 8, 5x30 3 | Gearboxes, joint to joint | Counted in the CAD. Where each goes: `hardware/arm/ur/README.md`. For the J2 load test: 5x20 19, 5x28 8, 4x10 3, plus 5x10 and 5x16 (9 of each for J1 to J3) |
| 59 | M3 heat-set inserts, 4 mm hole, up to 5.5 mm long | Arm 37: hubs 21, J2 web ring 8, foot 8. Box 22 | |
| 0-2    | 90 deg USB-B adapter (male-female) | Pi to Uno A/B inside the box | Only if the straight plugs (32 mm) don't fit the new box |
| ~190 + 5 % | Screws of the arm. M3 countersunk: x6 43, x8 65, x10 20, x20 2, x30 3. M3 socket head: x8 4, x10 8, x25 3, x35 9, x45 6. M2x4 pan head 24. M4x40 countersunk + nut 1 | Arm | Gripper: `hardware/arm/slim/gripper_parallel/README.md`. Check C014 first |
| ~75 | Screws of the box. M3 countersunk: x8 19. M3 socket head: x8 20, x12 17 + 11 nuts. M3x6 6, M3x16 + nut 4, M3x10 2 | Box | `hardware/base_ur/README.md` |
| 4      | M4x12 screw (no washer) | PSU in the box | **Never longer:** at most 3 mm may reach into the PSU case |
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
