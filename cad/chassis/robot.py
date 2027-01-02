"""The whole robot as rigid bodies in the robot frame, and the checks on it: static, sweep, roll, keep-out map.

ROBOT FRAME (robot_interface.py): origin on the centreline, at roll-axis height, at the RM-01 centre; X forward,
Y up, Z to the robot's right. Limbs: RF, LF, RR, LR.

Every limb comes from the code that already built and checked it (leg/limb.py, left/build_left.py) in its own limb
frame, and is moved by robot_interface.LIMB_TO_ROBOT. In the rear limbs only MH-01, BR-01 and the 4 MH-02 are turned
(brief 3.3). Chassis bodies come from chassis/frame.py, electronics.py and covers.py when those files exist.

A body = (base shape without location, base location, limb, group). Groups: the leg groups of limb.py (FEMUR, CRANK,
...), STATIC (hub side: rolls with the limb), ROLLOUT (turning output of the limb's roll servo: rolls too), PLUG (the
cable keep-out of brief 3.4: a virtual body, rolls with the hub, never in the static check) and FIXED (chassis side).
"""
import contextlib, fcntl, functools, importlib, itertools, math, os, sys, tempfile, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
import fcl
import numpy as np
from check_assy import common_volume, TOL_V
from kit import kitted
kitted.build_kitted = functools.lru_cache(None)(kitted.build_kitted)      # one servo geometry for all 12 kits
from kit import interface as KI
from lib.common import box
from lib.geom import V
from leg import leg_interface as L, limb as M
from left import build_left as BL, mirror as MR
from chassis import robot_interface as R

TOUCH = 0.05                  # meshes lie within 0.02 of the surfaces: a larger mesh distance proves no contact
LIMBS = ("RF", "LF", "RR", "LR")
ROLL_OUT = M.DISC_BODIES + ("ST-05_IDLER_HORN", "ST-12_SCREW_M3x4_FLANGE")
CHASSIS_MODULES = ("frame", "electronics", "covers")
VARIANT = "LG-04B"


# ---- geometry cache: one mesh per distinct solid -----------------------------------------------------------
class Geo:
    _all = {}

    def __init__(self, s0):
        self.shape = s0
        v, f = s0.tessellate(0.02, 0.2)
        self.v, self.f = np.array([p.toTuple() for p in v]), np.array(f)
        self.bvh = fcl.BVHModel()
        self.bvh.beginModel(len(v), len(f)); self.bvh.addSubModel(self.v, self.f); self.bvh.endModel()

    @classmethod
    def of(cls, s0):
        k = s0.hashCode()
        for g in cls._all.get(k, []):
            if g.shape.wrapped.IsSame(s0.wrapped):
                return g
        g = cls(s0); cls._all.setdefault(k, []).append(g)
        return g


class Body:
    def __init__(self, name, shape, limb, group, mod, kind):
        """shape: located in the robot frame at its reference place. kind: limb | roll | frame | electronics | battery | covers"""
        p = shape.location()
        self.name, self.limb, self.group, self.mod, self.kind = name, limb, group, mod, kind
        self.base, self.p = shape.moved(p.inverse), MR.mat(p)

    @functools.cached_property
    def geo(self):
        return Geo.of(self.base)

    def at(self, m=None):
        """4x4 of the body when its group is moved by m (robot frame)."""
        return self.p if m is None else m @ self.p

    def shape(self, t=None):
        return self.base.moved(MR.loc(self.p if t is None else t))

    def __repr__(self):
        return self.name


def _ren(b):
    return b.name.replace("/", "-").replace("@", "-")


def to_robot(limb):
    return MR.mat(R.LIMB_TO_ROBOT[limb])


@functools.lru_cache(None)
def limb_local(limb):
    """(leg bodies, hub static, discs) as limb.Body objects in the limb's own frame; rear: hub parts turned."""
    if limb[0] == "R":
        leg, (static, disc) = M.leg_bodies(VARIANT), M.hub_bodies()
    else:
        leg, (static, disc) = BL.leg_bodies(VARIANT), BL.hub_bodies()
    if limb[1] == "R":
        static = [M.Body(b.name, b.shape.moved(R.REAR_HUB_TURN), b.group, b.mod)
                  if b.name[:5] in R.TURNED_PNS else b for b in static]
    return leg, static, disc


