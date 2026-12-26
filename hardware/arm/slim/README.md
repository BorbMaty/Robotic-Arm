# Slim arm, detail design of all six joints

> **Replaced 2026-12-25 by the UR-type arm** (`hardware/arm/ur/`). Kept as reference. `loads.py` and `cad/export_unity.py` need the `robotic_arm` package
> of commit `ef03561`: the present one calculates the new arm.

Started 2026-12-22, approved by Mara as an overnight run. **Status: draft, nothing printed, nothing measured on a real drive.** Replaces the block model in `../slim_study/`.
Open `S_Arm.iam`; the pose is set in one place, `S_Pose.ipt` (`q1` to `q6`). All shared sizes and fits are in `S_Params.ipt`; its rule `DesignChecks`
writes the number of failed checks into `chk_fail` (0 now).

![arm level](img/arm_level.png)

![arm bent](img/arm_bent.png)

## Joints

| Joint | Diameter x length, mm | Mass, kg | Ratio | SF at efficiency 0.70 / 0.60 / 0.54 | Hard stop | Main open point |
|---|---|---|---|---|---|---|
| [J1 base](j1/README.md) | 100 x 126, foot 150 | 1.17 | 11 | needs no holding torque; at most 339 deg/s2 with SF 2 | +-153 | backlash, no gravity holds it |
| [J2 shoulder](j2/README.md) with upper link | 85 x 126 | 1.24 | 66 | **2.13 / 1.83 / 1.65** | -22 / 202 | lobe contact 66 of 68 MPa |
| [J3 elbow](j3/README.md) | 72 x 109 | 0.65 | 42 | **2.21 / 1.89 / 1.70** | +-117 | sun tooth tips 0.33 mm |
| [J4 roll](j4/README.md) | 64 x 90, collar 68 | 0.46 | 25 | 2.34 / 2.01 / 1.81 | +-95 | motor heat in the closed tube |
| [J5 pitch](j5/README.md) | gear side 65 x 27, total width 92 | 0.39 | 31.1 | 2.92 / 2.50 / 2.25 | +-100 | NEMA 14 shaft length |
| [J6 and gripper](j6/README.md) | 42, collar 57 | 0.36 | 5 | torque only 0.10 N*m: 2.80 / 2.40 / 2.16 | +-95 | range, servo sizes |

Diameters stay within the study's sizes, sensor pockets reach further out. The +-95 deg stop of J4 is confirmed; **all other stops are proposals**.
J6 uses the 0.10 N*m of `docs/mechanics.md`; everything else is calculated by `loads.py` from CAD masses (solid prints) and assumed motor torques.

| Whole arm | Value |
|---|---|
| Shoulder height / upper arm / forearm / tool | 174.4 / 90 / 200.2 / 100 mm |
| Reach from the base axis | **390 mm** (study 381) |
| Mass without base box and payload | 4.27 kg; 2.15 kg moves with J2 |
| **All masses +20 %, efficiency 0.70** | **J2 1.89, J3 1.98** |
| Tipping with the two-storey box (`../../base_slim/`), still / 5 N push | 2.33 / 1.58 |

**J2 and J3 pass the limit of 2.0 with expected masses, but not with 20 % more.** Every 10 g at the wrist costs about 0.01. If a real test shows less than 65 % efficiency, J2 is below 2.0 too.
Ways out, none chosen: a shorter forearm (J5 motor back outside), a lighter payload, or a real torque test of the C003 first.

## Collision and range check
319 poses: J2 in 7 steps, J3 in 23 deg steps, wrist straight, bent both ways and rolled; 40 more for the wrist alone. J1 does not matter for these.

| Result | |
|---|---|
| Control poses (elbow -160 and 160, J5 130 deg) | all reported |
| Joint interfaces at zero, all 15 pairs of joints | clear |
| Wrist: J4 +-95, J5 +-100, J6 +-90 | clear |
| Arm above the table | clear, **except J2 135 / J3 115 with the wrist bent up: the gripper hits the base** |
| Arm low (J2 below 45 or above 135 deg with the elbow folded down) | the table is the limit, so the software needs the table check it already has |
| CAD against the software's kinematics, 3 poses | equal to 0.01 mm |

The table test uses bounding boxes, so it reports slightly too early. The base box, cables between joints and a held object are not in the model.

## Print rules
- **Nozzle:** 0.2 mm on the A1 mini for suns, planets, pinions and pulleys (20 different small parts, all under 45 mm). Everything else 0.4 mm on the A1.
  0.4 mm is enough for cycloid discs (lobes with 3.5 mm radius or more) and module 0.85 to 1 rings; for the module 0.75 rings in J5 and J6 it is borderline.
