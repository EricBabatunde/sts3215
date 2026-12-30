"""LG-08 FOOT - soft treaded sole that slides onto the T-rail of the tibia and wraps round it.
Old name: 'Foot low profile' (rev4 body 21). Idea: the foot of the 'Kangal' robot dog by Baris Alp (Eric's reference).

LIMB FRAME, reference pose. STATED: contact R 9.0 about F in the leg plane (blueprint B-P3-15: F keeps its height and the
  load passes through F at any tilt), contact over 41 deg of tilt and 30 deg of roll (largest pose + 10 deg margin), grip,
  room for a later sensor (D-08).
MEASURED (Kangal, 'tibia foot TPUflex' STL): 20.0 wide x 28.0 long x 16.0 high, elliptical sole (radius about 18 at the
  bottom), 10.0 of rubber under a T-rail 20.0 x 3.0, lips 3.0 thick hooking 3.5, half-round cross grooves dia 3.0, 14.0
  long, held by the friction of the fit only. rev4 body 21: dia 18.0 x 8.0 high, hard, screwed through its contact face.
CHOSEN [Default]: barrel tread, R 9.0 round the Z axis through F, with a crown of R 16.0 across it, built from flats at 0, 10,
  20 and 30 deg (within 0.07 of the arc); grooves 1.2 wide x 1.2 deep, six across the walking direction at 20 deg pitch and
  two round the tread 4.0 either side of the middle; lips 2.5 thick that hook 2.0 over the rail; outboard wall 2.5 thick with
  an ear for one M3x8 (LF-02), washer (LF-05) and insert (LF-08). Material flexible TPU, Shore 85A.

Features (build order):
  1 revolve round the Z axis through F: tread profile, lower half only
  2 upper block 18.0 wide, from the rail plane (F) up to the ankle shoulder, 5.0 above F
  3 outboard wall and ear, Z 59.00..61.50, round the screw 9.5 above F
  4 T-slot, open at the inboard end, closed by the outboard wall
  5 six cross grooves (one cut, patterned round F)
  6 two grooves round the tread (revolved cuts, 120 deg)
  7 dia 3.4 hole in the ear
CHANGED FROM THE DOMED LG-08: a separate soft sole instead of a hard smooth dome. The dome touched at a point on hard plastic;
  the sole is soft, touches over a patch and has edges across the slip direction. Wider sideways: crown R 16.0, not 9.0.
SENSOR: the pocket is in the rail (LG-06), between hard rail and soft sole, so the foot load passes through it without a
  sliding joint. To fit a sensor, print a sole with a dia 7.0 x 1.3 button on the slot floor; nothing else changes.
CHANGED FROM KANGAL: round about F instead of elliptical, so the load keeps passing through F and the motor and force tables
  stay valid; crowned, because our leg rolls 20 deg and a flat-sided sole would stand on its edge; smaller (18.0 long) to
  fit the 17.9 ankle; grooves open at the ends so water can leave; one screw, so the sole cannot walk off the rail.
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
GROOVE_W, GROOVE_T = 1.2, 1.2
CROSS_AT = (-50, -30, -10, 10, 30, 50)              # deg round F from straight down: a land lies in the middle
ROUND_AT, ROUND_SPAN = 4.0, 120.0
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


def lathe(pts, span=360.0, start=0.0):
    """revolve [(z, r)] round the Z axis through F, `span` deg centred on `start` deg from straight down."""
    f = cq.Face.makeFromWires(cq.Wire.makePolygon([cq.Vector(FX, FY - r, FZ + z) for z, r in pts], close=True))
    s = cq.Solid.revolve(f, span, cq.Vector(FX, FY, 0), cq.Vector(FX, FY, 1))
    return s.rotate(cq.Vector(FX, FY, 0), cq.Vector(FX, FY, 1), start - (span / 2 if span < 360 else 0.0))


def floor(z):
    """groove floor radius at z: GROOVE_T under the crown."""
    p = crown()
    p = [(-20.0, p[0][1] - 0.5774 * (20.0 - HALF_W))] + p + [(20.0, p[-1][1] - 0.5774 * (20.0 - HALF_W))]
    for (z0, r0), (z1, r1) in zip(p, p[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0) - GROOVE_T


def cross_groove(a):
    zs = [-HALF_W - 1] + [z for z, _ in crown()[1:-1]] + [HALF_W + 2.0]
    pts = [(z, floor(z)) for z in zs] + [(zs[-1], R + 3), (zs[0], R + 3)]
    f = cq.Face.makeFromWires(cq.Wire.makePolygon([cq.Vector(FX - GROOVE_W / 2, FY - r, FZ + z) for z, r in pts], close=True))
    return cq.Solid.extrudeLinear(f, cq.Vector(GROOVE_W, 0, 0)).rotate(cq.Vector(FX, FY, 0), cq.Vector(FX, FY, 1), a)


def build():
    c = crown()
    end = c[-1]
    prof = [(c[0][0], 0.0)] + c + [(HALF_W + WALL_T, end[1] - WALL_T), (HALF_W + WALL_T, 0.0)]     # 45 deg at the wall
    s = lathe(prof)
    s = s.cut(cq.Solid.makeBox(40, 40, 60, cq.Vector(FX - 20, FY, FZ - 30)))
    q = lambda x, y: (FX + x, FY + y)
    rect = [("L", q(-R, 0), q(R, 0)), ("L", q(R, 0), q(R, SHOULDER_UP)), ("L", q(R, SHOULDER_UP), q(-R, SHOULDER_UP)),
            ("L", q(-R, SHOULDER_UP), q(-R, 0))]
    s = s.fuse(O.prism(rect, RAIL_Z[0], Z_WALL))
    w, c1 = WALL_HW - 1, SHOULDER_UP - 1
    ear = O.belt_segments([(*q(-w, 1), 1.0, 1), (*q(w, 1), 1.0, 1), (*q(w, c1), 1.0, 1), (*q(0, SCREW_UP), EAR_R, 1), (*q(-w, c1), 1.0, 1)])
    s = s.fuse(O.prism(ear, Z_WALL, Z_WALL + WALL_T)).clean()
    s = s.cut(O.prism(rail_outline(), RAIL_Z[0] - 1, Z_WALL))
    for a in CROSS_AT:
        s = s.cut(cross_groove(a))
    for z in (-ROUND_AT, ROUND_AT):
        z0, z1 = z - GROOVE_W / 2, z + GROOVE_W / 2
        s = s.cut(lathe([(z0, floor(z0)), (z1, floor(z1)), (z1, R + 3), (z0, R + 3)], ROUND_SPAN))
    return s.cut(cylz(M3_CLEAR, q(0, SCREW_UP), Z_WALL - 1, Z_WALL + WALL_T + 1))


def build_dome():
    """the domed LG-08 this one replaces (30 December 2026), only for the comparison picture and mass."""
    V = lambda r, y: cq.Vector(FX + r, FY + y, FZ)
    k = 9.0 * math.sqrt(0.5)
    w = cq.Wire.assembleEdges([cq.Edge.makeThreePointArc(V(0, -9), V(k, -k), V(9, 0)), cq.Edge.makeLine(V(9, 0), V(9, 8)),
                               cq.Edge.makeLine(V(9, 8), V(0, 8)), cq.Edge.makeLine(V(0, 8), V(0, -9))])
    s = cq.Solid.revolve(cq.Face.makeFromWires(w), 360.0, V(0, 0), V(0, 1))
    cy = lambda d, y0, y1: cq.Solid.makeCylinder(d / 2, y1 - y0, V(0, y0), cq.Vector(0, 1, 0))
    return s.cut(cy(14.0, 5.0, 9.0)).cut(cy(4.2, 0.5, 6.0))


PREVIOUS = ("smooth dome (replaced)", build_dome)

if __name__ == "__main__":
    s = build(); b = s.BoundingBox()
    print(PN, NAME, "volume %.1f" % s.Volume(), "valid", s.isValid(), len(s.Solids()), sorted({f.geomType() for f in s.Faces()}), "Z", b.zmin, b.zmax)
