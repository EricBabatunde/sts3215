"""CH-12 SWITCH_BRACKET - the master switch (= emergency stop, Eric, 1 Jan 2027) at the rear top, on the rear bulkhead (PLA).

ROBOT FRAME. STATED: bulkhead outer face X -148.45, upper bolts BULK_BRACKET (Y 36, Z +-18); switch Littelfuse 58312: cut-out 36.83 x 21.08,
  panel 2.4 to 4.7 thick, 25 A at 12 V DC [datasheet, from a search result].
CHOSEN [Default]: level panel, top Y 57, so a hand coming down from above and behind presses it; two side gussets carry the press to the
  flange. Heads in counterbores 1.0 deep (M3x8 flush inside), reached before the switch goes in.
Features: 1 L profile extruded across Z; 2 two gussets 3.0; 3 cut-out, pockets; 4 bolt holes and counterbores. Profile corners R1 instead of
  chamfers, because the gussets are flush with the profile's ends.
PRINT: flange on the bed, panel and gussets upright, no support (the cut-out bridges 21).
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from chassis.frame_common import *

PN, NAME, MAT = "CH-12", "SWITCH_BRACKET", "pla_red"
XF, FL, HW = -R.BULK_X[1], 3.0, 29.0
Y_TOP, T, X_END, Y_LOW = 57.0, 3.0, -184.0, 24.0
SWITCH_X = -168.0
CUT = (21.08 + 0.3, 36.83 + 0.3)
BOLTS = [(y, z) for y, z in R.BULK_BRACKET if y > 0]


def xcyl(d, x0, x1, y, z):
    return cq.Solid.makeCylinder(d / 2, x1 - x0, cq.Vector(x0, y, z), cq.Vector(1, 0, 0))


def build():
    prof = [(XF, Y_LOW), (XF, Y_TOP), (X_END, Y_TOP), (X_END, Y_TOP - T), (XF - FL, Y_TOP - T), (XF - FL, Y_LOW)]
    seg = rounded(prof, [1.0, 1.0, 1.0, 1.0, 2.0, 1.0])
    s = O.prism(seg, -HW, HW)
    tri = rounded([(XF - 1, Y_LOW + 3), (XF - 1, Y_TOP - 1), (X_END + 2, Y_TOP - 1), (X_END + 2, Y_TOP - T - 3.0), (XF - 6, Y_LOW + 3)], 1.0)
    for z0 in (-HW, HW - 3.0):
        s = s.fuse(O.prism(tri, z0, z0 + 3.0))
    s = s.clean()
    cx, cz = CUT
    s = s.cut(block(SWITCH_X - cx / 2, SWITCH_X + cx / 2, Y_TOP - T - 1, Y_TOP + 1, -cz / 2, cz / 2))
    s = s.cut(cq.Workplane().add(block(XF - FL - 1, XF + 1, Y_LOW + 4, Y_TOP - 7, -12.0, 12.0)).edges("|X").fillet(3.0).val())
    web = rounded([(XF - 7, Y_LOW + 14.0), (XF - 7, Y_TOP - 8.5), (X_END + 11, Y_TOP - 8.5)], 2.0)
    s = s.cut(O.prism(web, -HW - 1, HW + 1))
    for y, z in BOLTS:
        s = s.cut(xcyl(D, XF - FL - 1, XF + 1, y, z)).cut(xcyl(7.0, XF - FL - 1, XF - FL + 1.0, y, z))
    s = s.clean()
    return s if isinstance(s, cq.Solid) else s.Solids()[0]


if __name__ == "__main__":
    s = build(); b = s.BoundingBox()
    print(PN, NAME, "%.1f g" % (s.Volume() * 1.24e-3), "valid", s.isValid(), len(s.Solids()), b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)
