"""Rear limbs (brief 3.3 and 7.2): the turned hub, the limb checks of build_leg / build_left on them, and flag C1.

Stages: rear:RR, rear:LR          turned hub against both kits, BR-01 on its journal, boss on the rear roll disc;
                                  then static + 60-pose sweep of the limb
        rearroll:RR, rearroll:LR  roll -20..20 deg at the reference pose and the gait extremes against RM-01 + roll kits
        frontroll:RF, frontroll:LF  the same for the front limbs, because the roll mount in use may be the relieved one
        c1:RR, c1:LR              how much inboard roll every pose can take
        c1opt:RR                  what would give it more (relief in RM-01, longer boss, rear feet further forward)
        control                   positive control: dummy bodies that clash or come too close must be caught

Roll angles are printed in the blueprint's sign: + = foot outboard, - = foot inboard, on both sides.

FLAG C1: the crank (LG-01) of a rear leg meets the rear end of RM-01 and the rear roll kit when the foot swings
inboard. With RM-01 that leaves 9 deg, with the relieved RM-01B (Eric asked for it, 1 January 2027) 14 deg; beyond that the stages
print FAIL and save it, but return False only for an interference that is not C1 (`known()`).
"""
import functools, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
import cadquery as cq
from check_assy import common_volume, TOL_V
from leg import leg_interface as L, limb as M
from left import mirror as MR
from chassis import robot as B, robot_interface as R
from chassis.build_chassis import say, save

CRANK_SIDE = ("LG-01", "LF-01", "LF-06", "BR-02", "LF-07", "LF-05", "LG-02")      # the crank and what hangs on its pin A
SGN = lambda limb: -1 if limb[0] == "R" else 1        # blueprint roll -> right-hand roll about +X


def known(leg_body, fixed, roll_bp):
    """is this clash flag C1? crank side against the roll side, foot inboard."""
    return roll_bp < -R.REAR_INBOARD_MAX - 0.01 and leg_body[:5] in CRANK_SIDE and ("RM-01" in fixed or "ROLL_" in fixed)


def patch(limb):
    """point the limb checks at this limb's hub and roll side, as build_left.patch_limb does."""
    leg, static, disc = B.limb_local(limb)
    roll = B.roll_local(limb)
    M.hub_bodies, M.roll_bodies = (lambda: (static, disc)), (lambda: roll)
    return leg, static, disc, roll


