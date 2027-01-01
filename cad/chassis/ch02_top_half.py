"""CH-02 TOP_HALF - one half of the upper frame: electronics deck, core ribs, beam to the bulkhead (PLA, x2).
rev4 counterpart: 'topCover' (half of it) plus one 'TopShoulder', in one piece.

ROBOT FRAME, front place. The rear one is the same part turned 180 deg about Y.
STATED (robot_interface): plate Y 16.75..20.75 on the RM-01 top tabs; tab holes X 50, Z +-38, M3x8 = plate 4.0 + 4.0 (the tab
  takes 4.5 at most); outline |Z| 50 to X 58, |Z| 32 to X 72, beam |Z| 12.5 to X 142.45; ribs no lower than Y 2.75; core ribs at
  |Z| 29..32 so the hanging boards keep the CORE_BAY; lap bolts X -8, Z 10 / 22; bulkhead bolts Y 15.85 / 7.65, Z +-10.5.
MEASURED: RM-01 flange tops Y 18.25 at X 60..69, |Z| 34.5..71.5 (hence the step to |Z| 32), RM-01 inner face |Z| 33.0, tube top
  Y 13.51 under the stand bolts; cable keep-out of a rolled hub reaches |Z| 15.5 at X 100..116 (hence the 25 wide beam).
CHOSEN [Default]: beam walls 2.5, core ribs 3.0 x 10.0, cross rib 3.0 x 14.0, cable passage |Z| <= 5 through the end block.

Features (build order):
  1 plate: one line-and-arc outline, deck + beam
  2 ribs under it: core ribs to Y 6.75, cross rib X 69..72 to 2.75, beam walls |Z| 10..12.5 to 2.75, end block |Z| 16, X 133.45..142.45
  3 lap tongue on the +Z side, X -16..16, Z 4..28.5, Y 12.15..16.75: lies under the other half's plate
  4 pads under the stand bolts, 0.75 deep (nut pocket floor 2.15)
  5 pockets: cable passage through cross rib and end block, two cable windows in the deck, stadiums in the beam, lightening pockets in the deck.
    A pocket is left out where deck_holes.py puts an electronics hole
  6 holes dia 3.4: 2 tabs, 2 + 2 lap, 4 stand, 4 bulkhead; electronics holes from deck_holes.py
  7 nut pockets AF 5.7 from below (lap, stand) and from the sides of the end block (bulkhead)
  8 0.5 x 45 chamfer on the top outline
PRINT: upside down, top face on the bed; ribs and pads grow upward. The tongue (15.9 long, 4.0 above the bed) needs support.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from chassis.frame_common import *
from chassis import deck_holes

PN, NAME, MAT = "CH-02", "TOP_HALF", "pla_red"
Y0, Y1 = R.TOP_Y                                   # 16.75, 20.75
YB = R.RIB_TOP_Y0                                  # 2.75
XE = R.BULK_X[0]
XB = XE - R.END_BLOCK["x"]
ZB = R.END_BLOCK["z_top"]                          # 16.0
XW, ZW, XC, ZC, BZ = R.TOP_DECK["x_wide"], R.TOP_DECK["z_wide"], R.TOP_DECK["x_core"], R.TOP_DECK["z_core"], R.BEAM_Z
RIB_Z, RIB_Y = (29.0, 32.0), 6.75
WALL = 2.5
TONGUE = dict(z=(4.0, 28.5), y=(Y0 - 4.6, Y0))     # 2.0 floor + 2.6 nut pocket
PAD_Y = Y0 - 0.75                                  # 16.0
NUT_X = (XE - 3.0 - NUT_DEEP, XE - 3.0)

_H = [(XW, ZW), (XW, ZC), (XC, ZC), (XC, BZ), (XB, BZ), (XB, ZB), (XE, ZB)]
_RH = [7, 2, 4, 6, 2, 2, 2]
OUTLINE = [(END_GAP, ZW)] + _H + [(x, -z) for x, z in _H[::-1]] + [(END_GAP, -ZW)]
OUT_R = [2] + _RH + _RH[::-1] + [2]


def candidates():
    """deck pockets as polygons (robot X, |Z|) with corner radius; each on both sides."""
    return [([(13.5, 35.0), (43.0, 35.0), (34.0, 40.5), (13.5, 40.5)], 2.0),           # wing, inboard of the stand bolts
            ([(14.5, 42.5), (33.5, 42.5), (33.5, 47.5), (14.5, 47.5)], 2.0),           # wing edge, between the stand bolts
            ([(18.5, 3.0), (42.0, 26.0), (18.5, 26.0)], 2.0),                          # core triangles: an X of webs
            ([(21.5, 0.0 + 2.8), (64.5, 2.8), (44.5, 22.8)], 2.0),
            ([(66.0, 7.0), (66.0, 26.0), (47.0, 26.0)], 2.0)]


def _free(poly, holes, gap=4.5):
    f = cq.Face.makeFromWires(O.wire(rounded(poly, 2.0)))
    return all(f.distance(cq.Vertex.makeVertex(x, y, 0)) - d / 2 > gap for x, y, d in holes)


def build():
    seg = rounded([xz(*p) for p in OUTLINE], OUT_R)
    s = O.prism(seg, Y0, Y1)
    inside = O.prism(seg, YB, Y1)                                  # ribs follow the plate's rounded corners
    for sg in (1, -1):
        s = s.fuse(block(END_GAP, XC - 0.5, *sorted((sg * RIB_Z[0], sg * RIB_Z[1])), RIB_Y, Y0 + 1))
        s = s.fuse(block(XC - 1, XB + 1, *sorted((sg * (BZ - WALL), sg * BZ)), YB, Y0 + 1))
    s = s.fuse(block(XC - 3.0, XC, -RIB_Z[1], RIB_Z[1], YB, Y0 + 1)).intersect(inside)
    s = s.fuse(O.prism(rect(XB, XE, -ZB, ZB), YB, Y0 + 1))
    s = s.fuse(O.prism(rect(-R.LAP_X, R.LAP_X, -TONGUE["z"][1], -TONGUE["z"][0]), *TONGUE["y"]))
    half = lambda pts: sorted({R.half_xz(*p) for p in pts})
    stand = half(R.STAND_BOLTS)
    for x, z in stand:                                             # pads: 2.1 of wall round the nut
        s = s.fuse(O.prism(rect(x - 5.35, x + 5.35, -z - 5.0, -z + 5.0, 2.0), PAD_Y, Y0 + 1))
    s = s.clean()
    # cables: through the cross rib into the beam, and through the end block to the bulkhead's window
    s = s.cut(block(XC - 4, XC + 1, -(BZ - WALL), BZ - WALL, YB - 1, Y0 - 4.0))
    s = s.cut(block(XB - 1, XE + 1, -5.0, 5.0, YB - 1, Y0 - 1.0))
    holes = [(x, -z, d) for x, z, d in deck_holes.half_holes()]
    for poly, r in candidates():
        for sg in (1, -1):
            p = [(x, sg * y) for x, y in poly]
            if _free(p, holes):
                s = s.cut(O.prism(rounded(p, r), Y0 - 1, Y1 + 1))
    for x in (82.0, 100.0, 118.0):                                 # stadiums along the beam
        s = s.cut(O.prism(rect(x - 6.5, x + 6.5, -6.5, 6.5, 3.0), Y0 - 1, Y1 + 1))
    hole = lambda x, z, d=D: cylz(d, xz(x, z), 0.0, Y1 + 1)
    for x, z in half(R.TAB_HOLES) + stand + list(R.LAP_BOLTS_TOP):
        s = s.cut(hole(x, z) if (x, z) not in R.LAP_BOLTS_TOP or x > 0 else cylz(D, xz(x, z), TONGUE["y"][0] - 1, Y0 + 1))
    for x, y, d in holes:
        s = s.cut(cylz(d, (x, y), Y0 - 1, Y1 + 1))
    for x, z in R.LAP_BOLTS_TOP:
        if x < 0:
            s = s.cut(hexz(AF, xz(x, z), TONGUE["y"][0] - 1, TONGUE["y"][0] + NUT_DEEP))
    for x, z in stand:
        s = s.cut(hexz(AF, xz(x, z), PAD_Y - 1, PAD_Y + NUT_DEEP))
    for y, z in R.BULK_BOLTS_TOP:
        s = s.cut(cq.Solid.makeCylinder(D / 2, 8.0, cq.Vector(XE + 0.5, -z, y), cq.Vector(-1, 0, 0)))
        s = s.cut(nut_slot_side(z, y))
    return deck(chamfer(s, [O.wire(seg)], (Y1,)))


def nut_slot_side(z, y):
    """nut pocket with flats normal to Y, slot of the same height open to the nearer side face."""
    a, r, sg = AF / 2, AF / 3 ** 0.5, 1 if z > 0 else -1
    pts = [(-r, 0), (-r / 2, -a), (10, -a), (10, a), (-r / 2, a)]                 # +p = toward the side face
    w = cq.Wire.makePolygon([cq.Vector(NUT_X[0], -z - sg * p, y + q) for p, q in pts], close=True)
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(NUT_X[1] - NUT_X[0], 0, 0))


if __name__ == "__main__":
    s = build(); b = s.BoundingBox()
    print(PN, NAME, "volume %.1f (%.1f g)" % (s.Volume(), s.Volume() * 1.24e-3), "valid", s.isValid(), "solids", len(s.Solids()),
          "bbox X %.2f..%.2f Y %.2f..%.2f Z %.2f..%.2f" % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))