@functools.lru_cache(None)
def roll_local(limb):
    """the roll servo side seen from one limb, in that limb's frame, without the output it drives (for limb checks)."""
    T = R.LIMB_TO_ROBOT[limb].inverse
    return [M.Body(b.name, b.shape().moved(T), "STATIC", b.mod) for b in roll_side(limb[0]) if b.group == "FIXED"
            or b.limb != limb]


@functools.lru_cache(None)
def roll_side(side):
    """roll servo mount (robot_interface.ROLL_MOUNT) and both roll kits of one side, robot frame. side R or L."""
    from roll import rm01_roll_servo_mount as rm
    mod = R.roll_mount()
    T = R.ROLL_TO_ROBOT[side]
    _, kit = kitted.build_kitted(bolts=True, nuts=True)
    if side == "R":
        locs = {"R": rm.LOC_R, "L": rm.LOC_L}
        mount = mod.build()
    else:                                              # left: RM-01 turned 180 about the vertical axis (out/09_left)
        back = L.mount_to_limb().inverse
        locs = {k: back * v for k, v in BL.roll_kit_locs().items()}
        mount = mod.build().moved(cq.Location(cq.Vector(), cq.Vector(0, 1, 0), 180))
    out = [Body(f"{side}-{mod.PN}_{mod.NAME}", mount.moved(T), None, "FIXED", mod, "roll")]
    for tag, lc in locs.items():
        limb = side + ("F" if (T * lc).toTuple()[0][0] > 0 else "R")
        for n, s, m in kitted.place_shapes(kit, T * lc):
            out.append(Body(f"{side}-ROLL_{limb}-{n}", s, limb, "ROLLOUT" if n in ROLL_OUT else "FIXED", m, "roll"))
    return out


def plug_zones(limb):
    """cable keep-outs of a limb's two leg servos (brief 3.4), robot frame."""
    from hub import mh01_motor_hub as mh01
    x0, x1, zc = KI.CABLE_WINDOW
    z = box(V(x0)[0], V(x1)[0], KI.SLEEVE_Y0 - KI.CABLE_DEPTH, KI.SLEEVE_Y0, -zc, zc)
    T, out = L.hub_to_limb(), []
    for tag, lc in (("A", mh01.LOC_A), ("B", mh01.LOC_B)):
        k = T * lc if limb[0] == "R" else MR.left_kit_location(T * lc)
        out.append(Body(f"{limb}-{tag}-CABLE_KEEP_OUT", z.moved(R.LIMB_TO_ROBOT[limb] * k), limb, "PLUG", None, "limb"))
    return out


@functools.lru_cache(None)
def limb_bodies(limb):
    """the whole limb at leg_model's reference pose, robot frame."""
    leg, static, disc = limb_local(limb)
    T = R.LIMB_TO_ROBOT[limb]
    return [Body(f"{limb}-{_ren(b)}", b.shape.moved(T), limb, b.group, b.mod, "limb") for b in leg + disc + static]


@functools.lru_cache(None)
def chassis_bodies(kinds=None):
    """bodies of the frame, electronics, battery and covers that exist so far.
    Each module has bodies() -> [(name, part module or class, cq.Location part frame -> robot frame, kind)]."""
    out = []
    for n in CHASSIS_MODULES:
        if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), n + ".py")):
            continue
        for name, mod, lc, kind in importlib.import_module("chassis." + n).bodies():
            if kinds is None or kind in kinds:
                out.append(Body(name, part_shape(mod).moved(lc), None, "FIXED", mod, kind))
    return out


_PART = {}


def part_shape(mod):
    k = (getattr(mod, "PN", ""), getattr(mod, "NAME", ""), id(mod))
    if k not in _PART:
        s = mod.build()
        _PART[k] = s.val() if isinstance(s, cq.Workplane) else s
    return _PART[k]


