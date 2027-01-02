"""CV-02 BELLY_PAN - underside of one frame half, round the battery tray (PLA, x2: front, rear = turned 180 about Y).
rev4 counterpart: the skin of 'bottomCover'.

ROBOT FRAME, front place. STATED: walls 2.0; bolts BELLY_BOLTS (27, +-45), (112, +-22) from below into nuts in CH-01; the tray CH-04 (ears to |Z| 37.5,
  |X| 81) comes out with this pan in place.
MEASURED: CH-01 underside Y -52.75 and its outline; heads of the RM-01 tab screws reach Y -54.40.
CHOSEN [Default]: plate Y -56.75..-54.75 on a 2.0 rim; 0.8 round the tray; screw heads sunk flush, so the tray's own screw heads (Y -57.40) stay
  the lowest point.

Features (build order): 1 plate, outline of CH-01; 2 rim, 4 pads dia 10; 3 tray opening; 4 rounded triangles in the rail part; 5 holes dia 3.4,
  counterbores dia 6.6; 6 0.5 x 45 chamfer on the lower outline.
PRINT: as placed, plate on the bed, no support.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from chassis.cover_common import *
from chassis import ch01_bottom_half as CH01

PN, NAME, MAT = "CV-02", "BELLY_PAN", MAT_COVER
Y0, Y1, YT = -56.75, -54.75, R.BOT_Y[0]
Y_HEAD = -54.85                                            # head bearing face: 2.1 of pad under it
X0, XE = 0.3, CH01.XE
TRAY = [(-1.0, 38.4), (73.0, 38.4), (79.5, 31.0), (82.0, 31.0)]


def outline(i=0.0):
    P = [(X0, 50 - i), (62 - 0.35 * i, 50 - i), (88 - 0.35 * i, CH01.ZB - i), (XE - i, CH01.ZB - i)]
    return rounded(P + [(x, -z) for x, z in P[::-1]], [0.6, 8, 10, 2, 2, 10, 8, 0.6])


def build():
    seg = outline()
    s = py(seg, Y0, Y1)
    rim = py(seg, Y1 - 0.5, YT).cut(py(outline(WALL), Y1 - 1, YT + 1)).cut(block(X0 - 1, X0 + 1.5, Y1, YT + 1, -47.9, 47.9))
    s = s.fuse(rim)
    bolts = [(x, z) for x, z in R.BELLY_BOLTS if x > 0]
    for x, z in bolts:
        s = s.fuse(cy(10.0, Y1 - 0.5, YT, x, z).intersect(py(seg, Y0, YT)))
    s = one(s).cut(py(rounded(TRAY + [(x, -z) for x, z in TRAY[::-1]], [0.6, 2, 1, 1.5, 1.5, 1, 2, 0.6]), Y0 - 1, YT + 1))
    a, b, c = 88.5, 137.5, 113.0
    for p in ([(a, -19.5), (a, 19.5), (c - 5.0, 0.0)], [(b, -19.5), (b, 19.5), (c + 5.0, 0.0)],
              [(95.5, 25.5), (105.0, 25.5), (105.0, 14.5)],
              [(95.5, -25.5), (105.0, -25.5), (105.0, -14.5)], [(119.0, 25.5), (130.0, 25.5), (119.0, 13.5)], [(119.0, -25.5), (130.0, -25.5), (119.0, -13.5)]):
        s = s.cut(py(rounded(p, 2.0), Y0 - 1, Y1 + 1))
    for x, z in bolts:
        s = s.cut(cy(D, Y0 - 1, YT + 1, x, z)).cut(cy(6.6, Y0 - 1, Y_HEAD, x, z))
    return chamfer_y(one(s), seg, (Y0,), keep=lambda e: True)


if __name__ == "__main__":
    report(sys.modules[__name__])