# ---- turned hub ---------------------------------------------------------------------------------------------
def stage_rear(limb):
    leg, static, disc, roll = patch(limb)
    hub = [b for b in static if b.name[:5] in R.TURNED_PNS]
    rest = [b for b in static + disc if b not in hub]
    mh, br = (next(b for b in hub if b.name.startswith(p)) for p in ("MH-01", "BR-01"))
    bad, n = [], 0
    for i, a in enumerate(hub):
        for b in rest + hub[i + 1:]:
            if M.bb_overlap(a.shape, b.shape, 0.01):
                n += 1
                v, _ = common_volume(a.shape, b.shape)
                if v is None or v > TOL_V:
                    bad.append((a.name, b.name, v))
    ok = say(not bad, f"{limb} turned hub, BR-01 and disc screws against both kits and each other: {n} close pairs, {len(bad)} interferences {bad[:5]}")
    d = M.min_distance(br.shape, mh.shape)
    bb = br.shape.BoundingBox()
    jx = R.BR01["x"]
    x0, x1 = sorted((-jx[0] - R.REAR_SHIFT, -jx[1] - R.REAR_SHIFT))
    ok &= say(d < 1e-6 and abs(bb.xmin - x0) < 1e-3 and abs(bb.xmax - x1) < 1e-3,
              f"{limb} BR-01 on the journal: line-to-line (distance {d:.6f}), robot X {bb.xmin + R.REAR_SHIFT:.3f}..{bb.xmax + R.REAR_SHIFT:.3f}")
    T = R.LIMB_TO_ROBOT[limb].inverse
    dsc = next(b for b in B.roll_side(limb[0]) if b.limb == limb and b.name.endswith("ST-04_DRIVE_HORN")).shape().moved(T)
    v, d = common_volume(mh.shape, dsc)[0], M.min_distance(mh.shape, dsc)
    boss = mh.shape.BoundingBox().xmax
    ok &= say(v < TOL_V and d < 1e-6 and abs(boss + R.REAR_SHIFT + R.DISC_X) < 1e-3,
              f"{limb} boss face on the rear roll disc: line-to-line (distance {d:.6f}, common volume {v:.5f}), robot X {boss + R.REAR_SHIFT:.3f}")
    with B.sweep_slot():
        ns, fails = M.static_check(leg)
        ok &= say(not fails, f"{limb} static, reference pose: {ns} close pairs, {len(fails)} interferences {fails[:5]}")
        rows, clash, nb = M.sweep(leg)
    ok &= say(not clash, f"{limb} sweep, {len(M.poses()) - 1} poses: {len(clash)} interferences, {nb} exact booleans, {len(rows)} pairs closer than 5 mm {clash[:5]}")
    tight = [(k, r[0]) for k, r in rows.items() if not r[2] and r[0] < L.CLR_Z_LAYER - 1e-3]
    ok &= say(not tight, f"{limb} every free pair is at least {L.CLR_Z_LAYER:.2f} apart {tight[:5]}")
    save(f"rear:{limb}", dict(hub_pairs=n, hub_clashes=bad, static_pairs=ns, static_fails=fails, clashes=clash, booleans=nb, ok=ok,
                              sweep=[[a, b, *v] for (a, b), v in sorted(rows.items(), key=lambda kv: kv[1][0])]))
    return ok


def stage_frontroll(limb):
    """build_left.stage_roll for a front limb against the roll mount in use: no interference allowed at any angle."""
    leg, static, disc, roll = patch(limb)
    with B.sweep_slot():
        rows, clash, nb = M.roll_check(leg, M.gait_extremes(), angles=range(-20, 21, 5))
    d = min((r for r in rows if r[2] is not None), key=lambda r: r[2])
    ok = say(not clash, f"{limb} roll +-20 deg against {R.ROLL_MOUNT}: {len(clash)} interferences, {nb} exact booleans; nearest {d[2]:.3f} at {SGN(limb) * d[0]:+d} deg, {d[1]}: {d[3]} | {d[4]}")
    save(f"frontroll:{limb}", dict(mount=R.ROLL_MOUNT, rows=[[SGN(limb) * r[0], *r[1:]] for r in rows], clashes=clash, ok=ok))
    return ok


def stage_rearroll(limb):
    leg, static, disc, roll = patch(limb)
    s = SGN(limb)
    with B.sweep_slot():
        rows, clash, nb = M.roll_check(leg, M.gait_extremes(), angles=range(-20, 21, 5))
    rows = [[s * r[0], *r[1:]] for r in rows]
    clash = [[s * c[0], *c[1:]] for c in clash]
    new = [c for c in clash if not known(c[2], c[3], c[0])]
    say(not clash, f"{limb} roll +-20 deg at the reference pose and the gait extremes: {len(clash)} interferences, {nb} exact booleans")
    for c in sorted(clash, key=lambda c: -c[4])[:12]:
        print(f"     {c[0]:+3d} deg {c[1]:8s} {c[2]} | {c[3]}: {c[4]:.1f} mm3")
    for a in (-20, 20):
        r = min((x for x in rows if x[0] == a and x[2] is not None), key=lambda x: x[2])
        print(f"     nearest at {a:+d} deg ({'foot inboard' if a < 0 else 'foot outboard'}): {r[2]:.3f} mm, {r[3]} | {r[4]} ({r[1]})")
    free = {a: min((x[2] for x in rows if x[0] == a and x[2] is not None), default=None) for a in range(-20, 21, 5)}
    print("     smallest gap per angle: " + ", ".join(f"{a:+d}: {'>6' if v is None else f'{v:.2f}'}" for a, v in free.items()))
    ok = not new
    if clash and ok:
        print(f"FLAG C1 {limb}: every interference is the crank side against the roll side at inboard roll; see stage c1:{limb}")
    save(f"rearroll:{limb}", dict(rows=rows, clashes=clash, clashes_not_c1=new, check_passed=not clash, flag="C1" if clash else None, ok=ok))
    return ok


