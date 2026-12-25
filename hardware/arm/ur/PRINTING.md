# Printing the UR-type arm

Sliced 2026-12-25 with Bambu Studio, Generic PETG, textured PEI plate. **Nothing is printed yet, and the fits are not tested.** The box is not
included. Rebuild: `print_plates.py` (command in its first lines). It writes `print/<plate>/<plate>.3mf`, to open in Bambu Studio.

**All 134 pieces with the gripper: 21 plates, about 97 h, 1.93 kg of filament** (1.82 kg in the parts, the rest is support). Colours: 1.73 kg white,
0.15 kg purple, 0.05 kg black.

| Plate | Printer, nozzle | Pieces | Time, h | Filament, g |
|---|---|---|---|---|
| J1_white_plain | A1 mini, 0.4 | 7 | 2.0 | 52 |
| J1_white_support_1, _2 | A1, 0.4 | 7 | 4.2 + 18.3 | 504 |
| J2_white_plain | A1, 0.4 | 12 | 3.1 | 72 |
| J2_white_support | A1, 0.4 | 6 | 15.8 | 355 |
| J3_white_plain | A1 mini, 0.4 | 14 | 4.1 | 87 |
| J3_white_support | A1, 0.4 | 5 | 12.0 | 239 |
| J4_white_plain | A1 mini, 0.4 | 6 | 1.4 | 32 |
| J4_white_support | A1 mini, 0.4 | 4 | 5.9 | 112 |
| J5_white_plain | A1 mini, 0.4 | 5 | 0.4 | 6 |
| J5_white_support | A1 mini, 0.4 | 5 | 5.2 | 102 |
| J6_white_plain | A1 mini, 0.4 | 7 | 1.1 | 18 |
| J6_white_support | A1 mini, 0.4 | 3 | 3.9 | 78 |
| all_purple_1, _2 (caps, J6 wire cover) | A1 and A1 mini, 0.4 | 8 | 5.9 + 1.2 | 152 |
| all_black_1, _2 (rings, bands, flange) | A1, 0.4 | 9 | 1.1 + 0.7 | 45 |
| gripper_white_plain | A1 mini, 0.4 | 7 | 0.7 | 12 |
| gripper_white_support | A1 mini, 0.4 | 3 | 1.5 | 27 |
| spacers, 0.1 mm layers | A1, 0.4 | 6 | 0.2 | 2 |
| small_gears of J4, J5, J6 | A1 mini, **0.2** | 20 | 8.7 | 30 |

- **Start with J2 only:** its two white plates and the spacers, about 19 h and 430 g. Then the J2 load test (`docs/simulation-report.md`). The other joints
  wait for the result.
- **Try the J6 WireCover with the Flange first** (`U6_WireCover`, `U6_Flange`): the snap and its 0.2 mm gap are assumed.
- Print the fit tests before that: the dowel, bearing and tooth clearances are guesses (`FIT` rows in `cad/params.py`).
- Gears and load paths are solid with 4 or 5 walls, shells have 5 walls and 40 % gyroid. The torque calculation counts everything solid, so the
  real arm should come out lighter.
- Layers are 0.2 mm, so heights such as 4.5 or 15.7 mm come out up to 0.1 mm off. The axial gaps are 0.3 to 0.5 mm.
- Supports also stand inside bores and tooth rings. Check in the preview that they can be reached and removed, above all in the
  housings and the ring gears.
