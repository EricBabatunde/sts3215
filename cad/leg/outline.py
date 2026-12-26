"""Line-and-arc sketch helpers for the leg parts (limb frame, XY plane).

belt([(x, y, r, s), ...]) is the one outline tool: a closed belt run counter-clockwise round a list of
circles, joined by their common tangent lines. s = +1: convex arc (material inside the circle: an eye or a
corner). s = -1: concave arc (material outside the circle: a waist or a fillet). Everything is tangent, so
the extruded side faces are planes and cylinders only, and a 0.5 x 45 edge chamfer gives planes and cones.
"""
import math
import cadquery as cq


def frame(a, b):
    """(at, L): at(s, t) = point s along a->b from a and t to the left of that direction; L = |ab|."""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    return (lambda s, t=0.0: (a[0] + s * ux - t * uy, a[1] + s * uy + t * ux)), L


def touching(c0, d0, c1, d1, left=True):
    """centre at distance d0 from c0 and d1 from c1, on the left (or right) of c0 -> c1: the centre of an arc
    that touches two others directly (d = R + r for a concave arc between two eyes, R - r for a crown)."""
    at, D = frame(c0, c1)
    s = (d0 ** 2 - d1 ** 2 + D ** 2) / (2 * D)
    h = math.sqrt(d0 ** 2 - s ** 2)
    return at(s, h if left else -h)


def belt_segments(circles):
    """-> [("L", p0, p1) | ("A", p0, pmid, p1)] in order, zero-length lines dropped."""
    n, lines = len(circles), []
    for i in range(n):
        x0, y0, r0, s0 = circles[i]
        x1, y1, r1, s1 = circles[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        d, k = math.hypot(dx, dy), (r1 * s1 - r0 * s0)
        assert abs(k) <= d + 1e-9, f"no common tangent between circles {i} and {(i + 1) % n}"
        phi = math.asin(max(-1.0, min(1.0, k / d)))
        a = math.atan2(dy, dx) - phi
        nx, ny = -math.sin(a), math.cos(a)                       # left normal of the tangent line
        p, q = (x0 - r0 * s0 * nx, y0 - r0 * s0 * ny), (x1 - r1 * s1 * nx, y1 - r1 * s1 * ny)
        if math.dist(p, q) < 1e-3:                               # arcs that touch directly: one shared point
            p = q = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        lines.append((p, q))
    segs = []
    for i in range(n):
        x, y, r, s = circles[i]
        p0, p1 = lines[i - 1][1], lines[i][0]                    # arc on circle i
        a0, a1 = math.atan2(p0[1] - y, p0[0] - x), math.atan2(p1[1] - y, p1[0] - x)
        sweep = ((a1 - a0) * s) % (2 * math.pi)
        if 1e-7 < sweep < 2 * math.pi - 1e-7:
            am = a0 + s * sweep / 2
            segs.append(("A", p0, (x + r * math.cos(am), y + r * math.sin(am)), p1))
        if math.dist(*lines[i]) > 1e-6:
            segs.append(("L",) + lines[i])
    return segs


def wire(segs, z=0.0):
    V = lambda p: cq.Vector(p[0], p[1], z)
    ed = [cq.Edge.makeLine(V(s[1]), V(s[2])) if s[0] == "L" else
          cq.Edge.makeThreePointArc(V(s[1]), V(s[2]), V(s[3])) for s in segs]
    return cq.Wire.assembleEdges(ed)


def prism(segs, z0, z1, holes=()):
    """extrude a closed segment list (and optional inner loops) from z0 to z1."""
    f = cq.Face.makeFromWires(wire(segs, z0), [wire(h, z0) for h in holes])
    return cq.Solid.extrudeLinear(f, cq.Vector(0, 0, z1 - z0))


def poly(segs, step_deg=2.0):
    """segment list -> point list (for quick planar checks)."""
    out = []
    for s in segs:
        out.append(s[1])
        if s[0] == "A":
            p0, pm, p1 = s[1:]
            ax, ay, bx, by, cx, cy = *p0, *pm, *p1
            D = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
            ux = ((ax**2 + ay**2) * (by - cy) + (bx**2 + by**2) * (cy - ay) + (cx**2 + cy**2) * (ay - by)) / D
            uy = ((ax**2 + ay**2) * (cx - bx) + (bx**2 + by**2) * (ax - cx) + (cx**2 + cy**2) * (bx - ax)) / D
            r = math.hypot(ax - ux, ay - uy)
            a0, am, a1 = (math.atan2(p[1] - uy, p[0] - ux) for p in (p0, pm, p1))
            ccw = ((am - a0) % (2 * math.pi)) < ((a1 - a0) % (2 * math.pi))
            sw = (a1 - a0) % (2 * math.pi) if ccw else -((a0 - a1) % (2 * math.pi))
            n = max(2, int(abs(math.degrees(sw)) / step_deg))
            out += [(ux + r * math.cos(a0 + sw * i / n), uy + r * math.sin(a0 + sw * i / n)) for i in range(1, n)]
    return out
