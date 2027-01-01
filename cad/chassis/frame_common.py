"""Shared helpers of the frame parts CH-01 to CH-05 (agent A).

Flat parts are sketched in a LOCAL frame (XY = sketch plane, +Z = extrude direction) with the leg's line-and-arc tools
(leg/outline.py, leg/leg_common.py) and turned into the robot frame as the last step:
  deck(s)      local x = robot X, local y = -robot Z, local z = robot Y      (CH-01, 02, 04, 05)
  bulkhead(s)  local x = -robot Z, local y = robot Y, local z = robot X      (CH-03)
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from leg import outline as O
from leg.leg_common import cylz, hexz, edges_on, circle_wire
from chassis import robot_interface as R

CH = 0.5
D, AF = R.M3_CLEAR_D, R.M3_NUT_POCKET_AF          # 3.4, 5.7
NUT_DEEP = 2.6                                    # nut pocket depth for the 2.4 nut
END_GAP = 0.10                                    # each half stops this far short of X 0: the lap faces locate, not the ends


def xz(x, z):
    """robot (X, Z) -> local sketch point of a deck part."""
    return (x, -z)


def turned(s, deg_axis):
    s = s.clean()
    s = s if isinstance(s, cq.Solid) else s.Solids()[0]
    for ax, d in deg_axis:
        s = s.rotate(cq.Vector(), cq.Vector(*ax), d)
    return s


def deck(s):
    return turned(s, [((1, 0, 0), -90)])


def bulkhead(s):
    """local (x, y, z) -> robot (z, y, -x)."""
    return turned(s, [((0, 1, 0), 90)])


def rounded(pts, r):
    """closed tangent line-and-arc outline through a polygon (either direction), corner radius r (number or one per point)."""
    n = len(pts)
    rr = [r] * n if isinstance(r, (int, float)) else list(r)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    if area < 0:
        pts, rr = list(pts)[::-1], rr[::-1]
    c = []
    for i, (p, q) in enumerate(zip(pts, rr)):
        a, b = pts[i - 1], pts[(i + 1) % n]
        u = ((a[0] - p[0]) / math.dist(a, p), (a[1] - p[1]) / math.dist(a, p))
        v = ((b[0] - p[0]) / math.dist(b, p), (b[1] - p[1]) / math.dist(b, p))
        bis = (u[0] + v[0], u[1] + v[1]); m = math.hypot(*bis)
        half = math.acos(max(-1, min(1, u[0] * v[0] + u[1] * v[1]))) / 2
        k = q / math.sin(half)
        turn = (p[0] - a[0]) * (b[1] - p[1]) - (p[1] - a[1]) * (b[0] - p[0])
        c.append((p[0] + bis[0] / m * k, p[1] + bis[1] / m * k, q, 1 if turn > 0 else -1))
    return O.belt_segments(c)


def rect(x0, x1, y0, y1, r=2.0):
    return rounded([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r)


def block(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def chamfer(s, wires, zs, c=CH, keep=lambda e: True):
    """0.5 x 45 on the outline edges at heights zs (local frame); keep filters edges."""
    ed = [e for e in edges_on(s, wires, zs) if keep(e)]
    assert ed, "no outline edges"
    return s.chamfer(c, None, ed)


def wall_2d(segs, holes):
    """smallest distance from circles / points [(x, y, r)] to an outline: a quick wall check."""
    w = O.wire(segs)
    return min(w.distance(cq.Vertex.makeVertex(x, y, 0)) - r for x, y, r in holes)
