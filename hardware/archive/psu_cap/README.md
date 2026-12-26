# PSU end cap

> **Superseded (2026-12-10):** the PSU now sits in the printed arm base, `hardware/base/`.
> The fit-tested values below (inlet window, M3 ears, M4 hole positions) carry over there.
> Kept for its measurements and tooling notes.

Printed cap that covers the terminal end of the S-360-24 PSU (C001) and holds the mains
inlet module (C021), the two 24 V fuses and the 24 V output connector. Status and handoff
notes for whoever picks this up next (human or Claude session), as of 2026-11-30.

## Why a cap, not a full box
- The PSU's metal case is already closed. The only exposed live part is the terminal strip
  at one end, so only that end needs covering.
- The printer is a **Bambu A1 mini (180 x 180 x 180 mm bed)**; the A1 is out of service. A full
  box (~300 x 130 x 66 mm) would need 4+ parts. The cap (~90 x 125 x 65 mm) prints in one piece.
- The PSU fan (60 mm, top, far end, temperature controlled) stays unobstructed.

## Decisions (made by Mara)
- **No E-stop.** The inlet's mains switch is the power stop. See `docs/wiring.md` section 1.
- **Inventor** for CAD (via the inventor MCP), not OpenSCAD.
- **PETG** (ASA warps on the open-frame A1 mini; PLA softens near a warm PSU).
- Cap contents: inlet module (horizontal, on the end wall), 2x inline blade fuse holders
  (5 A, inside), XT60 panel-mount output (female on the cap), cable-tie anchor points.
- Lid or access closed with screws, not snap fits.

## Inputs
All measurements are in `docs/psu.md` ("Measurements for the end cap"). Key numbers:

| Item | Value |
|------|-------|
| PSU outer size | 214.3 x 113.7 x 50.3 mm |
| Side mounting holes (side with the 115/230 V switch) | 2x M4, centres 11.3 / 36.4 mm from bottom, 32.6 mm from terminal end |
| Other long side | no holes, so the cap gets a lip that hooks under the PSU |
| Top vents | start ~35 mm from the terminal end, so the cap's top overlap is at most ~30 mm |
| Side vents | near the terminal end, under the cap, so the cap gets matching slots |
| Inlet cutout | 46.3 x 26.6 mm body; M3 ears at 54.4 mm centres; ~50 mm free depth behind the panel (21.6 mm body + spade connectors) |

The hole centres were derived from edge-to-edge caliper readings assuming ~3.4 mm tapped holes;
the fit test below checks them.

## Status
- [x] Mains wiring done and documented (`docs/psu.md`, `docs/wiring.md`).
- [x] Fit-test plates modelled: `PSU_Cap_FitTest.ipt` (STL exported next to it, git-ignored).
  - Plate A 80 x 45 x 3: inlet window 46.7 x 27.0 (+0.4 print clearance), 2x Ø3.4 at 54.4 mm.
  - Plate B 40 x 50.3 x 3: hole gauge, 2x Ø4.5 at (32.6, 11.3) and (32.6, 36.4) from the
    left/bottom corner (left edge = terminal end, bottom edge = PSU bottom).
- [x] Fit test printed and passed (2026-12-10): inlet window, M3 ears and both M4 hole
  positions fit as modelled, so the cap keeps these values.
- [x] Full cap modelled (2026-11-30), **before** the fit test, so expect parameter tweaks:
  - `PSU_Cap_Shell.ipt`: open-bottom shell, 99.5 x 119.5 x 53.2 mm. Print **top face down**,
    no supports (the inlet window top bridges 46.7 mm). Top overlap 30 mm (vents), side walls
    42 mm (to reach the M4 holes on the switch side, -Y). End wall: inlet window + 2x M3 ears,
    XT60 cutout + 2 screw holes. 4 corner bosses with Ø2.5 pilots for M3 self-tapping screws.
    5 vent slots per side over the PSU, 2 cable-tie anchors under the top (3.6 mm ties).
  - `PSU_Cap_Plate.ipt`: 4 mm bottom plate, 4x M3 with Ø6.5 x 2 counterbores. Its part under
    the PSU is the lip on the side without holes. The PSU sits on it, so it is raised 4 mm at
    the cap end: shim the far end or mount the PSU on the plate.
  - Frame: X = 0 at the PSU terminal end (PSU along +X), Z = 0 at the PSU bottom, Y = 0 centred.
  - Every dimension is a named user parameter (Manage -> Parameters) and every sketch is
    fully constrained. The plate repeats the shared parameters; change both files together.
  - `PSU_Cap.iam`: shell + plate + `PSU_S360_24_Dummy.ipt` (a plain box at the measured PSU
    size). All three share the frame above, so they are grounded at the origin instead of
    constrained. Interference check: none (2026-11-30).
- [ ] Before printing the cap, check: fit-test result (inlet window, M4 positions); real XT60
  cutout and screw pitch (`xt60_*`, guessed); side vent positions (`vent_*`, guessed: the PSU's
  side vents were not measured); that the 115/230 V switch does not stick out past the case side;
  nothing protruding from the PSU bottom under the plate.
- [ ] Print, fit, then update `docs/psu.md` with the assembly order and the 24 V wiring inside the cap.

## Not yet bought
2x inline blade fuse holders + 5 A fuses, XT60 panel-mount connector. Design for standard
parts (XT60 panel cutout, typical blade fuse holder), and make those sizes parameters.

## Open questions
- Whether the earth path is one continuous green-yellow wire. Mara said "standard green-yellow
  cable", but an earlier photo looked like two wires. Confirm before the first plug-in.
- PSU input current from its label (fuse check): assumed ~4 A at 230 V, so a T4A-T5A fuse.

## Tooling notes (Inventor MCP)
- The server lives at `C:\tools\inventor-mcp`, registered for this project with local scope
  (`claude mcp get inventor`). Start Inventor first, then call `connect`.
- Installed: **Inventor 2027.1**; the server and skill were written for 2026. If an enum or COM
  error appears, see `C:\tools\inventor-mcp\docs\inventor-api-notes.md`.
- `draw_rectangle(x, y, w, h)` takes the **centre**, not a corner.
- `extrude(..., extent_type="all")` = through-all (not `"through_all"`).
- In `execute_python`, `comp` is not bound right after `create_part` in the same call:
  use `app.ActiveDocument.ComponentDefinition`.
- Check each cut by its volume change (the tools print `V ... (-N mm³)`).
- Branch: `feat/psu-end-cap` (cut from `docs/hardware-plan`, neither merged; there is no remote yet).