# ---- motion ---------------------------------------------------------------------------------------------------
def motion(limb, pose, roll=0.0):
    """{group: 4x4 in the robot frame} for a limb at a leg pose and a roll angle (deg, right-hand about +X)."""
    T = to_robot(limb); Ti = np.linalg.inv(T)
    roll_m = T @ MR.mat(L.roll_about_axis(roll)) @ Ti
    d = {g: roll_m @ T @ MR.mat(l) @ Ti for g, l in M.pose_locs(pose).items()}        # includes STATIC
    d["ROLLOUT"] = d["PLUG"] = roll_m
    return d


def start_pose():
    """foot at scripts/leg_model.START_FOOT: where the robot stands (brief, check 3)."""
    import leg_model
    return L._pose(L.leg(), leg_model.START_FOOT)


def _tf(m):
    return fcl.Transform(m[:3, :3].copy(), m[:3, 3].copy())


def aabb(g, m):
    p = g.v @ m[:3, :3].T + m[:3, 3]
    return p.min(0), p.max(0)


def gap(a, b):
    """distance between two boxes (lower bound of the distance of their bodies)."""
    return float(np.linalg.norm(np.maximum(0, np.maximum(a[0] - b[1], b[0] - a[1]))))


def nested(a, b):
    return bool((np.all(a[0] >= b[0] - .1) and np.all(a[1] <= b[1] + .1)) or (np.all(b[0] >= a[0] - .1) and np.all(b[1] <= a[1] + .1)))


def mesh_distance(a, ta, b, tb):
    d = fcl.distance(fcl.CollisionObject(a.geo.bvh, _tf(ta)), fcl.CollisionObject(b.geo.bvh, _tf(tb)),
                     fcl.DistanceRequest(), fcl.DistanceResult())
    return max(0.0, d)


_VOL = {}


def overlap(a, ta, b, tb):
    """exact common volume; the same two solids in the same relative place are computed once (12 equal servos)."""
    rel = np.linalg.inv(ta) @ tb
    k = (id(a.geo), id(b.geo), tuple(np.round(rel, 5).ravel() + 0.0))
    if k not in _VOL:
        _VOL[k] = common_volume(a.shape(ta), b.shape(tb))[0]
    return _VOL[k]


_DIST = {}


def exact_distance(a, ta, b, tb):
    """exact (B-rep) distance, computed once per pair of solids in the same relative place, as overlap()."""
    k = (id(a.geo), id(b.geo), tuple(np.round(np.linalg.inv(ta) @ tb, 5).ravel() + 0.0))
    if k not in _DIST:
        _DIST[k] = M.min_distance(a.shape(ta), b.shape(tb))
    return _DIST[k]


# ---- the sweep slots: never more than two heavy interference runs at once on the machine ----------------------
@contextlib.contextmanager
def sweep_slot(n=2):
    files = [open(os.path.join(tempfile.gettempdir(), f"sts3215_sweep_{i}.lock"), "w") for i in range(n)]
    got = None
    while got is None:
        for f in files:
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); got = f; break
            except OSError:
                pass
        else:
            time.sleep(1.0)
    try:
        yield
    finally:
        fcntl.flock(got, fcntl.LOCK_UN)
        for f in files:
            f.close()


# ---- checks -----------------------------------------------------------------------------------------------------
def all_bodies(kinds=None):
    b = sum((limb_bodies(l) for l in LIMBS), []) + roll_side("R") + roll_side("L")
    return b + chassis_bodies(kinds)


_JOBS = []


def _job(i):
    a, ta, b, tb, touch = _JOBS[i]
    v = overlap(a, ta, b, tb)
    return v, exact_distance(a, ta, b, tb) if touch and v is not None and v <= TOL_V else None


def _rel_key(a, ta, b, tb):
    return id(a.geo), id(b.geo), tuple(np.round(np.linalg.inv(ta) @ tb, 5).ravel() + 0.0)


