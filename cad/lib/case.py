"""Sketch helpers for the case parts (ZK / SG / XG), all in VENDOR (x, z) coordinates.

Sketch plane: y = 0, xDir = +X, normal = +Y  ->  local (u, v) = (X_world, -Z).
`prism(sketch, y0, y1)` extrudes a closed sketch between two heights.
"""
import math
import cadquery as cq
from lib.geom import DX

S2 = math.sqrt(0.5)
MOTOR = (0.0, -1.25)            # motor axis (vendor x, z)


def plane(y=0.0):
    return cq.Plane(origin=(0, y, 0), xDir=(1, 0, 0), normal=(0, 1, 0))


def xz(x, z):
    return (x + DX, -z)


def prism(sk, y0, y1):
    lo, hi = min(y0, y1), max(y0, y1)
    return sk.extrude(hi - lo).val().translate(cq.Vector(0, lo, 0))


def ang(c, p):
    return math.degrees(math.atan2(p[1] - c[1], p[0] - c[0]))


def arcpt(c, r, a):
    a = math.radians(a)
    return (c[0] + r * math.cos(a), c[1] + r * math.sin(a))


def arc_mid(c, p0, p1, ccw):
    a0, a1 = ang(c, p0), ang(c, p1)
    if ccw:
        while a1 <= a0: a1 += 360
    else:
        while a1 >= a0: a1 -= 360
    return arcpt(c, math.hypot(p0[0] - c[0], p0[1] - c[1]), (a0 + a1) / 2)


def path(segs):
    """segs: ('M', p) first, then ('L', p) or ('A', centre, p, ccw); ccw in the vendor X-Z frame."""
    w = cq.Workplane(plane())
    cur = segs[0][1]; w = w.moveTo(*xz(*cur))
    for s in segs[1:]:
        if s[0] == 'L':
            w = w.lineTo(*xz(*s[1])); cur = s[1]
        else:
            _, c, p, ccw = s
            w = w.threePointArc(xz(*arc_mid(c, cur, p, ccw)), xz(*p)); cur = p
    return w.close()


def poly(pts):
    return cq.Workplane(plane()).polyline([xz(*p) for p in pts]).close()


def circle(c, d):
    return cq.Workplane(plane()).center(*xz(*c)).circle(d / 2)


def case_outline(xL, xR, zH, r, cL1, cL2, cR, bulge=None):
    """Case-shaped outline: left corners = R arcs at cL1 (top, +Z) / cL2 joined by a 45 deg chamfer,
    right corners R arcs at cR; mirrored in Z. bulge = (R, x_out): right edge bulges out to x_out
    along a circle of radius R about MOTOR (SG spigot)."""
    a1, a2, aR = cL1, cL2, cR
    segs = [('M', (a1[0], -zH)), ('L', (aR[0], -zH)),
            ('A', (aR[0], -aR[1]), (xR, -aR[1]), True)]
    if bulge:
        R, xo = bulge
        zlo = MOTOR[1] - math.sqrt(R * R - xR * xR)
        zhi = MOTOR[1] + math.sqrt(R * R - xR * xR)
        zlo2 = MOTOR[1] - math.sqrt(R * R - xo * xo)
        zhi2 = MOTOR[1] + math.sqrt(R * R - xo * xo)
        segs += [('L', (xR, zlo)), ('A', MOTOR, (xo, zlo2), True), ('L', (xo, zhi2)),
                 ('A', MOTOR, (xR, zhi), True)]
    segs += [('L', (xR, aR[1])), ('A', aR, (aR[0], zH), True),
             ('L', (a1[0], zH)), ('A', a1, (a1[0] - r * S2, a1[1] + r * S2), True),
             ('L', (a2[0] - r * S2, a2[1] + r * S2)), ('A', a2, (xL, a2[1]), True),
             ('L', (xL, -a2[1])), ('A', (a2[0], -a2[1]), (a2[0] - r * S2, -a2[1] - r * S2), True),
             ('L', (a1[0] - r * S2, -a1[1] - r * S2)), ('A', (a1[0], -a1[1]), (a1[0], -zH), True)]
    return path(segs)


