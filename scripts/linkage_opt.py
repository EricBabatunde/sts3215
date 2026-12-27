#!/usr/bin/env python3
"""
Knee-drive linkage optimisation for the STS3215 hub (blueprint B-P3-09, B-P3-11).

Held (relative to H): femur H->K, tibia + foot. With --free-p (B-P3-11) the rocker P arm (length, angle) and the
lever K->B (length, angle on the tibia) are free as well and the long link P->B follows; otherwise they are held.
Fixed by the new motor hub: C = H + (27.5, -36.0)  (servo 2 axis, from cad/hub/mh01_motor_hub.py).
Free: crank length CR and its angle at the reference pose, rocker Q arm length rq and its angle to the P arm.
The short link length A->Q follows from those at the reference pose (geometry stays pin-derived).

Score: servo torques in the 240 mm crawl (crawl_stability.py loads, duty 0.8, ideal +/-25 mm sway, 4.5 kg):
minimise the larger of servo 1 / servo 2 rms, then peak.  Constraints over the gait AND a stand-up sweep:
linkage closes, transmission angles >= MU_MIN, knee 30..150 deg, planar clearances no worse than the old,
physical limits (short link clear of the hip bearing, crank arm clear of the rocker plate).

    python linkage_opt.py --baseline      # old leg and old linkage on the new C, for comparison
    python linkage_opt.py                 # optimise, print the result and the new pins
"""
import argparse
import numpy as np
from scipy.optimize import differential_evolution
import leg_model as L
import crawl_stability as CS

C_REL = np.array([27.5, -36.0])          # servo 2 axis relative to the hip, new hub [model]
# rev4 (CLS6336) pins in the limb frame: the fixed baseline of this optimiser (leg_model.PINS holds the STS3215 limb
# since P3-2). Keeps the joint45 result reproducible: pins_for(*np.load("linkage_opt_joint45.npy")).
REV4_PINS = dict(H=(95.15, 24.25), C=(115.15, -4.75), A=(147.55, 8.40), Q=(129.77, 49.73),
                 P=(62.75, 52.49), B=(-14.10, -53.60), K=(14.18, -77.45), F=(108.18, -178.68))
DEPTH, START, DUTY, SWAY, MASS = 240.0, 67.5, 0.8, 25.0, 4.5
MU_MIN = 30.0
HIP_CLR = 24.0     # short-link centreline to H: 61705 bearing r 16 + 623 link eye r 8
MAX_TRAVEL = 1e9   # servo 2 travel cap over one gait cycle (deg), --max-travel
ROCK_CLR = 15.0    # crank-arm centreline to the rocker plate (triangle H, Q, P): half widths + margin
N = 160
FEM_CLR = 14.0     # long-link centreline to the femur centreline: femur half width ~9 + link half width ~5
LP_MAX = 180.0     # long link soft cap (buckling, mass); P7 checks buckling


def seg_dist(P, A, B):
    """distance from point P to segment AB."""
    AB, AP = B - A, P - A
    t = np.clip(AP @ AB / (AB @ AB), 0, 1)
    return float(np.linalg.norm(AP - t * AB))


def seg_seg(A, B, C, D):
    return min(seg_dist(A, C, D), seg_dist(B, C, D), seg_dist(C, A, B), seg_dist(D, A, B))


def cr(u, v):
    return u[0] * v[1] - u[1] * v[0]


def in_tri(X, A, B, C):
    s = [cr(B - A, X - A), cr(C - B, X - B), cr(A - C, X - C)]
    return all(v >= 0 for v in s) or all(v <= 0 for v in s)


def seg_tri(A, B, T):
    """distance from segment AB to the filled triangle T (0 if they overlap)."""
    if in_tri(A, *T) or in_tri(B, *T):
        return 0.0
    d = min(seg_seg(A, B, T[i], T[(i + 1) % 3]) for i in range(3))
    return d if d > 1e-9 else 0.0


