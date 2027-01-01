"""CV-06 SHOULDER_HOOD - roof over a pair of motor hubs, between the top cover and a bulkhead (PLA, x2: front, rear = turned 180 about Y).

ROBOT FRAME, front place. STATED: walls 2.0; nothing below Y 43.5 over the hubs (rolled hub top 40.90), so the sides end at Y 44.0; upper cover
  bolts BULK_COVER (50, +-34) of the bulkhead, outer face X 148.45.
MEASURED: bulkhead head R8 at (49, +-35), top Y 57.0. CHOSEN [Default]: |Z| 45.5 outside, roof Y 59..61; 2.0 pads on the bulkhead's top beside the
  centre, which stays free for the tongue of the red switch surround at the rear; 0.85 gap to the top cover.
A separate part, because a hood in one piece with the nose or the tail would print with a 60 wide unsupported step.

Features (build order): 1 arch profile extruded along X; 2 pocket from below; 3 two tabs outside the bulkhead; 4 pads; 5 gills in the roof and
  notches where the bulkhead widens; 6 holes dia 3.4; 7 0.5 x 45 chamfer on the inner end of the arch.
PRINT: roof on the bed, no support.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from chassis.cover_common import *

PN, NAME, MAT = "CV-06", "SHOULDER_HOOD", MAT_COVER
X0, XB, XT = 74.0, R.BULK_X[1], R.BULK_X[1] + WALL        # 74.0, 148.45, 150.45
ZO, Y0, YI, YT = 45.5, 44.0, 59.0, 61.0
ROOF_R = 10.0


def arch(z, y0, y1, r):
    return rounded([(-z, y0), (z, y0), (z, y1), (-z, y1)], [0.6, 0.6, r, r])


def build():
    seg = arch(ZO, Y0, YT, ROOF_R)
    s = px(seg, X0, XT)
    s = s.cut(px(arch(ZO - WALL, Y0 - 20, YI, ROOF_R - WALL), X0 - 1, XB))
    s = s.cut(block(XB - 1, XT + 1, Y0 - 1, YI, -30.4, 30.4))                     # between the tabs: bracket and switch surround
    s = s.cut(block(R.BULK_X[0] - 0.6, XB, Y0 - 1, 50.0, -60.0, 60.0))            # the bulkhead widens downward past the sides
    s = s.cut(block(150.0, XT + 1, R.BULK_Y[1], YT + 1, -60.0, 60.0))             # the strain relief reserve starts at X -150
    for sg in (1, -1):
        s = s.fuse(block(R.BULK_X[0], XB + 0.5, R.BULK_Y[1], YI + 0.5, *sorted((sg * 26.0, sg * 33.0))))
    s = one(s)
    for g in gills(81.0, 139.0, -27.0, 27.0, 7, 5.0, 0.0):                         # (X, Z)
        s = s.cut(py(g, YI - 1, YT + 1))
    for y, z in R.BULK_COVER[:2]:
        s = s.cut(cx(D, XB - 1, XT + 1, y, z))
    return chamfer_x(one(s), seg, (X0,))


if __name__ == "__main__":
    report(sys.modules[__name__])
