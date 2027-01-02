"""CH-05 LIDAR_STAND - table over the electronics deck that carries the RPLIDAR C1 and the top cover (PLA, x1).
No rev4 counterpart.

ROBOT FRAME, its only place.
STATED (robot_interface): centre X -24; roof Y 63..67, X -56..8, |Z| <= 48; legs |Z| 44..48; feet on the deck (Y 20.75), bolts
  (-39 / -9, +-45), M3x8 into nuts in CH-02; top cover bolts (-51 / 3, +-39) into nuts in the roof; underside clear above
  Y 62 (DECK_BAY). RPLIDAR C1: 4 x M2.5 on 43 x 43 [assumed: two community projects, not Slamtec's drawing], at most 4.0 into the C1 [datasheet].
CHOSEN [Default]: feet 3.0 thick, legs 8 x 4 with a 6 x 45 deg gusset under the roof, roof rim 8 and webs 7 wide.

Features (build order):
  1 roof plate 64 x 96 x 4, corners R4
  2 four legs, gussets under the roof, feet pointing toward each other along X (the deck between |Z| 41 stays free)
  3 pads under the 4 cover bolts (0.6 deep: 2.0 of floor over the nut)
  4 pockets: big centre window (C1 underside and cable), rounded triangles outside the C1
  5 LiDAR holes dia 2.9 with dia 5.4 x 1.5 counterbores from below (M2.5x6: 3.5 into the C1), dia 3.4 feet and cover holes
  6 nut pockets AF 5.7 from below for the cover bolts
  7 0.5 x 45 chamfer on the upper roof outline
PRINT: upside down, roof top on the bed; the feet overhang 13 and need support, or print them as the last bridged layers.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from chassis.frame_common import *

PN, NAME, MAT = "CH-05", "LIDAR_STAND", "pla_red"
X0, X1 = R.STAND["x"]                               # -56, 8
Z = R.STAND["z"]                                    # 48
YD, (YR0, YR1) = R.TOP_Y[1], R.STAND["roof"]        # 20.75, 63, 67
LEG_Z, LEG_X = R.STAND["leg_z"], 8.0
FOOT_T, FOOT_Z = 3.0, (41.0, 49.0)
XL = R.LIDAR_X
C1 = dict(hole=21.5, d=2.9, cb_d=5.4, cb=1.5)
PAD = YR0 - 0.6                                     # 62.4


def roof_pockets():
    r1 = Z - 4.0
    mid = [(XL - 17, -17), (XL + 17, -17), (XL + 17, 17), (XL - 17, 17)]
    out = [(mid, 6.0)]
    for sg in (1, -1):                              # between the C1 holes and the cover bolts
        out.append(([(XL - 16.0, sg * 28.5), (XL + 16.0, sg * 28.5), (XL + 19.5, sg * 34.0), (XL + 19.5, sg * r1), (XL - 19.5, sg * r1), (XL - 19.5, sg * 34.0)], 2.5))
    for sg in (1, -1):                              # ends, beside the centre window
        out.append(([(XL + sg * 23.5, -15.0), (XL + sg * 23.5, 15.0), (XL + sg * 28.0, 15.0), (XL + sg * 28.0, -15.0)], 2.0))
    return out


def build():
    seg = rect(X0, X1, -Z, Z, 4.0)
    s = O.prism(seg, YR0, YR1)
    for sx, xo in ((1, X0), (-1, X1)):              # sx: direction from the leg toward the middle
        for sg in (1, -1):
            x0, x1 = sorted((xo, xo + sx * LEG_X))
            z0, z1 = sorted((sg * LEG_Z[0], sg * LEG_Z[1]))
            leg = block(x0, x1, z0, z1, YD, YR0 + 1)
            s = s.fuse(leg.intersect(O.prism(seg, YD - 1, YR0 + 2)))
            # gusset in the plane of the leg (along X), 45 deg
            g = [cq.Vector(xo + sx * (LEG_X - 0.01), z0, YR0 + 0.01), cq.Vector(xo + sx * (LEG_X + 6), z0, YR0 + 0.01),
                 cq.Vector(xo + sx * (LEG_X - 0.01), z0, YR0 - 6.0)]
            s = s.fuse(cq.Solid.extrudeLinear(cq.Face.makeFromWires(cq.Wire.makePolygon(g, close=True)), cq.Vector(0, z1 - z0, 0)))
            bx = min((b for b, _ in R.STAND_BOLTS), key=lambda b: abs(b - xo))
            f0, f1 = sorted((xo, bx + sx * 4.5))
            s = s.fuse(O.prism(rect(f0, f1, *sorted((sg * FOOT_Z[0], sg * FOOT_Z[1])), 3.0), YD, YD + FOOT_T))
    for x, z in R.STAND_COVER_BOLTS:
        s = s.fuse(cylz(10.6, xz(x, z), PAD, YR0 + 1).intersect(O.prism(seg, PAD - 1, YR1)))
    s = s.clean()
    for p, r in roof_pockets():
        s = s.cut(O.prism(rounded(p, r), YR0 - 1, YR1 + 1))
    for sx in (1, -1):
        for sg in (1, -1):
            p = xz(XL + sx * C1["hole"], sg * C1["hole"])
            s = s.cut(cylz(C1["d"], p, YR0 - 1, YR1 + 1)).cut(cylz(C1["cb_d"], p, YR0 - 1, YR0 + C1["cb"]))
    for x, z in R.STAND_BOLTS:
        s = s.cut(cylz(D, xz(x, z), YD - 1, YD + FOOT_T + 1))
    for x, z in R.STAND_COVER_BOLTS:
        s = s.cut(cylz(D, xz(x, z), PAD - 1, YR1 + 1)).cut(hexz(AF, xz(x, z), PAD - 1, PAD + NUT_DEEP))
    return deck(chamfer(s, [O.wire(seg)], (YR1,)))


if __name__ == "__main__":
    s = build(); b = s.BoundingBox()
    print(PN, NAME, "volume %.1f (%.1f g)" % (s.Volume(), s.Volume() * 1.24e-3), "valid", s.isValid(), "solids", len(s.Solids()),
          "bbox X %.2f..%.2f Y %.2f..%.2f Z %.2f..%.2f" % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))
