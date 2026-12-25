# Two-storey base box for the slim arm

> **Replaced 2026-12-25 by the UR-type arm** (`hardware/base_ur/`). Kept as reference. `checks.py` needs the `robotic_arm` package
> of commit `ef03561`: the present one calculates the new arm.

PSU and mains below, electronics above (Mara, 2026-12-23). **Draft: nothing printed, no wiring checked. This text does not say that the box is safe to energise; Mara checks the wiring.**
Replaces the flat box in `../base/`, which stays as reference. Open `BS_Box.iam`; all sizes are in `BS_Master.ipt` (rule `DesignChecks`, result in `chk_fail`, 0 now).

![open](img/box_open.png)

![exploded](img/box_exploded.png)

![with the arm](img/box_with_arm.png)

| | Flat box, slim arm | **Two-storey** |
|---|---|---|
| Footprint with the J1 tile | 435 x 285 mm | **335 x 285 mm** |
| Height | 78 mm | 128.5 mm |
| Tipping still / 5 N push (limits 2.0 / 1.5) | 2.38 / 1.59 | **2.33 / 1.58** |
| Deck above the PSU, estimate, limit 55 C | no deck | 43 C at 100 W out and 25 C room; 54 C at 150 W and 30 C |
| Printed mass, solid | about 1.35 kg | 1.58 kg |

It passed every fallback check, so the flat layout was not needed. The thinnest margin is heat with more than 150 W for a long time in a hot room.

## Layout
- **Below:** PSU in the same direction, with the same four M4 screws, rails and exhaust as in the old box. Inlet on the +Y side. A closed wall runs along the whole front of the PSU.
- **Channel, 12 mm:** between that wall and the front wall. The arm's wires come in at the front, turn up and go through a slot in the deck.
- **Above:** Pi on a shelf at the arm's right (-Y), the two Unos in the middle, XL4015 and two fuse holders at +Y. The multiplexer is not in the box, it goes on the J1 turret (Mara, 2026-12-24).
- **PSU air:** slots in the right wall, a closed duct under the Pi shelf, a collar down to the PSU fan. Slots 1 764 mm2, collar about 2 100 mm2; the old lid grille had 1 555.
  Exhaust leaves only through the back wall below the deck. The same back wall got small extra slots for the 7 mm gap over the PSU.
- **Electronics air:** the driver fan blows in from the front, out through the back wall above the deck.
- **Shoulder height:** 180.4 mm above the table, because J1 stands on the 6 mm tile.

## Mains separation

| Test with a 2 mm probe on the real parts | Result |
|---|---|
| Mains bay to channel, electronics, PSU exhaust, fan duct | no path |
| PSU exhaust to electronics or fan duct | no path |
| Fan duct to electronics | no path |
| Control: seam bar left out / wire gate left out | path found, as it should be |

- The 24 V wires cross at one place: a notch in the wall, closed around two wires by `LeadGate`. **Leave no part of `SeamBar` or `LeadGate` out: they are the barrier.**
- All board screws end in blind holes. Deck screws end in solid columns or in the seam bar. The deck seam lies outside the mains bay.
- Changed against the old box: notch moved from beside the PSU terminals to 28 mm past them, about 40 mm from the inlet tabs (tab position from the old notes); deck 7.2 mm over the PSU top (the lid was 13.7). Inlet to wall is the same 64 mm.
- Taking the **deck** off opens the mains bay. Taking only the lid off does not. Unplug before removing the deck.
- Protective earth to the PSU case as before (`docs/psu.md`). Set the PSU to **230 V before it goes in**; the switch is hidden afterwards.

## Displays and cables

| Cable | Way | Notes |
|---|---|---|
| HDMI, USB-C supply | straight into the Pi through the right wall | plug bodies measured 12.7 x 9.6 and 11.2 x 7.1 mm: `hdmi_w`, `hdmi_h`, `usbc_w`, `usbc_h`; 0.3 mm air on each side. Side by side at most 14.8 mm on average, now 11.95 |
| Touch USB | from the Pi's USB socket, through the same insert | cable 5 mm assumed (`tch_d`) |
| Arm wires, 33 | foot window, clamp on the tile, channel, deck slot, clamp inside | smallest bend about 6.5 mm for single wires; leave about 250 mm from the front wall |
| USB-B at the Unos | straight plugs, 32 mm measured | free behind the plug: Uno A 15.4 mm to the back wall; Uno B 7.4 mm to the seam rib, 15.4 mm beside it. **Bend radius for a 5 mm cable (thickness assumed): Uno A about 13 mm; Uno B about 9 mm towards +Y, about 5 mm upwards.** Tight, try it with the real cables |
| 24 V | gate, channel, second deck slot, fuses | about 200 mm |

The insert is split at the plugs' middle: the opening is open at the top, so cables go in with their plugs on, and the lid closes it. Each cable is tied to a rest outside.
The display has its own case beside the box, outside the arm's reach: `../display_case/`. The block `BS_D_Display` here is only the old placeholder.

