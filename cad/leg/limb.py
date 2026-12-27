"""The right front limb as bodies in rigid groups, and the checks on it: static, sweep, roll, hub rules.

Every body is stored at the reference pose in the limb frame with the group that carries it. A group moves
with leg_interface.placement(). The hub side (hub, both kits, roll kit, screws, BR-01) is static, except the two
drive discs with their shafts and horn screws, which turn with the femur and the crank.
"""
import functools, itertools, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
import fcl
import numpy as np
from shapely.geometry import MultiPoint
from shapely import affinity
from check_assy import common_volume, TOL_V
from leg import leg_interface as L, lf_hardware as H
from leg.leg_common import S, PIN, disc_points, Z_PIN_HEAD, Z_NUT_TOP, Z_NUT_TOP_LEVER
from leg import (lg01_knee_crank as lg01, lg02_short_link as lg02, lg03_rocker as lg03, lg04_long_link as lg04,
                 lg04b_long_link_623zz as lg04b, lg05_femur as lg05, lg06_tibia as lg06, lg07_hip_spacer as lg07, lg08_foot as lg08, lg09_bearing_retainer as lg09)

VARIANTS = {"LG-04": lg04, "LG-04B": lg04b}
GROUP_PART = dict(FEMUR="FEMUR", CRANK="KNEE_CRANK", ROCKER="ROCKER", SHORT="SHORT_LINK", LONG="LONG_LINK",
                  TIBIA="TIBIA", HIP_DISC="HIP_DISC", KNEE_DISC="KNEE_DISC")
RIGID = [{"FEMUR", "HIP_DISC"}, {"CRANK", "KNEE_DISC"}]       # groups that turn together
DISC_BODIES = ("ST-04_DRIVE_HORN", "ST-06_OUTPUT_SHAFT", "ST-11_SCREW_M3x4_PAN")


class Body:
    def __init__(self, name, shape, group, mod):
        self.name, self.shape, self.group, self.mod = name, shape, group, mod

    @functools.cached_property
    def hull(self):
        """(plan convex hull, z0, z1) from a fine mesh, 0.02 oversize: a safe lower bound for distances."""
        v, _ = self.shape.tessellate(0.02, 0.2)
        z = [p.z for p in v]
        return MultiPoint([(p.x, p.y) for p in v]).convex_hull.buffer(0.02), min(z), max(z)

    @functools.cached_property
    def mesh(self):
        """collision mesh, within 0.02 of the true surface."""
        v, f = self.shape.tessellate(0.02, 0.2)
        m = fcl.BVHModel()
        m.beginModel(len(v), len(f)); m.addSubModel(np.array([p.toTuple() for p in v]), np.array(f)); m.endModel()
        return m

    @functools.cached_property
    def corners(self):
        """mesh points, for quick boxes in any orientation."""
        return np.array([p.toTuple() for p in self.shape.tessellate(0.02, 0.2)[0]])

    @functools.lru_cache(None)
    def round_about(self, pin):
        """is the body a solid of revolution about this pin's axis? (every edge a circle on the axis or a seam)"""
        x, y = PIN[pin]
        for f in self.shape.Faces():
            if f.geomType() not in ("PLANE", "CYLINDER", "CONE", "TORUS"):
                return False
        for e in self.shape.Edges():
            if e.geomType() == "CIRCLE":
                c = e.arcCenter()
                if math.dist((c.x, c.y), (x, y)) > 1e-6 or abs(e.startPoint().z - e.endPoint().z) > 1e-9:
                    return False
            elif e.geomType() == "LINE":                     # a seam lies in one half plane through the axis
                a, b = e.startPoint(), e.endPoint()
                ra, rb = (a.x - x, a.y - y), (b.x - x, b.y - y)
                if abs(ra[0] * rb[1] - ra[1] * rb[0]) > 1e-6 or abs(a.z - b.z) < 1e-9:
                    return False
            else:
                return False
        return True

    @property
    def label(self):
        return self.name.split("@")[0]


def _at(xy, z, turn=0.0):
    return cq.Location(cq.Vector(xy[0], xy[1], z)) * cq.Location(cq.Vector(), cq.Vector(0, 0, 1), turn)


@functools.lru_cache(None)
def _shape(m):
    return m.build()


