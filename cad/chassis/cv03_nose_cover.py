"""CV-03 NOSE_COVER - snout over the sensors on CH-11 (PLA, x1).

ROBOT FRAME, its only place. STATED: walls 2.0; bolts BULK_COVER: (50, +-34) over the tab of CV-06 (X 150.45), (-30, +-40) on the bulkhead (X 148.45).
MEASURED (placed bodies): bracket |Z| 30.0, top Y 46.1; sensors end at X 183.2; camera lens face centre (178.0, 30.3, -14.6), thermal
  (182.4, 29.0, +14.6), both 10 deg down; ultrasonic faces X 179.0 at (5.0, +-13.0); CO sensor axis Y -17.5; probe port (Y -38, Z 0).
  View volumes at the outer face X 187, from the whole lens front face: camera 66 x 41 deg Y 20.4..36.0, Z -25.7..-3.5; thermal 55 x 35 deg
  Y 21.5..34.2, Z 6.8..22.4; ultrasonic 15 deg cone dia 18.2 (beam [assumed]).
CHOSEN [Default]: section 67 x 103, clear of the heads of the lower bulkhead screws with 45 deg shoulders, so the upper screws stay outside; inner front face X 185.0; 3.0 bevel on the front.

Features (build order):
  1 snout: line-and-arc section extruded along X; four screw ears outside the walls
  2 pocket from behind in two steps (the front 3.0 is 3.0 narrower, so the bevel keeps 2.0 of wall); space for the tabs of CV-06
  3 boss for the thermocouple probe
  4 windows: camera, thermal (OPEN: PLA, glass and acrylic block the 8 to 14 um band), 2 x dia 19 ultrasonic, gas inlet slots, probe hole dia 4.0
  5 gills in the sides, drain slots in the floor
  6 holes dia 3.4
  7 3.0 x 45 bevel on the front outline, 0.5 chamfers on the rear outline
PRINT: front face on the bed; the four ears (last 2.0) need a little support.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from chassis.cover_common import *

PN, NAME, MAT = "CV-03", "NOSE_COVER", MAT_COVER
XB, XT = R.BULK_X[1], R.BULK_X[1] + WALL                   # 148.45 bulkhead face, 150.45 tab of CV-06
X0, XI, X1 = XB + 0.15, 185.0, 187.0
ZO, Y0, Y1, TOP_S, LOW_S = 33.5, -44.4, 59.0, 79.63, 72.5    # half width, bottom, top, |Z| + |Y| of the shoulders
BEVEL = 3.0
PROBE = (-38.0, 0.0)
CAM = (-26.6, -2.6, 19.5, 36.9)                            # Z0, Z1, Y0, Y1
THERMAL = (5.9, 23.3, 19.5, 36.9)


def section(i):
    """outline i mm inside the outer face."""
    z, t, b, k = ZO - i, Y1 - i, Y0 + i, i * 2 ** 0.5
    hi, lo = TOP_S - k, LOW_S - k
    p = [(z, hi - z), (hi - t, t)]
    q = [(lo + b, b), (z, -(lo - z))]
    return rounded([q[1], p[0], p[1], (-p[1][0], t), (-z, p[0][1]), (-z, q[1][1]), (-q[0][0], b), q[0]], 4.0)


def build():
    seg = section(0.0)
    s = px(seg, X0, X1)
    for y, z in R.BULK_COVER:
        sg = 1 if z > 0 else -1
        up = y > 0
        x0 = XT if up else XB
        ear = px(rounded([(sg * 24.0, y - 5.3), (z + sg * 5.3, y - 5.3), (z + sg * 5.3, y + 5.3), (sg * 24.0, y + 5.3)], 2.5), x0, x0 + WALL)
        s = s.fuse(ear)
    s = one(s)
    s = s.cut(px(section(WALL), X0 - 5, XI - BEVEL)).cut(px(section(WALL + BEVEL), X0, XI))
    s = s.cut(block(X0 - 1, XT, 43.7, 70.0, -60, 60))       # the tabs of CV-06 stand here
    s = one(s.fuse(cx(9.0, XI - 5.0, XI + 0.5, *PROBE)))
    for z0, z1, y0, y1 in (CAM, THERMAL):
        s = s.cut(px(rect(z0, z1, y0, y1, 2.5), XI - 1, X1 + 1))
    for z in (13.0, -13.0):
        s = s.cut(cx(19.0, XI - 1, X1 + 1, 5.0, z))
    for i, h in ((-2, 5.5), (-1, 8.5), (0, 9.0), (1, 8.5), (2, 5.5)):
        y = -17.5 + i * 4.6
        if i < 2:
            s = s.cut(px(slot((-h, y), (h, y), 2.6), XI - 1, X1 + 1))
    s = s.cut(cx(4.0, XI - 6, X1 + 1, *PROBE))
    for g in gills(154.5, 181.0, -24.0, 38.0, 3, 5.0, 8.0):  # (X, Y): leaning like those of the top cover
        for sg in (1, -1):
            s = s.cut(pz(g, *sorted((sg * (ZO - WALL - 1), sg * (ZO + 1)))))
    for g in gills(154.5, 180.0, -18.0, 18.0, 3, 5.0, 0.0):  # (X, Z) in the floor
        s = s.cut(py(g, Y0 - 1, Y0 + WALL + 1))
    for y, z in R.BULK_COVER:
        s = s.cut(cx(D, X0 - 2, XT + 4, y, z))
    return chamfer_x(one(s), seg, (X1,), BEVEL)


if __name__ == "__main__":
    report(sys.modules[__name__])
