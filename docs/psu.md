# PSU and mains inlet

Mains side of the arm: IEC inlet module (C021) to the S-360-24 PSU (C001).
**Unplug the cord before touching anything on this page.** The switch alone does not make it
safe: a Schuko plug can go in either way round, so neutral and live can swap.

## Measurements for the end cap (2026-11-30)

The cap covers the terminal end of the PSU and holds the inlet, the 24 V fuses and the
output connector. Measured with calipers. Hole centres are derived from edge
measurements, assuming ~3.4 mm M4 tapped holes.

| Item | Value |
|------|-------|
| PSU (S-360-24) outer size | 214.3 x 113.7 x 50.3 mm |
| Fan | 60 mm fan, Ø57.6 mm opening, on top at the far end (away from the terminals), temperature controlled. Blows **into** the PSU. Centre 45.9 mm from the far end and 36.7 mm from the left long edge (2026-12-11) |
| Side face (with the 115/230 V switch) mounting holes | 4x M4. Terminal-end pair: centres 11.3 mm and 36.4 mm from the bottom, 32.6 mm from the terminal end (fit-tested 2026-12-10). Far-end pair: mirror image, same heights, 32.6 mm from the far end (181.7 mm from the terminal end); fit-test plate B screwed into all four holes (2026-12-11) |
| 115/230 V switch | on the 4-hole side face, recessed in a hole (does not stick out, so the pad cannot press it). Hidden once the PSU is bolted in: set it to 230 V before mounting |
| Other long side | 2 screw holes (positions not measured) |
| Bottom vent slots | two strips, 20 mm wide, along both long edges, from 30 mm to 182.8 mm from the terminal end (152.8 mm long). The PSU must not stand flat on a floor: it exhausts downward (measured 2026-12-11) |
| Top vent slots | start ~35 mm from the terminal end (photo estimate): the cap's top must stop before them |
| Terminal strip | open from above over the last ~20-25 mm (photo estimate) |
| Inlet cutout (body) | 46.3 x 26.6 mm |
| Inlet screw holes | 54.4 mm between centres (M3) |
| Inlet depth behind panel | 21.6 mm body; ~50 mm free space needed including the spade connectors |

Orientation: "left/right" looking at the terminal end with the PSU standing on its bottom; the
4-hole switch face is on the right.

## Inlet module map (measured 2026-11-30)

Front (where the cord goes): pin **A** = earth (top centre), pin **B** = left, pin **C** = right.
Back: tab **E** = top centre, tab **D** = upper left, tab **F** = lower left, a long metal
strap on the right (inside the fuse path), and the two switch tabs at the bottom.

| Continuity | Meaning |
|------------|---------|
| A - E | Earth |
| C - D | Neutral path, no fuse |
| B - F | Live path, **through the fuse** (beep stops with the fuse drawer out) |
| Switch tab - switch tab | Beep only with the switch on I. The switch has no internal connection to the rest of the module. |

## Wiring

```
E (earth tab)  ----------------------------------> PSU earth terminal (green-yellow)
D (plain tab)  ----------------------------------> PSU N
F (fused tab)  --[red jumper C033]--> switch tab 1
                                      switch tab 2 --------> PSU L
```
- Wire 0.75-1.0 mm2 stranded. Fully insulated female spade connectors on the module tabs.
  Check the tab width: the switch tabs may be 4.8 mm, not 6.3 mm. Fork terminals on the PSU screws.
- Crimp with a crimping tool (red insulated connectors = 0.5-1.5 mm2). Pull-test every wire.
- No bare metal visible. Use heat-shrink where a connector's insulation doesn't cover the tab.
- Fuse: 5x20 mm, 250 V, slow-blow (T), 4-5 A. Check the input current on the PSU label.

## Checks before the first plug-in (cord unplugged)

- [ ] pin A to PSU earth screw: beep
- [ ] pin C to PSU N: beep
- [ ] pin B to PSU L: beep **only** with switch on I and fuse in
- [ ] pins B and C to pin A: **no** beep (otherwise there is a short to earth)
- [ ] pin B to pin C, resistance mode, switch on I: **not** about 0 ohm
- [ ] PSU 115/230 V selector (if it has one) on **230**
- [ ] PSU terminal cover closed

## First power-up

1. Unplugged: screw two short test wires onto +V and -V, bring them out, close the cover.
   You then measure on those wires and never put a probe near L and N.
2. Nothing else connected to the 24 V side. No metal objects around the PSU.
3. Plug into a socket protected by an RCD, switch on. The PSU's LED lights up.
   **A burning smell, crackling or loud buzzing: pull the plug at once** (the plug, not the switch).
4. DC volts across the test wires: **24.0 V +- 0.5 V**. Adjust with the ADJ pot if needed
   (plastic screwdriver).
5. Run 10 min, then switch off and unplug. The case may be warm, not too hot to hold.
6. After switch-off, wait about 1 min before touching the wiring: the capacitors discharge slowly.
