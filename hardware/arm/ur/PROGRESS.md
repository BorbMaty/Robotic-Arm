# Progress, UR3-type arm detail design

- 2026-12-25 All six joints, links, wires and the whole arm built, checked and exported. Results: `results.txt`, `strength.py`, `visible.py`; overview: `README.md`
- **The arm files are final since HANDOFF.md.** Change them only after a report. The box follows in `hardware/base_ur/`
- Resume: in the Inventor MCP session set `R` (first lines of `cad/base.py`), run base, sd, params, joint, j2, j3, j1, wrist, links, arm, export_unity, export_print in this order.
  `params.py` writes `U_Params.ipt`; `bld(j, rows)` rebuilds the parts of a joint. Rebuilding a `U<j>.iam` from scratch needs `pose_link()` and `arm_asm()` again
