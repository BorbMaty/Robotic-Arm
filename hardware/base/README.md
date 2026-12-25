# Arm base: electronics enclosure + J1 tile

The arm's base is a printed box that holds all the electronics (PSU, Pi 4, both Uno + CNC
shield stacks, XL4015, driver fan) and the mains inlet, plus a tile in front
that carries the J1 drive. It replaces the PSU end cap (`hardware/archive/psu_cap/`). Status and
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
| `Base_Electronics_Dummy.ipt` | Plain boxes for the PSU, Pi, Uno stacks (+ right-angle USB plugs), driver fan, inlet, and a Ø150 J1 drive envelope. The PSU box takes `psu_xb/xf/y0/y1/z0/h` from the master (parameters-only derive, 2026-12-11); the other boxes are still literal sizes. | - |
| `Base.iam` | The five printed parts + the dummy, all grounded at the origin | - |
| `drawings/Base_Drawings.idw` (+ `.pdf`) | 6 A3 sheets: assembly with parts list and fasteners, one sheet per printed part. Ordinate dimensions from each part's outer faces. Refreshed 2026-12-11 (no meter; PSU on rails, M4 through the back wall). **Draft until Mara approves.** | - |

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
- PSU on two printed rails, bottom at Z = `psu_z0` = 11 mm (8 mm air gap), top at 61.3 mm.
- Box 235 (X) x 285 (Y) x 75 mm + 3 mm lid. Seam at `seam_y` = 84 mm: left halves 226.5 mm
  wide, right halves 58.5 mm (all parts fit the 256 mm bed; largest 235 x 226.5 mm).
- The seam is bolted through flanges: a 10 mm floor flange (3x M3x12, X = `seam_bx1..3` =
  -310/-260/-130) and a rib in the front and back walls (2x M3x16 + nut each). The floor-flange
  nuts drop into top-loading slots in Tray_L (`seam_nut_*`: 5.9 x 2.8 mm, open to the top, floor
  at Z 4.8 so the nut's corner rests there and it centres on the hole; 1.2 mm wall to the
  flange face, 2.0 mm bearing wall to the seam). Why: the PSU terminal rail ends 2.2 mm in front
  of the flange face, so there is no room to hold a loose nut there. M3x12 because an M3x16
  would hit that rail (tip at Y 74 vs rail end 75.8); the M3x12 tip ends flush with the flange
  face and sticks 1.6 mm out of the nut (`chk_bolt_eng`, `chk_bolt_rail`, `chk_nut_wall`).
  Fit the floor bolts before the PSU.
- The tile bolts to the box front wall through 3 tabs (M3x12 + nut). Width 240 mm comes from
  the tipping check (`docs/mechanics.md`, "Tipping"): SF 2.09 sideways, 2.35 forward.

## Mains bay and airflow
- PSU along Y at the back, `psu_gap` = 7 mm from the back wall and the mains wall. Its 4-hole
  switch face (115/230 V) faces the back wall (-X). It stands on two cross rails under its
  vent-free ends (0-30 mm and 182.8-214.3 mm from the terminal end), `psu_air` = 8 mm high, so
  the bottom vents breathe.
- Airflow: the fan (top, centre 45.9 mm from the far end, 36.7 mm from the +X edge) draws
  through the lid grille (9 slots 57.6 x 3 over the measured fan) and blows into the PSU. The
  PSU exhausts downward into the 8 mm plenum between the rails. A skirt along the +X side of
  the plenum (in the mains-wall channel, between the rails) closes it there, so the exhaust
  leaves only to -X: into the back channel and out through 19 back-wall slots (3 x 45, Z 3-48,
  pitch 7, Y from 4 mm past the far pad to 3.7 mm short of the mains boundary). The PSU's heat
  does not go into the low-V bay. The old back and +Y wall slots in the mains bay stay.
