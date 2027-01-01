"""CV-04 REAR_COVER - tail round the master switch bracket CH-12 and the open space under it (PLA, x1).

ROBOT FRAME, its only place. STATED: walls 2.0; bolts BULK_COVER of the rear bulkhead: (50, +-34) over the tab of CV-06 (X -150.45), (-30, +-40) on the
  bulkhead (X -148.45); the reserves pump (X -192..-152, Y -48..0, |Z| 38) and hose strain relief (from Y 57 up, Z 30..54) stay empty.
MEASURED: CH-12 X -184..-148.45, |Z| 29.0, top Y 57.0; switch terminals and XT60 inside X -181..-155.
CHOSEN [Default]: same |Z| 45.5 as the shoulder hoods; shelf Y 55..57 beside the switch (right side: seat for the hose strain relief); hose entry
  dia 18 in the rear wall at (30, +33.5); rear wall X -192.5..-194.5.

Features (build order): 1 section extruded along X; 2 pocket from the front; space for the tabs of CV-06; 3 four screw lugs inside; 4 opening in the
  shelf round the switch; 5 hose entry; driver holes dia 7.0 in line with the screws; gills in the sides, the rear wall and the floor; 6 holes dia 3.4;
  7 1.0 x 45 bevel on the rear outline.
PRINT: rear face on the bed; the lugs (last 2.0) need a little support.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from chassis.cover_common import *

PN, NAME, MAT = "CV-04", "REAR_COVER", MAT_COVER
XB, XT = -R.BULK_X[1], -R.BULK_X[1] - WALL                 # -148.45, -150.45
X0, XI, X1 = XB - 0.15, -192.5, -194.5
ZO, Y0, Y1, LOW_S = 45.5, -50.5, 57.0, 89.6
HOSE = (30.0, 33.5, 18.0)                                  # Y, Z, dia                                          [assumed hose size]
OPEN = (-187.0, 29.4)                                      # shelf opening: rear end, half width


def section(i):
    z, t, b, lo = ZO - i, Y1 - i, Y0 + i, LOW_S - i * 2 ** 0.5
    return rounded([(z, -(lo - z)), (z, t), (-z, t), (-z, -(lo - z)), (-(lo + b), b), (lo + b, b)], [4.0, 6.0 - i, 6.0 - i, 4.0, 4.0, 4.0])


def build():
    seg = section(0.0)
    s = px(seg, X1, X0)
    s = s.cut(px(section(WALL), XI, X0 + 1))
    s = s.cut(block(XT, X0 + 1, 43.7, 70.0, -60, 60))
    s = s.cut(block(-151.0, X0 + 1, Y0 - 1, -44.4, -29.0, 29.0))                   # heads of the lower bulkhead screws
    for y, z in R.BULK_COVER:
        sg, x1 = (1 if z > 0 else -1), (XT if y > 0 else XB)
        z0, y1 = (30.4, 56.0) if y > 0 else (36.0, y + 5.0)
        y0 = 44.0 if y > 0 else y - 5.0
        s = s.fuse(block(x1 - WALL, x1, y0, y1, *sorted((sg * z0, sg * (ZO - 1.0)))))
    s = one(s)
    s = s.cut(py(rect(OPEN[0], X0 + 5, -OPEN[1], OPEN[1], 2.0), 50.0, Y1 + 1))
    s = s.cut(cx(HOSE[2], X1 - 1, XI + 1, HOSE[0], HOSE[1]))
    for y, z in R.BULK_COVER:
        s = s.cut(cx(7.0, X1 - 1, XI + 1, y, z)).cut(cx(D, XT - 4, X0 + 2, y, z))
    for g in gills(-21.0, 21.0, 8.0, 46.0, 5, 5.0, 0.0) + gills(-32.0, 32.0, -42.0, -2.0, 7, 5.0, 0.0):       # (Z, Y) rear wall
        b = O.wire(g).BoundingBox()
        if all(math.hypot(max(b.xmin - z, 0, z - b.xmax), max(b.ymin - y, 0, y - b.ymax)) > 5.5 for y, z in R.BULK_COVER):
            s = s.cut(px(g, X1 - 1, XI + 1))
    for g in gills(-189.5, -154.0, -36.0, 46.0, 4, 5.0, 8.0):                                                     # (X, Y) sides
        for sg in (1, -1):
            s = s.cut(pz(g, *sorted((sg * (ZO - WALL - 1), sg * (ZO + 1)))))
    for g in gills(-188.0, -154.0, -28.0, 28.0, 4, 5.0, 0.0):                                                     # (X, Z) floor
        s = s.cut(py(g, Y0 - 1, Y0 + WALL + 1))
    return chamfer_x(one(s), seg, (X1,), 1.0)


if __name__ == "__main__":
    report(sys.modules[__name__])
