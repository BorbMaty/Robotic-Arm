# Wiring guide

Phase 1 goal: power the electronics safely and spin **one** motor from one driver, before
wiring the rest. Read the whole guide once before you start, and tick the checks as you go.

## 0. Safety rules (read first)

- **Mains (230 V AC) can kill.** Touch the inlet, the switch or the PSU's L/N/PE terminals
  only when the power cord is **unplugged**, not just switched off. After unplugging, wait about
  1 min: the PSU's capacitors stay charged for a while after the power is removed.
- **Protective earth (PE)** must run from the inlet to the PSU's earth terminal, and to any
  metal frame. Never leave it out: it is what trips the fuse if a live wire touches the case.
- **Never plug or unplug a stepper motor while its driver has power.** The voltage spike
  from the motor coil destroys the A4988 instantly.
- **Driver orientation:** the A4988's `EN` pin goes to the shield's `EN` mark. Inserting a
  driver backwards destroys it (and possibly the shield) the moment power is applied.
- Before power-up, measure with the multimeter instead of assuming. Every check below gives
  the expected value.

## 1. Power topology

```
230 VAC wall
  -> IEC C14 inlet, fuse + switch (C021)
  -> S-360-24 PSU (C001): L, N, PE in / 24 V out (V+, V-)
       V+ --[inline fuse 5 A]--+--> CNC Shield #1 (Uno A) 12-36 V terminal
                               +--> CNC Shield #2 (Uno B) 12-36 V terminal
       V+ --[inline fuse 5 A]--> XL4015 IN  -> OUT 5.0 V -> MG996R servo (+5 V, GND)
       V+ --> 40 mm 24 V fan (C006) over the drivers
       V- --> common ground: both shields, XL4015 IN-, fan
  Raspberry Pi 4: own USB-C 5 V 3 A supply. USB cables to Uno A and Uno B
  (they power the Unos' logic and carry serial).
```

Why this layout:
- **No separate E-stop (decided 2026-11-30): the inlet's mains switch is the power stop.**
  Switching it off cuts the 24 V, and the motors go limp after a short delay while the
  PSU's capacitors discharge. Keep the switch within reach at the front of the desk. A raised arm
  drops when power is cut, so park it low while testing. The firmware has a software stop.
- **The Pi doesn't share the servo's supply.** An MG996R stall pulls about 2.5 A in short
  bursts. On a shared 5 V rail those dips reset the Pi.
- **Fuses on the 24 V branches** (5 A, automotive blade type): the PSU can deliver 15 A, which
  is enough to burn a thin wire before the PSU's own protection reacts.
- **One common ground:** the servo signal from Uno B means nothing unless the servo's GND
  is tied to the Uno's GND. Here the XL4015's input and output ground are joined, and the
  shields tie the Uno GND to PSU V-.

## 2. Mains side (PSU input)

**Use `docs/psu.md`**: it has the measured inlet map and the exact wiring. The steps below
are the general version.

Do this with the cord **unplugged**.

1. **Check the PSU's 115/230 V selector** (a small slide switch on many S-360-24 units, near the
   terminals). It must read **230 V**. On 115 V, plugging into a 230 V outlet destroys the PSU.
   If there is no switch, the label says "full range" or the input is auto-ranging.
2. Inlet (C021) to PSU: brown/live to `L`, blue/neutral to `N`, green-yellow to the `PE`
   (earth symbol). Reuse the donor leads (C029 fork terminals, C033 spade jumper) where they
   came from; take photos of the original wiring before you change anything.
3. Check the fuse inside the inlet's drawer: for a 360 W PSU on 230 V, **3.15 A to 5 A slow-blow**
   is typical. Note the rating you find in the inventory (C021).
4. Close the PSU's terminal cover if it has one.

Check (cord still unplugged): continuity from the inlet's earth pin to the PSU `PE` terminal
reads about 0 ohm.

First power-up (nothing connected on the 24 V side): plug in, switch on, and measure `V+` to
`V-`: **24.0 V +- 0.5 V**. Leave the PSU's `V-ADJ` potentiometer alone unless it is outside
that range. Switch off and unplug.

## 3. 24 V side

Wires: at least **0.75 mm2 (18 AWG)** from the PSU to the fuses and shields. Thin
breadboard jumpers are not for 24 V power.

1. PSU `V+` to two inline fuse holders (5 A each).
2. Fuse 1 to the `+` screw terminal of both shields. Polarity is marked on the shield: **reversed polarity destroys the drivers.**
3. Fuse 2 to XL4015 `IN+`. PSU `V-` to XL4015 `IN-` and to both shields' `-` terminals.
4. Fan (C006, 24 V): red to `V+`, black to `V-`. Point it at the driver heatsinks.

