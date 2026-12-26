# Hand-over of the flat box

- CAD ready: `BU_Box.iam`, 14 printed parts, sizes in `BU_Params.ipt`
- Unity and web meshes ready: `simulation/Assets/Models_UR/Box/box.json`, 24 parts, every part has a `colour`. Origin: J1 axis at table level.
- `bbox_mm` is larger than 285 x 285 x 78 because inlet, plugs, cable rest, PSU screws and the arm cable stand out. The walls themselves are unchanged.
- STEP ready: `export/step/` (14 parts + `BU_Box.stp`)
- STL and `export/print_list.json` ready, same keys as for the arm, `joint` is "box"
- Sliced, imported into Unity and the web page: README and `simulation/README.md`
