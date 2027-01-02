"""CH-04 BATTERY_TRAY - floor of the battery bay and bottom hatch in one: the pack is strapped to it and comes out downward
with it, without touching the electronics (PLA, x1). No rev4 counterpart (rev4 had no battery bay).

ROBOT FRAME, its only place.
STATED (robot_interface): plate Y -55.75..-52.75 under both bottom halves, |X| <= 81, |Z| <= 30; ears to |Z| 37.5 round the 8 bolts
  (26 / 68, 33.5; M3x8 from below into nuts in CH-01); bay 141 x 49 (X -74.0..67.0, |Z| <= 24.5); pack 138.5 x 46.9 x 38.8 at
  X -72.75..65.75; end stops no higher than Y -43.30 (the rolled rear hub reaches -40.90); deck opening |X| <= 77, |Z| <= 27.
CHOSEN [Default]: walls 2.0, side walls to Y -43.30 as well, two 20 wide straps through slots beside the pack (|Z| 24.5..27).

Features (build order):
  1 plate with ears: one line-and-arc outline
  2 walls: 2.0 thick frame round the bay, standing inside the deck opening (0.5 clear at the sides)
  3 pockets through the floor: rounded triangles, 4 wide webs; the pack is a hard case and rests on the webs
  4 wall gaps and strap slots at X -43..-21 and 14..36
  5 8 holes dia 3.4
  6 0.5 x 45 chamfer on the lower outline
PRINT: as placed, plate on the bed, no support.
USE: cut the power, undo the 8 bolts from below, lower the tray, unplug the XT60. The bay sits 3.5 toward the rear;
  turned round, the tray still fits and clears (the pack is then 3.5 forward of centre).
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from chassis.frame_common import *

PN, NAME, MAT = "CH-04", "BATTERY_TRAY", "pla_red"
Y0, Y1 = R.TRAY["y"]                                # -55.75, -52.75
X, Z, ZE = R.TRAY["x"], R.TRAY["z"], R.TRAY["ear_z"]
WALL, YW = 2.0, R.TRAY["stop_y1"]
BX0, BX1 = R.BAY[0], R.BAY[1]                       # -74.0, 67.0
BZ = R.BAY[5]                                       # 24.5
STRAPS = [(-43.0, -21.0), (14.0, 36.0)]             # 22 long slots for 20 wide straps
SLOT_Z = (BZ, BZ + 2.5)


def outline():
    r, c = ZE - 33.5, []                            # ears: R4 round each bolt
    xs = sorted({x for x, _ in R.TRAY_BOLTS})
    side = [(-X + 4, -(Z - 4), 4.0, 1)]
    for x in xs:
        side += [(x - 9.5, -(Z + 3.0), 3.0, -1), (x, -33.5, r, 1), (x + 9.5, -(Z + 3.0), 3.0, -1)]
    side += [(X - 4, -(Z - 4), 4.0, 1)]
    return O.belt_segments(side + [(-a, -b, q, s) for a, b, q, s in side])


def floor_pockets():
    """triangles in the clear floor between the walls and the strap slots: zigzag webs."""
    x = [BX0 + 1.5, -46.0, -18.5, 11.5, 38.5, BX1 - 1.5]
    out, z = [], BZ - 3.0
    for a, b in zip(x[:-1], x[1:]):
        m = (a + b) / 2
        out += [[(a + 2.6, -z + 4.2), (a + 2.6, z - 4.2), (m - 2.2, 0.0)], [(b - 2.6, -z + 4.2), (b - 2.6, z - 4.2), (m + 2.2, 0.0)],
                [(a + 5.0, z), (b - 5.0, z), (m, 4.6)], [(a + 5.0, -z), (b - 5.0, -z), (m, -4.6)]]
    return out


def build():
    seg = outline()
    s = O.prism(seg, Y0, Y1)
    w = O.prism(rect(BX0 - WALL, BX1 + WALL, -BZ - WALL, BZ + WALL, 2.0), Y0 + 1, YW)
    s = s.fuse(w.cut(block(BX0, BX1, -BZ, BZ, Y1, YW + 1)).cut(block(BX0, BX1, -BZ, BZ, Y0, Y1))).clean()
    for p in floor_pockets():
        s = s.cut(O.prism(rounded(p, 2.0), Y0 - 1, Y1 + 1))
    for x0, x1 in STRAPS:
        for sg in (1, -1):
            s = s.cut(block(x0 - 1, x1 + 1, *sorted((sg * BZ, sg * (BZ + WALL + 1))), Y1, YW + 1))
            s = s.cut(O.prism(rect(x0, x1, *sorted((sg * SLOT_Z[0], sg * SLOT_Z[1])), 1.2), Y0 - 1, Y1 + 1))
    for x, z in R.TRAY_BOLTS:
        s = s.cut(cylz(D, xz(x, z), Y0 - 1, Y1 + 1))
    return deck(chamfer(s, [O.wire(seg)], (Y0,)))


if __name__ == "__main__":
    s = build(); b = s.BoundingBox()
    print(PN, NAME, "volume %.1f (%.1f g)" % (s.Volume(), s.Volume() * 1.24e-3), "valid", s.isValid(), "solids", len(s.Solids()),
          "bbox X %.2f..%.2f Y %.2f..%.2f Z %.2f..%.2f" % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))
