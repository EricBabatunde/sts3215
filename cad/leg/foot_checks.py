"""Checks on the foot (docs/tasks/foot_dome_brief.md, section 6, carried over to the slide-on sole): where the tread touches the
ground, its shape, what else comes near the ground, and the driver path to the foot screw. Called by build_leg.py (stages foot and ground:<variant>).

Roll angles use the sign of leg_interface.roll_about_axis: + swings the foot inboard."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
import fcl
import numpy as np
from leg import leg_interface as L, limb as M, lg08_foot as lg08, lg06_tibia as lg06
from leg.leg_common import S

ROLLS = (-20.0, -15.0, 0.0, 15.0, 20.0)
INBOARD_MAX = dict(roll=15.0, depth=240.0, ahead=67.5)      # B-P3-13: beyond this depth or reach, at most this inboard roll
MARGIN = 10.0                                               # deg round the largest contact angles           [brief]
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


def tread_points(shape):
    """mesh points of the sole's tread: everything below the rail plane (the horizontal plane through F)."""
    v = np.array([p.toTuple() for p in shape.tessellate(0.005, 0.05)[0]])
    return v[v[:, 1] < CF[1] - 1e-3]


def contact(shape):
    """where the real tread (rigid, as modelled, grooves included) touches the ground, for every case.
    -> rows [pose, roll, tilt angle, roll angle on the tread (deg), fore-aft offset, sideways offset of the contact from F,
    height of F above the ground (mm)]. An offset is the middle of the points within 0.01 of the ground."""
    v, rows = tread_points(shape) - CF, []
    for n, p, r in cases():
        A, _ = _rt(L.roll_about_axis(r) * L.placement("TIBIA", p))
        d = A.T @ np.array([0.0, -1.0, 0.0])
        w = v @ A.T
        lo = w[:, 1].min()
        on = w[w[:, 1] < lo + 0.01]
        rows.append([n, r, math.degrees(math.atan2(d[0], -d[1])), math.degrees(math.asin(d[2])),
                     float((on[:, 0].min() + on[:, 0].max()) / 2), float((on[:, 2].min() + on[:, 2].max()) / 2), float(-lo)])
    return rows


def sole(shape, tibia, crown_model=True):
    """-> (errors, facts) for the re-imported LG-08 and LG-06: tread round F, never proud of the crown arc, trace point on F,
    and enough tread for the largest contact angles plus MARGIN. crown_model: also hold the sideways contact to
    leg_model.contact_shift and the tread to the crown arc (the print version). The FeatureWorks version's flat 30 deg bevels
    cannot follow the crown, so for it both are reported, not judged (flag F23)."""
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    errs = []
    mid = []
    for f in shape.Faces():
        if f.geomType() == "CYLINDER":
            c = BRepAdaptor_Surface(f.wrapped).Cylinder()
            if abs(c.Radius() - L.FOOT_R) < 1e-6:
                q = c.Axis().Location()
                mid.append(math.hypot(q.X() - CF[0], q.Y() - CF[1]))
    if not mid or max(mid) > 0.01:
        errs.append(f"tread R {L.FOOT_R}: {len(mid)} faces, axis off F by {max(mid, default=9.9):.4f}")
    v = tread_points(shape) - CF
    v = v[np.abs(v[:, 2]) <= lg08.HALF_W + 1e-6]
    r, arc = np.hypot(v[:, 0], v[:, 1]), np.sqrt(L.FOOT_CROWN_R ** 2 - v[:, 2] ** 2) - (L.FOOT_CROWN_R - L.FOOT_R)
    dev = float((r - arc).max())
    if crown_model and dev > 0.10:
        errs.append(f"tread stands {dev:.3f} proud of the crown arc")
    rim = [e for e in tibia.Edges() if e.geomType() == "CIRCLE" and abs(e.radius() - lg06.POCKET_D / 2) < 1e-6]
    dt = min((float(np.linalg.norm(np.array(e.arcCenter().toTuple()) - CF)) for e in rim), default=9.9)
    if dt > 0.01:
        errs.append(f"sensor pocket rim is {dt:.3f} from F")
    rows = contact(shape)
    import leg_model as LM
    off = max(abs(x[5] - LM.contact_shift(math.radians(x[1]))[0]) for x in rows)      # half a flat of the crown is 1.4
    if crown_model and off > 1.5:
        errs.append(f"contact is {off:.2f} from leg_model.contact_shift")
    tilt, roll = max(abs(x[2]) for x in rows), max(abs(x[3]) for x in rows)
    span = max(lg08.CROSS_AT) + math.degrees(lg08.GROOVE_W / 2 / L.FOOT_R)          # tread pattern reaches this far fore and aft
    if tilt + MARGIN > span or roll + MARGIN > lg08.ROLL_SPAN + 1e-6:
        errs.append(f"contact angles {tilt:.1f} / {roll:.1f} + {MARGIN:g} leave the tread ({span:.1f} / {lg08.ROLL_SPAN:g})")
    return errs, dict(axis_err=max(mid, default=9.9), crown_dev=dev, trace_err=dt, tilt=tilt, roll=roll, tilt_span=span,
                      roll_span=lg08.ROLL_SPAN, fore=max(abs(x[4]) for x in rows), side=max(abs(x[5]) for x in rows),
                      height=[min(x[6] for x in rows), max(x[6] for x in rows)],
                      side_sway=(L.FOOT_CROWN_R - L.FOOT_R) * math.sin(math.radians(6.4)), cases=len(rows), shift_err=off)


