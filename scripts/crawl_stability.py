#!/usr/bin/env python3
"""
Quasi-static crawl check for the four-leg robot. Needs leg_model.py in the same folder, NumPy and SciPy.

For each instant of the crawl it finds the feet on the ground, the static stability margin (distance from the
centre of mass to the nearest edge of the support polygon, negative = tips) and the vertical load on each foot,
then converts those loads to servo 1 / servo 2 torque with the leg model.

Limits: level ground, vertical loads only (sideways loads only with --side), no inertia, no leg mass, roll torque only
in the --side table.
With four feet down the load split is indeterminate; the minimum-norm split is used.
--sway S lets the body shift sideways to the best position within +/-S mm at EVERY instant, with no limit on how
fast it moves, so the result is an upper bound on what a real sway pattern can reach.

--side FRAC adds a table for a horizontal ground force of +/-FRAC times the vertical load on each foot, held through the
whole stance: fore-aft (X) for servos 1 and 2, lateral (Z, + = outboard) for the roll servo. The force acts at the ground
contact, FOOT_R below F on the round foot (blueprint B-P3-15), so the table compares foot_r 0 with FOOT_R. The leg plane is
taken as upright for servos 1 and 2 (the sway tilts it by about 6 degrees); the sway does enter the roll torque.

Body axes here: X forward, Y to the robot's right, origin at the chassis centre (midway between the hub planes).

    python crawl_stability.py --depth 240 --start 67.5 --duty 0.8 --mass 4.5 --sway 25
    python crawl_stability.py --sway 25 --side 0.3
"""
import argparse
import numpy as np
from scipy.spatial import ConvexHull
import leg_model as L

# ----- chassis geometry (mm), user's SolidWorks readings, 13 December 2026 -----
HUB_SPACING = 210.3       # front hub plane to rear hub plane
HIP_BEHIND_HUB = 10.0     # hip axis sits this far behind its hub plane (all four hubs face the same way)
ROLL_AXIS_SPACING = 106.0
FOOT_OUTBOARD = L.FOOT_Z - L.ROLL_Z   # foot outside its roll axis at roll 0 (41.00 since P3-2; rev4 43.77)
LIFT = {"FL": 0.0, "RR": 0.25, "FR": 0.5, "RL": 0.75}   # cycle fraction at which each foot lifts


HIP_X = {"F": None, "R": None}       # hip axis X relative to the chassis centre, set by --hip-front / --hip-rear


def hip_x(leg):
    if HIP_X[leg[0]] is not None:
        return HIP_X[leg[0]]
    return (HUB_SPACING / 2 if leg[0] == "F" else -HUB_SPACING / 2) - HIP_BEHIND_HUB


def margin(pts):
    return min(-e[2] for e in ConvexHull(pts).equations)     # centre of mass at the origin


def run(depth, start, duty, stride=115.0, lift=25.0, com_x=0.0, com_y=0.0, sway=0.0, mass=4.5, n=400, leg=None):
    leg = leg or L.Leg()
    ev = L.evaluate(leg, L.d_path(leg, n, start - stride / 2, depth, stride, lift, duty))
    if ev is None:
        return None
    unit = np.array([L.static_torque_kgfcm(leg, t, 1.0) for t in ev["th"]])
    half = ROLL_AXIS_SPACING / 2 + FOOT_OUTBOARD
    load = {k: np.zeros(n) for k in LIFT}
    lateral = {k: np.full(n, FOOT_OUTBOARD) for k in LIFT}       # foot outboard of its own roll axis, sway included
    margins = []
    shifts = np.arange(-sway, sway + 0.1, 1.0) if sway else np.array([0.0])
    for k in range(n):
        pts, who = [], []
        for name in LIFT:
            u = (k / n - LIFT[name] - (1 - duty)) % 1.0
            if u < duty - 1e-9:
                y = half if name[1] == "R" else -half
                pts.append([hip_x(name) + start - stride * u / duty - com_x, y - com_y])
                who.append((name, int(round(u * n)) % n))
        pts = np.array(pts)
        m, s = max((margin(pts + [0, d]), d) for d in shifts)
        margins.append(m)
        q = pts + [0, s]
        A = np.vstack([np.ones(len(q)), q.T / 100])
        f = np.linalg.lstsq(A, np.array([mass, 0, 0]), rcond=None)[0]
        for (name, j), v in zip(who, f):
            load[name][j] = v
            lateral[name][j] = FOOT_OUTBOARD + (s if name[1] == "R" else -s)
    tq = {k: load[k][:, None] * unit for k in LIFT}
    return dict(margin=min(margins), max_load=max(v.max() for v in load.values()),
                rms=np.max([np.sqrt((t**2).mean(0)) for t in tq.values()], axis=0),
                peak=np.max([np.abs(t).max(0) for t in tq.values()], axis=0),
                joint=ev["mu"].min(), knee=(ev["knee"].min(), ev["knee"].max()),
                d1=(ev["d1"].min(), ev["d1"].max()), d2=(ev["d2"].min(), ev["d2"].max()), load=load, lateral=lateral, ev=ev)