# ---- flag C1 --------------------------------------------------------------------------------------------------
@functools.lru_cache(None)
def _sides(limb):
    leg = [b for b in B.limb_bodies(limb) if b.group not in ("STATIC", "HIP_DISC", "KNEE_DISC")]
    fixed = [b for b in B.roll_side(limb[0]) if b.group == "FIXED" or b.limb != limb]
    return leg, [(f, B.aabb(f.geo, f.p)) for f in fixed]


def least_gap(limb, pose, roll_bp, shift=(0.0, 0.0, 0.0), fixed=None, stop=0.0, cap=8.0):
    """smallest mesh distance of the leg to the roll side (within 0.04 of exact), leg moved by shift."""
    leg, fx = _sides(limb)
    mv = B.motion(limb, pose, SGN(limb) * roll_bp)
    S = np.eye(4); S[:3, 3] = shift
    best = (cap, None, None)
    for b in leg:
        t = S @ mv[b.group] @ b.p
        bx = B.aabb(b.geo, t)
        for f, fb in fx:
            if (fixed and not fixed(f.name)) or B.gap(bx, fb) >= best[0]:
                continue
            d = B.mesh_distance(b, t, f, f.p)
            if d < best[0]:
                best = (d, b.name, f.name)
                if d <= stop:
                    return best
    return best


def free_roll(limb, pose, gap=0.0, top=20.0, **k):
    """largest inboard roll (deg, positive number) up to which the leg keeps more than `gap` from the roll side."""
    g = gap + 0.04                                                      # both meshes are within 0.02 of the surfaces
    ok = lambda a: least_gap(limb, pose, -a, stop=g, **k)[0] > g
    lo = 0.0
    if not ok(0.0):
        return -1.0
    for a in np.arange(2.0, top + 0.1, 2.0):
        if ok(a):
            lo = a; continue
        hi = a
        while hi - lo > 0.05:
            m = (lo + hi) / 2
            lo, hi = (m, hi) if ok(m) else (lo, m)
        return lo
    return top


def relief(limb, poses, gap, rolls, h=0.75):
    """material of RM-01 inside the crank's sweep grown by `gap`: points of a h-grid, in the robot frame.
    The crank is taken as its plan outline at every height above its underside (the pin stack at A is inside it)."""
    import shapely
    from shapely.geometry import MultiPoint
    from OCP.BRepClass3d import BRepClass3d_SolidClassifier
    from OCP.gp import gp_Pnt
    from OCP.TopAbs import TopAbs_IN
    from leg import lg01_knee_crank as lg01
    crank = next(b for b in B.limb_bodies(limb) if b.name[3:8] == "LG-01")
    arm = lg01.build().intersect(cq.Solid.makeBox(400, 400, 1.0, cq.Vector(-100, -200, L.Z_SWEEP_MIN + 1)))
    plan = MultiPoint([(p.x, p.y) for p in arm.tessellate(0.05, 0.1)[0]]).convex_hull.buffer(gap)
    shapely.prepare(plan)
    s = 1 if limb[0] == "R" else -1
    xs, ys = np.arange(-69.05 + h / 2, -35, h), np.arange(-48.25 + h / 2, 18.25, h)
    zs = s * np.arange(53.0 + h / 2, 71.5, h)
    P = np.array(np.meshgrid(xs, ys, zs, indexing="ij")).reshape(3, -1).T
    hit = np.zeros(len(P), bool)
    for pose in poses:
        for a in rolls:
            m = np.linalg.inv(B.to_robot(limb)) @ B.motion(limb, pose, -SGN(limb) * a)["CRANK"] @ B.to_robot(limb)
            q = (P[~hit] - MR.mat(R.LIMB_TO_ROBOT[limb])[:3, 3])
            w = np.linalg.inv(m)
            q = q @ w[:3, :3].T + w[:3, 3]
            zz = q[:, 2] if s > 0 else 20.0 - q[:, 2]                   # left limb frame: mirrored through z = 10
            near = zz >= L.Z_SWEEP_MIN - gap
            k = np.zeros(len(q), bool)
            k[near] = shapely.contains_xy(plan, q[near, 0], q[near, 1])
            idx = np.where(~hit)[0]; hit[idx[k]] = True
    P = P[hit]
    out = {}
    for name, test in (("RM-01", lambda n: "RM-01" in n), ("roll kit", lambda n: "RM-01" not in n and "ROLL_" + limb in n)):
        pts = []
        for b in [b for b in B.roll_side(limb[0]) if b.group == "FIXED" and test(b.name)]:
            lo, hi = B.aabb(b.geo, b.p)
            c = BRepClass3d_SolidClassifier(b.shape().wrapped)
            for p in P[np.all(P >= lo, axis=1) & np.all(P <= hi, axis=1)]:
                c.Perform(gp_Pnt(*map(float, p)), 1e-4)
                if c.State() == TopAbs_IN:
                    pts.append(p)
        pts = np.array(pts)
        out[name] = dict(mm3=len(pts) * h ** 3, box=[pts.min(0).tolist(), pts.max(0).tolist()] if len(pts) else None)
    return out


