# Test rig: M1 torque drum

A printed drum for the M1 motor-torque test (`docs/roadmap.md`). The NEMA 17 is clamped to
the table with its shaft horizontal. The drum sits on the shaft, a string in its groove lifts
a hanging mass, and the holding / pull-out torque is

    T = m * g * r_string        (T in N*m, m in kg, g = 9.81 m/s^2, r_string in m)

The string centre radius is 20.0 mm by design. The groove is wide enough for 10 wraps side by
side, so the string never stacks and the radius stays constant.

![Torque drum](../../docs/tests/m1_torque/img/drum.png)

![Rig: drum on a NEMA 17, string and hanging mass](../../docs/tests/m1_torque/img/rig.png)

## Files
| File | What |
|------|------|
| `Torque_Drum.ipt` | the drum (print this) |
| `Torque_Drum.stl` | export, High resolution, mm (git-ignored, regenerate from the .ipt) |
| `Torque_Weight_Dummy.ipt` | string + hanging mass placeholder, display only |
| `Torque_Rig.iam` | drum on the NEMA 17 placeholder (`../archive/cycloid_j2/Cycloid_J2_Nema17.ipt`, grounded) with the string and mass |

## Frame and layout
- Drum axis = Z. z = 0 is the hub end on the motor side; z grows away from the motor.
- Bore flat and grub screw face +X, the same direction as the placeholder's shaft flat.
- Along the axis: hub boss (0 to 10), inner flange (rim 10 to 11.5, then a 45 deg cone down to
  the groove floor at 17.5), groove 17.5 to 29.5, outer flange 29.5 to 32.5 mm.
- The shaft tip sits `L_eng` = 14 mm into the drum. For a 24 mm shaft the hub end is 10 mm from
  the motor face (8 mm clear of the 2 mm centring boss).
- In the assembly the drum is placed by three flush constraints: its YZ and XZ planes to the
  motor's, and its work plane `wp_shaft_tip` (z = `L_eng`) to the shaft tip face. The mass hangs
  from the drum's `wp_string` (x = `r_string`) and `wp_groove_mid` planes. Change `L_eng`,
  `r_string` or the motor's `L_shaft` and everything follows.

## Parameters (`Torque_Drum.ipt`, Manage > Parameters)
| Parameter | Value | Meaning |
|-----------|-------|---------|
| `r_string` | 20 mm | string-centre radius; the torque lever arm |
| `d_string` | 1 mm | string diameter (enter the measured value) |
| `n_wraps`, `c_groove` | 10, 2 mm | wraps side by side, extra width |
| `w_groove` | `n_wraps * d_string + c_groove` = 12 mm | groove floor width |
| `r_floor` | `r_string - d_string / 2` = 19.5 mm | groove floor radius (follows the string, so `r_string` stays exact) |
| `h_lip` | 5 mm | flange height above the top of the string |
| `r_flange` | `r_string + d_string / 2 + h_lip` = 25.5 mm | flange radius (OD 51 mm) |
| `t_rim`, `t_fl`, `c_bed` | 1.5, 3, 0.5 mm | inner flange rim, outer flange, bed-edge chamfer |
| `d_shaft`, `w_flat` | 5, 4.5 mm | shaft diameter and size across the flat (caliper-check) |
| `c_shaft` | 0.2 mm | bore clearance on the diameter |
| `d_bore` | `d_shaft + c_shaft` = 5.2 mm | bore |
| `x_flat` | `w_flat - d_shaft / 2 + c_shaft / 2` = 2.1 mm | bore flat from the axis (shaft flat at 2.0) |
| `L_eng` | 14 mm | shaft engagement in the drum |
| `L_dflat` | 11 mm | bore D-flat length back from the shaft tip; must be <= shaft flat length - 2 mm |
| `z_fs` | `L_eng - L_dflat` = 3 mm | start of the bore D-flat (round bore before it) |
| `d_grubhole` | 3.4 mm | radial grub-screw clearance hole |
| `z_grub` | `z_fs + d_grubhole / 2 + 1 mm` = 5.7 mm | grub-screw axis; always on the shaft flat |
| `s_nut`, `m_nut`, `c_nut` | 5.5, 2.4, 0.3 mm | M3 nut across flats, thickness, trap clearance |
| `t_nutwall` | 1.2 mm | wall between the bore flat and the nut trap |
| `r_nut_in` | `x_flat + t_nutwall` = 3.3 mm | nut trap inner face |
| `z_slot` | `z_grub + s_nut / cos 30 / 2 + c_nut / 2` = 9.03 mm | nut trap depth (nut sits corner-down) |
| `L_boss` | `ceil(z_slot + 0.5 mm)` = 10 mm | hub boss length, grows with the nut trap |
| `r_boss` | 10 mm | hub boss radius (Ø20) |
| `w_tick`, `h_tick` | 1.5, 3 mm | reference notch in the outer flange rim, at the grub-screw angle (+X) |
| `d_anchor`, `r_anchor` | 2 mm, 20.8 mm | axial anchor hole through the outer flange, at +Y, just above the floor |
| `L_grub` | 6 mm | grub screw length used by the check below |
| `z_g0`, `z_g1`, `L_total` | 17.5, 29.5, 32.5 mm | groove start, groove end, drum length |