- Mains bay boundary: the mains wall (X = `mw_x0`, from Y = `mw_y0` = 37 mm to the +Y wall),
  the mains rib (+X channel) and the terminal-end back pad (-X channel), both from Y = 37 mm
  up to the PSU top, and the lid's baffle (Y = 37-40, from 1 mm above the PSU top up to the
  lid). Under the PSU, the terminal-end rail spans both channels from Y = 45.8 mm (vent end)
  to the terminal end. It overlaps the rib and the pad by 3.6 mm (`chk_seal_rib`,
  `chk_seal_pad`), so the plenum has no path into the mains bay. The PSU's own bottom vents
  between Y = 37 and 45.8 open into the plenum (low-V side). Only the PSU's metal case is there,
  as along the rest of its length. So the low-V bay is closed off from 230 V while the lid is on.
  **The lid is not a mains barrier when it is off: unplug before opening.**
- The PSU is held by 4x M4x12 (no washer) from outside the back wall, through the wall (3 mm)
  and two pads (7 x 12.4 mm, at the hole pairs, over the vent-free ends) into the switch-face
  holes: 2 mm of thread into the PSU (`chk_m4_eng`, max 3 mm by `chk_m4_max`). The mains rib
  on the +X side is a plain locator, 0.4 mm (`psu_clr`) clear of the PSU.
- 24 V leads cross to the low-V bay through a 15 x 15 mm notch at the top of the mains wall
  (Y 60-75, Z 60-75: `lead_*`), level with the raised PSU top.

## Parameters (Manage -> Parameters in `Base_Master.ipt`)
Every sketch is fully constrained and every dimension is a parameter expression.
Key ones: `box_x0/box_x1/box_hw/box_h`, `wall_t`, `floor_t`, `lid_t`, `psu_*` (measured PSU,
fit-tested M4 holes), `mw_*`, `seam_*`, `inlet_*` (fit-tested window and ears), `pi_x0/pi_y0`,
`uno_x0/unoA_y0/unoB_y0` (standard Uno R3 and Pi 4 hole patterns), `fan_psu_*` (follow the
measured `psu_fan_d/dx/dy`), `fan_drv_*`, `tile_*`, `j1_pcd/j1_n`, `j1_mot_w/j1_mot_y/j1_cs`. PSU mounting (2026-12-11):
`psu_air`, `psu_z0`, `psu_vent0/1`, `psu_clr`, `m4_len`, `exb_*` (back-wall exhaust), `lead_*`.
Design-rule checks, all must stay > 0 (Manage -> Parameters, comment starts with CHECK):
`chk_head` (baffle >= 6 mm over the PSU), `chk_m4_eng`, `chk_m4_max`, `chk_seal_rib`,
`chk_seal_pad`, `chk_exb`, `chk_air` (gap >= 6 mm), `chk_nut_wall` (>= 1.2 mm behind the nut),
`chk_bolt_eng` (bolt >= 1 mm past the nut), `chk_bolt_rail` (bolt tip clear of the PSU rail).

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
  (they were also stale from the meter move). Local backups (git-ignored) in `../archive/backups/backup_pre_meter_drop/`.
- [x] PSU mounting reworked from Mara's measurements (2026-12-11): M4 moved from the mains
  wall to the back wall (4 holes into the switch face), PSU raised 8 mm on rails with a
  plenum to new back-wall exhaust slots, lid grille on the measured fan, baffle raised 8 mm,
  24 V notch made parametric. Volumes vs hand calculation, per feature: Tray +65 367.3 mm³
  (rib +418.0, holes +146.3, pads +1 577.3, rails +70 920.7, exhaust -7 695.0), Lid -4 580.4
  (grille -1 515.6, baffle -3 064.8), Tile 0; all as calculated. Flexed `psu_air` 6/10 mm:
  no sick features. Halves still split cleanly (all changes on the L halves, Y < 75.8),
  interference none, STLs re-exported, drawings refreshed. Local backups in
  `../archive/backups/backup_pre_psu_rails/`.
- [x] Seam floor-flange nut slots (2026-12-11): the nuts at X -310/-260 could not be fitted
  behind the PSU rail. 3 top-loading M3 nut slots in Tray_L (`SeamNutSlots`, all 3 bolts for
  one assembly method), floor bolts M3x16 -> M3x12, bolt X positions made parameters.
  Tray_L -328.9 mm³ (= 3 x (5.9 x 2.8 x 8.175 - pi x 1.7² x 2.8), as calculated), other parts
  unchanged; flexed `seam_h` 8/12, `seam_nut_wo` 1/1.6, `seam_nut_af` 5/6, `seam_y` 86/88: no sick
  features; interference none; `Base_Tray_L.stl` re-exported. Drawing: DETAIL D + note 8 added
  on the Tray_L sheet, hole callouts and parts list updated in the `.idw`. The derived-body rebuild left the
  Tray_L views bound to the old body (empty views); re-bound by hiding and showing the body
  in each view, PDF re-exported. Local backups in `../archive/backups/backup_pre_seam_slots/`.