## Printed parts (PETG, 0.4 mm nozzle)

| Part | Size, mm | g | Printer | Orientation |
|---|---|---|---|---|
| Tray_L | 150 x 227 x 69 | 469 | A1 only | floor down |
| J1_Tile | 185 x 240 x 28 | 351 | A1 only | flat |
| Lid_L | 150 x 178.5 x 5 | 98 | A1; the mini only just | top face down |
| Deck_L | 150 x 174.5 x 57 | 193 | both (tight on the mini) | floor down |
| Deck_R, Tray_R, Lid_R | up to 150 x 111 x 57 | 156, 130, 63 | both | floor down, lid top down |
| PiShelf, SeamBar, FanCollar | up to 143 x 80 | 44, 28, 8 | both | flat; collar flange down |
| Insert_Low, Insert_Up | 140 long | 18, 19 | both | low: standing on the cable rest; up: standing |
| LeadGate, ClampTile, ClampDeck | up to 40 | 1, 3, 2 | both | flat; gate standing |

No supports planned. Bridges: seam bolt and window tops, wire openings up to 26 mm.

## Assembly
1. Inserts: tile 8 + 2, Deck_L 2. PSU to 230 V. Trays together (3 M3x12 below, 4 M3x16 in the ribs, nuts), then the tile (3 M3x12 with nuts in the channel).
2. PSU in, 4 M4x12 from the back, inlet, mains wiring. 24 V wires through the notch, LeadGate over them, SeamBar on the PSU.
3. Deck_L and Deck_R together (4 M3x16 from the +Y side, thread-forming), pull the wires through the slots, 8 M3x10 down, 10 M3x8 countersunk into the seam bar.
4. FanCollar, driver fan, shelf (4 M3x10 countersunk), Pi, Unos, small boards with one cable tie each.
5. J1 with 8 M3x10 countersunk from above, before J2 goes on. Arm wires through both clamps.
6. Cables, Insert_Up, lids (8 M3x10).

With the lid off you reach the fuses, the potentiometers on the drivers, all USB plugs and the Pi. The SD card has a window in the back wall; it sits just inside, so use tweezers.

## Checks

| Check | Result |
|---|---|
| Interference, 25 parts and stand-ins | none |
| Controls: Uno stack 47 and 49 mm | clash and alarm |
| Flex: driver fan 20 mm, PSU 51 mm high, HDMI plug 19 mm wide, storey 60 mm high | alarm in each case |
| Flex: HDMI plug 11 mm high, XL4015 70 x 43 mm | clear |
| Arm, 395 + 104 poses, 128.5 mm high outline | free with J1 within +-90 as long as J2 does not lean back past 183 deg; level arm free at every J1 |
| **Smallest gap at the side: 4.0 mm** | J1 +90, J2 lowered: outer face of the upper link (81 mm from the arm's plane) to the box front (85 mm). On the other side the closest part is the J2 can, 69.6 mm |
| **J1 past about +90 with J2 lowered: the upper link hits the box** | safe again with J2 at -7 deg or higher up to J1 +105, at -5 up to +120, at 0 up to +150. J1 -105 stays free (5 mm) |
| Arm to the rear and **lower than level**, or gripper low over the box | hits: 38 poses. The software needs the box as a keep-out block (x -235 to -85, y +-142.5, z up to 128.5) |

Tipping, heat and a second pose grid: `uv run python hardware/base_slim/checks.py`. The heat numbers are a hand estimate; the assumptions are in `deck_temperature`.

## Parts to have ready

| Part | Quantity |
|---|---|
| M3x8 / M3x10 / M3x12 / M3x16 socket or pan head | 10 / 18 / 6 / 14 |
| M3 countersunk x8 / x10 | 10 / 12 |
| M3 nut / M3 heat-set insert | 16 / 12 |
| M4x12 / M2.5x6 | 4 / 4 |
| Cable ties, small | 6 |

## Open points
- **Measure before printing the decks:** fuse holders (46 x 18 mm, assumed).
- Measured 2026-12-24 and now in the CAD: Uno stack, HDMI, USB-C and USB-B plugs, driver fan, XL4015.
- **USB-C cable rest:** the measured plug is 28.6 mm long, but only 15.2 mm of it fits between the Pi and the rest outside the wall. The rest stands 1.7 mm into the plug's path. Solve before printing `Insert_Low`; measure the HDMI plug's length too.
- The pictures above still show the old plugs, Uno stack and multiplexer holder.
- Heat, sag of the deck and rattling: only a real print shows them. Measure the deck once with the PSU loaded.
- `config/loads.toml` still holds the old footprint. **Not changed.**
- Drawings of the box are not made.

## Rebuild
Inside the Inventor MCP session: `base.py` and `sd.py` of `../arm/slim/cad/`, then `cad/master.py`, `cad/parts.py`, `cad/asm.py`.
