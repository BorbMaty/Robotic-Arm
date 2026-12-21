# Mechanics: joint sizing (first pass)

Sizing for the 6-DOF arm with a spherical wrist and a 3D-printed cycloidal drive at every
joint. It gives the reduction ratio and motor for each joint. **Every mass is an estimate**
and the motor torques are typical values, not measured: redo this table once the J2 prototype
is tested (M2) and the CAD gives real masses (phase 3).

## Layout

| Joint | Axis | Motor | Board slot |
|-------|------|-------|------------|
| J1 base | vertical (yaw) | C004 NEMA 17 | Uno A, X |
| J2 shoulder | horizontal (pitch) | C003 NEMA 17, 39.1 mm body (longest) | Uno A, Y |
| J3 elbow | horizontal (pitch) | C004 NEMA 17 | Uno A, Z |
| J4 forearm roll | along the forearm | C005 pancake, 22.2 mm body (if it passes M1), else to buy | Uno B, X |
| J5 wrist pitch | perpendicular to J4 | light motor (to buy) | Uno B, Y |
| J6 tool roll | perpendicular to J5 | light motor (to buy) | Uno B, Z |

J4, J5 and J6 intersect in one point, the wrist centre. That splits inverse kinematics into
position (J1-J3 place the wrist centre) and orientation (J4-J6), which has a closed-form
solution (Pieper's method, Craig, *Introduction to Robotics*, ch. 4).

Link lengths (parameters in the CAD skeleton):

| Symbol | Value | Meaning |
|--------|-------|---------|
| `L1` | 0.10 m | base bottom to shoulder axis (no effect on torque) |
| `L2` | 0.13 m | shoulder axis to elbow axis |
| `L3` | 0.12 m | elbow axis to wrist centre |
| `L_tool` | 0.15 m | wrist centre to the gripper's grip point (signed-off limit, `docs/requirements.md`; flange ~0.08 m out) |
| reach | 0.40 m | `L2 + L3 + L_tool`, arm straight out |

Each link is ~13 cm long, so it prints in one piece on the 256 mm bed.

## Assumptions

| Item | Value | Note |
|------|-------|------|
| Payload | 0.25 kg | object only, at the grip point |
| Gripper + MG996R | 0.12 kg | servo 55 g + printed jaws; centre of mass 0.115 m from the wrist centre (flange 0.08 m + half of the 0.07 m tool) |
| Wrist cluster (J4-J6 motors + drives + housing) | 0.70 kg | lumped at the wrist centre. Conservative: the J4 motor really sits near the elbow |
| Elbow joint (J3 motor + drive) | 0.45 kg | NEMA 17 ~0.30 kg + cycloid ~0.15 kg |
| Upper arm, forearm links | 0.15 kg each | at mid-length |
| NEMA 17 usable torque | 0.25 N*m | at moderate speed, ~60% of a typical 0.4 N*m holding torque. **Verify** |
| Light wrist motor usable torque | 0.08 N*m | pancake NEMA 17 / NEMA 14 class. **Verify when choosing the part** |
| Cycloid efficiency `eta` | 0.7 | estimate for a printed drive with steel pins. Measure on the prototype |
| Safety factor `SF` | 2 | covers acceleration, friction and mass underestimates |

## Torque per joint

Static joint torque with the arm horizontal (worst case for gravity):
`tau = g * sum(m_i * r_i)`, with `r_i` the horizontal distance from the joint axis to mass `i`
(static force balance, Craig ch. 5). Required ratio: `N >= SF * tau / (eta * tau_motor)`.

| Joint | sum(m*r), kg*m | Static `tau`, N*m | With SF, N*m | Motor N*m | Min. ratio | **Chosen** |
|-------|----------------|-------------------|--------------|-----------|------------|------------|
| J2 shoulder | 0.416 | 4.08 | 8.2 | 0.25 | 46.6 | **45:1** (SF 1.93) |
| J3 elbow | 0.189 | 1.85 | 3.7 | 0.25 | 21.2 | **20:1** (SF 1.89) |
| J1 base | (inertia, below) | - | 1.0 | 0.25 | 5.7 | **10:1** |
| J4 forearm roll | 0.051 | 0.50 | 1.01 | 0.08 | 18.0 | **20:1** |
| J5 wrist pitch | 0.051 | 0.50 | 1.01 | 0.08 | 18.0 | **20:1** |
| J6 tool roll | 0.005 | 0.05 | 0.10 | 0.08 | 1.8 | **20:1** |

Where the sums come from (`L_tool` = 0.15 m, sign-off 2026-12-10):
- J2: payload 0.25 x 0.40 + gripper 0.12 x 0.365 + wrist 0.70 x 0.25 + elbow 0.45 x 0.13
  + upper arm 0.15 x 0.065 + forearm 0.15 x 0.19.
- J3: payload 0.25 x 0.27 + gripper 0.12 x 0.235 + wrist 0.70 x 0.12 + forearm 0.15 x 0.06.
- J4/J5: payload 0.25 x 0.15 + gripper 0.12 x 0.115 (J4 is loaded like this when J5 is at 90 deg).
- J6: payload centre of mass assumed 0.02 m off the roll axis.
- J1 carries no gravity torque. Inertia about the base axis `I = sum(m*r^2) ~ 0.091 kg*m^2`;
  accelerating at pi rad/s^2 (180 deg/s^2) takes `I * alpha ~ 0.29 N*m`. The 1.0 N*m budget adds
  base-bearing friction and margin.

Why 10:1 for J1 when less would do: a single cycloid stage below ~10:1 needs a large
eccentricity and few, big lobes, which is harder to print well. 10:1 also gives 0.011 deg per
1/16 microstep. The wrist is 20:1 because the 150 mm tool needs ~18:1 at J4/J5; J6 needs far
less but takes the same design, so one 20:1 design serves J4-J6 (three copies of the same parts).

Shoulder and elbow: 45:1 and 20:1 were chosen for the 60 mm tool. With the 150 mm tool they
run at SF ~1.9 instead of 2. Kept on purpose: the motor torque and efficiency are still
assumed, and the M2 test replaces them with measured values; re-run this table then.
Shoulder: 45:1 is close to the limit of what one printed stage carries at ~8 N*m. It is the
first prototype for that reason. If it slips or wears, add an extension spring between the
base and the upper arm to cancel part of the gravity torque, before going to two stages.

## Tipping (printed base, 2026-12-10)

The base is printed and holds the electronics (`hardware/base/`): a J1 tile in front, the
electronics box (PSU, Pi, both Unos) behind it. Origin on the J1 axis, X forward.
Check: the arm stretched out horizontally with payload, static. It tips about the footprint
edge nearest the load when `sum(m_i * d_i)` beyond the edge exceeds the restoring moment
of everything behind it (moment balance about the tipping edge, Hibbeler, *Statics*, ch. 4).
`SF = restoring / overturning`.

| Mass | kg | Where |
|------|----|-------|
| Arm, moving (payload, gripper, wrist, elbow, links) | 1.82 | moment 0.420 kg*m about the J1 axis (J2 sums with the concept tool, grip point 0.415 m out; the signed-off 0.15 m tool gives 0.416, so the result stands) |
| J1 turret + drive + motor, J2 drive + motor | 1.15 | on the J1 axis |
| Base: PSU 0.80, electronics + wiring 0.55, printed PETG ~0.56 | 1.91 | centre of mass 190 mm behind the J1 axis |

| Footprint (tile width / box width) | J1 = 0 (forward) | J1 = 90 deg (sideways) |
|-------------------------------------|------------------|------------------------|
| 170 mm / 250 mm | 2.35 (edge 85 mm) | **1.30** (edge 93 mm) |
| **240 mm / 285 mm (chosen)** | 2.35 | **2.09** (edge 125 mm) |

Sideways is the worst case: the tile's front corners set the edge. The 240 mm tile (fits the
bed) gives SF > 2 everywhere, so the base does not need to be clamped to the desk. The clamp
tabs stay optional. Not included: acceleration loads from a hard J1 stop, and the mass
estimates themselves. Redo with weighed parts.

