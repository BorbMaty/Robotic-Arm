# Flat base box of the UR-type arm

285 x 285 x 78 mm, arm axis 30 mm in front of the centre. White trays and lids, purple bridge. Calculated and checked in CAD, nothing printed yet.

**This is not a release to switch the mains on.** The checks below are about the geometry. Mara checks the wiring, the earth connection and the 230 V selector before the first use.

![closed](img/box_closed.png)
![open](img/box_open.png)

## Parts
| Part | What |
|---|---|
| `Tray_RL`, `Tray_RR` | rear trays: PSU, mains bay, mains wall |
| `Tray_FL`, `Tray_FR` | front trays: Uno A and B, XL4015, fuses / Pi; ribs and columns under the arm |
| `Bridge` | 10 mm plate under the arm foot; its rib underneath closes the mains bay above the PSU |
| `LidFront`, `LidRight`, `LidLeft`, `LidPSU`, `LidMains` | five lids, all come off with the arm in place |
| `TermCover` | second cover over the PSU terminals |
| `LeadGate` | closes the 24 V opening round the two wires, held by the lids |
| `UnoClip` | slide that carries the far end of Uno A |
| `CableRest` | outside on the right: HDMI and USB-C are tied down here |

The walls keep the fixed outline. These stand outside it: inlet flange 5 mm (left), PSU screw heads 3 mm (rear), plugs and `CableRest` 30 mm (right, below 17 mm). `config/collision.toml` includes them.

## Mains bay
- Closed by the mains wall (4 mm, plus 3 mm on the front trays), rails under and beside the PSU, the rib of the bridge, and `LidMains`.
- The inserts for the seam screws end in closed bosses, at least 2 mm of plastic behind them. Only the two screws of `TermCover` are inside the bay.
- `probe.py`: with all screw holes open, a 2 mm probe gets nowhere from the bay. Controls without the gate, the lid, the inlet or the bridge all find a way out.
- **The gate is only closed with the two wires in it.** The slots fit round wires of 2.6 mm over the insulation (assumed). Without wires the test finds a way out. Measure the wires first.

Order: set the PSU to 230 V, inlet wires with crimped lugs, earth from the inlet to the earth terminal of the PSU and with a continuity check to its case, tie the wires to the two floor bridges, `TermCover`, `LeadGate`, `LidMains`.

## Assembly
1. Inserts: 16 in the mains wall from the front side, 4 on the ribs, 2 at the inlet.
2. Screw the trays together, first left to right, then front to rear.
3. PSU from above, four M4x12 from behind. **Not longer: they may reach at most 3 mm into the PSU.**
4. Wire the mains bay, then the boards. Put `UnoClip` on Uno A before its shield goes on.
5. On the bench: arm foot onto the bridge, eight screws from below. Then lower arm and bridge as one piece, plug in and tie the arm cable, six screws from above.
6. Lids.

Reachable with the arm on: both Unos, their USB plugs, fuses, XL4015, Pi. The driver potentiometers of Uno A are set with the board lifted out. **The SD card needs the Pi taken out (4 screws). The PSU needs the arm and bridge off.**

## Checks (`checks.py`, calculated)
| Check | Result | Limit |
|---|---|---|
| Tipping still / with 5 N push | 2.87 / 2.01 | 2.0 / 1.5 |
| The same with PSU 0.80 kg and a 15 % lighter print | 2.62 / 1.84 | 2.0 / 1.5 |
| Sliced print (1.19 kg, 20 % under solid), PSU 0.95 kg, `robotic_arm.gate` | 2.73 / 1.91 | 2.0 / 1.5 |
| Moment on the bridge | 7.6 N*m | |
| Highest screw pull, front rib screws | 64 N | 150 N assumed |
| Bridge beside the opening, foot not counted | 4.6 MPa | 20 MPa |
| Movement at the grip point from the bridge, foot not counted | 2.2 mm | none set |
| Bridge underside, PSU 150 W, 30 C room, PSU fan standing | 53 C | 55 C |

- Interference: none, also with the real arm on top. Controls (arm 1 mm lower, PSU gap changed) were found.
- Sizes of PSU, Uno and XL4015 varied by about 0.5 mm both ways: no clash, no failed design check.
- 15 STEP files read back, 14 STL files closed, volumes equal to the CAD.

**Air:** one fan in `LidFront` blows on Uno A. From the free areas about a third of 1.5 l/s (assumed) reaches Uno B, 7 K warmer air. That is an estimate, not a test. If its drivers get too hot, put a second fan of the same type into `LidLeft`: grille and holes are there. The PSU has its own way: in through `LidPSU`, out through the rear wall.

## Measure before printing
24 V wires over the insulation (2.6 mm), touch cable plug (16 x 8 mm), fuse holders (46 x 18 mm), depth of the PSU terminals (20 mm), length of the USB-A plugs in the Pi (38 mm), how far HDMI and USB-C stand out (16 mm), PSU weight (0.95 kg), inlet body depth with lugs (50 mm).

## To buy or find
| Item | Quantity |
|---|---|
| M3 heat-set insert, 4 mm hole, up to 5.5 mm long | 22 |
| M3x8 countersunk (lids) | 19 |
| M3x8 socket head (16 seam, 2 `TermCover`, 2 `CableRest`) | 20 |
| M3x12 socket head (6 bridge, 11 tray seams) + M3 nut | 17 + 11 |
| M4x12, PSU | 4 |
| M3x6, Unos | 6 |
| M2.5x6, Pi | 4 |
| Fan screws M3x16 + nut; twice if the second fan is used | 4 + 4 |
| Inlet screws M3x10 | 2 |

## Print
Everything fits the A1, PETG. `export/print_list.json` has orientation and settings. Try first: an insert in a 4 mm hole, an M3 screw in a 2.5 mm hole, `LeadGate` with the real wires, `UnoClip`. The four trays and the bridge are flagged for supports; whether the openings really need them has to be seen in the preview.

Sliced 2026-12-25 with `../arm/ur/print_plates.py` (command in its first lines), Generic PETG, 0.4 nozzle: **7 plates, about 51 h, 1.20 kg** (1.01 kg white, 0.19 kg purple).

| Plate in `print/` | Parts | Printer | Time, h | Filament, g |
|---|---|---|---|---|
| box_white_support_1 | Tray_FL | A1 | 11.7 | 287 |
| box_white_support_2 | Tray_RR | A1 | 7.7 | 198 |
| box_white_support_3 | Tray_RL, Tray_FR | A1 | 15.0 | 372 |
| all_purple | Bridge, TermCover, LeadGate | A1 | 10.6 | 193 |
| box_white_plain_1 | LidFront, LidPSU | A1 | 2.3 | 59 |
| box_white_plain_2 | LidMains, LidRight, LidLeft, UnoClip | A1 | 3.3 | 88 |
| box_white_plain_3 | CableRest | A1 mini | 0.4 | 7 |

## Rebuild
Inventor MCP session: `base.py` and `sd.py` of `../arm/ur/cad`, then here `params`, `parts`, `asm`; then `export_unity` and `export_print` of the arm and `export` here. Sizes live in `BU_Params.ipt`. After that `probe.py`, `checks.py`, `print_files.py`.