def static_check(bodies=None, only=None, pose=None, contact_tol=1e-3, workers=2):
    """every pair of bodies at the start pose. only: a set of kinds; then only pairs with at least one body of these.
    -> (number of close pairs, clashes [a, b, mm3], contacts [a, b] of pairs that touch and are not both in one
    servo kit, leg or hub that was checked before)."""
    bodies = bodies or all_bodies()
    pose = pose or start_pose()
    mv = {l: motion(l, pose) for l in LIMBS}
    T = [b.p if b.group == "FIXED" else mv[b.limb][b.group] @ b.p for b in bodies]
    box_ = [aabb(b.geo, t) for b, t in zip(bodies, T)]
    lo, hi = np.array([b[0] for b in box_]), np.array([b[1] for b in box_])
    pairs = []
    for i, a in enumerate(bodies):
        near = np.where(np.all(lo[i + 1:] <= hi[i] + TOUCH, axis=1) & np.all(hi[i + 1:] >= lo[i] - TOUCH, axis=1))[0] + i + 1
        for j in near:
            b = bodies[j]
            if only and a.kind not in only and b.kind not in only:
                continue
            if mesh_distance(a, T[i], b, T[j]) > TOUCH and not nested(box_[i], box_[j]):
                continue
            pairs.append((a, T[i], b, T[j], a.kind not in ("limb", "roll") or b.kind not in ("limb", "roll") or a.kind != b.kind))
    # every distinct pair once (equal solids in the same relative place), shared between forked workers
    uniq = {}
    for p in pairs:
        k = _rel_key(*p[:4])
        if k not in uniq or p[4]:
            uniq[k] = p
    _JOBS[:] = uniq.values()
    if workers > 1 and len(_JOBS) > 40:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(workers) as pool:
            res = pool.map(_job, range(len(_JOBS)), chunksize=4)
    else:
        res = [_job(i) for i in range(len(_JOBS))]
    res = dict(zip(uniq, res))
    clash, touch = [], []
    for p in pairs:
        v, d = res[_rel_key(*p[:4])]
        if v is None or v > TOL_V:
            clash.append((p[0].name, p[2].name, v))
        elif p[4] and d < contact_tol:
            touch.append((p[0].name, p[2].name))
    n = len(pairs)
    return n, clash, touch


def pass_check(limb, cases, movers, fixed, cap=10.0):
    """bodies of one limb against fixed bodies over cases [(label, {group: 4x4})].
    -> rows {(mover, fixed): [min distance, case]} for pairs that come closer than cap, clashes, number of booleans.
    Distances are exact (B-rep) at the closest case found by mesh, which is within 0.04 of exact."""
    with sweep_slot():
        fb = [(f, aabb(f.geo, f.p)) for f in fixed]
        rows, clash, nb = {}, [], 0
        for b in movers:
            seen = {}
            for name, mv in cases:
                t = mv[b.group] @ b.p
                key = tuple(np.round(t, 6).ravel())
                if key in seen:
                    continue
                seen[key] = name
                bx = aabb(b.geo, t)
                for f, fx in fb:
                    g = gap(bx, fx)
                    k = (b.name, f.name)
                    if g > min(cap, rows[k][0] + TOUCH if k in rows else cap):
                        continue
                    d = mesh_distance(b, t, f, f.p)
                    if d <= TOUCH or nested(bx, fx):
                        nb += 1
                        v = overlap(b, t, f, f.p)
                        if v is None or v > TOL_V:
                            clash.append((b.name, f.name, name, v)); d = 0.0
                    if d <= cap and (k not in rows or d < rows[k][0]):
                        rows[k] = [d, name, t, b, f]
        for k, r in rows.items():
            if r[0] > 0 or not any(c[:2] == k for c in clash):
                r[0] = exact_distance(r[3], r[2], r[4], r[4].p)
            rows[k] = [round(r[0], 4), r[1]]
        return rows, clash, nb


def movers(limb, leg=True, hub=True):
    out = []
    for b in limb_bodies(limb):
        is_hub = b.group == "STATIC"
        if b.mod.PN == "BR-01":                       # the bearing is meant to touch the frame: static check covers it
            continue
        if (is_hub and hub) or (not is_hub and leg):
            out.append(b)
    return out + (plug_zones(limb) + [b for b in roll_side(limb[0]) if b.limb == limb and b.group == "ROLLOUT"] if hub else [])


def sweep_cases(limb):
    return [(n, motion(limb, p)) for n, p in M.poses()] + [("start", motion(limb, start_pose()))]