def leg_bodies(variant="LG-04"):
    out = []
    lab = lambda m: f"{m.PN}_{m.NAME}"

    def add(m, group, loc=None, tag=""):
        s = _shape(m)
        out.append(Body(lab(m) + (f"@{tag}" if tag else ""), s.moved(loc) if loc else s, group, m))

    long_ = VARIANTS[variant]
    for m, g in ((lg01, "CRANK"), (lg02, "SHORT"), (lg03, "ROCKER"), (long_, "LONG"), (lg05, "FEMUR"),
                 (lg07, "FEMUR"), (lg06, "TIBIA"), (lg08, "TIBIA"), (lg09, "ROCKER")):
        add(m, g)
    # disc screws
    for i, p in enumerate(disc_points("C")):
        add(H.ScrewCrank, "CRANK", _at(p, lg01.Z_CB), f"C{i + 1}")
    for i, p in enumerate(disc_points("H")):
        add(H.ScrewHip, "FEMUR", _at(p, lg05.Z_CB), f"H{i + 1}")
    # bearing retainer: M3x8 into captive nuts in the rocker
    for i, p in enumerate(lg03.retainer_points()):
        add(H.ScrewCrank, "ROCKER", _at(p, S["retainer"][1]), f"R{i + 1}")
        add(H.Nut, "ROCKER", _at(p, Z_NUT_TOP - L.M3["nut_t"]), f"R{i + 1}")
    # bearings
    add(H.Bearing61705, "FEMUR", _at(PIN["H"], S["b61705"][0]), "H")
    for i, (z0, _) in enumerate(S["b623_knee"]):
        add(H.Bearing623, "FEMUR", _at(PIN["K"], z0), f"K{i + 1}")
    # pin joints: seat group carries the clamped stack
    nut_t = L.M3["nut_t"]
    for pin, seat, link in (("A", "CRANK", "SHORT"), ("Q", "ROCKER", "SHORT"), ("P", "ROCKER", "LONG"),
                            ("B", "TIBIA", "LONG")):
        xy, cap = PIN[pin], L.Z_CAP_UNDER
        if link == "LONG" and variant == "LG-04":
            cap = lg04.Z_WASHER
            add(H.Bushing, seat, _at(xy, L.PIN_BOSS_TOP), pin)
        else:
            add(H.Bearing623, link, _at(xy, S["links"][0]), pin)
            add(H.Sleeve, seat, _at(xy, S["links"][0] + L.BEARINGS["623ZZ"]["B"]), pin)
        add(H.Washer, seat, _at(xy, cap), pin)
        add(H.ScrewPin, seat, _at(xy, cap + Z_PIN_HEAD - L.Z_CAP_UNDER), pin)
        add(H.Nut, seat, _at(xy, (Z_NUT_TOP_LEVER if pin == "B" else Z_NUT_TOP) - nut_t), pin)
    # knee screw and nut, foot insert
    add(H.ScrewKnee, "TIBIA", _at(PIN["K"], S["knee_screw"][1]), "K")
    add(H.Nut, "TIBIA", _at(PIN["K"], lg06.Z_KNEE_NUT - nut_t), "K")
    ins = cq.Location(cq.Plane(origin=(PIN["F"][0], lg06.Y_PAD, L.Z_LEG_MID), xDir=(1, 0, 0), normal=(0, 1, 0)))
    add(H.Insert, "TIBIA", ins, "F")
    add(H.ScrewCrank, "TIBIA", cq.Location(cq.Plane(origin=(PIN["F"][0], lg08.Y_HEAD, L.Z_LEG_MID), xDir=(1, 0, 0),
                                                    normal=(0, -1, 0))), "F")
    return out


@functools.lru_cache(None)
def hub_bodies():
    """hub side in the limb frame -> (static bodies, disc bodies)."""
    from kit.kitted import build_kitted, place_shapes
    from hub import mh01_motor_hub as mh01, mh02_screw_m3x6 as mh02, br01_bearing_625 as br01
    T = L.hub_to_limb()
    _, kit = build_kitted(bolts=True, nuts=True)
    static, disc = [], []
    for tag, loc, g in (("A", mh01.LOC_A, "HIP_DISC"), ("B", mh01.LOC_B, "KNEE_DISC")):
        for n, s, m in place_shapes(kit, T * loc):
            b = Body(f"{tag}/{n}", s, g if n in DISC_BODIES else "STATIC", m)
            (disc if n in DISC_BODIES else static).append(b)
    static.append(Body("MH-01_MOTOR_HUB", mh01.build().moved(T), "STATIC", mh01))
    static.append(Body("BR-01_BEARING_625_2Z", br01.build().moved(T), "STATIC", br01))
    scr = mh02.build()
    for i, loc in enumerate(mh02.instances()):
        static.append(Body(f"MH-02_SCREW_M3x6_PAN-{i + 1}", scr.moved(T * loc), "STATIC", mh02))
    return static, disc


