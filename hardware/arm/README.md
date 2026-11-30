# Arm CAD

Top-down CAD for the 6-DOF arm. Design basis and sizing: `docs/mechanics.md`.
Status and handoff notes, as of 2026-11-30.

## Files
- `Arm_Skeleton.ipt`: layout only, no solid. User parameters + one sketch `sk_layout`
  (side view on the XZ plane, fully constrained).
- `Arm.iam`: top assembly. The skeleton is grounded at the origin; joint modules will be
  placed against it.

## Frame and parameters
- Origin at the base's bottom centre, Z up, arm reaching along +X at J1 = 0.
  The sketch's X axis points to world -X (Inventor's XZ plane is mirrored), so the arm is
  drawn towards sketch -X.

| Parameter | Value | Meaning |
|-----------|-------|---------|
| `L1` | 100 mm | base bottom to shoulder axis (guess until the J1/J2 modules exist) |
| `L2` | 130 mm | shoulder axis to elbow axis |
| `L3` | 120 mm | elbow axis to wrist centre |
| `L_tool` | 60 mm | wrist centre to grip point |
| `q2`, `q3`, `q5` | 0 deg | pose angles for checking reach and clearance |

- Pose angles: `q2` is the upper arm from horizontal, `q3` the forearm relative to the upper
  arm, `q5` the tool relative to the forearm. Positive lifts the link (counter-clockwise seen
  from -Y). All zero = arm straight out horizontally, the worst case for gravity torque.
  These are layout angles only; the firmware's joint zero and limits come from homing and
  live in config files.
- The angle dimensions are `90 deg + q2`, `90 deg - q3`, `90 deg - q5`, measured against the
  vertical base line and two 10 mm construction lines that sit perpendicular to the upper arm
  and forearm. Why: an angle dimension between two collinear lines (0 or 180 deg) does not solve.
- Checked: zero pose gives elbow (130, 100), wrist (250, 100), tip (310, 100) mm; q2 = 45,
  q3 = -90 gives elbow (91.9, 191.9) mm as expected.

## Next
- [ ] Shoulder (J2) cycloid prototype, 45:1: parametric disc (`N`, eccentricity, ring-pin
  circle, pin diameter), ring housing, output, two discs 180 deg out of phase. Parts <= 240 mm
  (256 mm bed). Print, test load and backlash, then reuse the design for the other joints.
- [ ] Work points/axes at each joint in the skeleton, once a module needs to constrain to one.

## Tooling notes
Same Inventor MCP setup as `hardware/psu_cap/README.md` ("Tooling notes"). Additionally:
`Sketch.ConstraintStatus` 51713 = fully constrained, 51714 = under-constrained (checked on
Inventor 2027.1 against a free line).