def sway_roll(sway=25.0, depth=240.0):
    """roll that swings the foot `sway` mm inboard in space at constant ground height (deg, positive = inboard)."""
    import leg_model as LM
    y = LM.Leg().H[1] - depth
    f = lambda out: LM.roll_ik((0.0, y, LM.ROLL_Z + out))[0]
    return math.degrees(abs(f(LM.FOOT_Z - LM.ROLL_Z - sway) - f(LM.FOOT_Z - LM.ROLL_Z)))


def stage_c1(limb):
    P = M.poses() + [("start", B.start_pose())]
    with B.sweep_slot():
        rows = []
        for n, p in P:
            f = [free_roll(limb, p, g) for g in (0.0, 0.5, 1.0)]
            w = least_gap(limb, p, -20.0)
            rows.append([n, float(p["F"][0] - p["H"][0]), float(p["H"][1] - p["F"][1]), *f, w[1], w[2]])
    gait = [r for r in rows if r[0].startswith("gait")]
    stand = [r for r in rows if r[0].startswith("stand")]
    lim = {k: [min(r[3 + i] for r in s) for i in range(3)] for k, s in (("gait", gait), ("stand", stand))}
    print(f"{limb}: largest free inboard roll, deg (20 = the whole range). foot X is ahead of the hip, depth is below it")
    print("     pose               foot X   depth   free   0.5 mm gap   1.0 mm gap")
    for r in sorted(rows, key=lambda r: r[3])[:14]:
        print(f"     {r[0]:16s} {r[1]:8.1f} {r[2]:7.1f} {r[3]:6.2f} {r[4]:9.2f} {r[5]:12.2f}")
    print(f"     whole 115 mm / 0.8 gait: free to {lim['gait'][0]:.2f} deg, 0.5 mm gap to {lim['gait'][1]:.2f}, 1.0 mm gap to {lim['gait'][2]:.2f}; "
          f"stand-up poses {lim['stand'][0]:.2f} / {lim['stand'][1]:.2f} / {lim['stand'][2]:.2f}; {sum(r[3] >= 20 for r in rows)} of {len(rows)} poses take all 20 deg")
    sway = sway_roll()
    with B.sweep_slot():
        at = min(least_gap(limb, p, -sway)[0] for n, p in P if n.startswith("gait"))
    need = sway <= lim["gait"][2]
    say(need, f"{limb} crawl sway of 25 mm inboard needs {sway:.2f} deg of roll: smallest gap {at:.2f} mm over the gait, {lim['gait'][2] - sway:.2f} deg left to the 1.0 mm limit")
    # the design angle, exactly: no interference and the B-rep gap, every pose
    a = R.REAR_INBOARD_MAX
    leg_b, fx = _sides(limb)
    cases = [(n, B.motion(limb, p, SGN(limb) * -a)) for n, p in P]
    got, clash, _ = B.pass_check(limb, cases, leg_b, [f for f, _ in fx], cap=3.0)        # takes its own sweep slot
    k, v = min(got.items(), key=lambda t: t[1][0])
    need &= say(not clash, f"{limb} at {a:g} deg inboard with {R.ROLL_MOUNT}, all {len(P)} poses: {len(clash)} interferences, exact gap {v[0]:.3f} mm ({k[0]} | {k[1]}, {v[1]}); foot travel {inboard_shift(a):.1f} mm")
    save(f"c1:{limb}", dict(mount=R.ROLL_MOUNT, design_deg=a, design_gap=v[0], design_pair=[*k, v[1]], foot_shift_at_design=inboard_shift(a), rows=rows, limits=lim, sway_deg=sway, sway_gap=at, foot_shift_at_9deg=inboard_shift(9.0), ok=need))
    return need