- **Every part fits both printers.** The largest is the link, 168 x 85 mm.
- Print the parts of one gearbox with the same filament. No supports in gear teeth or bearing seats.
- No gear or fit was printed yet. **First print: `test/ST_FitTest.stl`, instructions in [test/README.md](test/README.md)** with `S6_Sun` and one `S6_Planet` (0.2 mm): module 0.75 ring, 6800 seat, and three steps each of
  the 5 mm press pin, 4 mm press pin, planet bore and M3 insert. Then set `c_press`, `c_pin`, `c_brg` and `c_tooth`, and run the scripts in `cad/` again.

![test piece](test/fit_test.png)

## Parts to buy or take from stock

| Bearing        | Quantity | Where                                   |
| -------------- | -------- | --------------------------------------- |
| 6800 (10x19x5) | 7        | encoders J1-J4, J6; J5 idler and pulley |
| 6801 (12x21x5) | 4        | J1, J2                                  |
| 6803 (17x26x5) | 4        | J1, J2                                  |
| 6804 (20x32x7) | 2        | J6                                      |
| 6808 (40x52x7) | 3        | J4 2, J5 1                              |
| 6809 (45x58x7) | 2        | J3                                      |
| 6810 (50x65x7) | 2        | J1                                      |
| 6811 (55x72x9) | 2        | J2                                      |

| Steel dowel | Quantity | Where                              |
| ----------- | -------- | ---------------------------------- |
| 5x12 / 5x16 | 12 / 12  | J1-J4, 3 each                      |
| 5x18 / 5x22 | 19 / 12  | ring pins J2 / J1                  |
| 5x26 / 5x30 | 17 / 3   | J1 6, J2 8, J4 3 / J3              |
| 4x10 / 4x16 | 20 / 3   | J2 3, J3 3, J4 3, J5 1, J6 10 / J5 |

| Screws, inserts | Quantity |
|---|---|
| M3 countersunk x6 / x8 / x10 / x20 | 12 / 55 / 26 / 2 |
| M3 socket head x4 / x5 / x6 / x8 / x10 / x20 | 2 / 12 / 4 / 24 / 6 / 6 |
| M3 socket head x25 / x30 / x35 / x40 | 3 / 3 / 3 / 12 |
| M3 set screw x5 / x8 | 2 / 6 |
| M3 heat-set insert, 4 mm hole | 65 |

Plus 8 screws from the foot into the base box.

| Other | Quantity | Note |
|---|---|---|
| Motors from the donor printer | C003 2x (J1, J2), C004 1x (J3), C005 1x (J4) | one C004 stays spare |
| **NEMA 14, 35 x 35 x 26 mm, shaft 20 to 24 mm** | **2** (J5, J6) | to buy, for example 14HS10-0404S (shaft 20.5, flat 16.5); `docs/bom.md` lists only one |
| Closed GT2 belt **200 mm**, 6 mm wide | 1 | to buy; `docs/bom.md` still says about 174 mm. Do not buy 180 mm: it no longer fits |
| AS5600 with magnet / TCA9548A | 6 / 2 | |
| MG996R servo | 1 | |

**Not priced.** 26 bearings and about 100 dowels need a price check against the 800 lei budget. Sort the screws in stock first (C014).

## Files
- `cad/base.py` and `cad/sd.py` library, then `j2.py`, `link.py`, `j3.py`, `j1.py`, `j4.py`, `j5.py`, `j6.py`, `arm.py`, `test.py`: rebuild the parts inside the Inventor MCP session,
  in this order. Tested by rebuilding J6 from these files alone: same volume, no interference. Tooth and disc outlines are calculated points: after
  changing a tooth or disc fit, run the script again, a parameter update is not enough.
- `loads.py` holding torque and tipping, `strength.py` stresses, `masses.json` from CAD. Run with `uv run python hardware/arm/slim/loads.py`.

## Still missing
- Holder for the multiplexer on the turret and at the wrist, cover for the wires on the turret, light covers. The base box is in `../../base_slim/`.
- On the tile of that box the shoulder is **6 mm higher, 180.4 mm** above the table; the software has to use that value.
- Values for the software: `arm.toml` needs the four lengths above, side offset 0, ratios 11 / 66 / 42 / 25 / 31.111 (80/18 x 7) / 5 and the soft limits. **Not changed here.**
- Heat, backlash, wear and efficiency: only a real test can answer these.
