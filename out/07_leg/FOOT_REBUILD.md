# Rebuilding the foot in SolidWorks

Written by `cad/leg/foot_rebuild.py`; do not edit by hand. Lengths in mm. The sizes below were checked by building the parts again from
them alone and comparing with the STEP files. FeatureWorks itself has not been run on these files.

**F** is at (107.08, -175.18, 51.00) in the part files. Below, x and y are measured from F in the leg plane (x forward, y up), and z from
the middle plane Z 51.00 (outboard positive).

## Which file to use

| File | Use |
|---|---|
| `LG-08_FOOT.step` | the finished sole |
| `LG-08_FOOT_NO_TREAD.step` | the same without the grooves: the easier one for FeatureWorks. Recognise this, then add step 6 yourself |
| `LG-06_TIBIA.step` | the tibia with the new foot rail; replaces the old one |

Suggested order: run FeatureWorks on `LG-08_FOOT_NO_TREAD.step`, then add step 6 as one cut and one circular pattern. If a feature is not
recognised, sketch it from the table.

## LG-08 FOOT, features in order

| # | Feature | Sketch and size |
|---|---|---|
| 1 | Revolve 180 deg, lower half | Axis: the line through F along Z. Profile (z, distance below the axis): (-8, 6.856), (-6.788, 7.556), (-4.157, 8.514), (-1.4, 9), (1.4, 9), (4.157, 8.514), (6.788, 7.556), (8, 6.856), (10.5, 4.356); close it along the axis |
| 2 | Boss-extrude | Rectangle x -9 to 9, y 0 to 5; from z -8 to 8 |
| 3 | Boss-extrude, wall and ear | x -7 to 7 at y 0, straight up to y 5, then lines tangent to an R4.5 arc centred (0, 9.5) (they touch at x +-4.094, y 11.368); from z 8 to 10.5 |
| 4 | Cut-extrude, T-slot | (-6.5, 0), (6.5, 0), (6.5, 2.5), (4.5, 2.5), (4.5, 6), (-4.5, 6), (-4.5, 2.5), (-6.5, 2.5); from z -8 to 8, open at the inboard end |
| 5 | Hole, dia 3.4 | Centre (0, 9.5), through the ear |
| 6 | Cut-extrude, groove, then circular pattern | Slot 1.2 wide, straddling a line 12 deg from straight down through F, flat floor 7.2 from F, open downwards; through all along Z. Pattern about the axis of step 1: 6 slots, at -60, -36, -12, 12, 36 and 60 deg |

Material: flexible TPU, Shore 85A, 1.15 g/cm3. Set it in SolidWorks as a custom material for the mass.

## LG-06 TIBIA, the new ankle only

Everything above the ankle is as in the version you already rebuilt.

| # | Feature | Sketch and size |
|---|---|---|
| 1 | Ankle end | The ankle stops square at y 5 (it ended in the round pad before). The 0.5 edge chamfers run down to that face |
| 2 | Boss-extrude, T-rail | The T of the slot above; from z -8 to 8 |
| 3 | Hole, dia 4.2 x 5.5 deep | Centre (0, 9.5), from the outboard ankle face z 8: insert LF-08 |
| 4 | Cut, sensor pocket dia 8.4 x 1.6 deep | On the rail underside y 0, centred on F |
| 5 | Cut, cable channel | 6.0 wide, x -3 to 3: 1.0 deep in the rail underside from the pocket to the inboard end |
| 6 | Cut, cable channel | 6.0 wide, 1.2 deep in the inboard face z -8, from y 0 to 16 |

## Check after the rebuild

| Reading | Expected [model] |
|---|---|
| Volume of the sole | 2675.3 mm3 (2805.9 without the grooves) |
| Volume of the tibia | 56434.3 mm3 |
| Arc Center of the sensor pocket rim (tibia) | F: (107.08, -175.18, 51.00) in the part file. This is the trace point |
| Lowest point of the sole below F | 9.00 |
| Sole fitted on the tibia, Interference Detection | contact only, no interference: the slot and the rail are the same size. Print allowances come later (F17) |

The sole is the same front to back, so one part fits all four legs: turn it half round about the vertical for a left leg.