- [ ] Before printing, check (all guessed, all parameters):
  - Uno stack height (45 mm assumed, with A4988 heatsinks) vs the driver fan at 65-75 mm.
  - PSU 115/230 V switch faces the back wall once mounted: set it to **230 V before
    mounting** (`docs/psu.md`).
  - USB B plugs of the 2 cables on hand: straight or angled, and which way they point.
- [ ] Print `Base_Tray_R` first (the small one): checks the inlet window in the real wall and
  the seam flange holes. Then `Base_Tray_L`: standoffs take the boards, PSU sits on the
  rails and its 4 holes line up with the back-wall holes.
- [x] J1 tile fitted to the real J1 drive (2026-12-22): 44.5 x 44.5 mm opening at X = 0, Y = -46 for the J1 motor
  (`J1MotorOpening`), six M4 holes on PCD 130 countersunk from below, Ø9 at 90 deg (`J1Countersinks`, M4x12).
  Tile -12 167.8 mm³ (opening -11 881.5, countersinks -286.3), as calculated; Tray and Lid unchanged; interference
  none; `Base_J1_Tile.stl` re-exported. `j1_mot_y` must equal `a_gear` in `../arm/j1/J1_Params.ipt` (typed by hand, no link).
  Strength: with 10 N*m carried by the tile alone, 11 MPa across the opening (8 before), PETG yields at about 45. In use the
  tile lies on the table and J1's stand stiffens it. Local backups in `../archive/backups/backup_pre_j1_tile/`.
- [ ] `Base_Drawings.idw` and its PDF still show the old tile: refresh the tile sheet (opening, countersinks), then
  check for empty views.
- [ ] The first time `Base.iam` is opened, Inventor may offer to update and save the tray and lid parts, because the master is newer.
  Their shape doesn't change; saving is fine.

## Open questions
- Cables from J2-J6 go up through the middle of the J1 drive (`../arm/j1/README.md`, "Cables").
- No Ethernet/USB access to the Pi from outside (Wi-Fi assumed). Add a cutout if needed.
- XL4015 and fuse holders have no mounts yet (sizes not measured): cable ties or tape for now.
- Printed mass is ~1.35 kg if solid (1 061 cm³ of PETG after the PSU rails, 2026-12-11); the tipping check assumed 0.56 kg.
  More base mass only adds stability. Redo the check with weighed parts.

## Tooling notes (Inventor MCP, 2027.1)
See `hardware/archive/psu_cap/README.md` for the base notes. Learned here:
- `SplitFeatures.TrimSolid` ignored its remove-side argument (both directions kept the same
  side). The derived halves use an extrude cut through all from `wp_seam` instead
  (positive = removes Y > seam).
- A sketch on an XZ-based plane maps sketch x to world **-X**; dimensions are written as
  `abs(<world expression>)` so they stay positive.
- Iterating `UserParameters` with a Python `for` loop missed items; use `.Item(name)`.
- Expressions like `cos(0 * 360 deg / n)` fail to parse; write `cos(360 deg * k / n)`.
- Inventor shows parameter values with a decimal comma (Hungarian locale); values are right.
- In `execute_python`, `body` (like `doc`, `comp`) is re-bound before every call: a helper
  function named `body` is silently replaced. Use another name.
- `view.DrawingCurves()` on a part view needs its optional argument: call it through
  `_oleobj_.Invoke(dispid, 0, DISPATCH_PROPERTYGET, 1, pythoncom.Empty)`. Ordinate members
  are added with `OrdinateDimensionSet.AddMember(sheet.CreateGeometryIntent(curve))`; for a
  circle that gives its centre.
- A parameters-only link: `DerivedPartComponents.CreateDefinition(master)`, `ExcludeAll()`,
  then `IncludeEntity = True` on the wanted `Parameters` items (used by the dummy).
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
