"""CH-03 BULKHEAD - shoulder plate at each end of the body: holds the two BR-01 625 bearings of a hub pair (PLA, x2).
rev4 counterpart: 'Outer_Shoulder-13' (130 x 70 x 5).

ROBOT FRAME, front place. The rear one is the same part turned 180 deg about Y.
STATED (robot_interface): plate X 142.45..148.45 (2.0 clear of the hub end face at 140.45); bearing seats dia 16.0 line-to-line
  on the roll axes (Y 0, Z +-53), X 142.45..146.45, so 4.0 of the 5.0 ring; lip dia 13.0 x 2.0 outside, on the outer ring only
  (SKF Da max 14.0); eyes R11 round the roll axes, so they look the same to the leg at every roll angle; joint bolts to CH-02
  (Y 15.85 / 7.65, Z +-10.5) and CH-01 (Y -47.87, Z +-10 / +-25), heads outside; accessory holes BULK_BRACKET (36 and -14, +-18) and
  BULK_COVER (50, +-34; -30, +-40) with nut pockets on the inner face.
MEASURED (rev4 body 2): 5.0 thick, 625 seats at Z +-53 through the plate. The 625 outer ring stands 1.0 proud of this plate inward.
CHOSEN [Default]: outline a hexagon of tangent arcs: eyes R11, feet R7 at (-45.75, +-29), head R8 at (49, +-35).

Features (build order):
  1 plate: line-and-arc outline, 6.0 thick
  2 through pockets, R2.5 corners: two rounded triangles each side, with the struts from the eye to the top joint and to the foot round them, two in the
    middle, which are also the cable windows to the nose and the tail
  3 bearing seats, then the lips
  4 holes dia 3.4; nut pockets AF 5.7 x 2.6 on the inner face for the accessory holes (3.4 of floor)
  5 0.5 x 45 chamfer on both faces of the outline
PRINT: outer face on the bed; no support (the lip is a 1.5 step at the bottom of the seat).
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from chassis.frame_common import *

PN, NAME, MAT = "CH-03", "BULKHEAD", "pla_red"
X0, X1 = R.BULK_X
ZA = R.ROLL_AXIS_Z
# outline as circles (robot Z, Y, r): feet, eyes, head
FOOT, HEAD = (29.0, R.BULK_Y[0] + 7.0, 7.0), (35.0, R.BULK_Y[1] - 8.0, 8.0)


def outline():
    c = [(-FOOT[0], FOOT[1], FOOT[2], 1), (FOOT[0], FOOT[1], FOOT[2], 1), (ZA, 0.0, R.BULK_EYE_R, 1),
         (HEAD[0], HEAD[1], HEAD[2], 1), (-HEAD[0], HEAD[1], HEAD[2], 1), (-ZA, 0.0, R.BULK_EYE_R, 1)]
    return O.belt_segments(c)


def pockets():
    """(robot Z, Y) polygons of the right side and the middle."""
    side = [[(23.5, 21.5), (49.5, 14.5), (42.0, 43.5), (23.5, 43.5)],                  # upper, above the strut eye -> top joint
            [(23.5, 1.0), (42.5, -5.5), (30.0, -40.0), (23.5, -40.0)]]                 # lower, above the strut eye -> foot
    mid = [[(-12.5, 25.0), (12.5, 25.0), (12.5, 52.0), (-12.5, 52.0)], [(-12.5, -40.0), (12.5, -40.0), (12.5, -1.0), (-12.5, -1.0)]]
    return [(p, 2.5) for p in side] + [([(-z, y) for z, y in p], 2.5) for p in side] + [(p, 3.0) for p in mid] + \
        [([(-4.5, 3.5), (4.5, 3.5), (4.5, 20.0), (-4.5, 20.0)], 3.0)]                  # window behind CH-02's cable passage


def bolts():
    return R.BULK_BOLTS_TOP + R.BULK_BOLTS_BOT


def build():
    seg = outline()                                                                    # symmetric in Z: local x = -Z needs no sign
    s = O.prism(seg, X0, X1)
    for p, r in pockets():
        s = s.cut(O.prism(rounded(p, r), X0 - 1, X1 + 1))
    for sg in (1, -1):
        s = s.cut(cylz(R.BEARING_SEAT["d"], (sg * ZA, 0), X0 - 1, R.BEARING_SEAT["x"][1]))
        s = s.cut(cylz(R.BEARING_LIP["d"], (sg * ZA, 0), X0 - 1, X1 + 1))
    for y, z in bolts() + R.BULK_BRACKET + R.BULK_COVER:
        s = s.cut(cylz(D, (-z, y), X0 - 1, X1 + 1))
    for y, z in R.BULK_BRACKET + R.BULK_COVER:
        s = s.cut(hexz(AF, (-z, y), X0 - 1, X0 + NUT_DEEP, 90))
    return bulkhead(chamfer(s, [O.wire(seg)], (X0, X1)))


def walls():
    """least material (mm) in the plane: nut pocket corners, holes, seats against the outline and the pockets."""
    nuts = [(z, y, 3.29) for y, z in R.BULK_BRACKET + R.BULK_COVER]
    hol = [(z, y, 1.7) for y, z in bolts()] + [(sg * ZA, 0.0, 8.0) for sg in (1, -1)]
    return {"outline": wall_2d(outline(), nuts + hol), "pockets": min(wall_2d(rounded(p, r), nuts + hol) for p, r in pockets()),
            "pocket to outline": min(O.wire(outline()).distance(O.wire(rounded(p, r))) for p, r in pockets()),
            "pocket to pocket": min(O.wire(rounded(*a)).distance(O.wire(rounded(*b))) for i, a in enumerate(pockets()) for b in pockets()[:i])}


if __name__ == "__main__":
    s = build(); b = s.BoundingBox()
    print(PN, NAME, "volume %.1f (%.1f g)" % (s.Volume(), s.Volume() * 1.24e-3), "valid", s.isValid(), "solids", len(s.Solids()),
          "bbox X %.2f..%.2f Y %.2f..%.2f Z %.2f..%.2f" % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))
    print({k: round(v, 2) for k, v in walls().items()})