def patch(E, nu=0.48, Rx=L.FOOT_R, Rz=L.FOOT_CROWN_R, load=2.36):
    """Hertz estimate of the contact on a hard floor: (area mm2, mean pressure MPa, sink mm). The two radii are replaced by
    their geometric mean; grooves are left out."""
    Re, P, Es = math.sqrt(Rx * Rz), load * 9.80665, E / (1 - nu * nu)
    a = (3 * P * Re / (4 * Es)) ** (1 / 3)
    return math.pi * a * a, P / (math.pi * a * a), a * a / Re


def ground(variant, foot=None):
    """height of everything except the tread above the ground plane, in every case. foot: another LG-08 shape to test in
    place of lg08.build() (the print version).
    -> list of [min height, body, pose, roll] per body, lowest first. Mesh points find the case; the value is exact."""
    leg = M.leg_bodies(variant)
    if foot is not None:
        leg = [M.Body(b.name, foot, b.group, b.mod) if b.name.startswith("LG-08") else b for b in leg]
    static, disc = M.hub_bodies()
    items = []
    for b in leg + disc + static:
        s = b.shape
        if b.name.startswith("LG-08"):
            tread = tread_points(s)
            s = s.intersect(cq.Solid.makeBox(60, 40, 60, cq.Vector(CF[0] - 30, CF[1], CF[2] - 30)))      # rail plane upwards
        v = np.array([p.toTuple() for p in s.tessellate(0.02, 0.2)[0]])
        items.append((b, s, v, [9e9, None, None, None]))
    for n, p, r in cases():
        R, loc = L.roll_about_axis(r), M.pose_locs(p)
        T = {g: _rt(R * l) for g, l in loc.items()}
        A, t = T["TIBIA"]
        yg = float((tread @ A[1] + t[1]).min())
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
    """a straight driver (dia d, `length` long) on the foot screw, from outboard, with the limb assembled: nearest
    other body in each pose. -> (clearance to the ankle and sole, poses with > 0.5 clear, poses, best pose, its gap)"""
    leg = M.leg_bodies(variant)
    static, disc = M.hub_bodies()
    z = S["foot"][1] + 0.5 + 1.65 + 0.05
    tool = M.Body("DRIVER", cq.Solid.makeCylinder(d / 2, length, cq.Vector(CF[0], lg06.Y_SCREW, z), cq.Vector(0, 0, 1)), "TIBIA", None)
    own = min(M.min_distance(tool.shape, b.shape) for b in leg if b.name[:5] in ("LG-06", "LG-08"))
    out = []
    for n, p in M.poses():
        T = {g: M._tf(l) for g, l in M.pose_locs(p).items()}
        g = min(M.mesh_distance(tool, T["TIBIA"], b, T[b.group]) for b in leg + disc + static if b.group != "TIBIA")
        out.append((g, n))
    ok = [t for t in out if t[0] > 0.5]
    return own, len(ok), len(out), max(out)