def inboard_shift(deg, depth=240.0):
    """sideways foot travel at constant ground height that needs `deg` of inboard roll, mm."""
    lo, hi = 0.0, 120.0
    while hi - lo > 1e-3:
        m = (lo + hi) / 2
        lo, hi = (m, hi) if sway_roll(m, depth) < deg else (lo, m)
    return lo


def stage_c1opt(limb):
    """what would give the rear legs more inboard roll than the original RM-01 (once: the left limb is the mirror image)."""
    R.ROLL_MOUNT = "RM-01"                                              # the study that led to RM-01B: always against RM-01
    import leg_model as LM
    gait, o = [(n, p) for n, p in M.poses() if n.startswith("gait")], {}
    worst = sorted(gait, key=lambda t: free_roll(limb, t[1]))[:12]
    with B.sweep_slot():
        # B: RM-01 cut away
        o["kit_only"] = [min(free_roll(limb, p, g, fixed=lambda n: "RM-01" not in n) for _, p in worst) for g in (0.0, 0.5, 1.0)]
        print(f"     B  RM-01 cut away wherever needed: the roll kit itself (MK-02 ear, bolt, nut) then limits the roll to "
              f"{o['kit_only'][0]:.2f} deg free, {o['kit_only'][2]:.2f} with 1.0 mm")
        for top in (12.0, 15.0, 20.0):
            r = relief(limb, [p for _, p in worst], 1.0, np.arange(6.0, top + 0.1, 1.0))
            o[f"relief_{top:g}"] = r
            print(f"        relief in RM-01 for {top:g} deg with 1.0 mm gap: {r['RM-01']['mm3']:.0f} mm3, box {np.round(r['RM-01']['box'], 1).tolist() if r['RM-01']['box'] else None}; "
                  f"roll kit material in the way {r['roll kit']['mm3']:.0f} mm3")
        # C: rear hub pushed back by a longer boss
        o["shift"] = []
        for top, g in ((12.0, 1.0), (15.0, 1.0), (20.0, 0.5), (20.0, 1.0)):
            lo, hi = 0.0, 32.0
            good = lambda d: all(least_gap(limb, p, -a, shift=(-d, 0, 0), stop=g + 0.04)[0] > g + 0.04
                                 for _, p in worst for a in np.arange(5.0, top + 0.1, 1.25 if top > 12 else 1.0))
            while hi - lo > 0.1:
                m = (lo + hi) / 2
                lo, hi = (lo, m) if good(m) else (m, hi)
            o["shift"].append([top, g, hi])
            print(f"     C  rear hub pushed back: {hi:.1f} mm gives {top:g} deg with {g:g} mm gap (hip to hip {215.6 + hi:.1f})")
        # D: rear feet placed further forward
        o["foot"] = []
        for dx in (-10.0, 0.0, 10.0, 20.0):
            lg = L.leg()
            G = L.GAIT
            ps = [L._pose(lg, F) for F in LM.d_path(lg, 40, G["xc"] + dx, G["depth"], G["stride"], G["lift"], G["duty"])]
            ps = sorted(ps, key=lambda p: p["F"][0])[:14] + [max(ps, key=lambda p: p["F"][0])]
            f = [min(free_roll(limb, p, g) for p in ps) for g in (0.0, 1.0)]
            o["foot"].append([dx, *f])
            print(f"     D  rear feet {dx:+g} mm (foot {G['xc'] + dx:g} ahead of the hip at mid-stance): free to {f[0]:.2f} deg, 1.0 mm to {f[1]:.2f}")
    save(f"c1opt:{limb}", o)
    return True


