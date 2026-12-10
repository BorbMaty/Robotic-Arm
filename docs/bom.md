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
| J2 shoulder motor | NEMA 17, 42BYGH2303-B-22DP | C005 | Tentative: assumed strongest. Verify rated current and torque |
| J1 base, J3 elbow motors | NEMA 17, 42BYGH1603-B-20DN x2 | C004 | Verify rated current and torque |
| Spare motors | NEMA 17, 42BYGH439-B-20D x2 | C003 | Too heavy for the wrist now that motors sit at the joints. Part no. unclear on the label |
| Stepper cables | 6-pin to 4-pin x2 | C031, C032 | Measure the length; may replace 2 of the bought cables |
| Driver cooling | 40 mm 24 V fan | C006 | One fan over both shields |
| Host computer | Raspberry Pi 4, 8 GB | C016 | Runs kinematics + serial link |
| Joint controllers | Arduino Uno x2 | C019 | Uno A: base/shoulder/elbow, Uno B: wrist + servo |
| Bearings (maybe) | V-wheels x13, 5 mm bore | C012 | Small bearings inside, possibly reusable as joint bearings |
| Jog input (phase 5) | Joystick module | C039 | |
| Camera (later) | 1080p USB webcam | C002 | |
| Fasteners | Assorted screws | C014 | Sort M3/M4/M5 before designing around them |

## To buy

From `parts_to_get.txt`, corrected after the phase-1 review:

| Qty    | Part                                                                                           | Why                                         | Change vs parts_to_get.txt                                                                                   |
| ------ | ---------------------------------------------------------------------------------------------- | ------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| 7      | A4988 driver + heatsink                                                                        | 6 joints + 1 spare                          | Changed: 6-DOF. Limited to ~1 A per motor without a fan                                                      |
| 2      | CNC Shield V3                                                                                  | One per Uno                                 | Same. Check the input capacitor's voltage rating (wiring.md section 5)                                       |
| 20     | Jumper caps 2.54 mm                                                                            | 18 for microstepping + spares               | Same count (6 drivers x 3)                                                                                   |
| 1-3    | Stepper cable 6-pin to 4-pin, 50 cm                                                            | Base, shoulder, elbow                       | Measure donor cables C031/C032 first                                                                         |
| 3      | Stepper cable, 1 m                                                                             | Wrist motors                                | Changed: 3 wrist axes. Match the new motors' connector                                                       |
| 3      | NEMA 17 pancake (~20-25 mm body) or NEMA 14                                                    | J4-J6 wrist motors                          | **New**: light motors, because they ride on the arm. Pick by usable torque >= 0.08 N*m (`docs/mechanics.md`) |
| 1      | Step-down 24 V to 5 V, 5 A (XL4015)                                                            | **Servo only**                              | Changed: the Pi gets its own supply                                                                          |
| 1      | Raspberry Pi 4 USB-C supply, 5 V 3 A                                                           | Pi power                                    | **New**                                                                                                      |
| 1      | MG996R servo                                                                                   | Gripper                                     | Same                                                                                                         |
| 6      | AS5600 magnetic encoder breakout + diametric magnet                                            | Absolute joint angle at each output         | **New** (2026-12-10). Replaces the 7 limit switches: no homing needed                                        |
| 1      | TCA9548A I2C multiplexer                                                                       | 6 encoders share one address                | **New**                                                                                                      |
| ~6 m   | 4-core cable, thin (e.g. 26 AWG)                                                               | Encoder wiring through the arm              | **New**                                                                                                      |
| 2      | Inline blade fuse holder + 5 A fuses                                                           | 24 V branch protection                      | **New**                                                                                                      |
| -      | Wire, 0.75 mm2 (18 AWG), red + black, ~2 m each                                                | 24 V power                                  | **New** (if none at home)                                                                                    |
| 1 set  | J2 prototype: 2x 6803, 2x 6802 (15x24x5), 61x 6 mm balls, 54x 3x16 dowels, Ø4 steel rod >= 100 mm | J2 hollow-centre can (M2)                   | **New** (2026-12-10). Full list in `hardware/arm/README.md`; screws may come from C014                       |
| 6 sets | Cycloid hardware per joint: eccentric bearing, ring/output pins (steel dowels), output bearing | Cycloidal drives                            | **New**, replaces the belts and pulleys. Sizes and counts after the shoulder prototype (phase 3)             |
| ~10    | 608ZZ bearing                                                                                  | Joint pivots, cycloid input shafts          | **New**, final count after CAD                                                                               |
| 1      | Large bearing or slewing ring for the base                                                     | Carries the arm's weight and tipping moment | **New**, size after CAD                                                                                      |
| ~50    | M3 heat-set inserts                                                                            | Strong screw threads in printed parts       | **New**                                                                                                      |
| 1      | DC power meter with LCD, 6.5-100 V, 0-20 A, built-in shunt (shows V, A, W, Wh)                 | 24 V stats on the base lid                  | **New**. Measure the panel cutout before printing (`meter_l`/`meter_w`)                                      |
| 2      | USB A to B cable, right-angle B plug, ~30 cm                                                   | Pi to Uno A/B inside the base               | **New**. A straight B plug does not fit the base                                                             |
| ~25    | M3 screws: 8x M3x10 self-tapping (lid), 8x M3x8 self-tapping (Unos), 7x M3x16 + nut (seam), 3x M3x12 + nut (J1 tile), 4x M3x16 + nut (fan) | Base enclosure (`hardware/base/`)           | **New**, check C014 first                                                                                    |
| 2      | M4x12 screw                                                                                    | PSU to the mains wall                       | **New**. Max ~3 mm into the PSU case                                                                         |
| 4      | M2.5x6 self-tapping screw                                                                      | Pi 4 on its standoffs                       | **New**                                                                                                      |

Prices: only the A4988 (12.58 lei) and shield (13.71 lei) are known (Ardushop). Fill in
the rest when ordering.
