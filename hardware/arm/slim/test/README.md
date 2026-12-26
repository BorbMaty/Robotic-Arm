# Fit test: print this before any joint

`ST_FitTest.stl` (84 x 44 x 8 mm), `S6_Sun.stl` and `S6_Planet.stl` (the real J6 gears). Exported 2026-12-23 from the `.ipt` files, millimetres, already in print position.
Checked: closed surface, volume within 0.04 % and the same box as the CAD part. The STL files are not in git.

![test piece](fit_test.png)

## Print

| | Printer, nozzle | Layer | Walls | Infill |
|---|---|---|---|---|
| ST_FitTest, 2x: one on **each** printer | A1 with 0.4; A1 mini with 0.4 | 0.2 mm | 4 | 25 % |
| S6_Sun and S6_Planet, 1x each | A1 mini with the 0.2 nozzle, after the test piece | 0.1 mm | 4 | 100 % |

No supports, no brim, no scaling. Use the PETG and the profile that the arm will get, the same filament on both printers, and write the printer on the back. Let it cool before testing.
The sun stands on its teeth, the collar points up. Two such small gears get hot: print both at once, or add one more planet.

## Measure and try
Hold the piece with the ring on the left and the bearing seat at the bottom right. Sizes are the CAD holes; printed holes usually come out 0.1 to 0.2 mm smaller, that is what this test finds.

| Feature | Holes | Test with | Good | Result sets |
|---|---|---|---|---|
| Press fit 5 mm, row of 3 above the bearing seat | left to right **5.00 / 4.95 / 4.90** mm | 5 mm steel dowel | goes in with a vice or firm hammer taps, no white marks or cracks, can't be pulled out by hand | `c_press` = 5.00 - best hole (now 0.05) |
| Press fit 4 mm, top row | **4.00 / 3.95 / 3.90** mm | 4 mm steel dowel | the same | `c_press`, one value for both; if they disagree, tell me |
| Planet on its pin, column right of the rows | bottom to top **4.10 / 4.20 / 4.30** mm | 4 mm steel dowel | falls through or turns freely, no wobble you can feel | `c_pin` = (best hole - 4.00) / 2 (now 0.10) |
| M3 insert, **on the underside**, last column | 3.8 / 4.0 / 4.2 mm, 7 deep; seen from above bottom to top | insert and soldering iron | sinks in straight, little plastic pushed up, holds an M3 screw tightened by hand | hole size in the scripts, now 4.0 |
| Bearing seat | 19.00 mm, 5 deep, one size | 6800 bearing | pushed in with the thumbs, does not fall out, inner ring still turns freely | `c_brg`: too tight +0.05, falls out -0.05 mm (now 0, on the radius) |
| Ring, 48 teeth, module 0.75 | teeth 6 mm high | the planet, on a 4 mm dowel in the small floor hole | see below | `c_tooth` (now 0.10) and the choice of nozzle for the rings |

**Gears.** Push a 4 mm dowel into the small hole in the floor of the ring, planet on it, turn it by hand.
Good: it turns without a tight spot, with a little play. Binding everywhere: `c_tooth` + 0.05. Rough at a few teeth only: look for strings and blobs first. Teeth rounded off or missing on the ring: the rings of J5 and J6 need the 0.2 nozzle.
The sun goes between planet and centre, teeth down. **It has a D-shaped bore**, so it needs a 5 mm motor shaft with a flat, from below through the middle hole; a round 5 mm dowel does not fit. Without such a shaft hold it by hand and check only that the teeth match.

A change of `c_tooth` needs the gear scripts, not only the parameter.

## What you need

| Part | Without it |
|---|---|
| 6800 bearing (10 x 19 x 5), 1 | measure the seat: 18.95 to 19.05 mm on three diameters |
| Steel dowels 5 mm and 4 mm, 1 each, up to 20 mm long | measure the holes; the inner jaws of a caliper read small holes 0.05 to 0.1 mm too small, so this is only a rough value |
| M3 heat-set inserts, 3 | nothing to judge; compare the hole with the size on the packet |
| Motor shaft 5 mm with a flat | see gears |

By caliper alone: outside 84.0 x 44.0 x 8.0 mm (tells the scaling), bearing seat 19.0, planet 14.6 mm over the teeth, sun 10.6 mm. **The press fits can't be decided without the dowels.**

Write down for each printer: best hole of each row, seat diameter, ring yes or no. The CAD has one value per fit: if the printers differ by more than 0.05 mm,
the second one gets "X-Y hole compensation" in Bambu Studio, or all parts of one gearbox go to one printer.

