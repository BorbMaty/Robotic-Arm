# Mechanics: joint sizing

> **Superseded 2026-12-25** by the UR-type arm. Everything after this table describes the 110 + 100 mm arm with a spherical wrist. The assumed
> motor torques, the efficiency and the method still apply. Present numbers: `docs/simulation-report.md`, joint details: `hardware/arm/ur/`.
>
> | Joint | Axis | Motor | Ratio | Board slot | SF holding 0.5 kg |
> |---|---|---|---|---|---|
> | J1 base | vertical | C003 | 11 | Uno A, X | no holding load |
> | J2 shoulder | lift | C003 | 72 (4 x 18) | Uno A, Y | 2.35 |
> | J3 elbow | lift | C004 | 42 | Uno A, Z | 2.89 |
> | J4 wrist lift | lift, parallel to J2 and J3 | C005 | 36 | Uno B, X | 2.55 |
> | J5 wrist turn | across J4 | NEMA 14, to buy | 25 | Uno B, Y | 2.74 |
> | J6 tool roll | along the tool | NEMA 14, to buy | 5 | Uno B, Z | 2.86 |

Sizing for the 6-DOF arm with a spherical wrist: 500 g payload, redesigned 2026-12-22 (smaller
arm, two-stage J2 and J3, no spring). The weights are **budgets** and the motor torques are
**assumed, not measured**: redo this after the J2 test (M2) and once CAD gives real masses.
Numbers come from `uv run python -m robotic_arm.loads` (`config/loads.toml`, `config/arm.toml`).

## Layout

| Joint | Axis | Motor | Drive | Board slot |
|-------|------|-------|-------|------------|
| J1 base | vertical (yaw) | C003 | cycloid 10:1 | Uno A, X |
| J2 shoulder | horizontal (pitch) | C003 | gears 3:1 + cycloid 20:1 = 60:1 | Uno A, Y |
| J3 elbow | horizontal (pitch) | C004 | gears 3:1 + cycloid 10:1 = 30:1 | Uno A, Z |
| J4 forearm roll | along the forearm | C004, beside the elbow | cycloid 10:1 | Uno B, X |
| J5 wrist pitch | perpendicular to J4 | C005 pancake (unproven) | 30:1, layout open | Uno B, Y |
| J6 tool roll | perpendicular to J5 | light motor (to buy) | flat planetary ~5:1 | Uno B, Z |

Why the heavy C003 is at J1: its weight there loads no joint, and J1 has the least margin in a
sudden stop. At J4 every gram is lifted by the shoulder, so the 62 g lighter C004 goes there
(Mara, 2026-12-22).

J4, J5 and J6 intersect in one point, the wrist centre. That splits inverse kinematics into
position (J1-J3) and orientation (J4-J6), which has a closed-form solution (Pieper's method,
Craig, *Introduction to Robotics*, ch. 4).

| Symbol | Value | Meaning |
|--------|-------|---------|
| `L1` | 0.16 m | base bottom to shoulder axis; can drop with the smaller J2 can |
| `L2` | 0.11 m | shoulder axis to elbow axis |
| `L3` | 0.10 m | elbow axis to wrist centre |
| `L_tool` | 0.10 m | wrist centre to grip point (limit, `docs/requirements.md`) |
| reach | 0.31 m | arm straight out |

## Weight budgets

The safety factors below hold only if the CAD stays within "expected".

| Part | Expected, kg | Heavy, kg | Distance |
|------|--------------|-----------|----------|
| Upper arm link | 0.15 | 0.20 | 0.055 m from the shoulder |
| J3 drive + motor | 0.60 | 0.75 | at the elbow |
| Forearm link / cables | 0.15 / 0.05 | 0.20 / 0.10 | 0.05 m past the elbow |
| J4 drive + motor | 0.49 | 0.59 | 0.03 m past the elbow |
| J5 drive + motor | 0.25 | 0.32 | wrist centre |
| J6 drive + motor | 0.25 | 0.32 | 0.057 m past the wrist centre |
| Gripper + MG996R | 0.12 | 0.12 | 0.07 m past the wrist centre |
| Payload | 0.50 | 0.50 | grip point, 0.02 m off the J6 axis |

## Torque per joint

Static torque `tau = g * sum(m_i * r_i)` (Craig ch. 5), largest over the pose grid. The drive gives
`tau_motor * N * eta`, with `eta` = 0.7 (estimate). Safety factor SF = gives / needs, target 2.

| Joint | Motor, N*m | Ratio | Gives, N*m | Needs, N*m | SF expected | SF heavy |
|-------|------------|-------|------------|------------|-------------|----------|
| J2 | 0.25 | 60:1 | 10.5 | 4.74 | 2.22 | 1.89 |
| J3 | 0.25 | 30:1 | 5.25 | 2.05 | 2.56 | 2.27 |
| J4 | 0.25 | 10:1 | 1.75 | 0.71 | 2.46 | 2.33 |
| J5 | 0.08 | 30:1 | 1.68 | 0.71 | 2.36 | 2.23 |
| J6 | 0.08 | 5:1 | 0.28 | 0.10 | 2.85 | 2.85 |

