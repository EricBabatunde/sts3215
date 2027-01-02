"""CH-01 BOTTOM_HALF - one half of the lower frame: core deck with the battery opening, rail and bulkhead end block (PLA, x2).
rev4 counterpart: 'bottomCover' (half of it) plus one 'BottomShoulder', in one piece.

ROBOT FRAME, front place. The rear one is the same part turned 180 deg about Y.
STATED (robot_interface): plate Y -52.75..-48.25 on the RM-01 bottom tabs (bearing face -48.25); tab holes X 50, Z +-38;
  battery opening |X| <= 77, |Z| <= 27; lap bolts X -8, Z 34 / 44 (rear half: X +8, Z -34 / -44); tray bolts
  (26, 68; +-33.5); belly bolts (27, +-45), (112, +-22); bulkhead bolts Y -47.87, Z +-10 / +-25; nothing above Y -43.00
  (rolled hub reaches -40.90); end face X 142.45.
MEASURED (RM-01): tube underside Y -41.01, flange underside -45.81 (X 60..69), so lap tongue and nuts fit under it.
CHOSEN [Default]: strips 23 wide beside the opening, ribs 2.5 wide at |Z| 27..29.5, end block 9.0 long.

Features (build order):
  1 plate: line-and-arc outline, |Z| 50 in the core, tapering to 31 at the end block
  2 ribs along the opening and the rail, Y to -43.00; cross rib at X 77..79.5; end block X 133.45..142.45
  3 lap tongue on the +Z side, X -16..16, Y -48.25..-43.65: lies on the other half's strip
  4 battery opening, rounded-triangle pockets in the rail (X bracing), stadium pockets in the strips
  5 holes dia 3.4: 2 tabs, 2 lap (strip) + 2 lap (tongue), 4 tray, 4 belly, 4 bulkhead
  6 nut pockets AF 5.7: lap, tray and belly from above (floor at least 2.0); bulkhead nuts in slots open upward, 3.0 behind the end face
  7 0.5 x 45 chamfer on the lower outline
PRINT: as placed, plate on the bed. The tongue (15.9 long, 4.5 above the bed) needs support.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from chassis.frame_common import *

PN, NAME, MAT = "CH-01", "BOTTOM_HALF", "pla_red"
Y0, Y1 = R.BOT_Y                                   # -52.75, -48.25
YR = R.BOT_RIB_Y1                                  # -43.00
XE = R.BULK_X[0]                                   # 142.45
XB = XE - R.END_BLOCK["x"]                         # 133.45
ZB = R.END_BLOCK["z_bot"]                          # 31.0
OX, OZ = R.DECK_OPENING["x"], R.DECK_OPENING["z"]  # 77, 27
RIB = 2.5
TONGUE_T = 4.6                                     # 2.0 floor + 2.6 nut pocket
NUT_X = (XE - 3.0 - NUT_DEEP, XE - 3.0)            # bulkhead nut slot

OUTLINE = [(END_GAP, 50), (62, 50), (88, ZB), (XE, ZB), (XE, -ZB), (88, -ZB), (62, -50), (END_GAP, -50)]
OUT_R = [2, 8, 10, 2, 2, 10, 8, 2]


def rail_pockets():
    """four rounded triangles between the ribs: the webs left are an X from the opening's corners to the end block."""
    a, b, h, w = OX + RIB + 1.5, XB - 1.5, OZ - 1.0, 3.2        # field and half width of the diagonals (along the sides)
    cx = (a + b) / 2
    left = [(a, h - 1.6 * w), (cx - 1.6 * w, 0), (a, -h + 1.6 * w)]
    right = [(b, h - 1.6 * w), (cx + 1.6 * w, 0), (b, -h + 1.6 * w)]
    return [left, right, [(a + 1.6 * w, h), (cx - 8.0, h), (cx - 8.0, 10.5), (cx - 2.0, 1.55 * w)][:0] or
            [(a + 1.7 * w, h), (cx, 1.6 * w), (cx + 1.0, h)], [(a + 1.7 * w, -h), (cx, -1.6 * w), (cx + 1.0, -h)]]


def build():
    seg = rounded(OUTLINE, OUT_R)
    s = O.prism(seg, Y0, Y1)
    for sg in (1, -1):
        y0, y1 = sorted((sg * OZ, sg * (OZ + RIB)))
        s = s.fuse(block(R.LAP_X + 1.0, XB + 1, y0, y1, Y0, YR))
    s = s.fuse(block(OX, OX + RIB, -OZ - 1, OZ + 1, Y0, YR))
    s = s.fuse(O.prism(rect(XB, XE, -ZB, ZB), Y0, YR))
    # lap tongue, robot Z 27.5..50 = local y -50..-27.5
    s = s.fuse(O.prism(rect(-R.LAP_X, R.LAP_X, -50.0, -27.5), Y1, Y1 + TONGUE_T)).clean()
    s = s.cut(O.prism(rounded([(-9, OZ), (OX, OZ), (OX, -OZ), (-9, -OZ)], 3.0), Y0 - 1, Y1 + 20).intersect(
        block(-20, OX + 1, -OZ, OZ, Y0 - 2, Y1 + 30)))
    for p in rail_pockets():
        s = s.cut(O.prism(rounded(p, 2.0), Y0 - 1, Y1 + 1))
    for sg in (1, -1):
        s = s.cut(O.prism(rect(34.0, 43.0, *sorted((sg * 32.0, sg * 47.0)), 3.0), Y0 - 1, Y1 + 1))
    hole = lambda x, z, y0=Y0 - 1, y1=Y1 + 6: cylz(D, xz(x, z), y0, y1)
    nut = lambda x, z, y, turn=0.0: hexz(AF, xz(x, z), y, y + 12, turn)
    half = lambda pts: sorted({R.half_xz(*p) for p in pts})
    for x, z in half(R.TAB_HOLES):
        s = s.cut(hole(x, z))
    for x, z in R.LAP_BOLTS_BOT:
        if x < 0:
            s = s.cut(hole(x, z)).cut(nut(x, z, Y1 + TONGUE_T - NUT_DEEP))
        else:
            s = s.cut(hole(x, z))
    for x, z in half(R.TRAY_BOLTS) + half(R.BELLY_BOLTS):
        s = s.cut(hole(x, z)).cut(nut(x, z, Y1 - 2.5))
    for y, z in R.BULK_BOLTS_BOT:
        s = s.cut(cq.Solid.makeCylinder(D / 2, 7.5, cq.Vector(XE + 0.5, -z, y), cq.Vector(-1, 0, 0)))
        s = s.cut(nut_slot_up(z, y))
    return deck(chamfer(s, [O.wire(seg)], (Y0,)))


def nut_slot_up(z, y):
    """nut pocket with flats normal to Y and corners along Z, as wide as the corners up to the open top."""
    a, r = AF / 2, AF / 3 ** 0.5
    pts = [(-r / 2, -a), (r / 2, -a), (r, 0), (r, 10), (-r, 10), (-r, 0)]
    w = cq.Wire.makePolygon([cq.Vector(NUT_X[0], -z + p, y + q) for p, q in pts], close=True)
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(NUT_X[1] - NUT_X[0], 0, 0))


if __name__ == "__main__":
    s = build(); b = s.BoundingBox()
    print(PN, NAME, "volume %.1f (%.1f g)" % (s.Volume(), s.Volume() * 1.24e-3), "valid", s.isValid(), "solids", len(s.Solids()),
          "bbox X %.2f..%.2f Y %.2f..%.2f Z %.2f..%.2f" % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))