def roll_cases(limb, angles=range(-20, 21, 5), poses=None):
    """angle label: + = foot outboard (blueprint 3 sign), on both sides."""
    sgn = -1 if limb[0] == "R" else 1                 # right-hand roll about +X swings a right foot inboard
    return [(f"roll {a:+d} {n}", motion(limb, p, sgn * a)) for a in angles for n, p in (poses or M.gait_extremes())]


# ---- keep-out map: how far in toward the centreline each limb ever comes ---------------------------------------
GRID = dict(x0=-260.0, y0=-245.0, step=1.0, nx=520, ny=345)
KEEPOUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out", "10_chassis", "checks", "keepout.npz")


def _samples(g, h=0.8):
    """points on a mesh no further than about h apart."""
    a, b, c = (g.v[g.f[:, i]] for i in range(3))
    n = np.maximum(1, np.ceil(np.max([np.linalg.norm(b - a, axis=1), np.linalg.norm(c - a, axis=1),
                                      np.linalg.norm(c - b, axis=1)], axis=0) / h)).astype(int)
    out = [g.v]
    for k in np.unique(n):
        i = np.where(n == k)[0]
        u, v = np.meshgrid(np.arange(k + 1), np.arange(k + 1)); ok = (u + v) <= k
        u, v = u[ok] / k, v[ok] / k
        out.append((a[i, None] + u[None, :, None] * (b - a)[i, None] + v[None, :, None] * (c - a)[i, None]).reshape(-1, 3))
    p = np.concatenate(out)
    return np.unique(np.round(p / (h / 2)).astype(np.int32), axis=0) * (h / 2)


def keepout_map(limb):
    """smallest |Z| reached in every 1 x 1 mm (X, Y) cell, for the hub side and for the leg. Hub: roll -20..20.
    Leg: gait + stand-up poses at roll 0, every gait pose at every 5 deg of roll (more than check 5 asks)."""
    G = GRID
    out = {}
    gait = [p for n, p in M.poses() if not n.startswith("stand")]
    cases = dict(hub=[motion(limb, L.ref_pose(), a) for a in range(-20, 21, 2)],
                 leg=[motion(limb, p) for _, p in M.poses()] + [motion(limb, p, a) for a in range(-20, 21, 5) if a for p in gait[::2]])
    for part, mv in cases.items():
        z = np.full(G["nx"] * G["ny"], np.inf)
        for b in movers(limb, leg=part == "leg", hub=part == "hub"):
            pts = _samples(b.geo)
            if part == "leg" and len(pts) < 400:
                continue                                          # small hardware is inside the printed parts' outline
            for m in mv:
                q = pts @ (m[b.group] @ b.p)[:3, :3].T + (m[b.group] @ b.p)[:3, 3]
                i = np.floor((q[:, 0] - G["x0"]) / G["step"]).astype(int)
                j = np.floor((q[:, 1] - G["y0"]) / G["step"]).astype(int)
                ok = (i >= 0) & (i < G["nx"]) & (j >= 0) & (j < G["ny"])
                np.minimum.at(z, i[ok] * G["ny"] + j[ok], np.abs(q[ok, 2]))
        out[part] = np.round(z, 2).reshape(G["nx"], G["ny"]).astype(np.float32)
    return out


@functools.lru_cache(None)
def _map():
    return dict(np.load(KEEPOUT))


def free_z(x0, x1, y0, y1, part="all", clear=2.0):
    """largest |Z| a fixed part may reach inside this X, Y window and keep `clear` from both limbs' sweep [model].
    Sampled on a 1 mm grid: use it to design, the exact checks decide."""
    G, m = GRID, _map()
    lo = lambda v, o: math.floor((v - clear - o) / G["step"] + 1e-6)
    hi = lambda v, o: math.ceil((v + clear - o) / G["step"] - 1e-6)
    i0, i1, j0, j1 = lo(x0, G["x0"]), hi(x1, G["x0"]), lo(y0, G["y0"]), hi(y1, G["y0"])
    keys = [k for k in m if part == "all" or k.endswith(part)]
    return float(min(m[k][max(0, i0):i1, max(0, j0):j1].min() for k in keys) - clear)
