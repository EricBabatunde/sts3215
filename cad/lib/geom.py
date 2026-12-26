"""Geometry helpers shared by the part scripts.

WORLD FRAME (all parts and the assembly):
    vendor ST3215.step coordinates shifted +25.5 mm in X, so the output axis is the world Y axis.
    +Y = toward the output (drive) horn, X along the case length (case spans X -10.11 .. 35.11),
    Z across the case width (+-12.36). Use V(x, y, z) to convert a vendor coordinate.
"""
import math
import cadquery as cq

DX = 25.5   # vendor -> world shift in X


def V(x, y=0.0, z=0.0):
    return (x + DX, y, z)


def revolve_y(profile, cx=0.0, cz=0.0):
    """Revolve a closed (r, y) polyline about the vertical axis through (cx, cz).
    profile: list of (r, y) points, closed automatically; r >= 0."""
    wp = cq.Workplane("XY").polyline(profile).close()
    s = wp.revolve(360, (0, 0, 0), (0, 1, 0)).val()
    return s.translate(cq.Vector(cx, 0, cz))


def ycyl(d, y0, y1, cx=0.0, cz=0.0):
    """Vertical cylinder (axis // Y) between y0 and y1."""
    lo, hi = min(y0, y1), max(y0, y1)
    return cq.Solid.makeCylinder(d / 2.0, hi - lo, cq.Vector(cx, lo, cz), cq.Vector(0, 1, 0))


def yprism(pts_xz, y0, y1):
    """Extrude a closed polygon given in (x, z) between y0 and y1."""
    lo, hi = min(y0, y1), max(y0, y1)
    w = cq.Wire.makePolygon([cq.Vector(x, lo, z) for x, z in pts_xz], close=True)
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(0, hi - lo, 0))


def yface_extrude(wire, y0, y1):
    lo, hi = min(y0, y1), max(y0, y1)
    w = wire.translate(cq.Vector(0, lo - wire.Center().y, 0))
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(0, hi - lo, 0))


def pt(r, a_deg, y, cx=0.0, cz=0.0):
    """Polar point about a Y axis; angle measured from +Z toward +X (vendor/remodel convention)."""
    a = math.radians(a_deg)
    return cq.Vector(cx + r * math.sin(a), y, cz + r * math.cos(a))


# --- 25-tooth output spline (measured on the drive horn, ST3215.step body 6, section Y=6.5) -------
SPL_N = 25
SPL_R_TIP = 2.600      # internal tooth tip arc radius (horn)
SPL_A_TIP = 2.0356     # half angle of the tip arc about the tooth centre, deg
SPL_R_ROOT = 3.025     # root chord end radius
SPL_A_ROOT0 = 6.2316   # root chord from +-6.2316 deg ...
SPL_A_ROOT1 = 8.1684   # ... to +-8.1684 deg (next tooth at 14.4 deg)


def spline_wire(y, cx=0.0, cz=0.0, phase=0.0):
    """Closed wire of the horn's internal spline boundary at height y (tooth 0 centred on +Z)."""
    edges = []
    p = 360.0 / SPL_N
    for i in range(SPL_N):
        c = phase + i * p
        a0, a1 = pt(SPL_R_TIP, c - SPL_A_TIP, y, cx, cz), pt(SPL_R_TIP, c + SPL_A_TIP, y, cx, cz)
        am = pt(SPL_R_TIP, c, y, cx, cz)
        r0 = pt(SPL_R_ROOT, c + SPL_A_ROOT0, y, cx, cz)
        r1 = pt(SPL_R_ROOT, c + SPL_A_ROOT1, y, cx, cz)
        n0 = pt(SPL_R_TIP, c + p - SPL_A_TIP, y, cx, cz)
        edges.append(cq.Edge.makeThreePointArc(a0, am, a1))
        edges.append(cq.Edge.makeLine(a1, r0))
        edges.append(cq.Edge.makeLine(r0, r1))
        edges.append(cq.Edge.makeLine(r1, n0))
    return cq.Wire.assembleEdges(edges)


def spline_prism(y0, y1, cx=0.0, cz=0.0):
    lo, hi = min(y0, y1), max(y0, y1)
    f = cq.Face.makeFromWires(spline_wire(lo, cx, cz))
    return cq.Solid.extrudeLinear(f, cq.Vector(0, hi - lo, 0))


# --- fasteners -----------------------------------------------------------------------------------
def pan_screw(d, L, dk, k, rf=None, recess_w=None, recess_d=None, flange=None):
    """Cross-recessed pan head screw, simplified (threads cosmetic: shank at nominal d).
    Local frame: head bearing face at y=0, head toward +y, shank toward -y (length L).
    flange: optional (D, t) washer face under the head (head starts at y=t)."""
    rf = rf if rf is not None else 0.25 * k
    y = 0.0
    c = 0.1 * d                                  # tip chamfer
    prof = [(0, -L), (d / 2 - c, -L), (d / 2, -L + c), (d / 2, 0)]
    if flange:
        D, t = flange
        prof += [(D / 2, 0), (D / 2, t)]
        y = t
    prof += [(dk / 2, y), (dk / 2, y + k - rf), (dk / 2 - rf, y + k), (0, y + k)]
    s = revolve_y(prof)          # head top edge: rf x 45 deg chamfer (part of the revolve profile)
    w =recess_w if recess_w is not None else 0.18 * dk
    dep = recess_d if recess_d is not None else 0.6 * k
    ln = 0.55 * dk
    top = y + k
    for ang in (0, 90):
        b = cq.Solid.makeBox(ln, dep, w, cq.Vector(-ln / 2, top - dep, -w / 2))
        b = b.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), ang)
        s = s.cut(b)
    return s


def place(shape, origin, ydir=(0, 1, 0)):
    """Move a local-frame part (axis = local +Y) to origin with its +Y along ydir."""
    yd = cq.Vector(*ydir).normalized()
    s = shape
    if (yd - cq.Vector(0, 1, 0)).Length > 1e-9:
        if (yd + cq.Vector(0, 1, 0)).Length < 1e-9:
            s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180)
        else:
            ax = cq.Vector(0, 1, 0).cross(yd)
            ang = math.degrees(math.acos(max(-1, min(1, cq.Vector(0, 1, 0).dot(yd)))))
            s = s.rotate(cq.Vector(0, 0, 0), ax, ang)
    return s.translate(cq.Vector(*origin))
