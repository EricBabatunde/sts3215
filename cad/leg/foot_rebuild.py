"""FeatureWorks help for the foot: LG-08_FOOT_NO_TREAD.step, the rebuild sheet out/07_leg/FOOT_REBUILD.md, and two checks:
  1 no face or edge small enough to trip feature recognition (LG-06, LG-08, LG-08 without tread; the print version
    LG-08_FOOT_PRINT.step is exported by build_leg.py stage foot and is not meant for FeatureWorks)
  2 the sheet is right: the sole and the foot rail are built again from the rounded sizes printed in it, with plain sketches,
    and compared with the STEP files."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from lib.common import export_part, ROOT
from leg import leg_interface as L, lg06_tibia as lg06, lg08_foot as lg08

OUT = os.path.join(ROOT, "out", "07_leg")
NO_TREAD = "LG-08_FOOT_NO_TREAD"
MIN_FACE, MIN_EDGE = 0.5, 0.25                         # mm2, mm                                      [Default]
F3 = (*L.PINS["F"], L.Z_LEG_MID)


def small(shape):
    return min(f.Area() for f in shape.Faces()), min(e.Length() for e in shape.Edges())


def sizes():
    """every number of the sheet, rounded as printed: x, y from F in the leg plane, z from the middle plane Z 51.00."""
    r = lambda v: round(v, 3)
    ear = [s for s in lg08.ear_outline() if s[0] == "A"][0]
    return dict(R=r(lg08.R), bw=r(lg08.BLOCK_HW), up=r(lg08.SHOULDER_UP), hw=r(lg08.HALF_W), cz=r(lg08.CH_Z), cr=r(lg08.CH_R), czo=r(lg08.CH_Z_OUT), cro=r(lg08.CH_R_OUT),
                flat=r(lg08.FLAT_HW), wall=r(lg08.WALL_T), tangent=(r(ear[1][0] - F3[0]), r(ear[1][1] - F3[1])),
                T=[(r(a[0] - F3[0]), r(a[1] - F3[1])) for _, a, _ in lg06.rail_outline()])


def redo_sole(n, tread=True):
    """the sole from the printed sizes, on a frame with its origin at F."""
    W = lambda z: cq.Workplane("XY", origin=(0, 0, z))
    R, bw, up, hw = n["R"], n["bw"], n["up"], n["hw"]
    z1 = hw + n["wall"]
    s = W(-hw).moveTo(-R, 0).threePointArc((0, -R), (R, 0)).close().extrude(z1 + hw)
    for z, cz, cr in ((-hw, n["cz"], n["cr"]), (z1, n["czo"], n["cro"])):
        s = s.edges(cq.selectors.BoxSelector((-R - 1, -R - 1, z - 0.1), (R + 1, -0.01, z + 0.1))).edges("%CIRCLE").chamfer(cz, cr)
        s = cq.Workplane().add(s.val())
    s = s.union(W(-hw).rect(2 * bw, up, centered=(True, False)).extrude(2 * hw))
    tx, ty = n["tangent"]
    s = s.union(W(8).moveTo(-7, 0).lineTo(7, 0).lineTo(7, 5).lineTo(tx, ty).threePointArc((0, 14.0), (-tx, ty)).lineTo(-7, 5).close().extrude(2.5))
    s = s.cut(W(-9).polyline(n["T"]).close().extrude(17))
    s = s.cut(W(7).center(0, 9.5).circle(1.7).extrude(5))
    if tread:
        slot = W(-9).polyline([(-0.6, -12), (0.6, -12), (0.6, -7.2), (-0.6, -7.2)]).close().extrude(21)
        for a in (-60, -36, -12, 12, 36, 60):
            s = s.cut(slot.rotate((0, 0, 0), (0, 0, 1), a))
    return s.val()


def redo_ankle(n):
    """what the new ankle leaves below 5.0 above F, and the cuts above it, from the printed sizes."""
    W = lambda z: cq.Workplane("XY", origin=(0, 0, z))
    s = W(-8).polyline(n["T"]).close().extrude(16).intersect(cq.Workplane("XY").box(60, 5, 60).translate((0, 2.5, 0)))
    s = s.cut(cq.Workplane("XZ").circle(4.2).extrude(-1.6))
    s = s.cut(cq.Workplane("XY").box(6, 1, 8, centered=(True, False, False)).translate((0, 0, -8)))
    return s.cut(cq.Workplane("XY").box(6, 16, 1.2, centered=(True, False, False)).translate((0, 0, -8))).val()


def diff(a, b):
    return a.cut(b).Volume() + b.cut(a).Volume()


def main():
    rd = lambda n: cq.importers.importStep(os.path.join(OUT, n + ".step")).val()
    export_part(lg08.body(), NO_TREAD, lg08.MAT, os.path.join(OUT, NO_TREAD + ".step"))
    foot, plain, tib, ok = rd("LG-08_FOOT"), rd(NO_TREAD), rd("LG-06_TIBIA"), True
    for n, s in (("LG-08_FOOT", foot), (NO_TREAD, plain), ("LG-06_TIBIA", tib)):
        a, e = small(s)
        types = sorted({f.geomType() for f in s.Faces()})
        good = a >= MIN_FACE and e >= MIN_EDGE and set(types) <= {"PLANE", "CYLINDER", "CONE"} and len(s.Solids()) == 1
        ok &= good
        print(f"{'ok  ' if good else 'FAIL'} {n:22s} {len(s.Faces()):3d} faces ({', '.join(types)}), smallest {a:.2f} mm2, shortest edge {e:.2f}")
    n, to = sizes(), cq.Location(cq.Vector(*F3))
    low = tib.intersect(cq.Solid.makeBox(60, 5, 60, cq.Vector(F3[0] - 30, F3[1], F3[2] - 30)))
    for lab, d in (("sole", diff(redo_sole(n).moved(to), foot)), ("sole without tread", diff(redo_sole(n, False).moved(to), plain)),
                   ("foot rail", diff(redo_ankle(n).moved(to), low))):
        good = d < 0.2
        ok &= good
        print(f"{'ok  ' if good else 'FAIL'} {lab} rebuilt from the sheet's sizes: differs by {d:.4f} mm3")
    write(n, foot, plain, tib)
    return ok


def write(n, foot, plain, tib):
    pts = lambda ps: ", ".join(f"({a:g}, {b:g})" for a, b in ps)
    t = f"""# Rebuilding the foot in SolidWorks