# ---- interfaces shared by mating parts ---------------------------------------------------------
# SG spigot (vendor SG-ZIJI_15, Y -2.20..-1.10): top outline of the case offset 0.666 inward,
# corner arcs R1.334, right edge bulging to X 8.964 along R9.80 about the motor axis.
Y_SPIG0, Y_SPIG1 = -2.20, -1.10


def sg_spigot_outline():
    return case_outline(-34.834, 8.834, 11.584, 1.334, (-32.072, 10.25), (-33.5, 8.822), (7.5, 10.25),
                        bulge=(9.80, 8.964))


# ZK spigot rim (vendor ZK_122, Y -15.10..-14.00): body bottom outline offset 0.75 inward, R1.25.
Y_RIM0, Y_RIM1 = -15.10, -14.00


def zk_rim_outline():
    return case_outline(-34.862, 8.862, 11.612, 1.25, (-32.118, 10.362), (-33.612, 8.868), (7.612, 10.362))


# case screws (vendor x, z): through SG, ZK, threaded into XG
CASE_SCREWS = [(-32.6, -9.35), (-32.6, 9.35), (7.25, -10.0), (7.25, 10.0)]


# ---- prisms in other planes (vendor coordinates) -------------------------------------------------
def prism_yz(pts_yz, x0, x1):
    """Polygon in the (y, z) plane (vendor), extruded along X from x0 to x1 (vendor)."""
    w = cq.Wire.makePolygon([cq.Vector(x0 + DX, y, z) for y, z in pts_yz], close=True)
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(x1 - x0, 0, 0))


def prism_xy(pts_xy, z0, z1):
    """Polygon in the (x, y) plane (vendor), extruded along Z from z0 to z1."""
    w = cq.Wire.makePolygon([cq.Vector(x + DX, y, z0) for x, y in pts_xy], close=True)
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(0, 0, z1 - z0))


def cone_y(c, r0, y0, r1, y1):
    """Solid frustum about a vertical axis at vendor (x, z) = c: radius r0 at y0 to r1 at y1."""
    return cq.Solid.makeCone(r0, r1, y1 - y0, cq.Vector(c[0] + DX, y0, c[1]), cq.Vector(0, 1, 0))


def box_v(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0 + DX, y0, z0))


def edges_where(shape, pred):
    """Edges of shape whose (vendor) centre/bbox satisfy pred(cx, cy, cz, bb)."""
    out = []
    for e in shape.Edges():
        c = e.Center(); bb = e.BoundingBox()
        if pred(c.x - DX, c.y, c.z, (bb.xmin - DX, bb.ymin, bb.zmin, bb.xmax - DX, bb.ymax, bb.zmax)):
            out.append(e)
    return out


def try_fillet(shape, r, edges, label, log):
    """Fillet; on failure keep the shape and record it in log (list)."""
    if not edges:
        log.append(f"{label}: no edges selected"); return shape
    try:
        s = shape.fillet(r, edges)
        if s.isValid():
            return s
        log.append(f"{label}: fillet R{r} invalid result ({len(edges)} edges)")
    except Exception as ex:
        log.append(f"{label}: fillet R{r} failed ({len(edges)} edges): {ex}")
    return shape


def multi_fillet(shape, groups, label, log):
    """One BRepFilletAPI_MakeFillet with per-edge radii: groups = [(radius, [edges]), ...]."""
    from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
    n = sum(len(e) for _, e in groups)
    if n == 0:
        log.append(f"{label}: no edges"); return shape
    mk = BRepFilletAPI_MakeFillet(shape.wrapped)
    for r, es in groups:
        for e in es:
            mk.Add(r, e.wrapped)
    try:
        mk.Build()
        if mk.IsDone():
            s = cq.Shape.cast(mk.Shape())
            s = s.Solids()[0] if len(s.Solids()) == 1 else s
            if s.isValid():
                return s
            log.append(f"{label}: invalid result ({n} edges)")
        else:
            log.append(f"{label}: not done ({n} edges)")
    except Exception as ex:
        log.append(f"{label}: failed ({n} edges): {ex}")
    return shape
