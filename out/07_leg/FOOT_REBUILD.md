# Rebuilding the foot in SolidWorks

Written by `cad/leg/foot_rebuild.py`; do not edit by hand. Lengths in mm. The sizes below were checked by building the parts again from
them alone and comparing with the STEP files. FeatureWorks itself has not been run on these files.

**F** is at (107.08, -175.18, 51.00) in the part files. Below, x and y are measured from F in the leg plane (x forward, y up), and z from
the middle plane Z 51.00 (outboard positive).

## Which file to use

| File | Use |
|---|---|
| `LG-08_FOOT.step` | the sole for SolidWorks: FeatureWorks version, used in the assembly and the motion studies |
| `LG-08_FOOT_PRINT.step` | the sole to print: same R 9.0 round F, rail slot and ear, plus the full R 16 crown and the six grooves. Not for FeatureWorks |
| `LG-06_TIBIA.step` | the tibia with the new foot rail; replaces the old one |

Suggested order: run FeatureWorks (automatic) on `LG-08_FOOT.step`. This version has only line-and-arc sketches on flat planes,
extruded straight: no chamfers, fillets, revolves or patterns, and only planes and cylinders. (History: the revolve-based sole
came up as "Unrecognized Body"; the next one, with chamfers on the tread arcs, was not fully recognised; and one build ended the
sole at the wall face, which made SolidWorks open it as a surface body.) If any feature is still not recognised, sketch it from
the table.

## LG-08 FOOT, features in order

| # | Feature | Sketch and size |
|---|---|---|
| 1 | Extrude (base) | Arc R 9 centred on F from (-9, 0) through (0, -9) to (9, 0), line to (9.5, 0), up to (9.5, 5), across to (-9.5, 5), down to (-9.5, 0), back to the arc; from z -8 to 10.5 |
| 2 | Cut-extrude, crown bevels | Sketch on the plane through F square to the walking direction (x 0), in (z, y): two quadrilaterals, (-0.5, -9.52), (-9, -4.612), (-9, -11), (-0.5, -11) and (0.5, -9.52), (0.5, -11), (11.5, -11), (11.5, -3.169). Their top lines are the 30 deg bevels through (z +-1.4, y -9); through all in x, both directions. The tread keeps a flat 2.8 wide in the middle and comes up to y -5.189 at z -8 and y -3.746 at z 10.5 |
| 3 | Boss-extrude, ear | On the block top: line x -7 to 7 at y 5, then lines tangent to an R4.5 arc centred (0, 9.5) (they touch at x +-4.094, y 11.368); from z 8 to 10.5 |
| 4 | Cut-extrude, T-slot | (-6.5, 0), (6.5, 0), (6.5, 2.5), (4.5, 2.5), (4.5, 6), (-4.5, 6), (-4.5, 2.5), (-6.5, 2.5); from z -8 to 8, open at the inboard end |
| 5 | Hole, dia 3.4 | Centre (0, 9.5), through the ear |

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
| Volume of the sole | 3086.3 mm3 |
| Volume of the tibia | 56434.3 mm3 |
| Arc Center of the sensor pocket rim (tibia) | F: (107.08, -175.18, 51.00) in the part file. This is the trace point |
| Lowest point of the sole below F | 9.00 |
| Sole fitted on the tibia, Interference Detection | contact only, no interference: the slot and the rail are the same size. Print allowances come later (F17) |

The sole is the same front to back, so one part fits all four legs: turn it half round about the vertical for a left leg.
