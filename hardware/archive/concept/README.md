# Concept model (placeholder, 2026-12-01)

![Concept, pose q2 = 45, q3 = -90, q5 = -45](Arm_Concept.png)

`Arm_Concept.iam`: what the finished arm could look like, to judge proportions and packaging.
Only the J2 drive is real (`../cycloid_j2/Cycloid_J2.iam`); everything else is a block or cylinder sized
for what it will hold (NEMA 17 / pancake motor + drive, MG996R gripper). Not for printing.

- Pose it with the assembly user parameters `q1`-`q6` (deg; same sign convention as the
  skeleton: +q2/q3/q5 lift, +q1 turns counter-clockwise seen from above, +q4/q6 right-hand
  about the link axis). Each joint is a flush + axis mate + angle constraint.
- Parts (`Concept_*.ipt`) are each modelled in their own joint frame: origin on the joint
  axis at the drive's output face, X along the link. The next joint is the work plane
  `pl_Jn` + work axis `ax_Jn`. Link lengths `L2`, `x_j4`, `x_wc` are part parameters, not
  linked to `Arm_Skeleton.ipt`.
- Checked: all 21 constraints healthy; no interference at zero pose and three working poses.
  Fully folded poses (q2 = 90, q3 = -160; q3 = q5 = -120) collide, so those need joint limits.

What the concept shows (to feed back into `docs/mechanics.md`):
- **Shoulder height:** the Ø144 mm J2 drive needs the shoulder axis at ~160 mm, not the
  100 mm `L1` guess.
- **Tool length:** J6 drive + motor (~80 mm) plus the gripper put the grip point ~165 mm past
  the wrist centre, not 60 mm. Redoing the `docs/mechanics.md` sums with only the payload
  (at 0.165 m) and gripper (at ~0.12 m) moved gives minimum ratios of ~47 for J2 (45 chosen),
  ~22 for J3 (20 chosen) and ~20 for J5 (10 chosen). **Resolved by the requirements sign-off
  (2026-12-10):** the grip point is at most 150 mm from the wrist centre (`L_tool` = 150 mm in
  the skeleton), the wrist J4-J6 go to 20:1 (one design), and J2 45:1 / J3 20:1 are kept at a
  safety factor of ~1.9 until the M2 test measures the motor torque and drive efficiency.
  The concept parts are not updated: their tool still reaches ~165 mm.
- **Side offset:** drives mount on the side of each link, so the wrist centre sits ~71 mm to
  the side of the base axis at zero pose. Inverse kinematics must include this offset.