# Second test: J2 housing ring and disc

`ST_RingTest.stl` (dia 85 x 14.3 mm, 28 g solid) and `ST_DiscTest.stl` (dia 69.5 x 6 mm, 20 g solid). Exported and checked like the first ones. Print them **after** the first test, so that a wrong fit is found on the cheaper piece.
Made by `ring_test.py` from the functions of the real parts: the ring is a slice of the J2 housing (room of one disc, rib with the 19 pin holes, 5 of the 9 mm of the 6811 seat), the disc is exactly `S2_Disc`.

![ring test](ring_test.png)

**Why a closed ring and not a 60 deg segment:** an open piece does not grip a bearing and shrinks differently, and the disc is only held if pins stand all around it. The disc is not wasted: if it fits, it is one of the two J2 discs.
No separate ring for the 65 mm 6810 of J1: 19 mm (first test) and 72 mm show whether the error grows with size, 65 mm lies between.

## Print
Both like the real parts: 0.4 mm nozzle, 0.2 mm layers, 4 walls, 25 % infill in the ring, 60 % in the disc, PETG, **same printer and filament for both**. One set on the A1. The real parts may also go on the mini: print a set there only if J2 will be printed there.
- Ring: as exported, bearing seat up. The rib inside overhangs by 3.6 mm: support **only under the rib**, none in the seat or the pin grooves. The real housing has the same step.
- Disc: as exported, bearing recess up, no support. Remove any elephant foot before measuring; it falsifies the lobes.

## Try

| Feature | CAD size | How | Good | Result sets |
|---|---|---|---|---|
| Large bearing seat | 72.00 mm | 6811, pushed in by hand; or caliper on three diameters | goes in with both thumbs, does not fall out, turns freely | `c_brg`, on the radius: new = old + (72.00 - measured) / 2 |
| Ring pins | 4.95 mm, 2.1 mm deep in the rib, a half-open groove below it | dowel 5 mm from the open side | pushed in firmly, stands straight, does not fall out when turned over | `c_press`: loose +0.05, does not go in or the rib cracks -0.05 |
| Pin circle | outside over a pin and the one 9 places further: 76.75 mm | caliper | 76.65 to 76.85 | nothing; a larger error means the printer's scaling |
| Disc size | 69.50 mm over opposite lobes | caliper, three directions | 69.4 to 69.6, all within 0.1 | `c_mesh`, see next row |
| Disc in the pins | 0.15 mm air per side | see below | drops in, rolls round without a tight spot, small play | `c_mesh`: jams +0.05; play clearly over 0.5 mm -0.05. Never below 0.05 |
| Output holes | 8.00 mm, 8 of them | caliper; or a 5 mm dowel in the hole, side to side travel 3.0 mm | 7.95 to 8.10 | `c_fit`, on the diameter: new = old + (8.00 - measured) |
| Small bearing in the disc | 26.00 mm, 5.25 deep | 6803 or caliper | as the large seat | `c_brg` |

**Rolling the disc:** ring on the table with the bearing seat down, pins in, disc from above onto the rib, either side up. Press it against one side and roll it round by hand; it turns slowly backwards.

`c_brg` is one value for all seats. If 19, 26 and 72 mm want different values, note all three: that needs a change in the scripts.
A change of `c_mesh` needs the disc script to be run again.

## What you need

| Parts | What it answers |
|---|---|
| nothing, only the caliper | seats, output holes and disc size, to about 0.05 mm. No press fit, no play |
| 3 to 5 dowels 5 mm | `c_press` and whether single lobes match the pins. **Not the play:** with 5 pins the disc is loose in more than a third of its positions |
| 7 dowels, in holes 1, 4, 6, 9, 12, 15, 17 | smallest set that always holds the disc; jamming shows, play comes out larger than in the real drive |
| **10 dowels, every second hole** | good answer: play about 0.4 to 0.6 mm from side to side when `c_mesh` is right |
| 19 dowels | the real drive: about 0.35 mm from side to side |
| one 6811 | feel of the large seat |

**Smallest useful set: one 6811 and 10 dowels 5x18.** J2 needs both anyway (two 6811, 19 dowels), so nothing is bought only for the test. Dowels of 12 to 18 mm also work. The 6803 can wait.
Pull the dowels out again and do not glue them. The play values are calculated for exact parts.

**Not answered by this test:** play of the output pins together with the hub, the real motion with the eccentric, torque, efficiency and wear. That needs the complete J2.
