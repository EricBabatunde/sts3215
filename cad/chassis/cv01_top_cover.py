"""CV-01 TOP_COVER - lid over the electronics deck, round the LiDAR (PLA, x1). rev4 counterpart: the upper part of 'topCover'.

ROBOT FRAME, its only place.
STATED: walls 2.0 (brief 5.4); roof inner face Y 67.0 = top of CH-05, fixed on STAND_COVER_BOLTS (-51 / 3, +-39) with M3x8 into its nuts, heads sunk flush so that the hose corridor (from Y 69.0 up) stays empty;
  rear wall inner face X -71.15 = exhaust fan, outer -73.15 (2.0 to the rolled rear hub at -75.15); intake fan under the roof at (32, -12).
MEASURED: deck edge |Z| 50.0, Y 16.75..20.75; RM-01 flange tops Y 18.25; C1 base 55.6 square at X -24.
CHOSEN [Default]: inside |Z| 50.3, so the side walls hang 1.75 over the deck edge and locate the lid; plan corners R10; end walls stop
  0.5 above the deck; leaning gills.

Features (build order):
  1 block, line-and-arc plan outline, Y 19.00..69.00
  2 pocket from below (2.0 walls and roof); end walls cut back to Y 21.25
  3 LiDAR opening 57.6 square
  4 fan grilles: stadiums inside dia 38, roof and rear wall
  5 gills: both sides, front wall
  6 holes dia 3.4 with 90 deg countersinks: 4 stand, 2 intake fan, 4 exhaust fan (flush: the rolled hub passes 2.0 behind the wall)
  7 0.5 x 45 chamfer on the roof outline
PRINT: roof on the bed, no support (the gills are in upright walls).
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from chassis.cover_common import *

PN, NAME, MAT = "CV-01", "TOP_COVER", MAT_COVER
XO, ZO = 73.15, 52.3
Y0, YE, Y1 = 19.0, 21.25, 69.0
YI = R.LIDAR_BASE_Y                                       # 67.0
XL = R.LIDAR_X
LIDAR_HALF = 27.8 + 1.0
FAN_IN, FAN_OUT = (32.0, -12.0), (41.25, -12.0)           # (X, Z) and (Y, Z) of the fan axes, chassis/electronics.py
PITCH = 16.0                                              # 40 mm fan: holes 32 apart
FAN_IN_SCREWS = [(48.0, 4.0), (48.0, -28.0)]              # the other two would put nuts in the AI HAT reserve
FAN_OUT_SCREWS = [(y, z) for y in (57.25, 25.25) for z in (4.0, -28.0)]


def grille(c, along_first=True):
    """7 stadiums inside dia 36 round c, 3.0 wide, 2.2 webs."""
    out = []
    for i in range(-3, 4):
        v = i * 5.2
        h = math.sqrt(18.0 ** 2 - v ** 2) - 1.5
        out.append(slot((c[0] - h, c[1] + v), (c[0] + h, c[1] + v), 3.0) if along_first else
                   slot((c[0] + v, c[1] - h), (c[0] + v, c[1] + h), 3.0))
    return out


def build():
    seg = rect(-XO, XO, -ZO, ZO, 10.0)
    s = py(seg, Y0, Y1)
    s = s.cut(py(rect(-XO + WALL, XO - WALL, -ZO + WALL, ZO - WALL, 8.0), Y0 - 1, YI))
    for sx in (1, -1):                                    # end walls end above the deck and the beam
        s = s.cut(block(*sorted((sx * (XO - 12.0), sx * (XO + 1))), Y0 - 1, YE, -ZO - 1, ZO + 1))
    s = s.cut(py(rect(XL - LIDAR_HALF, XL + LIDAR_HALF, -LIDAR_HALF, LIDAR_HALF, 8.0), YI - 1, Y1 + 1))
    for g in grille(FAN_IN):
        s = s.cut(py(g, YI - 1, Y1 + 1))
    for g in grille((FAN_OUT[1], FAN_OUT[0])):            # (Z, Y)
        s = s.cut(px(g, -XO - 1, -XO + WALL + 1))
    for x0, x1, n, lean in ((-60.0, -4.0, 7, 9.0), (6.0, 62.0, 7, 9.0)):
        for g in gills(x0, x1, 25.5, 63.0, n, 5.0, lean):
            for sg in (1, -1):
                s = s.cut(pz(g, *sorted((sg * (ZO - WALL - 1), sg * (ZO + 1)))))
    for g in gills(-40.0, 40.0, 26.0, 63.0, 9, 5.0, 0.0):
        s = s.cut(px(g, XO - WALL - 1, XO + 1))
    for x, z in R.STAND_COVER_BOLTS + FAN_IN_SCREWS:
        s = csk_hole(s, (x, Y1, z), (0, 1, 0), WALL)
    for y, z in FAN_OUT_SCREWS:
        s = csk_hole(s, (-XO, y, z), (-1, 0, 0), WALL)
    return chamfer_y(one(s), seg, (Y1,))


if __name__ == "__main__":
    report(sys.modules[__name__])