## Cycloid geometry (to detail in CAD)

Single-stage cycloidal drive: a disc with `N` lobes rolls inside a ring of `N + 1` pins, driven
by an eccentric on the motor shaft, and turns backwards once per `N` input turns, so the ratio
is `N:1`. Output pins pass through holes in the disc. Two discs 180 deg out of phase cancel
the vibration of the eccentric mass. Parameters per drive: lobe count `N`, ring-pin circle
diameter, pin diameter, eccentricity `e`, output-pin count and diameter.

Rough size check, shoulder: 46 ring pins on a ~100 mm circle gives a ~6.8 mm pin pitch, enough
for 3 mm steel pins.

## Speed

Joint speed `omega = f_step / (200 * microstep * N)` turns/s (200 full steps per motor turn).
The step rate `f_step` the Uno can produce per axis depends on the firmware: AccelStepper is
documented at roughly 4 kHz on a 16 MHz Arduino; a timer-interrupt step generator (as in GRBL)
reaches 10 kHz or more. Phase 2 has to measure this.

| Joint | Ratio | 1/16 step, 4 kHz | 1/8 step, 4 kHz | 1/8 step, 10 kHz |
|-------|-------|------------------|-----------------|------------------|
| J2 shoulder | 45:1 | 10 deg/s | 20 deg/s | 50 deg/s |
| J3, J4-J6 | 20:1 | 23 deg/s | 45 deg/s | 113 deg/s |
| J1 | 10:1 | 45 deg/s | 90 deg/s | 225 deg/s |

Conclusion: high-ratio joints want **1/8 microstepping and a timer-based step generator**.
The cycloid's reduction already makes 1/8 step smooth at the output.

Until moves have an acceleration ramp, `config/arm.toml` caps the rate at 2.4 kHz (1.5 motor
turns/s from standstill): 12 deg/s at J2, 27 at J3-J6, 54 at J1.

## Open points
- Motor torque is assumed, not measured: bench test skipped 2026-12-14 (`docs/roadmap.md`, M1).
  C003 is proven in the M2 test; C004 and C005 in their own joints.
- Pick the J5/J6 wrist motors (+ J4 if C005 is too weak) from a datasheet.
- Weigh real parts after the first prints and redo the table. The hollow-centre can adds
  ~222 cm³ of printed PETG per J2-size joint (motor plate + can) and moves the motor 36 mm
  off-axis: redo the J2/J3 sums and the tipping check with the real masses.
- Measure the shoulder prototype: efficiency, backlash, stiffness under 7.5 N*m.
- Backdriving: when power is cut, the 45:1 shoulder may or may not hold the arm. Test it and
  park the arm low until then (`docs/wiring.md` section 1).
