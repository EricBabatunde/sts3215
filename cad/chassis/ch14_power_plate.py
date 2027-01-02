"""CH-14 POWER_PLATE - carries the small power boards beside the Pi: voltage sensor, INA226, two bucks (PLA).

ROBOT FRAME. STATED: deck top Y 20.75; bolt positions = the CH-14 holes of deck_holes.py; stand feet reach in to |Z| 40.
CHOSEN [Default]: plate Y 26.75..28.75 on two bosses 6.0 high, which gives the same height as the Pi's standoffs and lets the stand's feet
  and bolt heads pass under it. M3x12 from under the deck, nuts flush in the plate top. The bought boards' hole patterns are not
  published in what could be read, so the boards are tied through the slots; add holes when the real boards are at hand.
Features: 1 plate 116 x 24 x 2; 2 bosses dia 11; 3 weight pockets = tie slots; 4 holes dia 3.4 and nut pockets AF 5.7; 5 chamfer.
PRINT: upside down (plate top on the bed), bosses up, no support.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from chassis.frame_common import *
from chassis import deck_holes

PN, NAME, MAT = "CH-14", "POWER_PLATE", "pla_red"
Y0, Y1 = R.TOP_Y[1] + 6.0, R.TOP_Y[1] + 8.0                 # 26.75, 28.75
ZR = (16.5, 40.5)
BOLTS = [(x, z) for x, z, d in deck_holes.HOLES if z == 22.5]
POCKETS = [(-54, -45, 19, 38), (-29, -19, 19, 38), (-15.5, -3.5, 19, 38), (0, 10, 19, 38), (13.5, 30.5, 19, 38), (49, 55.5, 19, 38),
           (-41.5, -32.5, 31, 38), (34, 45.5, 31, 38)]


def build():
    seg = rect(-58.0, 58.0, -ZR[1], -ZR[0], 4.0)
    s = O.prism(seg, Y0, Y1)
    for x, z in BOLTS:
        s = s.fuse(cylz(11.0, xz(x, z), R.TOP_Y[1], Y0 + 0.5))
    s = s.clean()
    for x0, x1, z0, z1 in POCKETS:
        s = s.cut(O.prism(rect(x0, x1, -z1, -z0, 2.0), Y0 - 1, Y1 + 1))
    for x, z in BOLTS:
        s = s.cut(cylz(D, xz(x, z), R.TOP_Y[1] - 1, Y1 + 1))
        s = s.cut(hexz(AF, xz(x, z), Y1 - NUT_DEEP, Y1 + 1))
    return deck(chamfer(s, [O.wire(seg)], (Y1,)))


if __name__ == "__main__":
    s = build(); b = s.BoundingBox()
    print(PN, NAME, "%.1f g" % (s.Volume() * 1.24e-3), "valid", s.isValid(), len(s.Solids()), b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)