def pins_for(CR, thA, rq, dqp, rp=None, pa=None, lv=None, ba=None, base=REV4_PINS, c_rel=C_REL):
    """pins from the design variables; rp/pa = rocker P arm length / world angle (deg), lv/ba = lever K->B length /
    world angle (deg), all at the reference pose. Q is placed relative to the P arm (angle dqp)."""
    p = {k: np.array(v, float) for k, v in base.items()}
    H = p["H"]
    base = dict(base)
    if rp is not None:
        p["P"] = H + rp * L.u(np.radians(pa)); base["P"] = tuple(p["P"])
        p["B"] = p["K"] + lv * L.u(np.radians(ba)); base["B"] = tuple(p["B"])
    C = H + c_rel
    A = C + CR * L.u(np.radians(thA))
    Q = H + rq * L.u(L.ang(p["P"] - H) + np.radians(dqp))
    out = dict(base)
    out.update(C=tuple(C), A=tuple(A), Q=tuple(Q))
    return out


# loads depend only on the footprint, not on the linkage: compute them once
_ref = CS.run(DEPTH, START, DUTY, sway=SWAY, mass=MASS, n=N, leg=L.Leg(REV4_PINS))
LOADS = _ref["load"]
PATH = L.d_path(L.Leg(REV4_PINS), N, START - 115.0 / 2, DEPTH, 115.0, 25.0, DUTY)
STAND = [(REV4_PINS["H"][0] + x, REV4_PINS["H"][1] - d) for x in (20.0, 67.5) for d in np.arange(160.0, 251.0, 10.0)]


def poses(leg, pts):
    th, out = [], []
    for F in pts:
        r = leg.ik(F)
        if r is None:
            return None, None
        th.append(r)
    th = np.array(th)
    th[:, 0], th[:, 1] = np.unwrap(th[:, 0]), np.unwrap(th[:, 1])
    for t in th:
        p = leg.fk(*t)
        if p is None:
            return None, None
        out.append(p)
    return th, out


def assess(pins):
    try:
        leg = L.Leg(pins)
    except Exception:
        return None
    th, ps = poses(leg, PATH)
    if th is None:
        return None
    ths, pss = poses(leg, STAND)
    if ths is None:
        return None
    unit = np.array([L.static_torque_kgfcm(leg, t, 1.0) for t in th])
    tq = {k: LOADS[k][:, None] * unit for k in LOADS}
    rms = np.max([np.sqrt((t**2).mean(0)) for t in tq.values()], axis=0)
    peak = np.max([np.abs(t).max(0) for t in tq.values()], axis=0)
    mu, knee, c_hip, c_rock, c_fem = [], [], [], [], []
    for p in ps + pss:
        m, k = leg.metrics(p)
        mu.append(min(m)); knee.append(k)
        c_hip.append(seg_dist(p["H"], p["A"], p["Q"]))                         # short link to the hip bearing
        c_fem.append(seg_seg(p["P"], p["B"], p["H"], p["K"]))                    # long link to the femur
        c_rock.append(seg_tri(p["C"], p["A"], (p["H"], p["Q"], p["P"])))         # crank arm to the rocker plate
    d2 = np.degrees(th[:, 1] - th[0, 1])
    d2s = np.degrees(ths[:, 1] - th[0, 1])
    return dict(leg=leg, rms=rms, peak=peak, mu=min(mu), mu_gait=min(mu[:len(ps)]), knee=(min(knee), max(knee)),
                c_hip=min(c_hip), c_rock=min(c_rock), c_fem=min(c_fem), d2=(d2.min(), d2.max()), travel=np.ptp(d2),
                travel_all=np.ptp(np.r_[d2, d2s]), LQ=leg.LQ, CR=leg.CR, rq=leg.rq)


