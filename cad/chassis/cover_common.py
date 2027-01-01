"""Shared helpers of the cover parts CV-01 to CV-06 (agent D).

Everything is modelled in the robot frame. Sketches are closed line-and-arc outlines (frame_common.rounded / rect), extruded along
one robot axis:  px(profile (Z, Y), x0, x1)   py(profile (X, Z), y0, y1)   pz(profile (X, Y), z0, z1)
Covers are 2.0 walls [STATED, brief 5.4] made by a base extrude and a pocket cut from the open side, never a shell feature.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from chassis.frame_common import *

WALL = 2.0
MAT_COVER = "pla_grey"


def _rot(s, ax, d):
    return s.rotate(cq.Vector(), cq.Vector(*ax), d)


def one(s):
    s = s.clean()
    return s if isinstance(s, cq.Solid) else s.Solids()[0]


def px(segs, x0, x1):
    """profile in (Z, Y), symmetric or not: local x = -Z."""
    return _rot(O.prism([tuple([k[0]] + [(-p[0], p[1]) for p in k[1:]]) for k in segs], x0, x1), (0, 1, 0), 90)


def py(segs, y0, y1):
    """profile in (X, Z)."""
    return _rot(O.prism([tuple([k[0]] + [(p[0], -p[1]) for p in k[1:]]) for k in segs], y0, y1), (1, 0, 0), -90)


def pz(segs, z0, z1):
    """profile in (X, Y)."""
    return O.prism(segs, z0, z1)


def cx(d, x0, x1, y, z):
    return cq.Solid.makeCylinder(d / 2, x1 - x0, cq.Vector(x0, y, z), cq.Vector(1, 0, 0))


def cy(d, y0, y1, x, z):
    return cq.Solid.makeCylinder(d / 2, y1 - y0, cq.Vector(x, y0, z), cq.Vector(0, 1, 0))


def slot(p, q, w):
    """stadium of width w between two centres."""
    return O.belt_segments([(*p, w / 2, 1), (*q, w / 2, 1)])


def gills(u0, u1, v0, v1, n, w, lean):
    """n leaning stadiums side by side between u0..u1, reaching v0..v1; lean = sideways run from bottom to top."""
    r, a = w / 2, [(u0 + w / 2 + i * (u1 - u0 - w - abs(lean)) / max(1, n - 1)) for i in range(n)]
    return [slot((u + max(0, -lean), v0 + r), (u + max(0, lean), v1 - r), w) for u in a]


def chamfer_x(s, segs, xs, c=CH, keep=lambda e: True):
    """0.5 x 45 on the edges of an X-extruded outline at the planes xs."""
    t = _rot(s, (0, 1, 0), -90)
    return one(_rot(chamfer(t, [O.wire([tuple([k[0]] + [(-p[0], p[1]) for p in k[1:]]) for k in segs])], xs, c, keep), (0, 1, 0), 90))


def chamfer_y(s, segs, ys, c=CH, keep=lambda e: True):
    t = _rot(s, (1, 0, 0), 90)
    return one(_rot(chamfer(t, [O.wire([tuple([k[0]] + [(p[0], -p[1]) for p in k[1:]]) for k in segs])], ys, c, keep), (1, 0, 0), -90))


CSK = dict(d=6.0, rim=0.2)                                 # M3 countersunk head, ISO 10642: 90 deg, k 1.7 (max 1.86) [datasheet]


def csk_part(length):
    """M3 countersunk screw, flush: top of the head on Z 0, overall length downward."""
    from chassis.fasteners import _Part, RHO, O0
    from leg.leg_common import conez

    def f():
        d, r = CSK["d"], CSK["rim"]; k = r + (d - 3.0) / 2
        s = cylz(d, O0, -r, 0).fuse(conez(3.0, d, O0, -k, -r)).fuse(cylz(3.0, O0, -float(length), -k + 0.1)).clean()
        return s.cut(hexz(2.0, O0, -1.0, 1.0))
    return _Part("CF-04", f"SCREW_M3x{length:g}_COUNTERSUNK", "steel_black", f, RHO["steel"])


def csk_hole(s, p, d, depth):
    """dia 3.4 hole with a 90 deg countersink; p on the outer face, d pointing out of the part."""
    v, q = cq.Vector(*d), cq.Vector(*p)
    r, a = CSK["d"] / 2, CSK["rim"]
    s = s.cut(cq.Solid.makeCylinder(D / 2, depth + 1, q + v * 0.5, v * -1))
    s = s.cut(cq.Solid.makeCylinder(r, a + 0.5, q + v * 0.5, v * -1))
    return s.cut(cq.Solid.makeCone(r, D / 2, r - D / 2, q - v * a, v * -1))


def report(m):
    s = m.build(); b = s.BoundingBox()
    print(m.PN, m.NAME, "%.1f g" % (s.Volume() * 1.24e-3), "valid", s.isValid(), "solids", len(s.Solids()),
          "X %.2f..%.2f Y %.2f..%.2f Z %.2f..%.2f" % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax), sorted({f.geomType() for f in s.Faces()}))
    return s
