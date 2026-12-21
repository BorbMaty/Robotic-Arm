# Load and CAD review (2026-12-21)

> **Superseded 2026-12-22** by the smaller 500 g arm (`docs/mechanics.md`). The numbers here describe
> the old 130/120/150 mm geometry; the spring option was rejected. Findings 1-8 still apply to the
> new design as things to avoid.

Can the arm carry itself and 250 g? Torques come from `uv run python -m robotic_arm.loads`
(weights and forces in `config/loads.toml`), geometry from a read-only review of every part in
`hardware/arm` and `hardware/base`.

**Result: don't print J2 yet.** The output-pin seats are overloaded, the housing has no mount,
and J2 and J3 have too little torque margin at realistic weights.

## How sure is this
- **Solid:** the geometry, the torque maths (reproduces the hand sums in `docs/mechanics.md`).
- **Estimated:** weights of J1, J3-J6 (not designed yet), J2 with infill.
- **Assumed:** motor torque 0.25 / 0.08 N*m and efficiency 0.7. All safety factors scale directly
  with both.
- **Not done:** a stress simulation. Inventor's Stress Analysis can't be scripted, and the flange
  has to change first. The pin stresses below are hand calculations.

## Torque and tipping, 250 g payload

Lowest safety factor over 8064 poses. Below 1 the motor slips. Target when holding: 2.

| Weights | Case | J1 | J2 | J3 | J4 | J5 | Tipping |
|---------|------|----|----|----|----|----|---------|
| Light | hold | - | 1.93 | 1.79 | 1.77 | 1.77 | 2.39 |
| Expected | hold | - | **1.39** | **1.41** | 1.60 | 1.60 | 1.93 |
| Expected | start/stop in 0.3 s | 2.96 | 1.32 | 1.32 | 1.49 | 1.48 | |
| Expected | stop in 0.05 s | **0.49** | 1.07 | 1.01 | 1.07 | 0.99 | |
| Expected | 5 N bump at the gripper | **0.85** | 1.03 | 0.91 | 0.77 | 0.77 | 1.28 (pushed down) |
| Heavy | hold | - | **1.03** | **1.11** | 1.43 | 1.43 | 1.62 |

J6 is above 7 everywhere. The start, stop and bump rows are upper bounds: all joints at once, worst
direction. Consequence for the firmware: every stop needs a ramp, the software stop included.

## Must be solved before printing J2

1. **Output-pin seats** (`Cycloid_J2_Output.ipt`). Eight 3 mm pins stand in PETG seats only 5 mm deep
   and stick out 11 mm. Force per pin `F = 4 T / (n r)` (ideal cycloid sharing), peak pressure
   `p = F / (d L) + 6 F (a + L/2) / (d L^2)` (rigid pin in its seat, `a` = 5.9 mm to the load):

   | J2 torque | 5 mm seat (now) | 7 mm | 8.5 mm |
   |-----------|-----------------|------|--------|
   | 5.7 N*m, expected weights | **~60 MPa** | ~35 MPa | ~26 MPa |
   | 7.9 N*m, motor limit | **~83 MPa** | ~48 MPa | ~36 MPa |

   Printed PETG yields at roughly 45-50 MPa, so the seats would go oval and the backlash would grow.
   The flange is 10 mm thick, so 8.5 mm seats fit. They need 3 x 20 mm pins (8 pieces).
2. **No mount on the housing** (`Cycloid_J2_Housing.ipt`). Nothing connects it to the shoulder, but
   the full J2 torque and the arm's weight have to pass there.
3. **Tilt play.** One ball row carries all tilting (up to ~2.6 N*m expected). Its groove clearance
   allows about +-1.3 mm sideways at the gripper, most of the +-2 mm target. Check it with a race test
   print; a second support further along the axis would fix it.
4. **`DogSlot` in `Cycloid_J2_Eccentric.ipt`** reports a broken reference. The shape is right today but
   may fail at the next parameter change.

## Must be solved before designing the other joints

5. **Side offset: 71 or 54 mm.** In the concept model the wrist centre is 54 mm from the J1 axis. The
   71 mm in `config/arm.toml` is the distance from the J2 output face. As configured, the gripper would
   be 17 mm off. The real turret design sets the final number.
6. **J3-J6 don't have the room.** A hollow-centre can needs about 108 mm diameter with a 42 mm
   motor and 90 mm with a 35 mm motor. The concept leaves 60 mm at J5 and 44 x 44 mm at J6. The wrist
   gets bigger and heavier, or uses another layout.
7. **`docs/mechanics.md` undercounts J5:** the J6 drive sits ~57 mm past the wrist centre.
8. **Concept model:** the turret and upper arm cut through the real J2 drive (9 clashes).

## Options for the missing torque

Holding safety factor, expected weights, 250 g unless stated. No option changes J1.

| Option | J2 | J3 | J4/J5 |
|--------|----|----|-------|
| Nothing | 1.39 | 1.41 | 1.60 |
| Spring at J2 (2 N*m, arm level) | 2.15 | 1.41 | 1.60 |
| J3 ratio 30:1 instead of 20:1 (a third slower) | 1.39 | 2.11 | 1.60 |
| Light drives: elbow 0.60 kg, wrist 0.25 kg each | 1.70 | 1.68 | 1.74 |
| Payload 100 g | 1.55 | 1.67 | 2.34 |
| **Spring + J3 at 30:1 + light drives** | **3.00** | **2.52** | 1.74 |

Recommended: the last row. `docs/mechanics.md` already names the spring as the fallback for J2, J3 is
not designed yet so its ratio costs nothing to change, and the light drives become weight budgets.
The spring also lowers the pin load. J4/J5 stay under 2 until the wrist motors are chosen.

## J2 test (M2)

The current pass mark, 7.5 N*m, equals a safety factor of only 1.3 at expected weights. New mark: holding
torque needed (from the simulation, after the decisions above) x 2. With the spring that is about
7.3 N*m at expected weights; without it, 11.3 N*m, which this motor and ratio can't reach (7.9).