@functools.lru_cache(None)
def roll_bodies():
    """roll mount side in the limb frame: RM-01 + both roll kits (without the turning output of the right one)."""
    from kit.kitted import build_kitted, place_shapes
    from roll import rm01_roll_servo_mount as rm
    T = L.mount_to_limb()
    _, kit = build_kitted(bolts=True, nuts=True)
    out = [Body("RM-01_ROLL_SERVO_MOUNT", rm.build().moved(T), "STATIC", rm)]
    for tag, loc in (("R", rm.LOC_R), ("L", rm.LOC_L)):
        for n, s, m in place_shapes(kit, T * loc):
            if tag == "R" and n in DISC_BODIES + ("ST-05_IDLER_HORN", "ST-12_SCREW_M3x4_FLANGE"):
                continue
            out.append(Body(f"{tag}/{n}", s, "STATIC", m))
    return out


# ---- placement -----------------------------------------------------------------------------------------
def pose_locs(pose):
    d = {g: L.placement(p, pose) for g, p in GROUP_PART.items()}
    d["STATIC"] = cq.Location()
    return d


def plan_move(group, pose):
    """the same motion as pose_locs()[group], for shapely plan shapes."""
    if group == "STATIC":
        return lambda g: g
    a, b = L.PART_PINS[GROUP_PART[group]]
    r0, r1, q0, q1 = PIN[a], PIN[b], pose[a], pose[b]
    d = math.atan2(q1[1] - q0[1], q1[0] - q0[0]) - math.atan2(r1[1] - r0[1], r1[0] - r0[0])
    return lambda g: affinity.translate(affinity.rotate(g, d, origin=r0, use_radians=True), q0[0] - r0[0], q0[1] - r0[1])


def relative(g1, g2):
    """do these groups move relative to each other?"""
    return g1 != g2 and not any({g1, g2} <= r for r in RIGID)


# pin on which two groups turn relative to each other. If one of two bodies is round about that pin, their
# relative position is the same in every pose, so one pose proves all of them.
_HINGE = {frozenset(k): v for k, v in {("FEMUR", "ROCKER"): "H", ("HIP_DISC", "ROCKER"): "H", ("FEMUR", "STATIC"): "H",
          ("ROCKER", "STATIC"): "H", ("CRANK", "STATIC"): "C", ("CRANK", "SHORT"): "A", ("SHORT", "ROCKER"): "Q",
          ("ROCKER", "LONG"): "P", ("LONG", "TIBIA"): "B", ("FEMUR", "TIBIA"): "K"}.items()}


def invariant(a, b):
    pin = _HINGE.get(frozenset((a.group, b.group)))
    return pin is not None and (a.round_about(pin) or b.round_about(pin))


# pairs that are meant to touch (bearing or journal fits and clamped faces of a joint)
def is_joint(a, b):
    la, lb, ta, tb = a.label, b.label, a.name.partition("@")[2], b.name.partition("@")[2]
    for x, y, tx in ((la, lb, ta), (lb, la, tb)):
        if x.startswith("BR-03") and y.startswith("LG-03"):
            return "H bearing seat"
        if x.startswith("BR-03") and y.startswith("LG-09"):
            return "retainer on the H bearing"
        if x.startswith("LB-01") and y.startswith("LG-04"):
            return f"{tx} bushing"
        if x.startswith("LG-04_") and y[:5] in ("LG-03", "LG-06"):
            return "bushed link on the pin boss edge"
        if x.startswith("BR-02") and tx in ("A", "Q", "P", "B") and y[:5] in ("LG-01", "LG-03", "LG-06", "LF-01", "LF-07"):
            return f"{tx} bearing" if y.startswith("LG") or (ta == tb) else None
        if x.startswith("BR-02") and tx[:1] == "K" and y.startswith("LF-04"):
            return "K bearing"
    return None


def min_distance(a, b):
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    assert d.IsDone()
    return d.Value()


# ---- checks ----------------------------------------------------------------------------------------------
def poses():
    return ([("ref", L.ref_pose())] + [(f"gait {i:02d}", p) for i, p in enumerate(L.gait_poses())]
            + [(f"stand dx{dx:g} h{d}", p) for (dx, d), p in zip(L.STAND, L.stand_poses())])


