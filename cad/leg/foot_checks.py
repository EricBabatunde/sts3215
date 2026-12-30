"""Checks on the domed foot (docs/tasks/foot_dome_brief.md, section 6): the contact cone, the shape of the dome, what comes
near the ground, and the driver path to the foot screw. Called by build_leg.py (stages foot and ground:<variant>).

Roll angles use the sign of leg_interface.roll_about_axis: + swings the foot inboard."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
import fcl
import numpy as np
from leg import leg_interface as L, limb as M, lg08_foot as lg08, lg06_tibia as lg06

ROLLS = (-20.0, -15.0, 0.0, 15.0, 20.0)
INBOARD_MAX = dict(roll=15.0, depth=240.0, ahead=67.5)      # B-P3-13: beyond this depth or reach, at most this inboard roll
MARGIN = 10.0                                               # deg round the contact cone                     [brief]
CLEAR = 1.0                                                 # mm above the ground for everything else        [brief]
CF = np.array([*L.PINS["F"], L.Z_LEG_MID])


def cases():
    """every (pose name, pose, roll) that B-P3-13 allows."""
    for n, p in M.poses():
        if n == "ref":
            continue
        far = p["H"][1] - p["F"][1] > INBOARD_MAX["depth"] + 1e-6 or p["F"][0] - p["H"][0] > INBOARD_MAX["ahead"] + 1e-6
        for r in ROLLS:
            if not (far and r > INBOARD_MAX["roll"]):
                yield n, p, r


def _rt(loc):
    t = M._tf(loc)
    return np.array(t.getRotation()), np.array(t.getTranslation())


def contact_cone():
    """polar angle of the ground contact from the foot axis (-Y of the tibia at the reference pose), for every case.
    -> rows (polar, pose, roll, direction in the tibia frame), largest first."""
    rows = []
    for n, p, r in cases():
        A, _ = _rt(L.roll_about_axis(r) * L.placement("TIBIA", p))
        d = A.T @ np.array([0.0, -1.0, 0.0])
        rows.append((math.degrees(math.acos(min(1.0, -d[1]))), n, r, d.tolist()))
    return sorted(rows, key=lambda t: -t[0])


def _sphere(f):
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    s = BRepAdaptor_Surface(f.wrapped).Sphere()
    c = s.Location()
    return s.Radius(), np.array([c.X(), c.Y(), c.Z()])


def is_seam(e, f):
    from OCP.BRep import BRep_Tool
    return BRep_Tool.IsClosed_s(e.wrapped, f.wrapped) or BRep_Tool.Degenerated_s(e.wrapped)


def dome(shape, polar):
    """-> (errors, facts) for the re-imported LG-08. The STEP format closes a revolved sphere with one parameter line
    (is_seam): it is not a break in the surface, so it does not count as an edge. Everything else does."""
    errs, sph = [], [f for f in shape.Faces() if f.geomType() == "SPHERE"]
    if len(sph) != 1:
        return [f"{len(sph)} sphere faces"], {}
    f = sph[0]
    r, c = _sphere(f)
    dc = float(np.linalg.norm(c - CF))
    if abs(r - L.FOOT_R) > 1e-3 or dc > 0.01:
        errs.append(f"sphere R {r:.4f}, centre {dc:.4f} from F")
    real = [e for e in f.Edges() if not is_seam(e, f)]
    eq = [e for e in real if e.geomType() == "CIRCLE"]
    de = max((float(np.linalg.norm(np.array(e.arcCenter().toTuple()) - CF)) for e in eq), default=9.9)
    if len(real) != 1 or len(eq) != 1 or de > 0.01 or abs(eq[0].radius() - L.FOOT_R) > 1e-3:
        errs.append(f"equator: {len(real)} edges, centre {de:.4f} from F")
    area = f.Area() / (2 * math.pi * r * r)                   # 1.0 = a complete hemisphere, nothing cut out of it
    if abs(area - 1) > 1e-6:
        errs.append(f"dome area is {area:.6f} of a hemisphere")
    # solid cone from F through the contact zone + margin: no other face may reach into it
    a, h = math.radians(polar + MARGIN), 15.0
    cone = cq.Solid.makeCone(0, h * math.tan(a), h, cq.Vector(*CF), cq.Vector(0, -1, 0))
    gap = min(M.min_distance(cone, g) for g in shape.Faces() if g.geomType() != "SPHERE")
    if gap <= 1e-6:
        errs.append("another face reaches into the contact cone")
    return errs, dict(radius=r, centre_err=dc, equator_err=de, hemisphere=area, cone_gap=gap)


def ground(variant):
    """height of everything except the dome above the ground plane, in every case.
    -> list of [min height, body, pose, roll] per body, lowest first. Mesh points find the case; the value is exact."""
    leg = M.leg_bodies(variant)
    static, disc = M.hub_bodies()
    items = []
    for b in leg + disc + static:
        s = b.shape
        if b.name.startswith("LG-08"):
            s = cq.Compound.makeCompound([f for f in s.Faces() if f.geomType() != "SPHERE"])
        v = np.array([p.toTuple() for p in s.tessellate(0.02, 0.2)[0]])
        items.append((b, s, v, [9e9, None, None, None]))
    for n, p, r in cases():
        R, loc = L.roll_about_axis(r), M.pose_locs(p)
        T = {g: _rt(R * l) for g, l in loc.items()}
        A, t = T["TIBIA"]
        yg = (A @ CF + t)[1] - L.FOOT_R
        for b, s, v, best in items:
            A, t = T[b.group]
            h = float((v @ A[1] + t[1]).min() - yg)
            if h < best[0]:
                best[:] = [h, n, r, (R * loc[b.group], yg)]
    rows, plane = [], None
    for b, s, v, (h, n, r, (loc, yg)) in sorted(items, key=lambda t: t[3][0]):
        if len(rows) < 12:                                       # exact height for the lowest bodies
            q = s.moved(loc)
            c = q.BoundingBox()
            plane = cq.Face.makePlane(400, 400, cq.Vector((c.xmin + c.xmax) / 2, yg, (c.zmin + c.zmax) / 2), cq.Vector(0, 1, 0))
            h = M.min_distance(q, plane) * (1 if h > 0 else -1)
        rows.append([h, b.name, n, r])
    return sorted(rows)


def driver_path(variant, d=6.0, length=100.0):
    """a straight driver (dia d, `length` long) on the foot screw, along the foot axis, with the limb assembled: nearest
    other body in each pose at roll 0. -> (clearance inside the tibia, poses with > 0.5 clear, poses, best pose, its gap)"""
    leg = M.leg_bodies(variant)
    static, disc = M.hub_bodies()
    y = lg06.Y_HEAD + 1.65 + 0.05
    tool = M.Body("DRIVER", cq.Solid.makeCylinder(d / 2, length, cq.Vector(CF[0], y, CF[2]), cq.Vector(0, 1, 0)), "TIBIA", None)
    tib = next(b for b in leg if b.name.startswith("LG-06"))
    own = M.min_distance(tool.shape, tib.shape)
    out = []
    for n, p in M.poses():
        T = {g: M._tf(l) for g, l in M.pose_locs(p).items()}
        g = min(M.mesh_distance(tool, T["TIBIA"], b, T[b.group]) for b in leg + disc + static if b.group != "TIBIA")
        out.append((g, n))
    ok = [t for t in out if t[0] > 0.5]
    return own, len(ok), len(out), max(out)