# ---- positive control -------------------------------------------------------------------------------------------
class _Dummy:
    MAT = "steel"

    def __init__(self, name, box):
        self.PN, self.NAME, self._b = "XX-" + name, name, box

    def build(self):
        from lib.common import box
        return box(*self._b)


def stage_control(_):
    """dummy chassis bodies: one that cuts a hub and one 1.0 mm beside it; the static, sweep and roll checks must see both."""
    hub_end = R.HUB_END_X
    mk = lambda n, b: B.Body("FRAME-" + n, _Dummy(n, b).build(), None, "FIXED", _Dummy(n, b), "frame")
    ok = True
    # static: a block 1 mm into the front right hub's end face; and the same block flush with it
    for n, x0, want in (("CUT", hub_end - 1.0, True), ("FLUSH", hub_end, False)):
        d = mk(n, (x0, x0 + 5, 18, 30, 40, 60))
        _, clash, touch = B.static_check(B.limb_bodies("RF") + B.roll_side("R") + [d], only=("frame",))
        ok &= say(bool(clash) == want and bool(touch) != want, f"control static {n}: clash {[(c[0], round(c[2], 1)) for c in clash]}, contacts {touch}")
    # roll: a wall across the hub's end face (its distance does not change with roll), 1.0 mm clear; and a cutting one
    for n, x0, want_clash in (("NEAR", hub_end + 1.0, False), ("CUT", hub_end - 1.0, True)):
        rows, clash, _ = B.pass_check("RF", B.roll_cases("RF", angles=(-20, 0, 20), poses=[("ref", L.ref_pose())]),
                                      B.movers("RF", leg=False), [mk(n, (x0, x0 + 3, 20, 40, 30, 80))])
        d = min((v[0] for v in rows.values()), default=None)
        ok &= say(bool(clash) == want_clash and (want_clash or abs(d - 1.0) < 1e-3), f"control roll {n}: {len(clash)} clashes, least distance {d}")
    # sweep: blocks against the foot at its lowest: the ground plane, 1.0 clear of the whole path, then 1 mm higher than it
    cases = B.sweep_cases("RR")
    foot = next(b for b in B.limb_bodies("RR") if "LG-08" in b.name)
    low = min(B.aabb(foot.geo, mv[foot.group] @ foot.p)[0][1] for _, mv in cases)
    for n, y, want_clash in (("NEAR", low - 1.0, False), ("CUT", low + 1.0, True)):
        rows, clash, _ = B.pass_check("RR", cases, [foot], [mk(n, (-300, 100, y - 4, y, 60, 130))])
        d = min((v[0] for v in rows.values()), default=None)
        ok &= say(bool(clash) == want_clash and (want_clash or abs(d - 1.0) < 0.05), f"control sweep {n}: {len(clash)} clashes, least distance {d}")
    save("control", dict(ok=ok))
    return ok


RUN = dict(frontroll=stage_frontroll, rear=stage_rear, rearroll=stage_rearroll, c1=stage_c1, c1opt=stage_c1opt, control=stage_control)
STAGES = ["control", "rear:RR", "rear:LR", "rearroll:RR", "rearroll:LR", "frontroll:RF", "frontroll:LF", "c1:RR", "c1:LR", "c1opt:RR"]
