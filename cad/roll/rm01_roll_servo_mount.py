"""RM-01 ROLL_SERVO_MOUNT - holds the two roll servos (kitted STS3215, MK-02) of a leg pair (PLA, FDM).

CONCEPT (as the old CLS6336 roll mount): a rectangular tube along the robot's left-right axis with a
thick flange at each end. Each kitted servo drops into the tube from its end, disc outward (servo +Y =
outward), and hangs on its 4 ears, which sit on the flange end face and are bolted down with M3x10
(MK-04) into M3 hex nuts (MK-05) captive in the flange. The second servo is the first one turned
180 deg about the vertical axis (a rotation, not a mirror).

MOUNT FRAME (this file, the demo assembly, all numbers below):
  origin on the roll axis, midway between the two disc faces; X = roll axis / long axis (+X = right
  servo's disc side); Y = up (the old roll mount's 56 mm height direction, = old limb Y);
  Z = completes a right-handed frame (= old limb Z). Old limb frame = mount frame + (0, 9.75, 10).
  Kitted servo locations (servo frame -> mount frame), see LOC_R / LOC_L:
    right: translate(+62.55, 0, 0) * rotZ(-90)              servo X -> -Y, servo Y -> +X, servo Z -> +Z
    left : translate(-62.55, 0, 0) * rotY(180) * rotZ(-90)  servo X -> -Y, servo Y -> -X, servo Z -> -Z
  -> horn end of both servos up (+Y), case body down, as the old servos; disc faces at X +-72.15.

KEY NUMBERS (mount frame, mm):
  disc faces X +-72.15 (old value kept); ear seating faces (= flange end faces) X +-69.05; captive nut
  top faces X +-66.05 (3.0 under the seat), pockets X 63.45..66.05, AF 5.7 hex, side-entry slots out to
  the +-Z faces; ear bolt holes dia 3.4 at Y +13.812 / -41.312, Z +-13.9.
  tube cavity (= kit sleeve + 0.2): Y -38.012..10.512, Z +-15.262, through the full length;
  tube outer Y -41.012..13.512, Z +-18.5 (walls 3.0 top/bottom, 3.24 sides);
  flanges X +-(60.0..69.05), Y -45.812..18.25, Z +-18.5;
  overall X +-69.05 (138.1), Y -48.25..18.25 (66.5), Z -20.0..18.5 (body tabs reach Z -20).
  Roll clearance: nothing of the mount beyond |X| 69.05 (limit 74.15 = servo Y 11.6).
  Body attachment (vertical M3 bolts through the body plates into captive nuts, slots open to -Z):
    top 2 holes   (X +-50, Z -15), bearing face Y +16.75  (old position kept exactly)
    bottom 2 holes (X +-50, Z -15), bearing face Y -48.25 (old -36.25: moved 12.0 down)
  Top-tab bolt length <= plate thickness + 4.5 (e.g. M3x6 with a 1.5 plate): a longer bolt reaches the
  servo kit below (kit top Y 10.31). Bottom tabs: <= plate + 9.5 (hole runs into the cavity).

WHAT MOVED vs the old roll mount (old limb frame: mount frame + (0, 9.75, 10)):
  kept : roll axis line (limb Y 9.75, Z 10), disc faces at X +-72.15, top body holes and their face.
  moved: mount length 110 -> 138.1 (ears sit 3.1 under the disc face, so the seats move out to
         +-69.05); height 56 -> 66.5 (STS3215 kit is 62.1 long vs 55 for the CLS6336 ears) - all the
         growth is downward: bottom body bearing face -36.25 -> -48.25 (limb Y -26.5 -> -38.5);
         width (Z) 32 -> 38.5 (limb Z -10..22 -> -10..28.5); the hub end face is now at X +-75.15
         (hub boss 3.0 on the disc face) instead of resting on the disc face at +-72.15.
  dropped: the old end-face M2.5 ear screw holes and the 1 mm marker holes (CLS6336 specific).

CABLES: the connectors sit on the servo backs (mount Y -11.55..-16.45, |Z| < 9.9) and their plugs face
the mount centre; the tube cavity is open from each kit back (X +-34.35) to the centre, so the
CABLE_DEPTH (15) plug zone is free, and cables leave through the central side windows (X +-26,
Y -32..4, both +-Z sides) or the bottom centre window into the body.

ASSUMPTIONS: the roll mount is part of the chassis and defines the body (body plates bolt to its tabs); M3 bolts
everywhere; print upright on one flange face (cavity vertical, no supports except window tops/slots).
Build: box tube -> flanges -> tabs (boss extrudes) -> cavity cut -> windows -> holes / nut pockets.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from lib.geom import V
from lib.common import box
from kit import interface as I

PN, NAME, MAT = "RM-01", "ROLL_SERVO_MOUNT", "cover_plastic"

# ---- placement of the kits ----------------------------------------------------------------------
DISC_X = 72.15                                # disc face |X| (old limb assembly value)
OFF = DISC_X - I.DISC_FACE_Y                  # 62.55: servo-frame origin at X +-62.55
LOC_R = cq.Location(cq.Vector(OFF, 0, 0)) * cq.Location(cq.Vector(), cq.Vector(0, 0, 1), -90)
LOC_L = (cq.Location(cq.Vector(-OFF, 0, 0)) * cq.Location(cq.Vector(), cq.Vector(0, 1, 0), 180)
         * cq.Location(cq.Vector(), cq.Vector(0, 0, 1), -90))
SWEEP_LIMIT_X = OFF + 11.6                    # 74.15: hub end face (servo Y 12.6) sweeps above this

# ---- derived from the kit interface (right end; the left end is the mirror X -> -X) ---------------
SEAT_X = OFF + I.EAR_Y0                       # 69.05 ear seating face = flange end face
NUT_X1 = OFF + I.NUT_Y1                       # 66.05 nut top face
NUT_X0 = OFF + I.NUT_Y0 - I.NUT_POCKET_EXTRA  # 63.45 nut pocket floor
CLR = I.POCKET_CLR
CAV_Y1 = -V(I.SLEEVE_X0)[0] + CLR             # 10.512 (horn end of the kits = up)
CAV_Y0 = -V(I.SLEEVE_X1)[0] - CLR             # -38.012
CAV_Z = I.SLEEVE_Z + CLR                      # 15.262
EAR_Y1 = -V(I.SLEEVE_X0 - I.EAR_L)[0]         # 17.312 top ear tips
EAR_Y0 = -V(I.SLEEVE_X1 + I.EAR_L)[0]         # -44.812 bottom ear tips
EAR_HOLES_YZ = [(-V(x)[0], z) for x, z in I.EAR_HOLES]   # (Y, Z) on the right flange

# ---- body parameters ------------------------------------------------------------------------------
WALL = 3.0
TUBE_Y0, TUBE_Y1 = CAV_Y0 - WALL, CAV_Y1 + WALL          # -41.012 .. 13.512
TUBE_Z = 18.5                                            # side walls 3.24 (nut slots open to +-Z)
FL_X0 = 60.0                                             # flange X 60..69.05 (9.05 thick)
FL_Y1 = 18.25                                            # = old mount top (axis-relative)
FL_Y0 = EAR_Y0 - 1.0                                     # -45.812
HOLE_D = I.EAR_HOLE_D                                    # 3.4 M3 clearance

# body attachment tabs (old pattern: holes X +-50, Z -15; tabs X 45..55, Z -20..-10)
BODY_X, BODY_Z = 50.0, -15.0
TAB_X, TAB_Z = (45.0, 55.0), (-20.0, -10.0)
TOP_FACE, BOT_FACE = 16.75, -48.25                       # body-plate bearing faces
TAB_T_HOLE = 2.0                                         # material between plate and nut
NUT_SLOT_H = I.NUT_T + 0.2                               # 2.6
BODY_HOLES = [(sx * BODY_X, y, BODY_Z) for y in (TOP_FACE, BOT_FACE) for sx in (1, -1)]

# windows
WIN_SIDE_C = (-26.0, 26.0)                               # central side windows (cables)
WIN_SIDE_K = (36.0, 57.0)                                # side windows along each kit
WIN_Y = (-32.0, 4.0)
WIN_BOT = (-20.0, 20.0, 9.0)                             # bottom centre window x0, x1, |z|


def hex_prism(axis, c, af, lo, hi):
    """Hex prism, corners along Z, axis 'x' or 'y' through c (2 coords of the other axes), lo..hi."""
    r = af / math.sqrt(3)
    pts2 = [(r * math.cos(math.radians(30 + 60 * i)), r * math.sin(math.radians(30 + 60 * i))) for i in range(6)]
    if axis == "x":          # (a, b) -> (Y, Z), corner at b
        pts = [cq.Vector(lo, c[0] + a, c[1] + b) for a, b in pts2]
        d = cq.Vector(hi - lo, 0, 0)
    else:                    # (a, b) -> (X, Z)
        pts = [cq.Vector(c[0] + a, lo, c[1] + b) for a, b in pts2]
        d = cq.Vector(0, hi - lo, 0)
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(cq.Wire.makePolygon(pts, close=True)), d)


def xcyl(d, x0, x1, y, z):
    return cq.Solid.makeCylinder(d / 2, x1 - x0, cq.Vector(x0, y, z), cq.Vector(1, 0, 0))


def ycyl(d, y0, y1, x, z):
    return cq.Solid.makeCylinder(d / 2, y1 - y0, cq.Vector(x, y0, z), cq.Vector(0, 1, 0))


def build():
    # 1 base extrude: the tube block
    s = box(-SEAT_X, SEAT_X, TUBE_Y0, TUBE_Y1, -TUBE_Z, TUBE_Z)
    # 2 flanges and body tabs (boss extrudes)
    for sx in (1, -1):
        s = s.fuse(box(*sorted((sx * FL_X0, sx * SEAT_X)), FL_Y0, FL_Y1, -TUBE_Z, TUBE_Z))
        x0, x1 = sorted((sx * TAB_X[0], sx * TAB_X[1]))
        s = s.fuse(box(x0, x1, CAV_Y1, TOP_FACE, *TAB_Z))
        s = s.fuse(box(x0, x1, BOT_FACE, TUBE_Y0 + 0.01, *TAB_Z))
    # 3 cavity: kit sleeve + clearance, through the full length (kits drop in from the ends)
    s = s.cut(box(-SEAT_X - 1, SEAT_X + 1, CAV_Y0, CAV_Y1, -CAV_Z, CAV_Z))
    # 4 windows: cable exits in the middle (both sides + bottom), lightening along the kits
    for zs in (1, -1):
        z0, z1 = sorted((zs * (CAV_Z - 0.5), zs * (TUBE_Z + 1)))
        s = s.cut(box(*WIN_SIDE_C, *WIN_Y, z0, z1))
        for sx in (1, -1):
            s = s.cut(box(*sorted((sx * WIN_SIDE_K[0], sx * WIN_SIDE_K[1])), *WIN_Y, z0, z1))
    s = s.cut(box(WIN_BOT[0], WIN_BOT[1], TUBE_Y0 - 1, CAV_Y0 + 0.5, -WIN_BOT[2], WIN_BOT[2]))
    # 5 ear bolt holes + captive nut pockets with side-entry slots (to the +-Z faces)
    for sx in (1, -1):
        for y, z in EAR_HOLES_YZ:
            x0, x1 = sorted((sx * (FL_X0 - 0.5), sx * (SEAT_X + 0.1)))
            s = s.cut(xcyl(HOLE_D, x0, x1, y, z))
            n0, n1 = sorted((sx * NUT_X0, sx * NUT_X1))
            s = s.cut(hex_prism("x", (y, z), I.NUT_POCKET_AF, n0, n1))
            za, zb = sorted((z, math.copysign(TUBE_Z + 1, z)))
            s = s.cut(box(n0, n1, y - I.NUT_POCKET_AF / 2, y + I.NUT_POCKET_AF / 2, za, zb))
    # 6 body attachment: M3 holes from the bearing faces + nut pockets with slots to the -Z face
    for x, yf, z in BODY_HOLES:
        sgn = -1 if yf > 0 else 1                        # inward direction from the face
        n_a = yf + sgn * TAB_T_HOLE
        n_b = n_a + sgn * NUT_SLOT_H
        # top: hole stops at the nut (solid floor over the kit); bottom: through into the cavity
        h0, h1 = sorted((yf - sgn * 0.1, n_b if yf > 0 else CAV_Y0 + 0.5))
        s = s.cut(ycyl(HOLE_D, h0, h1, x, z))
        y0, y1 = sorted((n_a, n_b))
        s = s.cut(hex_prism("y", (x, z), I.NUT_POCKET_AF, y0, y1))
        s = s.cut(box(x - I.NUT_POCKET_AF / 2, x + I.NUT_POCKET_AF / 2, y0, y1, TAB_Z[0] - 1, z))
    return s.clean()


if __name__ == "__main__":
    s = build(); b = s.BoundingBox()
    print(PN, NAME, "volume %.1f" % s.Volume(), "valid", s.isValid(), "solids", len(s.Solids()),
          "bbox X %.2f..%.2f Y %.2f..%.2f Z %.2f..%.2f" % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))
