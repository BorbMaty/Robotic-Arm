# Arm base: electronics enclosure + J1 tile

The arm's base is a printed box that holds all the electronics (PSU, Pi 4, both Uno + CNC
shield stacks, XL4015, driver fan) and the mains inlet, plus a tile in front
that carries the J1 drive. It replaces the PSU end cap (`hardware/psu_cap/`). Status and
handoff notes, as of 2026-12-11.

## Decisions (made by Mara, 2026-12-10)
- Fully enclosed PSU with the inlet, built into the arm base. Electronics box **behind** the arm.
- **All printed** base (no bought plate).
- An **internal wall** separates the mains bay (inlet, PSU terminals) from the low-voltage bay.
- ~~LCD power meter on the lid~~ **Dropped (Mara, 2026-12-11), no replacement.** The base holds
  no meter; the lid is a plain 3 mm wall where the cutout was.
- The PSU fan blows **into** the PSU (measured by Mara).
- PETG; Inventor via the inventor MCP. No E-stop: the inlet's switch is the power stop.

## Files
| File | What | Print |
|------|------|-------|
| `Base_Master.ipt` | **Source of truth.** One part with three solid bodies (Tray, Lid, Tile) and every parameter. Edit only this file. | - |
| `Base_Tray_L.ipt` / `Base_Tray_R.ipt` | Tray, derived from the master and cut at `seam_y` | floor down, no supports |
| `Base_Lid_L.ipt` / `Base_Lid_R.ipt` | Lid, derived and cut the same way | top face down (baffle points up) |
| `Base_J1_Tile.ipt` | J1 tile, derived | plate down |
| `Base_Electronics_Dummy.ipt` | Plain boxes for the PSU, Pi, Uno stacks (+ right-angle USB plugs), driver fan, inlet, and a Ø150 J1 drive envelope. Literal sizes, not linked to the master. | - |
| `Base.iam` | The five printed parts + the dummy, all grounded at the origin | - |
| `drawings/Base_Drawings.idw` (+ `.pdf`) | 6 A3 sheets: assembly with parts list and fasteners, one sheet per printed part. Ordinate dimensions from each part's outer faces. Refreshed 2026-12-11 (no meter). **Draft until Mara approves.** | - |

STLs are exported next to each part (git-ignored). Why derived parts: the halves come from one
parameter set, so they can't drift apart (the old cap and plate repeated their parameters by hand).

## Frame and layout
Origin on the J1 axis at floor level, X forward (toward the arm), Y left, Z up. Same frame in
every file, so all parts are grounded at the origin instead of constrained.

```
 top view, +Y up       back X=-335          X=-204           X=-100            X=+100
 Y=+142 +-----------------------------+-+--------------------+------------------+
        | mains bay: inlet on +Y wall |w| XL4015, fuses,     |                  |
        | PSU terminals, exhaust      |a|                    |                  |
 Y=+76  |- - - - - - - - - - - - - - -|l|                    |   J1 tile        |
        |                             |l|                    |   240 x 200 x 6  |
 Y=+37  |  PSU (214.3 mm along Y)     +-+--------------------|   J1 drive on    |
        |                             |    Uno B             |   6x M4, PCD 130 |
        |                             |    Uno A  (fan above)|                  |
        |  PSU fan (top, -Y end)      |    Pi 4              |                  |
 Y=-142 +-----------------------------+----------------------+------------------+
```
- Box 235 (X) x 285 (Y) x 75 mm + 3 mm lid. Seam at `seam_y` = 84 mm: left halves 226.5 mm
  wide, right halves 58.5 mm (all parts fit the 256 mm bed; largest 235 x 226.5 mm).
- The seam is bolted through flanges: a 10 mm floor flange (3x M3x16 + nut) and a rib in the
  front and back walls (2x M3x16 + nut each).
- The tile bolts to the box front wall through 3 tabs (M3x12 + nut). Width 240 mm comes from
  the tipping check (`docs/mechanics.md`, "Tipping"): SF 2.09 sideways, 2.35 forward.

## Mains bay and airflow
- PSU along Y at the back, `psu_gap` = 7 mm from the back wall and the mains wall. The fan
  (top, -Y end) draws through the lid grille. Air leaves through the PSU's side vents near
  the terminals into those 7 mm channels and the mains bay, then out through the slots in the
  back and +Y walls.
- Mains bay boundary: the mains wall (X = `mw_x0`, from Y = `mw_y0` = 37 mm to the +Y wall),
  the M4 pad and the rib behind the PSU (both at Y = 37-40, closing the channels), and the
  lid's baffle (same Y, from 1 mm above the PSU top up to the lid). So the low-V bay is
  closed off from 230 V while the lid is on. **The lid is not a mains barrier when it is off:
  unplug before opening.**
- The PSU is held by 2x M4x12 through the mains wall + pad into its side holes (fit-tested
  positions; max ~3 mm into the PSU case), plus locator ribs behind it.
- 24 V leads cross to the low-V bay through a 15 x 15 mm notch at the top of the mains wall.

## Parameters (Manage -> Parameters in `Base_Master.ipt`)
Every sketch is fully constrained and every dimension is a parameter expression.
Key ones: `box_x0/box_x1/box_hw/box_h`, `wall_t`, `floor_t`, `lid_t`, `psu_*` (measured PSU,
fit-tested M4 holes), `mw_*`, `seam_*`, `inlet_*` (fit-tested window and ears), `pi_x0/pi_y0`,
`uno_x0/unoA_y0/unoB_y0` (standard Uno R3 and Pi 4 hole patterns), `fan_psu_*`, `fan_drv_*`,
`tile_*`, `j1_pcd/j1_n`.