Check: continuity from PSU `V+` to the shield's `+` terminal, and from PSU `V-` to the
shield's `-` terminal. No continuity between `+` and `-`.

## 4. XL4015 (5 V for the servo)

1. **Set the output before connecting anything to it:** power the 24 V side with nothing on
   the XL4015 output, measure `OUT+` to `OUT-`, and turn the voltage potentiometer until it
   reads **5.0-5.2 V**. A new module often ships set to a higher voltage, and that would burn
   out the servo.
2. Only then connect the MG996R: red to `OUT+`, brown to `OUT-`. The servo signal (orange)
   goes to Uno B pin `A3` (the shield's `CoolEn` header; D11 is the Z endstop, which J6 needs).
   Leave the servo unconnected in phase 1.

## 5. CNC Shield V3 + A4988

**Before you power anything, check the shield:**
- Read the voltage printed on the large electrolytic capacitor near the power terminal.
  If it says **25 V**, replace it with a **35 V or higher** 100 uF part before using 24 V. Running
  a 25 V capacitor at 24 V is too close to its limit, and it can fail (bulge or pop).

**Pin map (fixed by the shield, follows the GRBL layout):**

| Axis slot | STEP | DIR | Endstop | Used on Uno A | Used on Uno B |
|-----------|------|-----|---------|---------------|---------------|
| X         | D2   | D5  | D9      | J1 base       | J4 forearm roll |
| Y         | D3   | D6  | D10     | J2 shoulder   | J5 wrist pitch  |
| Z         | D4   | D7  | D11     | J3 elbow      | J6 tool roll    |
| -         | -    | -   | -       | -             | gripper servo signal on A3 (`CoolEn` header) |
| all       | EN = D8, active LOW (shared by all drivers) | | | | |

**Microstepping jumpers:** three jumpers under each driver (MS1, MS2, MS3). Put **all three
on** for 1/16 step. That gives 200 x 16 = 3200 microsteps per motor revolution: smoother and
quieter, and fine for the phase-1 test. 6 drivers x 3 = 18 jumper caps. The high-ratio joints
may later need 1/8 step to reach a usable speed (`docs/mechanics.md`, "Speed").

**Driver insertion:** jumpers first, then the A4988, with the `EN` pin matching the `EN`
silk mark. Stick the heatsink on the driver IC (the square black chip), not on the pins.

## 6. Setting the current limit (Vref)

The A4988 limits the motor current to `I_max = Vref / (8 * R_sense)` (Allegro A4988 datasheet,
"Current Regulation" section; Pololu's A4988 carrier page gives the same formula).

1. Read **R_sense**: two small resistors next to the chip are marked `R100` (0.100 ohm),
   `R068` (0.068 ohm) or `R050` (0.050 ohm). Most clone boards are `R100`.
2. Pick **I_max**: start at **0.8 A** for every motor. That is safely below the A4988's
   ~1 A limit without a fan and enough for testing. Raise it towards 1.0-1.2 A only once
   you know the motor's rated current (phase 0) and the fan is running.
3. Compute `Vref = I_max * 8 * R_sense`. With R100 and 0.8 A: `0.8 * 8 * 0.1 =` **0.64 V**.
4. Measure: 24 V on, Uno on USB, **motor disconnected**. Black probe on shield GND, red probe
   on the driver's potentiometer (the metal top of the trim pot). Turn it slowly with a
   ceramic or plastic screwdriver until the meter shows the target Vref. Clockwise usually
   raises it.
5. Write each driver's Vref on a piece of tape on the board.

## 7. Connecting one motor (phase 1 test)

1. Everything off (24 V off **and** USB unplugged).
2. Find the motor's coil pairs: measure the resistance between motor wires. Two wires
   showing a few ohms are one coil; no continuity means different coils. The 4-pin plug on
   the shield goes `1A 1B 2A 2B` (coil 1, coil 2). If the motor only vibrates instead of
   turning, one coil is swapped in the middle: swap the two wires of **one** coil (power off!).
3. Plug the motor into the **X** slot of shield #1.
4. USB to the PC, then 24 V on, then run the jog test (`firmware/README.md`).

Pass criteria:
- The motor turns both ways, smoothly, without skipping or buzzing.
- After 5 min of jogging, the driver heatsink is warm but you can keep a finger on it.
  If it is too hot to touch, lower Vref or add the fan.
- With the mains switch off, the motor goes limp within about a second.

## Still to do (later phases)
- Endstop microswitches: wire the `NC` contact between the endstop pin and GND, with the
  internal pull-up enabled in firmware. Then a broken wire reads the same as "switch hit",
  so a fault stops the joint instead of letting it run into the frame. Details in phase 2.
- Repeat section 6 and section 7 for every driver and motor.