Design checks (read them back after any change; each must stay > 0):
| Check | Now | Means |
|-------|-----|-------|
| `chk_slot_floor` | 0.97 mm | nut trap ends inside the boss |
| `chk_key_gap` | 2.6 mm | room for the 1.5 mm hex key between the grub hole and the inner flange |
| `chk_boss_wall` | 3.34 mm | wall outside the nut trap corner |
| `chk_grub_proud` | 2.0 mm | the M3 x 6 grub ends 2 mm below the boss surface (>= 0 needed) |
| `chk_tick` | 2.0 mm | the notch stops above the string |

Flexed (all features healthy, all checks positive): `r_string` 15 / 30, `d_shaft` 4.9 / 5.1,
`w_flat` 4.3 / 4.7, `L_eng` 12 / 15, `L_dflat` 9, `n_wraps` 15, `d_string` 0.6. In
`Torque_Rig.iam`, `L_eng` 12 / 14 / 15 moves the drum and keeps the groove (and the mass) at the
same place; interference analysis: 0 hits. Minimum gap drum to motor: 0.1 mm (flat to flat).

## Print
- PETG, 0.4 mm nozzle, 0.2 mm layers.
- **Orientation: outer flange face down** (the face with the notch and the anchor hole), hub end
  up. No supports: the inner flange's underside is a 45 deg cone, the nut trap opens upwards,
  the bore, notch and anchor hole are vertical, and the Ø3.4 grub hole is a short horizontal
  bridge. 0.5 mm chamfer on the bed edge against elephant's foot.
- 4 perimeters (1.6 mm), 5 top and 5 bottom layers, 40 % gyroid infill. The hub is then solid
  near the bore and around the nut trap (bore-to-trap wall 1.2 mm is all perimeter).
- Size 51 x 51 x 32.5 mm, ~35 cm³ solid volume.

## Hardware
| Qty | Part | Note |
|-----|------|------|
| 1 | M3 x 6 grub screw (set screw), ISO 4029 / DIN 916 cup point | M3 x 8 also fits (ends flush with the boss); M3 x 5 is the shortest that fills the nut. Check the C014 screw box first |
| 1 | M3 hex nut, ISO 4032 (5.5 mm AF) | |
| ~1.5 m | braided line, ~1 mm | 10 wraps = 1.26 m of lift; rated >= 5 kg |
| 1 | hanging mass up to 2 kg | e.g. a bag or bottle; weigh it on a kitchen scale |
| - | 1.5 mm hex key | |

## Assembly
1. Drop the M3 nut into the slot in the hub end and push it down until it lines up with the
   radial hole. Start the grub screw from outside through the hole into the nut.
2. Slide the drum onto the shaft, hub first, with the grub screw over the shaft flat. Push it
   on until the hub end is `L_shaft - L_eng` from the motor face (10 mm for a 24 mm shaft).
3. Tighten the grub screw onto the flat (firm, not hard: the nut trap is plastic). The D-bore
   carries the torque; the grub screw only stops the drum sliding and rocking.
4. Thread the string from the groove through the anchor hole and knot it on the outside. Wind
   it in the groove, wraps side by side, and hang the mass so the string leaves the drum
   vertically.

## Before the test: measure, don't trust the nominal radius
- Measure the groove floor diameter `D_floor` of the printed drum and the string diameter
  `d_meas` with calipers. Use `r = D_floor / 2 + d_meas / 2` in the torque formula.
  A 0.1 mm error in r is 0.5 % in torque.
- Mark the notch with a pen: it is at the grub-screw angle. Count revolutions with it, and
  look for jumps of 7.2 deg (4 full steps = one magnetic pole pitch) as missed steps.

## Changing d_shaft after the caliper check
1. Measure the shaft diameter, the size across the flat and the flat length (from the tip).
2. In `Torque_Drum.ipt`, Manage > Parameters: set `d_shaft`, `w_flat`, and `L_dflat` to at most
   the flat length minus 2 mm. If the shaft is longer or shorter than 24 mm, nothing in the
   drum changes, but the hub end moves (step 2 of the assembly).
3. Update (Manage > Update), then read the `chk_*` parameters: all > 0.
4. If a test print is too tight on the shaft, raise `c_shaft` (0.3, 0.4 mm). If it rocks, lower it.
5. Export the STL again: File > Export > CAD Format > STL, Options: Units mm, Resolution High.

## Checks done (2026-12-11)
- Every feature checked by its volume change against a hand calculation: drum revolve
  36248.61 mm³, round bore -63.71, D-bore -595.72, grub hole -71.41 (numeric integral),
  nut trap -116.82, notch -13.30, anchor hole -9.42 mm³. All sketches fully constrained.
- STL: 4138 triangles, binary, mm; bounding box 51 x 51 x 32.5 mm.
- Torque at 1.5 kg: 1.5 * 9.81 * 0.020 = 0.294 N*m. At 2 kg: 0.392 N*m.

## Tooling notes
- `MassProperties.Accuracy` defaults to 24577 (low): it gave the grub hole as -71.65 instead of
  -71.41 mm³. Set it to 24579 for volume checks.
