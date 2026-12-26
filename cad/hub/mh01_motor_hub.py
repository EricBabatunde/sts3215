"""MH-01 MOTOR_HUB - printed (PLA, FDM) hub that carries the two leg servos and bolts to the roll servo.

HUB FRAME = the ROLL servo's servo frame (roll kitted servo at identity):
  world Y = roll axis (+Y away from the roll servo), roll drive disc face at Y 9.60.
  world Z = "hub top": both leg-servo outputs point +Z, ear seating plane (= hub top face) at Z 20.00.
  world X = across the hub (the two leg servos side by side in X).
Leg servos (kitted STS3215, kit/kitted.py) are placed with LOC_A / LOC_B (servo frame -> hub frame):
  LOC_A: servo x -> +Y, servo y -> +Z, servo z -> +X, origin (-18.0, 31.5, 13.5)
         horn end toward the roll end; output axis at X -18.0, Y 31.5 (drive disc face Z 23.10)
  LOC_B: servo x -> -Y, servo y -> +Z, servo z -> -X, origin (+18.0, 59.0, 13.5)
         = A turned 180 deg about its output axis; output axis at X +18.0, Y 59.0
  -> output axis spacing 27.5 along the hub (Y) x 36.0 across (X). 27.5 = sum of the sleeve end
     coordinates (-10.312 + 37.812): with it both kits occupy exactly the same Y span, so their ears
     line up in two rows (one per hub end) and the hub is as short as the kit allows. 36.0 across:
     ears reach |z| 17.0, so >= 34.0; 36.0 leaves 2.0 between the facing ears and 1.62 of PLA between
     the two inner captive-nut slots.

Envelope: X -36.0..36.0 (72.0), Y 12.60..77.90 (65.3, + 3.0 boss to Y 9.60, + 6.0 bearing journal to
  Y 83.90), Z -20.0..20.0 (40.0).
  The roll axis (X 0, Z 0) is the centre of the roll end face (Y 12.60).

Features (boxes, line/arc extrusions, cylinders and cuts only; 1 mm chamfers on the outer box):
  1 base box 72.0 x 65.3 x 40.0, 1.0 x 45 chamfer on its 12 edges
  2 roll boss dia 22.0 x 3.0 (Y 9.60..12.60) on the roll end face, face line-to-line on the roll disc
  3 kit cavity: both kit pockets merged (sleeve envelope + POCKET_CLR 0.2 on the outer sides and ends:
    X +-33.262, Y 20.988..69.512), from the top down to the floor top at Z -17.50 (servo y -31.00:
    0.51 under the idler screw head, 2.0 under the back M2 heads). The 5.88 gap between the two
    sleeves is left open (no rib): the kits are located by their 8 bolts.
  4 lightening under the ear decks: cavity extended to Y 15.80 / 74.70 below Z 11.00 -> each end =
    3.2 end plate + 9.0 ear deck (Z 11..20) + side walls + floor
  5 8 x dia 3.4 bolt holes through the ear decks (Z 11..20) under the kit ear holes
    (bolt tip at Z 12.50 = servo y -1.0, 1.5 free below it)
  6 8 captive M3 nut pockets, hex AF 5.7 (flats normal to Y = the MK-05 nut orientation), Z 14.40..17.00
    (nut top face at Z 17.00 = servo y 3.50, 3.0 of PLA under the seating face):
      outer 4 (X +-31.9): side-entry slots open to the hub side faces; push the nut in corner-first
        until it stops in the hex end (self-centred under the hole)
      inner 4 (X +-4.1): slots open into the kit cavity (toward the hub centre in Y), 6.58 wide
        (= pocket corner width); push the nut in flat-first with a finger or tweezers, the hex end
        centres it. Nuts are inserted before the kits go in; the bolt then locks each nut in place.
  7 roll joint: 4 x dia 3.4 through the boss on PCD 14 (+-X, +-Z) + 4 x dia 6.6 counterbore/access
    tunnels from the boss top (Y 12.60) through both end plates: the MH-02 M3x6 heads bear at Y 12.60
    (3.0 of boss under each head -> 3.0 thread past the disc face, tip 0.5 below the disc) and a
    screwdriver (dia 6.5 allowed) reaches every head straight along the roll axis through the far
    end plate and the empty cavity (hub is bolted to the roll disc before the kits drop in).
    Centre pocket dia 6.8 x 2.8 deep in the boss face for the disc's centre screw head (to Y 11.95).
  8 cable opening: floor window under both kits' connector windows (Y 38.3..52.2, X +-30.0, widened for easy wiring: plug zone
    = interface.CABLE_WINDOW, 15 mm below the sleeve back face, sticks 9.7 out of the hub bottom), and a
    16 x 6 channel from it along the floor through the bottom of the roll end plate (cables leave at the
    roll end, below the boss)
  9 big side windows (both side faces) 38.0 x 26.0, R4 corners
 10 bearing journal on the far end face, on the roll axis, for an SKF 625 (5 x 16 x 5) whose outer
    ring sits in an outer shoulder of the chassis: shoulder dia 7.5 x 1.0 (Y 77.90..78.90; SKF da min
    7.0, below the inner ring OD, so only the inner ring touches the hub and the shields/outer ring
    run 1.0 clear of the end face), journal dia 5.00 x 5.0 (Y 78.90..83.90 = bearing width), 0.5 x 45
    lead-in chamfer on the tip. Nominal 5.00 = line-to-line; tune for the printer (a printed pin
    usually needs +0.05..0.1, or ream/sand to a push fit). The screwdriver tunnels in the far end
    plate are dia 5.0 (shaft only), leaving a dia 9.0 solid core around the journal root.
    Assembly order: bolt the hub to the roll disc (driver through the far plate) before the bearing
    and the chassis shoulder go on: the fitted bearing covers the far tunnels.
ASSUMPTIONS: PLA, 0.2 pocket clearance as in the kit; disc screw = supplied M3x6 pan head; nuts MK-05.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from lib.common import box
from lib.geom import V, ycyl
from kit import interface as I

PN, NAME, MAT = "MH-01", "MOTOR_HUB", "cover_plastic"

# ---- frame / layout ----------------------------------------------------------------------------
ACROSS = 36.0                                            # output axis spacing across (X)
ALONG = V(I.SLEEVE_X0)[0] + V(I.SLEEVE_X1)[0]            # 27.5 along the roll axis (Y)
ZT = 13.5                                                # hub Z of the leg servos' y = 0
YA = 31.5                                                # servo A output axis Y
YB = YA + ALONG                                          # 59.0
LOC_A = cq.Location(cq.Plane(origin=(-ACROSS / 2, YA, ZT), xDir=(0, 1, 0), normal=(1, 0, 0)))
LOC_B = cq.Location(cq.Plane(origin=(ACROSS / 2, YB, ZT), xDir=(0, -1, 0), normal=(-1, 0, 0)))

# ---- roll joint --------------------------------------------------------------------------------
BOSS_D, BOSS_H = 22.0, 3.0
Y_BOSS = I.DISC_FACE_Y                                   # 9.60 boss face on the roll disc
Y0 = Y_BOSS + BOSS_H                                     # 12.60 hub roll end face = screw head seat
ROLL_HOLE_D = 3.4
TUNNEL_D = 6.6                                           # counterbore + screwdriver tunnel (roll end plate)
TUNNEL_FAR_D = 5.0                                       # screwdriver shaft only (far end plate, around the journal)
CENTRE_D, CENTRE_DEPTH = 6.8, 2.8
ROLL_HOLES = [(7.0, 0.0), (-7.0, 0.0), (0.0, 7.0), (0.0, -7.0)]   # (X, Z), = disc holes

# ---- envelope / walls --------------------------------------------------------------------------
END_MARGIN = 1.588                                       # hub end beyond the ear ends (nut wall 2.24)
Y1 = YB - V(I.SLEEVE_X0 - I.EAR_L)[0] + END_MARGIN     # 77.90 far end face
HALF_W = 36.0
Z_TOP = ZT + I.EAR_Y0                                    # 20.00 seating plane
Z_FLOOR = ZT - 31.0                                      # -17.50 floor top (idler screw -30.49)
Z_BOT = -20.0
CHAMFER = 1.0
CAV_X = ACROSS / 2 + I.SLEEVE_Z + I.POCKET_CLR           # 33.262
CAV_Y0 = YA + V(I.SLEEVE_X0)[0] - I.POCKET_CLR           # 20.988
CAV_Y1 = YB - V(I.SLEEVE_X0)[0] + I.POCKET_CLR           # 69.512
END_PLATE = 3.2                                          # bolt holes (Y 15.99..) open fully into the cavity below
Z_DECK = 11.0                                            # ear deck underside
NUT_Z0 = ZT + I.NUT_Y0 - I.NUT_POCKET_EXTRA              # 14.40
NUT_Z1 = ZT + I.NUT_Y1                                   # 17.00
WIN_SIDE = (26.25, 64.25, -13.0, 13.0, 4.0)              # side windows y0, y1, z0, z1, r
CABLE_WIN = (38.3, 52.2, 30.0, 2.0)                      # floor window y0, y1, |x|, corner r (widened 8.9 -> 13.9)
CABLE_CH = (8.0, -14.0)                                  # channel |x|, top Z (widened 12 -> 16)
YMID = (CAV_Y0 + CAV_Y1) / 2                             # tunnel diameter change, inside the cavity
# ---- bearing journal (far end, SKF 625: d 5, D 16, B 5; da min 7.0) ----------------------------
BRG_D, BRG_OD, BRG_B = 5.0, 16.0, 5.0
SHOULDER_D, SHOULDER_H = 7.5, 1.0
JOURNAL_D, JOURNAL_L, JOURNAL_CH = BRG_D, BRG_B, 0.5
Y_J0 = Y1 + SHOULDER_H                                   # 78.90 bearing inner-ring face


def to_hub(loc, p):
    """servo-frame point -> hub frame through a Location."""
    return cq.Vertex.makeVertex(*p).moved(loc).Center()


def ear_points():
    """[(X, Y, inner?)] of the 8 kit ear holes in the hub frame."""
    out = []
    for loc in (LOC_A, LOC_B):
        for x, z in I.EAR_HOLES:
            p = to_hub(loc, (V(x)[0], 0.0, z))
            out.append((round(p.x, 4), round(p.y, 4), abs(p.x) < ACROSS / 2))
    return out


def zprism(pts, z0, z1):
    w = cq.Wire.makePolygon([cq.Vector(x, y, z0) for x, y in pts], close=True)
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(0, 0, z1 - z0))


def nut_slot(x, y, inner):
    """hex AF 5.7 pocket (flats normal to Y) + insertion slot, as one line sketch extruded in Z."""
    a = I.NUT_POCKET_AF / 2                     # 2.85 half across flats (Y)
    r = I.NUT_POCKET_AF / math.sqrt(3)          # 3.291 corner radius (X)
    h = r / 2
    if not inner:                               # slot toward the nearer side face, along X
        sx = 1.0 if x > 0 else -1.0
        xo = sx * (HALF_W + 1.0)
        pts = [(x - sx * r, y), (x - sx * h, y - a), (xo, y - a), (xo, y + a), (x - sx * h, y + a)]
    else:                                       # slot toward the cavity, along Y
        sy = 1.0 if y < (Y0 + Y1) / 2 else -1.0
        yo = (CAV_Y0 if sy > 0 else CAV_Y1) + sy * 1.0
        pts = [(x - h, y - sy * a), (x + h, y - sy * a), (x + r, y), (x + r, yo), (x - r, yo), (x - r, y)]
    return zprism(pts, NUT_Z0, NUT_Z1)


def build():
    L = Y1 - Y0
    s = cq.Workplane("XY").box(2 * HALF_W, L, Z_TOP - Z_BOT).translate((0, (Y0 + Y1) / 2, (Z_TOP + Z_BOT) / 2))
    s = s.edges().chamfer(CHAMFER).val()
    s = s.fuse(ycyl(BOSS_D, Y_BOSS, Y0 + 0.01))
    # kit cavity + lightening below the ear decks
    s = s.cut(box(-CAV_X, CAV_X, CAV_Y0, CAV_Y1, Z_FLOOR, Z_TOP + 1))
    s = s.cut(box(-CAV_X, CAV_X, Y0 + END_PLATE, Y1 - END_PLATE, Z_FLOOR, Z_DECK))
    # side windows (through both side walls)
    y0, y1, z0, z1, r = WIN_SIDE
    w = cq.Workplane("XY").box(2 * HALF_W + 2, y1 - y0, z1 - z0).edges("|X").fillet(r)
    s = s.cut(w.translate((0, (y0 + y1) / 2, (z0 + z1) / 2)).val())
    # cable floor window + channel to the roll end
    y0, y1, xw, r = CABLE_WIN
    w = cq.Workplane("XY").box(2 * xw, y1 - y0, Z_FLOOR - Z_BOT + 2).edges("|Z").fillet(r)
    s = s.cut(w.translate((0, (y0 + y1) / 2, (Z_FLOOR + Z_BOT) / 2)).val())
    cx, cz = CABLE_CH
    s = s.cut(box(-cx, cx, Y0 - 1.0, y0 + r, Z_BOT - 1.0, cz))
    # ear bolt holes + captive nut pockets
    for x, y, inner in ear_points():
        s = s.cut(cq.Solid.makeCylinder(I.EAR_HOLE_D / 2, Z_TOP - Z_DECK + 2, cq.Vector(x, y, Z_DECK - 1),
                                        cq.Vector(0, 0, 1)))
        s = s.cut(nut_slot(x, y, inner))
    # roll joint: centre pocket, 4 holes through the boss, 4 counterbore / access tunnels
    s = s.cut(ycyl(CENTRE_D, Y_BOSS - 0.1, Y_BOSS + CENTRE_DEPTH))
    for x, z in ROLL_HOLES:
        s = s.cut(ycyl(ROLL_HOLE_D, Y_BOSS - 0.1, Y0 + 0.1, x, z))
        s = s.cut(ycyl(TUNNEL_D, Y0, YMID, x, z))
        s = s.cut(ycyl(TUNNEL_FAR_D, YMID, Y1 + 1.0, x, z))
    # bearing journal on the far end face (SKF 625 inner ring): shoulder + journal, tip lead-in chamfer
    s = s.fuse(ycyl(SHOULDER_D, Y1 - 0.01, Y1 + SHOULDER_H))
    j = cq.Solid.makeCylinder(JOURNAL_D / 2, JOURNAL_L, cq.Vector(0, Y_J0, 0), cq.Vector(0, 1, 0))
    j = cq.Workplane().add(j).faces(">Y").edges().chamfer(JOURNAL_CH).val()
    s = s.fuse(j)
    return s.clean()


if __name__ == "__main__":
    s = build()
    print(PN, NAME, "volume %.1f" % s.Volume(), "valid", s.isValid(), "solids", len(s.Solids()))
    bb = s.BoundingBox(); print("bbox", bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)
    print(ear_points())