## Status
- [x] Tipping check (`docs/mechanics.md`).
- [x] Master modelled; every feature checked by its volume change against a hand calculation.
- [x] Derived halves, `Base.iam`, interference analysis: none (2026-12-10). The first run
  found the back lid boss 2 mm inside the PSU; fixed by `psu_gap` 5 -> 7 mm.
- [x] Meter moved onto Lid_R (`meter_y` 61 -> 113.5 mm; it left a 1.5 mm strip at the seam)
  and the first +Y wall exhaust slots shifted 4 mm clear of the back lid boss (2026-12-10).
  Volumes checked, interference none, STLs re-exported.
- [x] Meter dropped (2026-12-11): lid cutout removed from `sk_lid_cuts`, `meter_*` parameters
  deleted, meter box removed from the dummy. Lid_R +10 191 mm³ (= 79 x 43 x 3, as calculated),
  other bodies unchanged; interference none; `Base_Lid_R.stl` re-exported; drawings refreshed
  (they were also stale from the meter move). Local backups (git-ignored) in `backup_pre_meter_drop/`.
- [ ] Before printing, check (all guessed, all parameters):
  - PSU fan position (`fan_psu_y` = 35 mm from the far end, assumed): measure.
  - PSU side-vent positions (never measured): the exhaust channel assumes they are near the
    terminal end.
  - Uno stack height (45 mm assumed, with A4988 heatsinks) vs the driver fan at 65-75 mm.
  - **PSU 115/230 V switch:** `docs/psu.md` puts it on the side face with the M4 holes, the
    face that bolts against the M4 pad. Check it isn't covered or pressed by the pad; if it
    is, recess the pad. Pushed to 115 V, the PSU dies at the next power-up on 230 V.
  - USB B plugs of the 2 cables on hand: straight or angled, and which way they point.
- [ ] Print `Base_Tray_R` first (the small one): checks the inlet window in the real wall and
  the seam flange holes. Then `Base_Tray_L`: standoffs take the boards, PSU seats on the pad.
- [ ] J1 tile: the bolt circle is a placeholder until the J1 drive exists.

## Open questions
- Cables from J2-J6 must cross the rotating J1 joint (+-150 deg). With the J1 motor on its
  axis there is no hollow bore, so it needs a service loop from the front-wall notch. Decide
  when designing the J1 drive.
- No Ethernet/USB access to the Pi from outside (Wi-Fi assumed). Add a cutout if needed.
- XL4015 and fuse holders have no mounts yet (sizes not measured): cable ties or tape for now.
- Printed mass is ~1.2 kg if solid (986 cm³ of PETG); the tipping check assumed 0.56 kg.
  More base mass only adds stability. Redo the check with weighed parts.

## Tooling notes (Inventor MCP, 2027.1)
See `hardware/psu_cap/README.md` for the base notes. Learned here:
- `SplitFeatures.TrimSolid` ignored its remove-side argument (both directions kept the same
  side). The derived halves use an extrude cut through all from `wp_seam` instead
  (positive = removes Y > seam).
- A sketch on an XZ-based plane maps sketch x to world **-X**; dimensions are written as
  `abs(<world expression>)` so they stay positive.
- Iterating `UserParameters` with a Python `for` loop missed items; use `.Item(name)`.
- Expressions like `cos(0 * 360 deg / n)` fail to parse; write `cos(360 deg * k / n)`.
- Inventor shows parameter values with a decimal comma (Hungarian locale); values are right.
- Renaming bodies in a part whose bodies were all made with "new body" extrudes did not stick
  (`Base_Electronics_Dummy.ipt`: Solid1-7, Solid9, Solid10 = PSU, Pi4, UnoA, UnoA_USB, UnoB,
  UnoB_USB, DriverFan, Inlet, J1Drive; Solid8 was the meter, deleted 2026-12-11).

Drawings (`Base_Drawings.idw`, by gazlowe, 2026-12-10):
- The ISO title block has no material/scale/units fields: the set uses a custom title block
  "Base TB" with prompted entries. `Sheet.AddTitleBlock(def)` needs the location enum (29444)
  and a `VARIANT(VT_ARRAY|VT_BSTR)` prompt array, else E_INVALIDARG.
- `HoleTables.Add` fails on derived parts (no hole features): use ordinates + "Nx Ø" callouts.
- `view.DrawingCurves(occ)` gives a type mismatch through dynamic dispatch: call it through
  `_oleobj_.Invoke(..., DISPATCH_PROPERTYGET, 1, occ._oleobj_)`.
- No standard view orientation gives Z up: `kBottomViewOrientation` = view from -Y (X right,
  Z up); isometrics need a custom camera with `UpVector` (0, 0, 1).
- Hungarian locale: set the dimension style's `TrailingZeroDisplay = False` and
  `DecimalMarkerType = 41473` (decimal point); FormattedText font sizes need a comma.
- PDF export of all sheets: `Sheet_Range = 14082`; set `NameValueMap` values through
  `Invoke(DISPATCH_PROPERTYPUT)`.
- A parts-only parts list switches on the "Parts Only" BOM view in `Base.iam` and re-saves it
  (no geometry change).
