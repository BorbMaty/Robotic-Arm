# Wiring guide

Phase 1 goal: power the electronics safely and spin **one** motor from one driver, before
wiring the rest. Read the whole guide once before you start, and tick the checks as you go.

Hungarian PDF version with diagrams: `docs/wiring_hu/bekotesi_utmutato.tex` (it also covers
the mains part of `docs/psu.md`). **Update it in the same change** whenever this file or
`docs/psu.md` changes.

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
     (no power meter: dropped 2026-12-11; use the multimeter for 24 V checks)
       V+ --[inline fuse 5 A]--+--> CNC Shield #1 (Uno A) 12-36 V terminal
                               +--> CNC Shield #2 (Uno B) 12-36 V terminal
                               +--> 40 mm 24 V fan (C006) over the drivers
       V+ --[inline fuse 5 A]--> XL4015 IN  -> OUT 5.0 V -> MG996R servo (+5 V, GND)
       V- --> common ground: both shields, XL4015 IN-, fan
  Raspberry Pi 4: own USB-C 5 V 3 A supply. USB cables to Uno A and Uno B
  (they power the Unos' logic and carry serial).
```

Why this layout:
- **No separate E-stop (decided 2026-11-30): the inlet's mains switch is the power stop.**
  Switching it off cuts the 24 V, and the motors go limp after a short delay while the
  PSU's capacitors discharge. A raised arm
  drops when power is cut, so park it low while testing. The firmware has a software stop.
- **Plug the box into a switched power strip that lies in front of you, outside the reach of the arm.** On the flat box the
  inlet sits on the left wall towards the rear, so its own switch may be behind a moving arm. The strip's switch is the one to
  hit in an emergency. It doesn't replace unplugging before you touch the mains side.
- **The Pi doesn't share the servo's supply.** An MG996R stall pulls about 2.5 A in short
  bursts. On a shared 5 V rail those dips reset the Pi.
- **Fuses on the 24 V branches** (5 A, automotive blade type): the PSU can deliver 15 A, which
  is enough to burn a thin wire before the PSU's own protection reacts. The inlet fuse doesn't
  help here: a 15 A short at 24 V draws only ~2 A from the mains. Every 24 V load sits behind a
  fuse, the fan included (on fuse 1, decided 2026-12-10), because its thin leads burn first.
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
3. Check the fuse inside the inlet's drawer: for a 360 W PSU on 230 V, **4-5 A slow-blow (T)**,
   as in `docs/psu.md`. Note the rating you find in the inventory (C021).
4. Close the PSU's terminal cover if it has one.

Check (cord still unplugged): continuity from the inlet's earth pin to the PSU `PE` terminal
reads about 0 ohm.

First power-up (nothing connected on the 24 V side): plug in, switch on, and measure `V+` to
`V-`: **24.0 V +- 0.5 V**. Leave the PSU's `V-ADJ` potentiometer alone unless it is outside
that range. Switch off and unplug.

## 3. 24 V side

Wires: at least **0.75 mm2 (18 AWG)** from the PSU to the fuses and shields. Thin
breadboard jumpers are not for 24 V power.

Everything here sits inside the flat box (`hardware/base_ur/README.md`). The PSU's `V+`/`V-`
terminals are on the mains side of the internal wall. Run the 24 V leads through the opening in
that wall and close it round the wires with `LeadGate`. `TermCover` goes over the PSU terminals and
`LidMains` over the whole mains bay. **Unplug the cord before taking off any lid**, and never switch
on without all three in place.

1. PSU `V+` to two inline fuse holders (5 A each). `V+` and `V-` below are the PSU terminals.
2. Fuse 1 to the `+` screw terminal of both shields. Polarity is marked on the shield: **reversed polarity destroys the drivers.**
3. Fuse 2 to XL4015 `IN+`. `V-` to XL4015 `IN-` and to both shields' `-` terminals.
4. Fan (C006, 24 V): red to fuse 1 (after the fuse, with the shields), black to `V-`. Point it
   at the driver heatsinks.

Check: continuity from `V+` through fuse 1 to the shield's `+` terminal, and from `V-` to the
shield's `-` terminal. No continuity between `+` and `-`. Then power up and measure with the
multimeter (DC V): 24 V +- 0.5 V across each shield's terminals and at the XL4015 `IN`.

## 4. XL4015 (5 V for the servo)

1. **Set the output before connecting anything to it:** power the 24 V side with nothing on
   the XL4015 output, measure `OUT+` to `OUT-`, and turn the voltage potentiometer until it
   reads **5.0-5.2 V**. A new module often ships set to a higher voltage, and that would burn
   out the servo.
2. Only then connect the MG996R: red to `OUT+`, brown to `OUT-`. The servo signal (orange)
   goes to Uno B pin `A3` (the shield's `CoolEn` header). D9-D11 stay free: there are no
   endstops (the encoders replaced them).
   Leave the servo unconnected in phase 1.

## 5. CNC Shield V3 + A4988

**Before you power anything, check the shield:**
- Read the voltage printed on the large electrolytic capacitor near the power terminal.
  If it says **25 V**, replace it with a **35 V or higher** 100 uF part before using 24 V. Running
  a 25 V capacitor at 24 V is too close to its limit, and it can fail (bulge or pop).

**Pin map (fixed by the shield, follows the GRBL layout):**

| Axis slot | STEP | DIR | Endstop | Used on Uno A | Used on Uno B |
|-----------|------|-----|---------|---------------|---------------|
| X         | D2   | D5  | D9      | J1 base       | J4 wrist lift   |
| Y         | D3   | D6  | D10     | J2 shoulder   | J5 wrist turn   |
| Z         | D4   | D7  | D11     | J3 elbow      | J6 tool roll    |
| -         | -    | -   | -       | -             | gripper servo signal on A3 (`CoolEn` header) |
| all       | EN = D8, active LOW (shared by all drivers) | | | | |

Bench test 2026-12-14, Uno A: with the same command, Y (J2, C003) turns opposite to X and Z.
Set the direction per joint in the phase-2 config.

**Microstepping jumpers:** three jumpers under each driver (MS1, MS2, MS3). They depend on the firmware:

| Firmware | MS1 | MS2 | MS3 | Step | Microsteps per motor turn |
|---|---|---|---|---|---|
| `jog` (phase-1 test) | on | on | on | 1/16 | 3200 |
| `uno_a`, `uno_b` (the arm) | on | on | **off** | 1/8 | 1600 |

**Take the MS3 jumper off all six drivers before the arm runs** (power off). `microstep = 8` in `config/arm.toml` must match:
with 1/16 left in, every joint turns only half as far as commanded, and the collision check works with the wrong pose. 1/8 is
needed because the high-ratio joints would be too slow at 1/16 (`docs/mechanics.md`, "Speed"). Settings: Allegro A4988
datasheet, microstep resolution table.

**Driver insertion:** jumpers first, then the A4988, with the `EN` pin matching the `EN`
silk mark. Stick the heatsink on the driver IC (the square black chip), not on the pins.

## 6. Setting the current limit (Vref)

The A4988 limits the motor current to `I_max = Vref / (8 * R_sense)` (Allegro A4988 datasheet,
"Current Regulation" section; Pololu's A4988 carrier page gives the same formula).

1. Read **R_sense**: two small resistors next to the chip are marked `R100` (0.100 ohm),
   `R068` (0.068 ohm) or `R050` (0.050 ohm). Most clone boards are `R100`.
2. Pick **I_max**: start at **0.7 A** for every motor. The rated current of our Shengyang
   42BYGH motors is unknown (no datasheet; coil resistance not measured, 2026-12-11), so the
   start value comes from how the donor printer drove them. The Magician Max firmware
   (community Marlin 2.1 port of Mingda's vendor 1.6.7.7, `github.com/peekpt/Mingda-Magician-Max-Marlin-2.1`,
   `Configuration_adv.h`) runs its TMC2208s at these RMS currents. They are the port's
   values; the vendor binary that shipped on the printer was not checked and may differ:

   | Printer axis | RMS current | Peak = RMS * 1.414 (what A4988 I_max sets) |
   |--------------|-------------|--------------------------------------------|
   | X            | 0.50 A      | 0.71 A |
   | Y            | 0.70 A      | 0.99 A |
   | Z, Z2        | 0.60 A      | 0.85 A |
   | E0 extruder  | 0.50 A      | 0.71 A |

   Every motor ran at >= 0.71 A peak, so 0.7 A is safe for all of them. C005 (the only
   pancake, 22.2 mm) was the extruder motor: 0.71 A peak. C003 (39.1 mm) drove X and Y,
   so one C003 already ran at 0.99 A peak; C004 (33.1 mm) drove Z and Z2 (0.85 A peak). Unlike the TMC2208s (hold current
   = 50 %), the A4988 holds at full current, so a joint that holds still runs hotter than
   the motor did in the printer. Raise it only if a joint test (M2 for J2) needs more: steps of
   0.1 A up to 1.2 A max (the A4988's practical limit, fan running). After 10 min of holding
   you must be able to keep a hand on the motor for 5 s; if not, go back one step. This is
   an open-air bench test: inside a closed PETG can the motor runs hotter, so the M2 test
   checks the can temperature separately (PETG softens at ~75 C).
3. Compute `Vref = I_max * 8 * R_sense`. With R100 and 0.7 A: `0.7 * 8 * 0.1 =` **0.56 V**.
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

## 8. Joint encoders (I2C on the Pi)

One AS5600 magnetic encoder per joint, at the joint **output**, read by the Pi. They are
absolute within one turn, so the Pi knows every joint angle at power-on: **no limit switches
and no homing run** (decided 2026-12-10). The chips are geared and
turn faster than the joints, but every chip stays under one turn between the hard stops (J2 is the closest, 349 deg), so no
turn is lost.

```
Pi 3.3 V (pin 1), GND (pin 6), SDA GPIO2 (pin 3), SCL GPIO3 (pin 5)
  -> multiplexer 1 (PCA9548, address 0x70, in J1 in front of the motor)
       channel 0: J1    channel 1: J2    channel 2: J3    channel 3: J4
       channel 7 -> multiplexer 2 (PCA9548, address 0x71, in J5 on the motor)
                      channel 4: J5    channel 5: J6
     every encoder is an AS5600 (3.3 V, GND, SDA, SCL)
```
- Why a multiplexer: every AS5600 has the same fixed address (0x36), so six on one bus
  would collide. The TCA9548A switches one channel through at a time. Each channel is also a
  separate wire run, so the long arm cables don't all load one bus.
- **Where they sit (2026-12-25):** multiplexer 1 in the J1 can beside the motor, multiplexer 2 in the J5 can. The second one saves
  wires in the wrist: one pair of bus wires passes J4 instead of a run per encoder. No encoder may be wired straight to the Pi: it
  would answer at 0x36 together with whichever channel is switched on. 
- **Multiplexer 2 hangs on channel 7 of multiplexer 1**, so it answers only while that channel is on. J1 to J4: write `1 << (joint - 1)`
  to 0x70. J5 and J6: write `0x80` to 0x70, then `0x10` or `0x20` to 0x71.
- **Set multiplexer 2 to 0x71 before it goes into the arm:** connect its pin A0 to 3.3 V, A1 and A2 stay on GND. Both answer at
  0x70 as bought.
- Power them from **3.3 V**, not 5 V: the Pi's I2C pins are 3.3 V only, and 5 V pull-ups on
  a breakout board would push 5 V into the Pi. Check the breakout's pull-ups before connecting.
- Bought part: a **PCA9548** module. It is the same chip function as the TCA9548A (same
  0x70 address, same channel-select byte), so everything here applies.
- Cable through the arm: 28 AWG silicone wires, glued side by side into flat ribbons that roll up in the cable chamber of each joint
  (`hardware/arm/ur/`). The alarm cable planned earlier is too stiff and too thick for the chambers.
- In the ribbon put a GND wire beside SDA and one beside SCL, and keep the motor wires at the other edge: the motor current
  switches fast and would disturb the bus. Run the bus at 100 kHz or slower: I2C is meant for short traces, and the way to the
  wrist is ~1 m.
- **Pull-ups per channel:** the multiplexer isolates each channel, so the Pi's own pull-ups
  don't reach the encoders. Every channel needs pull-up resistors from SDA and SCL to 3.3 V,
  either on the AS5600 board or added. Measure each board unpowered (SDA to VCC, SCL to VCC):
  if there is no resistor, add **10 kohm** at the encoder end. Not 4.7 kohm: on the way to the wrist the pull-ups of the Pi, both
  multiplexers, the trunk and the channel work in parallel, and the chips would have to sink more than the 3 mA they are rated for
  (estimate in `hardware/arm/ur/README.md`).
- **DIR pin:** tie it to GND on all six boards. Left floating on many cheap boards, it makes the angle jump. If a joint counts
  the wrong way, change its sign in `config/arm.toml` (`[encoders]`, `direction`), not the wire: the signs there assume GND.
- **Calibrate before the first move of the arm (M7):** the software gives no joint angles until `reading_at_middle_deg` is
  measured and `calibrated = true` is set in `config/arm.toml`.
- Magnet: diametrically magnetised disc on the joint axis, sensor 0.5-3 mm from it
  (check the breakout's datasheet). Some shops call it "axial"; check it with the first
  board: turning the magnet one full turn must sweep the angle once through 0-360 deg.

Check: `i2cdetect -y 1` shows 0x70; after writing `0x80` to it, 0x71 appears too; after selecting each encoder channel, 0x36 appears.

## Still to do (later phases)
- Repeat section 6 and section 7 for every driver and motor.
