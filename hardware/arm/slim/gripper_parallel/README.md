# Parallel-jaw gripper

**Draft, 2026-12-24. Modelled in Inventor, nothing printed, nothing measured on real parts.** The page, Unity and the load and collision checks use it
since 2026-12-24; the arm assembly `../j6/S6.iam` still holds the old gripper.
Open `SG_Gripper.iam` and set `q_grip`: 0 = closed, 84.03 deg = fully open. All own sizes are in `SG_Params.ipt`; its rule `DesignChecks` counts failed checks in `chk_gfail` (0 now).

![half open](img/half_assembled.png)

More pictures in `img/`: closed, half and open, each also as a section.

One MG996R turns a pinion. Pinion and idler (20 teeth) and two sector gears (24 teeth, module 1) turn the two sides in opposite directions.
Each jaw hangs on two equal parallel links, so it moves on an arc and does not turn.
Two gears, as in the present gripper, do not work here: they need 24 to 28 mm pitch radius and sweep through the tool flange.

## Measured in CAD

| Requirement | Result |
|---|---|
| Opening at least 82 mm | 0 to **83.0 mm** between the rubber faces |
| Jaws parallel within 0.5 deg | **0.000 deg** in 15 positions; the jaws are held only by the links, so the mechanism sets this |
| Tool at most 120 g | **117.6 g**: printed parts solid from CAD volume, servo 55 g (typical) |
| Grip point at most 100 mm from the wrist centre | 100.0 at 41.5 mm opening, 92.0 closed and fully open; jaw tips 11 mm further |
| Own parts and tooth mesh | no overlap in 15 positions and 11 steps within one tooth pitch; only press fits and screw threads |
| Wrist and forearm, J5 +-100, J6 +-95, J4 0 and +-95 / +-45 | no overlap, closed, half and open (879 checks); smallest distance to the J5 fork 21 mm |
| Flange screws to the J6 encoder mount | **only 0.2 mm** along the axis: no overlap, but too little for a print. See "Open points" |
| On the tool flange | no overlap |
| Start pose | clear of the arm; jaw tips above the table 49 mm closed and open, 41 mm half open; 6 mm more on the base box |
| Width | 135 mm open |
| Centre of mass | 76.5 mm from the wrist centre, 7 mm towards the servo |
| Controls: closed 3 deg too far, 100 deg open, idler and sector 3 deg off, J5 at 170 deg | all reported |
| Flex: servo 0.5 mm wider or narrower, shaft 0.5 mm further in, horn 0.5 mm higher | clear; horn 0.9 mm lower and links of 28 mm raise the alarm, as intended |

Folded arm, 440 poses with the gripper open: 10 hits with the foot or turret, against 8 for the present gripper in the same poses. None with the upper arm.
New are J2 135 / J3 115 / J5 45 (foot) and J2 165 / J3 115 / J5 95 (turret).

## Calculated (`layout.py`), not measured

| | Result |
|---|---|
| Servo torque for 500 g, friction 0.4, reserve 1.5, efficiency 0.85 (all assumed) | 0.42 to 0.56 N*m; MG996R about 0.9 at 5 V (typical, stall) |
| Tooth root / link / idler pin seat at 500 g | 17 / 7 / 11 MPa, limits 45 / 45 / 33 |
| **Servo stalled with one jaw blocked** | 66 / 28 / 43 MPa: **teeth and pin seat over the limit** |
| Jaw turn if every bore has 0.1 mm play | about 1.4 deg |
| Jaw sag, tool level | about 0.1 mm bending and 0.7 mm side play |
| J2 / J3 safety factor at 500 g, efficiency 0.70 | 2.08 / 2.14 (present gripper 2.13 / 2.21), 36 g more than the present gripper |

## Drive relation
`q` = `q_grip`, 0 to 84.03 deg; `t = q - 42.02 deg`. Agrees with the CAD.
- servo angle = 1.2 q (0 to 100.8 deg)
- opening = 41.5 + 62 sin(t) mm; each jaw moves by half of it
- grip point from the wrist centre = 100 - 31 (1 - cos(t)) mm
- from an opening w: t = asin((w - 41.5) / 62)

## Printing
STL files in `stl/`, already in print position; print the Follower twice. PETG, 0.4 mm nozzle.

| Part | Supports |
|---|---|
| Base | yes, under the two wings and inside the rim; keep them out of the pin holes. Test slice for the A1: 48 min, 14.6 g with supports |
| JawA, JawB | none, pad side down. Test slice of JawA: 17 min, 2.6 g |
| Strap, Pinion, Idler, DriveA, DriveB, Follower | none expected, flat; not sliced |

Steel: 8 dowels 4x16, 1 dowel 5x12, 9 M3x8 (3 countersunk). Horn screws and rubber pads (1.5 mm) are extra.

## Assembly
1. Dowels into the Base: 4x16 at the four outer holes, 5x12 for the idler.
2. Horn to the Pinion from behind. Base onto the tool flange with 3 M3x8, plug through the window. On the UR arm: wires, then the WireCover, then the gripper with M3x6, not M3x8 (`hardware/arm/ur/j6/README.md`).
3. Servo from behind with 4 M3x8, Pinion and horn onto the shaft, horn screw from the front.
4. Idler, both Drives and Followers onto their pins, with both sides at the same angle; Strap with 2 M3x8.
5. Jaws over the link ends, 4x16 dowels through. Glue on the rubber.

## Limits
- Mara, 2026-12-24: a 78 mm cylinder only has to be gripped standing upright. Lying across the jaws it does not fit in front of the servo.
- The links pass beside the pad: an object 78 mm wide that reaches past the pad in x may start about 6 mm in front of the servo.
- Changing the tool needs the servo out, because it covers two of the three flange screws, as on the present gripper.

## Open points
- **Flange screws, before printing:** the 3 countersunk M3x8 stick out 1 mm behind the tool flange (x = 56.3 mm) and pass the fixed encoder mount
  of J6 (up to 56.1 mm) when J6 turns. Proposal: M3x6, which end inside the flange with 3 of its 4 mm of thread in use.
- **Blocked jaw, not decided:** proposal is to limit the servo travel in software and keep the module 1 gears. A travel limit does not help if an object blocks only one jaw.
- Measure the MG996R before printing; its sizes are typical values. Only 2.4 g are left up to the limit.
- Pin and tooth fits need a test print, see `../test/`.
- Servo cable route from the body to the flange window, and servo heat while holding.
- Held objects are not in the collision check.

## Rebuild
In the Inventor MCP session: `base.py`, `sd.py`, `gripper_parallel.py` from `../cad/`, then `g_params()`, `tryp("G", JGP + JGB)`, `g_asm()`, `g_fit()`, `g_stl()`.
Tooth outlines are calculated points: after changing teeth or module run it again. `SG_Fit.iam` holds the arm at its zero pose; `g_sweep` moves the gripper for the wrist check.
Do not run `j6.py` for this, it saves `S_Params.ipt`.