def report(tag, r):
    print(f"{tag}: crank {r['CR']:.2f}, short link {r['LQ']:.2f}, rocker Q arm {r['rq']:.2f}")
    print(f"   servo 1 peak {r['peak'][0]:.1f} / rms {r['rms'][0]:.2f}   servo 2 peak {r['peak'][1]:.1f} / rms {r['rms'][1]:.2f} kgf*cm")
    print(f"   min transmission angle {r['mu']:.1f} (gait {r['mu_gait']:.1f}); knee {r['knee'][0]:.0f}..{r['knee'][1]:.0f}; "
          f"servo 2 travel gait {r['travel']:.1f} deg, with stand-up {r['travel_all']:.1f} deg")
    print(f"   long link {r['leg'].LP:.2f}, lever {r['leg'].LV:.2f}, rocker P arm {r['leg'].rp:.2f}; robot mass at 10 kgf*cm rms: "
          f"servo 1 {MASS * 10 / r['rms'][0]:.2f} kg, servo 2 {MASS * 10 / r['rms'][1]:.2f} kg")
    print(f"   clearance short link to H {r['c_hip']:.1f}; crank arm to rocker plate {r['c_rock']:.1f}; long link to femur {r['c_fem']:.1f} (planar, centrelines)")


def cost(x, max_travel=1e9, mu_min=30.0):
    with np.errstate(all="ignore"):
        return float(_cost(x, max_travel, mu_min))


def _cost(x, max_travel, mu_min):
    """mean and max of the two rms torques, a little peak, plus constraint penalties (module level for multiprocessing)."""
    try:
        r = assess(pins_for(*x))
    except Exception:
        return 1e3
    if r is None or not np.all(np.isfinite(r["rms"])):
        return 1e3
    pen = max(0, mu_min - r["mu"]) * 2
    pen += max(0, 30 - r["knee"][0]) + max(0, r["knee"][1] - 150)
    pen += max(0, HIP_CLR - r["c_hip"]) * 2 + max(0, ROCK_CLR - r["c_rock"]) * 2
    pen += max(0, r["travel"] - max_travel) * 0.5
    pen += max(0, r["leg"].LP - LP_MAX) * 0.5
    pen += max(0, FEM_CLR - r["c_fem"]) * 2
    return 0.5 * r["rms"].mean() + 0.5 * r["rms"].max() + 0.02 * r["peak"].max() + pen


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--baseline", action="store_true")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--max-travel", type=float, default=None, help="cap on servo 2 travel over the gait (deg)")
    ap.add_argument("--mu-min", type=float, default=None, help="minimum transmission angle (deg), default 30")
    ap.add_argument("--tag", default="best")
    ap.add_argument("--free-p", action="store_true", help="B-P3-11: also free the rocker P arm and the lever")
    a = ap.parse_args()
    global MAX_TRAVEL, MU_MIN
    if a.max_travel:
        MAX_TRAVEL = a.max_travel
    if a.mu_min:
        MU_MIN = a.mu_min
    old = assess(REV4_PINS)
    report("OLD rev4 leg (old C)", old)
    lim_hip, lim_rock = HIP_CLR, ROCK_CLR
    if a.baseline:
        return
    print(f"constraints: transmission >= {MU_MIN}, short link to H >= {lim_hip:.1f}, crank to rocker >= {lim_rock:.1f}")

    bounds = [(15, 50), (-180, 180), (25, 60), (-175, -30)]
    if a.free_p:
        H, K = np.array(REV4_PINS["H"]), np.array(REV4_PINS["K"])
        pa0 = np.degrees(L.ang(np.array(REV4_PINS["P"]) - H)); ba0 = np.degrees(L.ang(np.array(REV4_PINS["B"]) - K))
        bounds += [(30, 60), (pa0 - 60, pa0 + 60), (25, 50), (ba0 - 60, ba0 + 60)]
    res = differential_evolution(cost, bounds, args=(MAX_TRAVEL, MU_MIN), seed=a.seed, popsize=25, maxiter=150, tol=1e-7, polish=True, workers=-1, updating="deferred")
    x = res.x
    r = assess(pins_for(*x))
    print(f"\nbest x = {np.round(x, 3).tolist()}; cost {res.fun:.3f}")
    report("NEW", r)
    p = pins_for(*x)
    print("new pins (old leg frame, H held):", {k: tuple(round(float(c), 2) for c in v) for k, v in p.items()})
    np.save(f"linkage_opt_{a.tag}.npy", x)


if __name__ == "__main__":
    main()