J2 by hand: 0.15 x 0.055 + 0.60 x 0.11 + 0.20 x 0.16 + 0.49 x 0.14 + 0.25 x 0.21 + 0.25 x 0.267
+ 0.12 x 0.28 + 0.50 x 0.31 = 0.483 kg*m, x 9.81 = 4.74 N*m.

J1 carries no gravity torque. A stop from top speed in 0.05 s needs 1.6 times what J1 can give, so
**every stop needs a ramp**, the software stop included; 0.3 s gives SF 3.8.

## J2 two-stage drive (J2v2)

- **Why two stages:** 45:1 in one cycloid needs 46 ring pins, which made the can 144 mm wide. The
  existing gear pair was 1:1 and reduced nothing. A 3:1 pair in front of a 20-lobe disc needs only
  21 pins.
- **Gears 13/39, module 1** (accepted by Mara, 2026-12-22): the motor sits 26 mm off the axis,
  which gives a 110 mm can. The 18/54 pair planned first put it 36 mm out, where the motor's
  corners need a 128.5 mm can. 13 teeth need a profile shift against undercut. Root stress ~16 MPa
  at 0.25 N*m (Lewis), well below PETG's ~45 MPa. The motor gear's tooth tips are 0.52 mm wide:
  print the gears with the 0.2 mm nozzle.
- **Output pins:** the force per pin grows as the pin circle shrinks. `F = 4 T / (n r)`, seat
  pressure `p = F/(d L) + 6 F (a + L/2)/(d L^2)` (`docs/load-review.md`). Eight 5 mm pins on
  r = 20 mm in 12 mm deep seats, a = 5.9 mm: 14 MPa holding (4.7 N*m), 30 MPa at the motor limit
  (10.5 N*m). 3 mm pins would be far above PETG's strength.
- **Weak point, disc wear:** contact pressure on the cycloid disc (Hertz) is 44 MPa holding and
  65 MPa at the motor limit, around or above PETG's yield. Watch it in the M2 test.
- **Bearings:** two 6810s carry the output, so it can't tilt like the old single ball row. The
  housing bolts to the shoulder by its front face (accepted 2026-12-22).
- Result in CAD: 110 mm wide, 109.7 mm long, ~0.89 kg. Details: `hardware/arm/j2/README.md`.

## Tipping

Arm level with 500 g, worst J1 angle, footprint 240 mm tile / 285 mm box (`hardware/base/`).
SF = restoring / overturning moment (Hibbeler, *Statics*, ch. 4).

| Weights | Standing still | 5 N push down at the gripper |
|---------|----------------|------------------------------|
| Expected | 2.78 | 1.86 |
| Heavy | 2.57 | 1.86 |

No desk clamp needed. Redo with weighed parts.

## Cycloid geometry (to detail in CAD)

Single-stage cycloidal drive: a disc with `N` lobes rolls inside a ring of `N + 1` pins, driven
by an eccentric on the motor shaft, and turns backwards once per `N` input turns, so the ratio
is `N:1`. Output pins pass through holes in the disc. Two discs 180 deg out of phase cancel
the vibration of the eccentric mass. Parameters per drive: lobe count `N`, ring-pin circle
diameter, pin diameter, eccentricity `e`, output-pin count and diameter.

The J2 numbers are in "J2 two-stage drive" above.

## Speed

Joint speed `omega = f_step / (200 * microstep * N)` turns/s (200 full steps per motor turn).
The step rate `f_step` the Uno can produce per axis depends on the firmware: AccelStepper is
documented at roughly 4 kHz on a 16 MHz Arduino; a timer-interrupt step generator (as in GRBL)
reaches 10 kHz or more. Phase 2 has to measure this.

| Joint | Ratio | 1/16 step, 4 kHz | 1/8 step, 4 kHz | 1/8 step, 10 kHz |
|-------|-------|------------------|-----------------|------------------|
| J2 shoulder | 60:1 | 7.5 deg/s | 15 deg/s | 38 deg/s |
| J3, J5 | 30:1 | 15 deg/s | 30 deg/s | 75 deg/s |
| J1, J4 | 10:1 | 45 deg/s | 90 deg/s | 225 deg/s |
| J6 | 5:1 | 90 deg/s | 180 deg/s | 450 deg/s |

Conclusion: high-ratio joints want **1/8 microstepping and a timer-based step generator**.
The cycloid's reduction already makes 1/8 step smooth at the output.

Until moves have an acceleration ramp, `config/arm.toml` caps the rate at 2.4 kHz (1.5 motor
turns/s from standstill): 9 deg/s at J2, 18 at J3 and J5, 54 at J1 and J4,
108 at J6.

## Open points
- Motor torque is assumed, not measured: bench test skipped 2026-12-14 (`docs/roadmap.md`, M1).
  C003 is proven in the M2 test; C004 and C005 in their own joints.
- Pick the J6 motor (+ J5 if C005 is too weak) from a datasheet.
- Weigh real parts after the first prints and redo the table.
- Measure the shoulder prototype: efficiency, backlash, stiffness under 10 N*m.
- Backdriving: when power is cut, the 60:1 shoulder may or may not hold the arm. Test it and
  park the arm low until then (`docs/wiring.md` section 1).