def bb_overlap(a, b, m=0.0):
    p, q = a.BoundingBox(), b.BoundingBox()
    return not (p.xmax + m < q.xmin or q.xmax + m < p.xmin or p.ymax + m < q.ymin or q.ymax + m < p.ymin
                or p.zmax + m < q.zmin or q.zmax + m < p.zmin)


def static_check(leg):
    """every pair of leg bodies, and every leg body against the whole hub side, at the reference pose."""
    static, disc = hub_bodies()
    n, fails = 0, []
    for a, b in itertools.chain(itertools.combinations(leg, 2), itertools.product(leg, static + disc)):
        (ha, a0, a1), (hb, b0, b1) = a.hull, b.hull
        if a0 > b1 + 0.02 or b0 > a1 + 0.02 or not ha.intersects(hb):
            continue
        n += 1
        v, _ = common_volume(a.shape, b.shape)
        if v is None or v > TOL_V:
            fails.append((a.name, b.name, v))
    return n, fails


def _tf(loc):
    m = loc.wrapped.Transformation()
    return fcl.Transform(np.array([[m.Value(r, c) for c in (1, 2, 3)] for r in (1, 2, 3)]),
                         np.array([m.Value(r, 4) for r in (1, 2, 3)]))


def mesh_distance(a, ta, b, tb):
    r = fcl.DistanceResult()
    d = fcl.distance(fcl.CollisionObject(a.mesh, ta), fcl.CollisionObject(b.mesh, tb), fcl.DistanceRequest(), r)
    return max(0.0, d)


def sweep(leg, cap=5.0):
    """all gait and stand-up poses: common volume of every relatively moving pair, and its minimum distance.
    -> rows {(name a, name b): [min distance, pose, joint name]}, list of clashes, number of exact booleans.

    The meshes lie within 0.02 of the surfaces, so a mesh distance above TOUCH proves that the surfaces do not
    meet; then only a body wholly inside the other could share volume, and that needs its hull inside the
    other's hull. All other poses get an exact boolean. The minimum distance is exact (B-rep) at the poses that
    the meshes cannot rule out."""
    TOUCH = 0.05
    static, disc = hub_bodies()
    bodies = leg + disc
    pairs = [(a, b) for a, b in itertools.combinations(bodies, 2) if relative(a.group, b.group)]
    pairs += [(a, b) for a in leg for b in static]
    P = poses()
    locs = [pose_locs(p) for _, p in P]
    plan = [{g: plan_move(g, p) for g in list(GROUP_PART) + ["STATIC"]} for _, p in P]

    T = [{g: _tf(l) for g, l in d.items()} for d in locs]
    hulls = {}

    def hull(b, i):
        k = (id(b), i if b.group != "STATIC" else 0)
        if k not in hulls:
            hulls[k] = plan[i][b.group](b.hull[0])
        return hulls[k]

    def nested(a, b, i):
        (_, a0, a1), (_, b0, b1) = a.hull, b.hull
        return (a0 >= b0 - 0.1 and a1 <= b1 + 0.1 and hull(b, i).buffer(0.1).covers(hull(a, i))) or \
               (b0 >= a0 - 0.1 and b1 <= a1 + 0.1 and hull(a, i).buffer(0.1).covers(hull(b, i)))
    rows, clashes, nb = {}, [], 0
    for a, b in pairs:
        (_, a0, a1), (_, b0, b1) = a.hull, b.hull
        zgap = max(0.0, a0 - b1, b0 - a1)
        if zgap > cap:
            continue
        idx = range(1) if invariant(a, b) else range(len(P))
        near = [i for i in idx if math.hypot(hull(a, i).distance(hull(b, i)), zgap) <= cap]
        if not near:
            continue
        md = {i: mesh_distance(a, T[i][a.group], b, T[i][b.group]) for i in near}
        placed = lambda i: (a.shape.moved(locs[i][a.group]), b.shape.moved(locs[i][b.group]))
        hit = False
        for i in near:
            if md[i] <= TOUCH or nested(a, b, i):
                nb += 1
                v, _ = common_volume(*placed(i))
                if v is None or v > TOL_V:
                    clashes.append((a.name, b.name, P[i][0], v)); hit = hit or P[i][0]
        lo = min(md.values())
        if lo > cap:
            continue
        if hit:
            rows[(a.name, b.name)] = [0.0, hit, is_joint(a, b)]
        else:
            cand = sorted((i for i in near if md[i] <= lo + TOUCH), key=lambda i: md[i])
            d, i = min((min_distance(*placed(i)), i) for i in cand[:6])
            rows[(a.name, b.name)] = [d, P[i][0] if not invariant(a, b) else "all", is_joint(a, b)]
    return rows, clashes, nb


