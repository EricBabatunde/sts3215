"""LG-08 FOOT - soft treaded sole that slides onto the T-rail of the tibia and wraps round it.

TWO VERSIONS (Eric, 30 and 31 December 2026: FeatureWorks left the revolve build as 'Unrecognized Body', then could not fully
recognise the chamfer-cone build, so the SolidWorks version is now plain sketch-and-extrude features only):
  build()        FeatureWorks version: LG-08_FOOT.step, used in SolidWorks, the motion studies and every limb check here.
  build_print()  print version: LG-08_FOOT_PRINT.step, the full R16 crown and the grooves described below. Print this one.
  Both are R 9.0 round F in the leg plane, so the load passes through F in both and the tables do not change.

FEATUREWORKS VERSION, features in order (x, y from F in the leg plane, z from Z 51.00). Only line and arc sketches on flat
planes, extruded straight; no chamfers, fillets, revolves or patterns; faces are planes and cylinders only:
  1 base extrude, z -8 to 10.5: arc R 9.0 about F from (-9, 0) through (0, -9) to (9, 0), ledges to x ±9.5 at y 0, block up to
    y 5.0 (19.0 wide); the sole and block run on under the ear
  2 cut extrude, crown: two quadrilaterals sketched on the plane x 0, cut through all in x; their top lines are the 30 deg
    bevels through (z ±1.4, y -9): flat centre ±1.4, tread down to y -5.19 at z -8 and y -3.75 at z 10.5
  3 boss extrude, ear, z 8 to 10.5, standing on the block top y 5: tangent lines to an R 4.5 arc round the screw (0, 9.5)
  4 cut extrude, T-slot, z -8 to 8, open inboard
  5 hole dia 3.4 through the ear
  Lost against the print version (flag F23): no grooves; flat bevels instead of the crown arc, so off the middle plane the
  tread keeps R 9.0 further round than the crown (up to 2.1 proud of it at the tread edges, at large fore-aft tilt) and the
  contact sideways of F under roll differs; block 19.0 wide instead of 18.0 and full length under the ear.

PRINT VERSION (the rest of this docstring):
Old name: 'Foot low profile' (rev4 body 21). Idea: the foot of the 'Kangal' robot dog by Baris Alp (Eric's reference).

LIMB FRAME, reference pose. STATED: contact R 9.0 about F in the leg plane (blueprint B-P3-15: F keeps its height and the
  load passes through F at any tilt), contact over 41 deg of tilt and 30 deg of roll (largest pose + 10 deg margin), grip,
  room for a later sensor (D-08).
MEASURED (Kangal, 'tibia foot TPUflex' STL): 20.0 wide x 28.0 long x 16.0 high, elliptical sole (radius about 18 at the
  bottom), 10.0 of rubber under a T-rail 20.0 x 3.0, lips 3.0 thick hooking 3.5, half-round cross grooves dia 3.0, 14.0
  long, held by the friction of the fit only. rev4 body 21: dia 18.0 x 8.0 high, hard, screwed through its contact face.
CHOSEN [Default]: barrel tread, R 9.0 round the Z axis through F, with a crown of R 16.0 across it, built from flats at 0, 10,
  20 and 30 deg (within 0.07 of the arc); six grooves across the walking direction, 1.2 wide, 24 deg apart, with flat floors
  7.2 from F: 1.8 deep in the middle, running out 7.4 either side of it; lips 2.5 thick that hook 2.0 over the rail; outboard wall 2.5 thick with
  an ear for one M3x8 (LF-02), washer (LF-05) and insert (LF-08). Material flexible TPU, Shore 85A (B-P3-16; to be confirmed before printing, F12).

Features (build order):
  1 revolve 180 deg round the Z axis through F: tread profile, lower half
  2 upper block 18.0 wide, from the rail plane (F) up to the ankle shoulder, 5.0 above F
  3 outboard wall and ear, Z 59.00..61.50, round the screw 9.5 above F
  4 T-slot, open at the inboard end, closed by the outboard wall
  5 dia 3.4 hole in the ear
  6 cross groove: 1.2 slot cut through all along Z, circular pattern of 6 round F
FEATUREWORKS: the print version is not meant for it; LG-08_FOOT.step is. Sizes for a rebuild by hand are in
  out/07_leg/FOOT_REBUILD.md.
CHANGED FROM THE DOMED LG-08: a separate soft sole instead of a hard smooth dome. The dome touched at a point on hard plastic;
  the sole is soft, touches over a patch and has edges across the slip direction. Wider sideways: crown R 16.0, not 9.0.
SENSOR: the pocket is in the rail (LG-06), between hard rail and soft sole, so the foot load passes through it without a
  sliding joint. To fit a sensor, print a sole with a dia 7.0 x 1.3 button on the slot floor; nothing else changes.
CHANGED FROM KANGAL: round about F instead of elliptical, so the load keeps passing through F and the motor and force tables
  stay valid; crowned, because our leg rolls 20 deg and a flat-sided sole would stand on its edge; smaller (18.0 long) to
  fit the 17.9 ankle; grooves are plain slots with square edges; one screw, so the sole cannot walk off the rail.
ASSEMBLY: slide the sole on from outboard until the wall meets the rail, then one screw from outboard. Worn soles swap
  without touching the leg.
PRINT: outboard wall on the bed; the layers run round the tread, which slopes at most 45 deg from upright. The only overhang
  is a 2.0 step where the block stands out beside the wall.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from leg import leg_interface as L, outline as O
from leg.leg_common import *
from leg.lg06_tibia import rail_outline, SHOULDER_UP, RAIL_Z, Y_SCREW, SCREW_UP

PN, NAME, MAT = "LG-08", "FOOT", "tpu_white"
PART, PINS_USED, OLD = "FOOT", (), (21,)
R, RC = L.FOOT_R, L.FOOT_CROWN_R
FLATS = (0.0, 10.0, 20.0, 30.0)                     # deg: the flats that make up the crown
HALF_W = RC * math.sin(math.radians(FLATS[-1]))     # 8.0: tread half width = where the last flat touches the crown arc
WALL_T, WALL_HW, EAR_R = 2.5, 7.0, 4.5              # the wall is narrower than the block: its corners stay off the ground
GROOVE_W, GROOVE_R = 1.2, 7.2                       # slot width; height of its flat floor below F
CROSS_AT = (-60, -36, -12, 12, 36, 60)              # deg round F from straight down: a land lies in the middle
FX, FY, FZ = *PIN["F"], L.Z_LEG_MID
Z_WALL = RAIL_Z[1]
Z_EXT = S["foot"]
assert abs(HALF_W - (RAIL_Z[1] - RAIL_Z[0]) / 2) < 1e-9 and Z_EXT == (RAIL_Z[0], Z_WALL + WALL_T)


def crown():
    """tread profile [(z from the middle, r from the Z axis through F)], inboard to outboard."""
    c, step = math.radians, FLATS[1] / 2
    half = [(RC * math.sin(c(a + step)) / math.cos(c(step)), RC * math.cos(c(a + step)) / math.cos(c(step)) - (RC - R)) for a in FLATS[:-1]]
    half.append((HALF_W, RC * math.cos(c(FLATS[-1])) - (RC - R)))
    return [(-z, r) for z, r in reversed(half)] + half


def q(x, y):
    return FX + x, FY + y


def poly(pts, z0, z1):
    pts = [q(*p) for p in pts]
    return O.prism([("L", a, b) for a, b in zip(pts, pts[1:] + pts[:1])], z0, z1)


def ear_outline(y0=0.0):
    """wall and ear: straight sides from y0 up to the ankle shoulder, tangent lines to the arc round the screw. y0 = SHOULDER_UP
    gives the ear alone, standing on the block top (FeatureWorks version)."""
    d, h = math.hypot(WALL_HW, SCREW_UP - SHOULDER_UP), SCREW_UP - SHOULDER_UP
    t = math.atan2(-h, WALL_HW) + math.acos(EAR_R / d)                    # tangent point on the arc, seen from the screw
    tx, ty = EAR_R * math.cos(t), SCREW_UP + EAR_R * math.sin(t)
    top = [("L", q(WALL_HW, SHOULDER_UP), q(tx, ty)), ("A", q(tx, ty), q(0, SCREW_UP + EAR_R), q(-tx, ty)),
           ("L", q(-tx, ty), q(-WALL_HW, SHOULDER_UP))]
    if y0 >= SHOULDER_UP - 1e-9:
        return [("L", q(-WALL_HW, SHOULDER_UP), q(WALL_HW, SHOULDER_UP))] + top
    return ([("L", q(-WALL_HW, y0), q(WALL_HW, y0)), ("L", q(WALL_HW, y0), q(WALL_HW, SHOULDER_UP))] + top
            + [("L", q(-WALL_HW, SHOULDER_UP), q(-WALL_HW, y0))])


BLOCK_HW, FLAT_HW, CHAMFER_DEG = 9.5, 1.4, 30.0                     # FeatureWorks version [Default]
CH_Z = HALF_W - FLAT_HW                                             # 6.6: bevel run along Z to the inboard end
CH_R = CH_Z * math.tan(math.radians(CHAMFER_DEG))                   # 3.81: rise there (tread at y -5.19)
CH_Z_OUT = CH_Z + WALL_T                                            # 9.1: the outboard bevel runs on under the ear
CH_R_OUT = CH_Z_OUT * math.tan(math.radians(CHAMFER_DEG))           # 5.254 (tread at y -3.75)
ROLL_SPAN = CHAMFER_DEG                                             # roll the tread covers (deg): 30 in both versions
assert abs(ROLL_SPAN - FLATS[-1]) < 1e-9


def bevel_quads():
    """sketch of feature 2 on the plane x 0, as [(z from the middle, y from F)] per quadrilateral: the top line is the 30 deg
    bevel, carried 0.5 short of the middle and 1.0 past the part end, so the cutter touches the tread nowhere but on that line."""
    t = math.tan(math.radians(CHAMFER_DEG))
    y = lambda z: -R + (abs(z) - FLAT_HW) * t
    lo = -R - 2.0
    zi, zo = RAIL_Z[0] - FZ - 1.0, Z_EXT[1] - FZ + 1.0
    return [[(-0.5, y(-0.5)), (zi, y(zi)), (zi, lo), (-0.5, lo)], [(0.5, y(0.5)), (0.5, lo), (zo, lo), (zo, y(zo))]]


def body():
    """FeatureWorks version, features 1 to 5 (the whole part)."""
    z0, z1 = Z_EXT
    v = lambda x, y: cq.Vector(FX + x, FY + y, z0)
    w = cq.Wire.assembleEdges([cq.Edge.makeThreePointArc(v(-R, 0), v(0, -R), v(R, 0)), cq.Edge.makeLine(v(R, 0), v(BLOCK_HW, 0)),
                               cq.Edge.makeLine(v(BLOCK_HW, 0), v(BLOCK_HW, SHOULDER_UP)),
                               cq.Edge.makeLine(v(BLOCK_HW, SHOULDER_UP), v(-BLOCK_HW, SHOULDER_UP)),
                               cq.Edge.makeLine(v(-BLOCK_HW, SHOULDER_UP), v(-BLOCK_HW, 0)), cq.Edge.makeLine(v(-BLOCK_HW, 0), v(-R, 0))])
    s = cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(0, 0, z1 - z0))
    span = 2 * R + 4
    for quad in bevel_quads():
        pts = [cq.Vector(FX - span / 2, FY + y, FZ + z) for z, y in quad]
        s = s.cut(cq.Solid.extrudeLinear(cq.Face.makeFromWires(cq.Wire.makePolygon(pts, close=True)), cq.Vector(span, 0, 0)))
    s = s.fuse(O.prism(ear_outline(SHOULDER_UP), Z_WALL, Z_WALL + WALL_T)).clean()
    s = s.cut(O.prism(rail_outline(), RAIL_Z[0] - 1, Z_WALL))
    return s.cut(cylz(M3_CLEAR, q(0, SCREW_UP), Z_WALL - 1, Z_WALL + WALL_T + 1))


def grooves(s):
    w = GROOVE_W / 2
    slot = poly([(-w, -R - 3), (w, -R - 3), (w, -GROOVE_R), (-w, -GROOVE_R)], RAIL_Z[0] - 1, Z_WALL + WALL_T + 1)
    for a in CROSS_AT:
        s = s.cut(slot.rotate(cq.Vector(FX, FY, 0), cq.Vector(FX, FY, 1), a))
    return s


def build():
    """FeatureWorks version (LG-08_FOOT.step): no grooves."""
    return body()


def body_print():
    """print version, features 1 to 5: everything but the tread grooves."""
    c = crown()
    prof = [(c[0][0], 0.0)] + c + [(HALF_W + WALL_T, c[-1][1] - WALL_T), (HALF_W + WALL_T, 0.0)]       # 45 deg at the wall
    f = cq.Face.makeFromWires(cq.Wire.makePolygon([cq.Vector(FX - r, FY, FZ + z) for z, r in prof], close=True))
    s = cq.Solid.revolve(f, 180.0, cq.Vector(FX, FY, 0), cq.Vector(FX, FY, 1))                          # the lower half
    s = s.fuse(poly([(-R, 0), (R, 0), (R, SHOULDER_UP), (-R, SHOULDER_UP)], RAIL_Z[0], Z_WALL))
    s = s.fuse(O.prism(ear_outline(), Z_WALL, Z_WALL + WALL_T)).clean()
    s = s.cut(O.prism(rail_outline(), RAIL_Z[0] - 1, Z_WALL))
    return s.cut(cylz(M3_CLEAR, q(0, SCREW_UP), Z_WALL - 1, Z_WALL + WALL_T + 1))


def build_print():
    """print version (LG-08_FOOT_PRINT.step): full R16 crown."""
    return grooves(body_print())


def build_dome():
    """the domed LG-08 this one replaces (30 December 2026), only for the comparison picture and mass."""
    V = lambda r, y: cq.Vector(FX + r, FY + y, FZ)
    k = 9.0 * math.sqrt(0.5)
    w = cq.Wire.assembleEdges([cq.Edge.makeThreePointArc(V(0, -9), V(k, -k), V(9, 0)), cq.Edge.makeLine(V(9, 0), V(9, 8)),
                               cq.Edge.makeLine(V(9, 8), V(0, 8)), cq.Edge.makeLine(V(0, 8), V(0, -9))])
    s = cq.Solid.revolve(cq.Face.makeFromWires(w), 360.0, V(0, 0), V(0, 1))
    cy = lambda d, y0, y1: cq.Solid.makeCylinder(d / 2, y1 - y0, V(0, y0), cq.Vector(0, 1, 0))
    return s.cut(cy(14.0, 5.0, 9.0)).cut(cy(4.2, 0.5, 6.0))


PREVIOUS = ("print version (full R16 crown)", build_print)

if __name__ == "__main__":
    s = build(); b = s.BoundingBox()
    print(PN, NAME, "volume %.1f" % s.Volume(), "valid", s.isValid(), len(s.Solids()), sorted({f.geomType() for f in s.Faces()}), "Z", b.zmin, b.zmax)