def side_load(r, frac, depth, foot_r, leg=None):
    """torques with a horizontal ground force of frac x the vertical load, for a result r of run().
    -> {"X": servo 1 and 2 (peak, rms) with a fore-aft force, "Z": roll (peak, rms) with a lateral force}, worst foot.
    Roll torque = Fy x (lateral distance of the contact) + Fz x (height of the roll axis above the ground contact)."""
    leg = leg or L.Leg()
    unit = np.array([L.static_torque_kgfcm(leg, t, 1.0, frac, foot_r) for t in r["ev"]["th"]])
    arm = depth - (leg.H[1] - L.ROLL_Y) + foot_r                  # mm, roll axis to the contact
    tx = [r["load"][k][:, None] * unit for k in LIFT]
    # the foot's crown moves the contact a little as the leg rolls to sway (leg_model.contact_shift); not in the foot_r 0 case
    y = leg.H[1] - depth
    crown = lambda out: L.contact_shift(L.roll_ik((0.0, y, L.ROLL_Z + out))[0])[0] if foot_r else 0.0
    tz = [r["load"][k] * (r["lateral"][k] + np.array([crown(o) for o in r["lateral"][k]]) + frac * arm) / 10.0 for k in LIFT]
    pr = lambda ts: (np.max([np.abs(t).max(0) for t in ts], axis=0), np.max([np.sqrt((t**2).mean(0)) for t in ts], axis=0))
    return dict(X=pr(tx), Z=pr(tz), arm=arm)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--depth", type=float, default=240.0, help="hip axis height above the foot in stance (mm)")
    ap.add_argument("--start", type=float, default=67.5, help="foot X ahead of the hip at touchdown (mm)")
    ap.add_argument("--duty", type=float, default=0.8)
    ap.add_argument("--stride", type=float, default=115.0)
    ap.add_argument("--hip-front", type=float, default=None, help="front hip axes ahead of the chassis centre (mm; default: rev4 chassis, 95.15)")
    ap.add_argument("--hip-rear", type=float, default=None, help="rear hip axes ahead of the chassis centre (mm, negative; default: rev4 chassis, -115.15)")
    ap.add_argument("--com-x", type=float, default=0.0, help="centre of mass ahead of the chassis centre (mm)")
    ap.add_argument("--com-y", type=float, default=0.0, help="centre of mass to the right of the centreline (mm)")
    ap.add_argument("--sway", type=float, default=0.0, help="allowed sideways body shift, +/- mm")
    ap.add_argument("--mass", type=float, default=4.5, help="robot mass (kg)")
    ap.add_argument("--side", type=float, default=None, metavar="FRAC",
                    help="also print the sideways-load table for +/-FRAC x the vertical load (0.3 = 30%%)")
    ap.add_argument("--rated", type=float, default=10.0, help="continuous torque limit (kgf*cm)")
    a = ap.parse_args()
    HIP_X.update(F=a.hip_front, R=a.hip_rear)
    r = run(a.depth, a.start, a.duty, a.stride, com_x=a.com_x, com_y=a.com_y, sway=a.sway, mass=a.mass)
    if r is None:
        raise SystemExit("this stance is out of the leg's reach")
    print(f"worst stability margin {r['margin']:.1f} mm; largest foot load {r['max_load']:.2f} kgf")
    print(f"servo 1 peak {r['peak'][0]:.1f} / rms {r['rms'][0]:.1f} kgf*cm; servo 2 peak {r['peak'][1]:.1f} / rms {r['rms'][1]:.1f} kgf*cm")
    print(f"mass at which rms reaches {a.rated:g} kgf*cm: servo 1 {a.mass*a.rated/r['rms'][0]:.1f} kg, servo 2 {a.mass*a.rated/r['rms'][1]:.1f} kg")
    print(f"smallest joint angle {r['joint']:.0f} deg; knee {r['knee'][0]:.0f}-{r['knee'][1]:.0f} deg; "
          f"servo 1 {r['d1'][0]:+.1f}..{r['d1'][1]:+.1f}, servo 2 {r['d2'][0]:+.1f}..{r['d2'][1]:+.1f} deg")
    print(f"body: hip axis {a.depth + L.FOOT_R:.1f} mm above the ground ({a.depth:g} above F + foot R {L.FOOT_R:g})")
    if a.side is not None:
        res = {fr: {f: side_load(r, f, a.depth, fr) for f in (0.0, a.side, -a.side)} for fr in (0.0, L.FOOT_R)}
        print(f"\nsideways load, +/-{a.side:.0%} of the vertical load on every foot through the whole stance; peak / rms, kgf*cm")
        print(f"{'servo and load':38s} {'foot_r 0':>14s} {f'foot_r {L.FOOT_R:g}':>14s} {'change':>14s}")
        for lab, key, i in (("servo 1, fore-aft", "X", 0), ("servo 2, fore-aft", "X", 1), ("roll, lateral", "Z", None)):
            for f in (0.0, a.side, -a.side):
                v = [[float(q if i is None else q[i]) for q in res[fr][f][key]] for fr in (0.0, L.FOOT_R)]
                d = "none" if not f else f"{'+X forward' if f > 0 else '-X backward'}" if key == "X" else \
                    f"{'+Z outboard' if f > 0 else '-Z inboard'}"
                print(f"{lab + ' ' + d:38s} {v[0][0]:6.1f} / {v[0][1]:5.1f} {v[1][0]:6.1f} / {v[1][1]:5.1f} "
                      f"{v[1][0] - v[0][0]:+6.2f} / {v[1][1] - v[0][1]:+5.2f}")
        print(f"roll axis above F {res[0.0][0.0]['arm']:.1f} mm, above the ground {res[L.FOOT_R][0.0]['arm']:.1f} mm; limits: peak 24, rms 10")
