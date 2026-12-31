# Rebuilding the foot in SolidWorks

Written by `cad/leg/foot_rebuild.py`; do not edit by hand. Lengths in mm. The sizes below were checked by building the parts again from
them alone and comparing with the STEP files. FeatureWorks itself has not been run on these files.

**F** is at (107.08, -175.18, 51.00) in the part files. Below, x and y are measured from F in the leg plane (x forward, y up), and z from
the middle plane Z 51.00 (outboard positive).

## Which file to use

| File | Use |
|---|---|
| `LG-08_FOOT.step` | the sole for SolidWorks: FeatureWorks version, used in the assembly and the motion studies |
| `LG-08_FOOT_NO_TREAD.step` | the same without the grooves, if FeatureWorks stops at the grooves. Recognise this, then add step 6 yourself |
| `LG-08_FOOT_PRINT.step` | the sole to print: same R 9.0 round F, same rail slot, ear and grooves, but the full R 16 crown. Not for FeatureWorks |
| `LG-06_TIBIA.step` | the tibia with the new foot rail; replaces the old one |

Suggested order: run FeatureWorks (automatic) on `LG-08_FOOT.step`. The base is now one extrude, so it should not stop at
"Unrecognized Body" again (the first sole's base was a 180 deg revolve fused to a block on the same face). The sole runs on
under the wall: the first extrude version ended at the wall face, so the wall met the sole along one line only and SolidWorks
opened the file as a surface body. If it stops at the grooves,
use `LG-08_FOOT_NO_TREAD.step` and add step 6 as one cut and one circular pattern. If any feature is not recognised, sketch it from the table.

## LG-08 FOOT, features in order

| # | Feature | Sketch and size |
|---|---|---|
| 1 | Extrude (base), the sole | Half circle R 9 centred on F: arc from (-9, 0) through (0, -9) to (9, 0), closed by the line y 0; from z -8 to 10.5 (it runs on under the wall) |
| 2 | Chamfer, distance-distance | Inboard arc edge (z -8): 6.6 along Z, 3.811 radial (30 deg) |
| 2b | Chamfer, distance-distance | Outboard arc edge (z 10.5): 9.1 along Z, 5.254 radial (30 deg, the same cone carried on under the wall). With step 2 it leaves a flat 2.8 wide in the middle |
| 2c | Boss-extrude, block | Rectangle x -9.5 to 9.5, y 0 to 5; from z -8 to 8 |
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
| Volume of the sole | 2435.5 mm3 (2511.7 without the grooves) |
| Volume of the tibia | 56434.3 mm3 |
| Arc Center of the sensor pocket rim (tibia) | F: (107.08, -175.18, 51.00) in the part file. This is the trace point |
| Lowest point of the sole below F | 9.00 |
| Sole fitted on the tibia, Interference Detection | contact only, no interference: the slot and the rail are the same size. Print allowances come later (F17) |

The sole is the same front to back, so one part fits all four legs: turn it half round about the vertical for a left leg.
