# Arm CAD

Top-down CAD for the 6-DOF arm. Design basis and sizing: `docs/mechanics.md`.

## Contents
| Path | What | Status |
|------|------|--------|
| `Arm.iam`, `Arm_Skeleton.ipt` | top assembly and layout sketch (parameters + `sk_layout`, side view on the XZ plane). No joint is placed in it yet | old link lengths, see below |
| `j1/` | base drive, turntable, shoulder bracket | accepted 2026-12-22 |
| `j2/` | shoulder drive `J2v2` | accepted 2026-12-22 |
| `j3/` | elbow drive | accepted 2026-12-22 |
| `slim_study/` | slim UR3-like arm, layout study | **chosen 2026-12-22**, replaces `j1/`-`j3/` and `wrist/`; not detailed yet |
| `j4/` | printed planetary for the arm above | feasibility study, first stage reused in the slim J2 |
| `form_study/` | covers over the arm above | superseded |

Each joint folder has its own README. The first J2 and the concept model are in `../archive/`.
**Keep a joint's files together:** Inventor finds the parts of an assembly by their folder.

## Frame and parameters
- Origin at the base's bottom centre, Z up, arm reaching along +X at J1 = 0.
  The sketch's X axis points to world -X (Inventor's XZ plane is mirrored), so the arm is
  drawn towards sketch -X.

The skeleton still has the old arm; the current lengths are in `docs/mechanics.md` (110 / 100 / 100 mm).

| Parameter | Value | Meaning |
|-----------|-------|---------|
| `L1` | 100 mm | base bottom to shoulder axis (guess until the J1/J2 modules exist) |
| `L2` | 130 mm | shoulder axis to elbow axis |
| `L3` | 120 mm | elbow axis to wrist centre |
| `L_tool` | 150 mm | wrist centre to grip point (signed-off maximum, 2026-12-10; `docs/requirements.md`) |
| `q2`, `q3`, `q5` | 0 deg | pose angles for checking reach and clearance |

- Pose angles: `q2` is the upper arm from horizontal, `q3` the forearm relative to the upper
  arm, `q5` the tool relative to the forearm. Positive lifts the link (counter-clockwise seen
  from -Y). All zero = arm straight out horizontally, the worst case for gravity torque.
  These are layout angles only; the firmware's joint zero comes from the joint encoders
  (zero offsets) and the limits are soft limits, both in config files.
- The angle dimensions are `90 deg + q2`, `90 deg - q3`, `90 deg - q5`, measured against the
  vertical base line and two 10 mm construction lines that sit perpendicular to the upper arm
  and forearm. Why: an angle dimension between two collinear lines (0 or 180 deg) does not solve.
- Checked: zero pose gives elbow (130, 100), wrist (250, 100), tip (400, 100) mm; q2 = 45,
  q3 = -90 gives elbow (91.9, 191.9) mm as expected. Re-checked 2026-12-10 with `L_tool` =
  150 mm: sketch still fully constrained; at q2 = 45, q3 = -90, q5 = -45 the tip is at
  (176.8, -42.9) mm, i.e. below the base's bottom face (layout only, no table modelled).

## Tooling notes
Same Inventor MCP setup as `hardware/archive/psu_cap/README.md` ("Tooling notes"). Additionally:
`Sketch.ConstraintStatus` 51713 = fully constrained, 51714 = under-constrained (checked on
Inventor 2027.1 against a free line).

Learned on the J2 redesign (2026-12-10, Inventor 2027.1):
- `DimensionOrientationEnum`: kHorizontalDim = 19201, kVerticalDim = 19202, kAlignedDim =
  19203. Read enums from the type library instead of guessing
  (`app._oleobj_.GetTypeInfo().GetContainingTypeLib()`). A wrong orientation gives
  `kDriverLostHealth` (11780) on the sketch's feature, not an error.
- `SketchLine.StartSketchPoint` / `EndSketchPoint` (and on equation curves and arcs) come back as
  untyped COM objects: wrap them as
  `Dispatch(obj._oleobj_.Invoke(obj._oleobj_.GetIDsOfNames("StartSketchPoint"), 0, DISPATCH_PROPERTYGET, 1))`.
- `AddAsTwoPointCenteredRectangle` + `centrePoint.Merge(projectedOrigin)` gives a fully
  constrained centred rectangle. `AddCoincident` between those two points fails.
- Call `doc.Update()` after building a sketch and before `ExtrudeFeatures.Add`, or Add fails
  (work-plane offsets set by expression are not applied until the update).
- A join extrude with a through-all extent ends in `kDriverLostHealth`: use a distance.
- `CircularPatternFeatures.Add` failed on several features. `CreateDefinition` + `ComputeType
  = kIdenticalCompute` (47361) + `AddByDefinition` works.
- Equation curves: inside trig functions a unitless `t` is in **degrees**, so linear terms need
  `t * PI / 180 ul`. An involute starting exactly at t = 0 (cusp on the base circle) gives a
  closed profile that will not extrude: start at t = 1 deg. `SetEquation` on a constrained
  curve does not move its constrained points cleanly: rebuild the sketch instead.
- `psi` is a unit (pounds per square inch), so it cannot be a parameter name.
- STL translator option `Resolution`: 0 = High (0.003 mm sag on r 11), 1 = Medium (0.009),
  2 = Low, 3 = very coarse, 4 = custom (the default). Set it through
  `Invoke(..., DISPATCH_PROPERTYPUT, 0, "Resolution", 0)` on the NameValueMap.
- `MeasureTools.GetMinimumDistance` returns a tuple `(distance_cm, context)`.
- A document opened only as a reference (not visible) cannot `Activate()`; edit it without
  activating.