Written by `cad/leg/foot_rebuild.py`; do not edit by hand. Lengths in mm. The sizes below were checked by building the parts again from
them alone and comparing with the STEP files. FeatureWorks itself has not been run on these files.

**F** is at ({F3[0]:.2f}, {F3[1]:.2f}, {F3[2]:.2f}) in the part files. Below, x and y are measured from F in the leg plane (x forward, y up), and z from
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
| 1 | Extrude (base), the sole | Half circle R {n['R']:g} centred on F: arc from (-{n['R']:g}, 0) through (0, -{n['R']:g}) to ({n['R']:g}, 0), closed by the line y 0; from z -{n['hw']:g} to {n['hw'] + n['wall']:g} (it runs on under the wall) |
| 2 | Chamfer, distance-distance | Inboard arc edge (z -{n['hw']:g}): {n['cz']:g} along Z, {n['cr']:g} radial (30 deg) |
| 2b | Chamfer, distance-distance | Outboard arc edge (z {n['hw'] + n['wall']:g}): {n['czo']:g} along Z, {n['cro']:g} radial (30 deg, the same cone carried on under the wall). With step 2 it leaves a flat {2 * n['flat']:g} wide in the middle |
| 2c | Boss-extrude, block | Rectangle x -{n['bw']:g} to {n['bw']:g}, y 0 to {n['up']:g}; from z -{n['hw']:g} to {n['hw']:g} |
| 3 | Boss-extrude, wall and ear | x -7 to 7 at y 0, straight up to y 5, then lines tangent to an R4.5 arc centred (0, 9.5) (they touch at x +-{n['tangent'][0]:g}, y {n['tangent'][1]:g}); from z 8 to 10.5 |
| 4 | Cut-extrude, T-slot | {pts(n['T'])}; from z -8 to 8, open at the inboard end |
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
| Volume of the sole | {foot.Volume():.1f} mm3 ({plain.Volume():.1f} without the grooves) |
| Volume of the tibia | {tib.Volume():.1f} mm3 |
| Arc Center of the sensor pocket rim (tibia) | F: ({F3[0]:.2f}, {F3[1]:.2f}, {F3[2]:.2f}) in the part file. This is the trace point |
| Lowest point of the sole below F | 9.00 |
| Sole fitted on the tibia, Interference Detection | contact only, no interference: the slot and the rail are the same size. Print allowances come later (F17) |

The sole is the same front to back, so one part fits all four legs: turn it half round about the vertical for a left leg.
"""
    open(os.path.join(OUT, "FOOT_REBUILD.md"), "w").write(t)


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
