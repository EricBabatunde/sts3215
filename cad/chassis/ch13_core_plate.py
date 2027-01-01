"""CH-13 CORE_PLATE - hangs the low electronics under the top deck, above the battery (PLA).

ROBOT FRAME. STATED: CORE_BAY between the pack top (Y -13.95) and the deck (Y 16.75), core ribs at |Z| 29 down to Y 6.75, lap zone
  |X| < 17 above Y 10.5 (robot_interface, CH-02); post positions = the CH-13 holes of deck_holes.py.
CHOSEN [Default]: plate Y -9..-7 (2.0), so 4.95 stay free over the pack for a strap; five posts dia 10 up to the deck, M3x10 from the
  deck top into a nut 3.0 under the post end; ESP32 in a slide-in cradle (the DevKitC has no holes); adapter on 3.0 bosses.
Features (build order):
  1 plate 132 x 58 x 2, corners R4
  2 posts dia 10, adapter bosses dia 7.0, pads under the IMU and the MAX31856, cradle rails 1.6 x 6
  3 weight pockets, R2 corners
  4 holes: 5 x dia 3.4 x 10.5 in the posts, 4 x dia 2.9 through the adapter bosses
  5 nut slots AF 5.7 from the side of each post
  6 0.5 x 45 chamfer on the plate outline
PRINT: plate down, posts up, no support (the nut slots bridge 5.7).
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from chassis.frame_common import *
from chassis import deck_holes

PN, NAME, MAT = "CH-13", "CORE_PLATE", "pla_red"
Y0, Y1 = -9.0, -7.0
X, Z = 66.0, 29.0
POSTS = [(x, z) for x, z, d in deck_holes.HOLES if abs(z) == 21.0]
POST_D, NUT_Y = 10.0, (R.TAB_TOP_Y - 3.0 - NUT_DEEP, R.TAB_TOP_Y - 3.0)      # 11.15 .. 13.75
ADAPTER_C, BOSS = (-48.5, -7.0), 3.0
ADAPTER_HOLES = [(ADAPTER_C[0] + sx * 14.0, ADAPTER_C[1] + sz * 18.5) for sx in (1, -1) for sz in (1, -1)]
IMU_C, MAX_C = (-15.8, 0.0), (8.5, -14.5)
ESP_C, ESP_W = (33.9, 14.3), 25.4
PADS = [(-26.5, -7.5, 3.0), (-26.5, 7.5, 3.0), (-5.0, 7.5, 3.0), (-5.0, -7.5, 3.0),
        (0.5, -24.5, 2.0), (16.5, -24.5, 2.0), (0.5, -4.5, 2.0), (16.5, -4.5, 2.0)]                  # X, Z, height
POCKETS = [(-57.0, -40.0, -20.0, 7.0), (-21.5, -10.0, -12.0, 10.0), (4.5, 12.5, -21.0, -8.0), (34.0, 52.0, -24.0, -11.0),
           (9.0, 31.0, 6.0, 23.0), (36.0, 58.0, 6.0, 23.0), (-50.0, -33.0, 17.0, 25.5), (-14.0, -4.0, 16.0, 25.0)]   # X0, X1, Z0, Z1


def build():
    seg = rect(-X, X, -Z, Z, 4.0)
    s = O.prism(seg, Y0, Y1)
    for x, z in POSTS:
        s = s.fuse(cylz(POST_D, xz(x, z), Y1 - 0.5, R.TAB_TOP_Y))
    for x, z in ADAPTER_HOLES:
        s = s.fuse(cylz(7.0, xz(x, z), Y1 - 0.5, Y1 + BOSS))
    for x, z, h in PADS:
        s = s.fuse(cylz(4.0, xz(x, z), Y1 - 0.5, Y1 + h))
    for sg in (1, -1):
        z = ESP_C[1] + sg * (ESP_W / 2 + 0.2 + 0.8)
        s = s.fuse(block(6.0, 62.0, -z - 0.8, -z + 0.8, Y1 - 0.5, Y1 + 6.0))
    s = s.clean()
    for x0, x1, z0, z1 in POCKETS:
        s = s.cut(O.prism(rect(x0, x1, -z1, -z0, 2.0), Y0 - 1, Y1 + 0.4))
    for x, z in POSTS:
        s = s.cut(cylz(D, xz(x, z), R.TAB_TOP_Y - 10.5, R.TAB_TOP_Y + 1))
        r, a = AF / 3 ** 0.5, AF / 2                                   # slot open along X, toward the nearer plate end
        sg = 1 if x > 0 else -1
        lx, ly = xz(x, z)
        pts = [(lx - sg * r, ly), (lx - sg * r / 2, ly - a), (lx + sg * 8, ly - a), (lx + sg * 8, ly + a), (lx - sg * r / 2, ly + a)]
        w = cq.Wire.makePolygon([cq.Vector(p[0], p[1], NUT_Y[0]) for p in pts], close=True)
        s = s.cut(cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(0, 0, NUT_Y[1] - NUT_Y[0])))
    for x, z in ADAPTER_HOLES:
        s = s.cut(cylz(2.9, xz(x, z), Y0 - 1, Y1 + BOSS + 1))
    return deck(chamfer(s, [O.wire(seg)], (Y0,)))


if __name__ == "__main__":
    s = build(); b = s.BoundingBox()
    print(PN, NAME, "%.1f g" % (s.Volume() * 1.24e-3), "valid", s.isValid(), len(s.Solids()), b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)
