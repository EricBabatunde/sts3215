"""CH-11 SENSOR_BRACKET - holds the nose sensors on the front bulkhead (PLA).

ROBOT FRAME. STATED: bulkhead outer face X 148.45, bolts BULK_BRACKET (Y 36 / -14, Z +-18), nut pockets on its inner face 2.6 deep.
CHOSEN [Default]: one ring profile in the XY plane, 60 wide, walls 2.5 to 3.0; the upper front panel leans TILT = 10 deg so that
  the camera and the thermal camera look down together; the lower panel is upright for the ultrasonic and the CO sensor.
  Heads in counterbores 1.0 deep, so M3x8 ends flush with the bulkhead's inner face.
  The sensors' screw patterns are not published in what could be read: the boards sit on the panel over a window for their plugs;
  add the holes when the real boards are at hand.
Features (build order): 1 ring (closed line-and-arc profile, extruded across Z); 2 windows behind the sensors, driver holes dia 7, pockets
  in the flange and shelves; 3 bolt holes and counterbores; 4 0.5 x 45 chamfer on the outer profile.
PRINT: on a side face (Z), no support for the ring; the windows are then short vertical-wall openings with bridges up to 20 long.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from chassis.frame_common import *

PN, NAME, MAT = "CH-11", "SENSOR_BRACKET", "pla_red"
TILT = 10.0
HW = 30.0                                                        # half width
XF, XP, YB, YK = R.BULK_X[1], 164.0, -30.0, 17.0                 # flange face, lower panel face, bottom, knee of the panel
LEAN = 29.5                                                      # length of the tilted panel
T, FL = 2.5, 3.0
_t = math.radians(TILT)
TOP = (XP + LEAN * math.sin(_t), YK + LEAN * math.cos(_t))       # top front corner
S10, C10 = math.sin(_t), math.cos(_t)


def on_tilt(s, n=0.0):
    """point of the tilted panel: s up the face from the knee, n in front of it -> (X, Y)."""
    return (XP + s * S10 + n * C10, YK + s * C10 - n * S10)


def zbox(x0, x1, y0, y1, z0, z1, r=2.0, axis="X"):
    return cq.Workplane().add(block(x0, x1, y0, y1, z0, z1)).edges("|" + axis).fillet(r).val()


def xcyl(d, x0, x1, y, z):
    return cq.Solid.makeCylinder(d / 2, x1 - x0, cq.Vector(x0, y, z), cq.Vector(1, 0, 0))


def build():
    outer = [(XF, YB), (XP, YB), (XP, YK), TOP, (XF, TOP[1])]
    k = T * math.tan(_t / 2)
    inner = [(XF + FL, YB + T), (XP - T, YB + T), (XP - T, YK + k), (TOP[0] - T / C10 - T * math.tan(_t), TOP[1] - T), (XF + FL, TOP[1] - T)]
    seg = rounded(outer, [2, 3, 20, 3, 2])
    s = O.prism(seg, -HW, HW).cut(O.prism(rounded(inner, 2), -HW - 1, HW + 1))
    for sg in (1, -1):                                             # behind each camera; the upper bolts are reached through them
        w = zbox(-6, 3, -8.5, 8.5, -8.5, 8.5).rotate(cq.Vector(), cq.Vector(0, 0, 1), -TILT)
        s = s.cut(w.translate(cq.Vector(*on_tilt(18.5), sg * 15.2)))
    s = s.cut(zbox(XP - 5, XP + 1, -0.5, 10.5, -18, 18))           # ultrasonic
    s = s.cut(zbox(XP - 5, XP + 1, -24.0, -10.5, -8, 8))           # CO sensor
    for z in (18.0, -18.0):
        s = s.cut(xcyl(7.0, XP - 5, XP + 1, -14.0, z))             # driver, lower bolts
    s = s.cut(zbox(XF - 1, XF + FL + 1, -24.0, 39.5, -11.5, 11.5)) # flange
    s = s.cut(zbox(XF - 1, XF + FL + 1, 3.0, 20.5, -14.0, 14.0))   # round the heads of the bulkhead's own bolts (Z +-10.5)
    for sg in (1, -1):
        z0, z1 = sorted((sg * 16.0, sg * 27.5))
        s = s.cut(zbox(XF - 1, XF + FL + 1, -7.0, 29.0, z0, z1))
        s = s.cut(zbox(XF + 5, XP - 4.5, YB - 1, YB + T + 1, *sorted((sg * 2, sg * 27)), axis="Y"))
        s = s.cut(zbox(XF + 5, TOP[0] - 6.5, TOP[1] - T - 1, TOP[1] + 1, *sorted((sg * 2, sg * 27)), axis="Y"))
    for y, z in R.BULK_BRACKET:
        s = s.cut(xcyl(D, XF - 1, XF + FL + 1, y, z)).cut(xcyl(7.0, XF + FL - 1.0, XF + FL + 1, y, z))
    s = s.clean()
    s = s if isinstance(s, cq.Solid) else s.Solids()[0]
    return chamfer(s, [O.wire(seg)], (-HW, HW))


if __name__ == "__main__":
    s = build(); b = s.BoundingBox()
    print(PN, NAME, "%.1f g" % (s.Volume() * 1.24e-3), "valid", s.isValid(), len(s.Solids()), b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)