def gait_extremes():
    """named poses at the ends of the gait: foot furthest back, furthest forward, highest."""
    g = [(n, p) for n, p in poses() if n.startswith("gait")]
    return [("ref", L.ref_pose()), min(g, key=lambda t: t[1]["F"][0]), max(g, key=lambda t: t[1]["F"][0]),
            max(g, key=lambda t: t[1]["F"][1])]


def roll_check(leg, at, angles=(-20.0, 20.0), hub_at=("ref",), cap=6.0):
    """the limb rolled about the roll axis against RM-01 and the roll servo kits. `at` = [(name, pose)]; the hub
    side is rolled too, by 20 deg only, at the poses named in hub_at (it does not depend on the leg pose).
    -> rows [angle, pose, min distance of any leg body (or None: above cap), leg body, fixed body], clashes,
    number of booleans. Same reasoning as sweep(): meshes prove the clear pairs, exact booleans settle the rest."""
    TOUCH = 0.05
    static, disc = hub_bodies()
    fixed = roll_bodies()
    hub_side = [b for b in static if not b.name.startswith("BR-01")]          # BR-01 sits on the RM-01 journal
    eye = fcl.Transform()
    fb = [(f, f.corners.min(0), f.corners.max(0)) for f in fixed]
    rows, clashes, nb = [], [], 0
    for ang in angles:
        R = L.roll_about_axis(ang)
        for pn, pose in at:
            loc = pose_locs(pose)
            best = (cap, None, None, None)
            for b in leg + disc + (hub_side if pn in hub_at and abs(ang) == 20 else []):
                l = R * loc[b.group]
                T = _tf(l)
                pts = b.corners @ np.array(T.getRotation()).T + np.array(T.getTranslation())
                lo, hi = pts.min(0), pts.max(0)
                for f, flo, fhi in fb:
                    if np.linalg.norm(np.maximum(0, np.maximum(lo - fhi, flo - hi))) > cap:
                        continue
                    d = mesh_distance(b, T, f, eye)
                    if d <= TOUCH or (np.all(lo >= flo - .1) and np.all(hi <= fhi + .1)) or \
                            (np.all(flo >= lo - .1) and np.all(fhi <= hi + .1)):
                        nb += 1
                        v, _ = common_volume(b.shape.moved(l), f.shape)
                        if v is None or v > TOL_V:
                            clashes.append((ang, pn, b.name, f.name, v))
                    if b in leg and d < best[0]:
                        best = (d, b, f, l)
            if best[1] is None:
                rows.append((ang, pn, None, None, None))
            else:
                d = min_distance(best[1].shape.moved(best[3]), best[2].shape)
                rows.append((ang, pn, d, best[1].name, best[2].name))
    return rows, clashes, nb


def roll_limit(leg, name, pose, gap=0.0, a0=20.0, step=0.25):
    """largest roll angle, counting down from a0, at which body `name` is more than `gap` from RM-01."""
    b = next(x for x in leg if x.name == name)
    rm, eye, a = roll_bodies()[0], fcl.Transform(), a0
    while a > 0 and mesh_distance(b, _tf(L.roll_about_axis(a) * pose_locs(pose)[b.group]), rm, eye) <= gap + 0.02:
        a -= step
    return a


def hub_rules(leg):
    """section 9.6: lowest point of each leg body outside r 10.50 of its own axis."""
    axis = dict(FEMUR="H", CRANK="C", ROCKER="H", SHORT="A", LONG="P", TIBIA="K")
    rows = []
    for b in leg:
        x, y = PIN[axis[b.group]]
        out = b.shape.cut(cq.Solid.makeCylinder(L.SPIGOT_R, 60.0, cq.Vector(x, y, 20.0), cq.Vector(0, 0, 1)))
        z = min((v.Z for v in out.Vertices()), default=None)
        inner = b.shape.intersect(cq.Solid.makeBox(400, 400, L.Z_SPIGOT_TOP - 20.0 - 1e-6, cq.Vector(-200, -250, 20.0)))
        r = max((math.dist((v.X, v.Y), (x, y)) for v in inner.Vertices()), default=0.0)
        rows.append((b.name, b.group, z, r))
    return rows
