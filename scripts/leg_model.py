#!/usr/bin/env python3
"""
Rocker six-bar leg model: two-servo robot dog leg (rev2)
=========================================================

Planar mechanism, Front-plane XY (X right, Y up), lengths in mm, angles in degrees at the interface.

    H  hip axis: servo 1 shaft, femur pivot AND rocker pivot (rocker turns freely on a bearing)
    C  servo 2 axis (fixed to housing)
    A  crank pin      = C + CR * u(theta2)
    Q  rocker pin where the short link attaches (rocker arm H->Q, rigid with P)
    P  rocker pin where the long link attaches (rocker arm H->P)
    K  knee axis      = H + Lf * u(theta1)             (femur H->K, driven by servo 1)
    B  lever pin on the tibia (lever K->B, rigid with the tibia)
    F  foot trace point (fixed vector from K in the lever's frame)

    Chain: servo 2 crank (C->A) -> short link (A->Q) -> rocker (H->Q / H->P) -> long link (P->B)
           -> lever (K->B) on tibia.  Two inputs: theta1 (servo 1) and theta2 (servo 2).

Everything is DERIVED from measured pin coordinates at ONE reference pose (PINS below), so the
reference pose closes exactly.  No fitting.  The branch of every circle intersection is taken
from the reference pose.

Usage:
    python leg_model.py --check          # measured vs stated lengths
    python leg_model.py --selftest       # FK/IK round trip
    python leg_model.py --stride 115 --sway 25        # crawl gait tables from the start pose (GAIT defaults)
    python leg_model.py --signtest | --poses | --footload 10 | --p2force 2.36 | --softstart   # P3-3 test tables
    python leg_model.py                  # search the longest D-path stride (duty 0.5), write CSVs
Every table starts at START_FOOT (mid-stance of the decided crawl since P3-2). --duty, --stride, --lift, --period,
--start-foot, --start-phase, --loads, --roll-deg and --ease override the defaults.

The foot is round about F in the leg plane, radius FOOT_R (blueprint B-P3-15), with a flatter crown FOOT_CROWN_R across it.
F is the trace point; at roll 0 the ground is at ground_y(F) = F[1] - FOOT_R, directly below F at any tilt. Vertical loads act
through F in the leg plane, so tables and vertical-load torques of servos 1 and 2 do not depend on the foot; horizontal loads
act FOOT_R below F (static_torque_kgfcm, argument foot_r). Roll moves the contact sideways a little: contact_shift(phi).
"""
import argparse
import csv
import numpy as np

# ===== EDIT HERE: measured pin centres at one reference pose (mm, Front plane XY) =====
# LIMB FRAME (blueprint leg frame): X forward along the roll axis, Y up, Z outboard; roll axis at (Y 9.75, Z 10.0).
# P3-2, 27 December 2026: STS3215 limb (cad/leg, joint45 linkage), read from Eric's SolidWorks assembly
# cad/assem24 limb/Assem24_straight.STEP: circle centres of the mating holes on both parts of every pin,
# leg at servo 1 +8.22 / servo 2 -21.58 deg from the CAD reference pose.               [measured]
# NB: that SolidWorks assembly has its origin ON the roll axis: limb frame = SolidWorks frame + (0, 9.75, 10.0).
# rev4 (CLS6336) pins, for the record: H (95.15, 24.25) C (115.15, -4.75) A (147.55, 8.40) Q (129.77, 49.73)
#   P (62.75, 52.49) B (-14.10, -53.60) K (14.18, -77.45) F (108.18, -178.68), FOOT_Z 53.77.
PINS = dict(H=(94.050, 27.750), C=(121.550, -8.250), A=(162.656, 1.750), Q=(134.176, 41.911),
            P=(69.721, 48.522), B=(-15.398, -61.381), K=(28.454, -84.483), F=(100.743, -202.201))
# F = centre of the foot's curvature at roll 0 (B-P3-15; F13 first set it at the centre of the old flat face, the same
# point)                                                                                        [measured]
FOOT_Z = 51.00
FOOT_R = 9.0          # radius of the foot about F in the leg plane (blueprint B-P3-15)            [Default]
FOOT_CROWN_R = 16.0   # radius of the tread across the foot (sideways), centred above F (LG-08)     [Default]
# start pose of the gait tables and motion studies (Eric, 27 December 2026): standing at mid-stance,
# foot 240 below H and 10 ahead of it                                                           [Default -> decided]
START_FOOT = (104.05, -212.25)
START_PHASE = "mid"   # START_FOOT is the mid-stance point of the gait ("touchdown" = start of stance, the rev4 convention)
# the decided crawl (blueprint D-06 / D-07, 5.4): every table generator defaults to it
GAIT = dict(stride=115.0, lift=25.0, duty=0.8, period=4.0)
FOOT_LOADS_KGF = (2.36,)   # largest foot load in the 4.5 kg crawl, crawl_stability.py --sway 25 (P3-2)   [model]

# ----- roll (third servo) axis: a line along X through (Y, Z), new frame -----
ROLL_Y, ROLL_Z = 9.75, 10.0     # mm
ROLL_SIGN = -1.0                # table displacement = ROLL_SIGN x (right-hand rotation about +X). Sign test (4 Dec 2026): the SolidWorks roll motor's positive direction swings the foot toward +Z, so -1

# design lengths of the parts (centre to centre, cad/leg/leg_interface.py LENGTHS), only used by --check: they test the
# pin readings above against the parts as designed. (rev4 used 3D lengths read in SolidWorks here.)
STATED = dict(HK=129.996, KF=138.143, PB=139.010, AQ=49.234, HP=31.990, HC=45.302, CA=42.304, KB=49.565)

# motor sign: positive Data Points displacement -> world angle sign (+1 anticlockwise, -1 clockwise)
S1, S2 = -1.0, +1.0     # servo 1 positive = clockwise, servo 2 positive = anticlockwise


# ----- helpers -----------------------------------------------------------------
def u(a):
    return np.array([np.cos(a), np.sin(a)])


def ang(v):
    return float(np.arctan2(v[1], v[0]))


def rot(v, a):
    c, s = np.cos(a), np.sin(a)
    return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])


def circ(P0, r0, P1, r1, sign):
    """intersection of circle(P0,r0) and circle(P1,r1); sign +1 = left of P0->P1."""
    d = np.linalg.norm(P1 - P0)
    if d == 0 or d > r0 + r1 or d < abs(r0 - r1):
        return None
    a = (r0**2 - r1**2 + d**2) / (2 * d)
    h2 = r0**2 - a**2
    if h2 < 0:
        return None
    e = (P1 - P0) / d
    return P0 + a * e + sign * np.sqrt(h2) * np.array([-e[1], e[0]])


def side(P0, P1, X):
    return 1 if (P1[0]-P0[0]) * (X[1]-P0[1]) - (P1[1]-P0[1]) * (X[0]-P0[0]) >= 0 else -1


def angle_at(O, A, B):
    v1, v2 = A - O, B - O
    return float(np.degrees(np.arccos(np.clip(v1 @ v2 / np.linalg.norm(v1) / np.linalg.norm(v2), -1, 1))))


class Leg:
    def __init__(self, pins=PINS):
        p = {k: np.array(v, float) for k, v in pins.items()}
        H, C, A, Q, P, B, K, F = (p[k] for k in "HCAQPBKF")
        self.H, self.C = H, C
        self.Lf, self.CR, self.LQ = np.linalg.norm(K-H), np.linalg.norm(A-C), np.linalg.norm(Q-A)
        self.rq, self.rp = np.linalg.norm(Q-H), np.linalg.norm(P-H)
        self.LP, self.LV = np.linalg.norm(B-P), np.linalg.norm(B-K)
        self.dQP = ang(Q-H) - ang(P-H)                     # Q arm angle minus P arm angle
        psi0 = ang(B-K)
        self.fv = rot(F-K, -psi0)                          # foot vector in the lever's frame
        self.LKF = float(np.linalg.norm(self.fv))
        self.th0 = np.array([ang(K-H), ang(A-C)])          # reference servo angles (world)
        self.F0 = F
        # branches from the reference pose
        self.sQ, self.sB = side(A, H, Q), side(K, P, B)
        self.sK, self.sPk, self.sA = side(H, F, K), side(B, H, P), side(Q, C, A)

    def fk(self, th1, th2):
        K = self.H + self.Lf * u(th1)
        A = self.C + self.CR * u(th2)
        Q = circ(A, self.LQ, self.H, self.rq, self.sQ)
        if Q is None:
            return None
        P = self.H + self.rp * u(ang(Q - self.H) - self.dQP)
        B = circ(K, self.LV, P, self.LP, self.sB)
        if B is None:
            return None
        F = K + rot(self.fv, ang(B - K))
        return dict(H=self.H, C=self.C, A=A, Q=Q, P=P, B=B, K=K, F=F)

    def ik(self, F):
        F = np.asarray(F, float)
        K = circ(self.H, self.Lf, F, self.LKF, self.sK)
        if K is None:
            return None
        psi = ang(F - K) - ang(self.fv)
        B = K + self.LV * u(psi)
        P = circ(B, self.LP, self.H, self.rp, self.sPk)
        if P is None:
            return None
        Q = self.H + self.rq * u(ang(P - self.H) + self.dQP)
        A = circ(Q, self.LQ, self.C, self.CR, self.sA)
        if A is None:
            return None
        return ang(K - self.H), ang(A - self.C)

    def metrics(self, pose):
        """four joint transmission angles + knee interior angle (degrees)."""
        p = pose
        mu = [angle_at(p["B"], p["P"], p["K"]), angle_at(p["A"], p["C"], p["Q"]),
              angle_at(p["Q"], p["A"], p["H"]), angle_at(p["P"], p["H"], p["B"])]
        return mu, angle_at(p["K"], p["H"], p["F"])


def d_path(leg, n, xc, depth, stride, lift, duty=0.5):
    """D-shaped foot path relative to the hip. Stance runs toward -X (right to left in the front view)."""
    pts = []
    for k in range(n):
        t = k / n
        if t < duty:
            s = t / duty
            x, y = xc + stride / 2 - stride * s, 0.0
        else:
            s = (t - duty) / (1 - duty)
            x = xc - stride / 2 + stride * (s - np.sin(2 * np.pi * s) / (2 * np.pi))
            y = lift * (1 - np.cos(2 * np.pi * s)) / 2
        pts.append((leg.H[0] + x, leg.H[1] - depth + y))
    return np.array(pts)


def gait_path(leg, n, stride=None, lift=None, duty=None, start_foot=None, start_phase=None):
    """The crawl foot path, n samples per cycle, rolled so that sample 0 is the start foot. start_phase "mid": the start
    foot is mid-stance (depth and stance centre follow from it); "touchdown": it is the start of stance (rev4 tables).
    Returns (path, depth, xc, phase0) with phase0 = gait phase of sample 0 (0 = touchdown, as fraction of a cycle)."""
    stride = GAIT["stride"] if stride is None else stride
    lift = GAIT["lift"] if lift is None else lift
    duty = GAIT["duty"] if duty is None else duty
    Fs = np.array(START_FOOT if start_foot is None else start_foot, float)
    start_phase = START_PHASE if start_phase is None else start_phase
    depth = float(leg.H[1] - Fs[1])
    if start_phase == "mid":
        xc, k0 = float(Fs[0] - leg.H[0]), duty * n / 2
    elif start_phase == "touchdown":
        xc, k0 = float(Fs[0] - leg.H[0]) - stride / 2, 0.0
    else:
        raise ValueError(f"start_phase must be 'mid' or 'touchdown', not {start_phase!r}")
    if abs(k0 - round(k0)) > 1e-9:
        raise ValueError(f"duty x samples / 2 = {k0:g} must be a whole number so a sample lands on the start foot")
    k0 = int(round(k0))
    path = np.roll(d_path(leg, n, xc, depth, stride, lift, duty), -k0, axis=0)
    assert np.allclose(path[0], Fs, atol=1e-9), (path[0], Fs)
    return path, depth, xc, k0 / n


def stance_weight(phase, duty, ramp_frac):
    """0..1 load factor at a gait phase (fraction of a cycle, 0 = touchdown): full in stance, 0 in swing, cosine ramps of
    ramp_frac (fraction of a cycle) at both ends of the stance."""
    u = phase % 1.0
    if u >= duty:
        return 0.0
    if u < ramp_frac:
        return 0.5 * (1 - np.cos(np.pi * u / ramp_frac))
    if u > duty - ramp_frac:
        return 0.5 * (1 + np.cos(np.pi * (u - (duty - ramp_frac)) / ramp_frac))
    return 1.0


def evaluate(leg, path, sway=0.0):
    """IK along a path. With sway != 0 the foot also moves sideways: world Z = FOOT_Z + sway*sin(2 pi k/n) (zero at sample 0,
    the start pose) while its
    X, Y follow the path, so the roll angle is solved with roll_ik and the planar IK sees the rolled-back target."""
    th, phis = [], []
    n = len(path)
    for k, F in enumerate(path):
        if sway:
            rr = roll_ik((F[0], F[1], FOOT_Z + sway * np.sin(2 * np.pi * k / n)))
            if rr is None:
                return None
            phi, F = rr
        else:
            phi = 0.0
        r = leg.ik(F)
        if r is None:
            return None
        th.append(r); phis.append(phi)
    th = np.array(th)
    phis = np.unwrap(np.array(phis))
    d3 = ROLL_SIGN * np.degrees(phis - phis[0])
    th[:, 0], th[:, 1] = np.unwrap(th[:, 0]), np.unwrap(th[:, 1])
    mu_all, knee = [], []
    for t in th:
        pose = leg.fk(*t)
        if pose is None:
            return None
        mu, kn = leg.metrics(pose)
        mu_all.append(mu); knee.append(kn)
    mu_all, knee = np.array(mu_all), np.array(knee)
    d1 = S1 * np.degrees(th[:, 0] - th[0, 0])
    d2 = S2 * np.degrees(th[:, 1] - th[0, 1])
    return dict(th=th, mu=mu_all, knee=knee, d1=d1, d2=d2, d3=d3, phi=phis,
                range1=float(np.ptp(d1)), range2=float(np.ptp(d2)), range3=float(np.ptp(d3)))


def search(leg, lift=25.0, duty=0.5, mu_lo=30.0, knee_lo=30.0, knee_hi=150.0, max_range=60.0):
    ref_depth = leg.H[1] - leg.F0[1]
    best = None
    for depth in np.arange(max(100, ref_depth - 80), ref_depth + 41, 10):
        for xc in np.arange(-60, 61, 10):
            for stride in np.arange(20, 321, 10):
                ev = evaluate(leg, d_path(leg, 40, xc, depth, stride, lift, duty))
                if ev is None or ev["mu"].min() < mu_lo or ev["mu"].max() > 180 - mu_lo \
                        or ev["knee"].min() < knee_lo or ev["knee"].max() > knee_hi \
                        or max(ev["range1"], ev["range2"]) > max_range:
                    break
                if best is None or stride > best[0]:
                    best = (stride, xc, depth, ev)
    return best


def foot_jacobian(leg, th, h=1e-6):
    """2x2 matrix dF/dtheta (mm per rad) at joint angles th = (theta1, theta2), by finite differences."""
    p0 = leg.fk(*th)["F"]
    J = np.zeros((2, 2))
    for k in range(2):
        t = np.array(th, float); t[k] += h
        J[:, k] = (leg.fk(*t)["F"] - p0) / h
    return J


def ground_y(F):
    """height of the ground (leg frame Y) under a foot at F, roll 0: it touches the ground directly below F at any tilt."""
    return F[1] - FOOT_R


def contact_shift(phi):
    """rolled by phi (rad, about +X): (shift of the ground contact from F in world +Z, extra height of F above the ground), mm.
    The crown's centre lies FOOT_CROWN_R - FOOT_R above F in the leg plane, and the contact is directly below that centre.
    With the foot swung outboard (phi < 0) the shift is inboard, so it shortens the roll servo's lever arm."""
    e = FOOT_CROWN_R - FOOT_R
    return float(e * np.sin(phi)), float(e * (1 - np.cos(phi)))


def contact_jacobian(leg, th, foot_r=FOOT_R, h=1e-6):
    """2x2 matrix (mm per rad) of the tibia-fixed point that sits at the ground contact now, F + (0, -foot_r) in the leg
    frame. The point moves with the tibia: dF plus the tibia's turn d(psi) times foot_r, which is horizontal because the
    point is directly below F. d(psi) is a finite difference of the tibia angle K->F, with the same step as foot_jacobian."""
    J = foot_jacobian(leg, th, h)
    p0 = leg.fk(*th)
    for k in range(2):
        t = np.array(th, float); t[k] += h
        p = leg.fk(*t)
        dpsi = ang(rot(p["F"] - p["K"], -ang(p0["F"] - p0["K"])))
        J[0, k] += foot_r * dpsi / h
    return J


def static_torque_kgfcm(leg, th, foot_load_kgf, side_kgf=0.0, foot_r=FOOT_R):
    """Static servo torques (kgf*cm) that balance a ground reaction on the foot (virtual work, tau = J^T R).
    foot_load_kgf: upward vertical reaction; side_kgf: horizontal reaction (+X). Both act at the contact point, foot_r
    below F (foot_r = 0: at F itself). The vertical part does not depend on foot_r. Ignores leg mass, inertia, friction."""
    G = 9.80665
    R = np.array([side_kgf * G, foot_load_kgf * G])        # newtons
    return contact_jacobian(leg, th, foot_r).T @ R / (G * 10.0)       # N*mm -> kgf*cm


def roll_foot(x, y, phi, z=None):
    """Leg-plane foot (x, y), lying at Z = FOOT_Z, rolled by phi (rad, about +X through the roll axis) -> world (X, Y, Z)."""
    z = FOOT_Z if z is None else z
    dy, dz = y - ROLL_Y, z - ROLL_Z
    c, s = np.cos(phi), np.sin(phi)
    return np.array([x, ROLL_Y + dy * c - dz * s, ROLL_Z + dy * s + dz * c])


def roll_ik(target):
    """World foot (X, Y, Z) -> (phi rad, leg-plane foot (x, y)), foot below the roll axis. None if out of reach."""
    X, Y, Z = target
    dyt, dzt = Y - ROLL_Y, Z - ROLL_Z
    dz = FOOT_Z - ROLL_Z
    r2 = dyt ** 2 + dzt ** 2
    if r2 < dz ** 2:
        return None
    dy = -np.sqrt(r2 - dz ** 2)
    phi = np.arctan2(dzt, dyt) - np.arctan2(dz, dy)
    return float(np.arctan2(np.sin(phi), np.cos(phi))), np.array([X, ROLL_Y + dy])


def sign_test(prefix, amp=10.0, hold=1.0, ramp=1.0, gap=0.5):
    """Staged test of the three motor signs from the start pose. Each stage ramps one motor to +amp deg (cosine ramp),
    holds, and returns, with the other two at 0:  roll, then servo 1, then servo 2.  Writes <prefix>_motor1_deg.csv,
    <prefix>_motor2_deg.csv, <prefix>_roll_deg.csv (no header) and <prefix>_expected_foot.csv (time, X, Y, Z, stage)
    with the foot position the model predicts if the SolidWorks motor directions match the model's sign convention."""
    leg = Leg()
    th0 = np.array(leg.ik(np.array(START_FOOT, float)))
    dt = 0.05
    stage_len = gap + ramp + hold + ramp
    T = 3 * stage_len + gap
    ts = np.arange(0, T + 1e-9, dt)

    def prof(t, k):
        u = t - (k * stage_len + gap)
        if u < 0 or u > 2 * ramp + hold:
            return 0.0
        if u < ramp:
            return amp * 0.5 * (1 - np.cos(np.pi * u / ramp))
        if u < ramp + hold:
            return amp
        return amp * 0.5 * (1 + np.cos(np.pi * (u - ramp - hold) / ramp))

    d = {name: np.array([prof(t, k) for t in ts]) for k, name in enumerate(("roll", "motor1", "motor2"))}
    for name in ("motor1", "motor2", "roll"):
        with open(f"{prefix}_{name}_deg.csv", "w", newline="") as f:
            w = csv.writer(f, lineterminator="\r\n")
            for t, v in zip(ts, d[name]):
                w.writerow([f"{clean(t):.4f}", f"{clean(v):.4f}"])

    def foot_at(i):
        th = th0 + np.radians([S1 * d["motor1"][i], S2 * d["motor2"][i]])
        F = leg.fk(*th)["F"]
        return roll_foot(F[0], F[1], ROLL_SIGN * np.radians(d["roll"][i]))

    with open(f"{prefix}_expected_foot.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["time_s", "X_mm", "Y_mm", "Z_mm", "stage"])
        for i, t in enumerate(ts):
            P3 = foot_at(i)
            st = "roll" if d["roll"][i] > 0 else "servo1" if d["motor1"][i] > 0 else "servo2" if d["motor2"][i] > 0 else "-"
            w.writerow([f"{t:.2f}", f"{P3[0]:.2f}", f"{P3[1]:.2f}", f"{P3[2]:.2f}", st])
    out = []
    for k, name in enumerate(("roll", "motor1", "motor2")):
        t_hold = k * stage_len + gap + ramp + hold / 2
        out.append((name, t_hold, foot_at(int(round(t_hold / dt)))))
    return T, out


def pose_hold_tables(prefix, roll_deg=20.0, dt=0.1, move=0.5, hold=1.0, lead=0.5, period=None, n=800,
                     stride=None, lift=None, duty=None, start_foot=None, start_phase=None):
    """Interference-inspection tables. Visits (gait pose) x (roll -roll_deg, 0, +roll_deg) in turn: a cosine move of
    `move` s, then a `hold` s hold, so each pose can be paused and inspected. Gait poses: touchdown, mid-stance, lift-off
    and top of the swing of the gait (GAIT defaults), as displacements from the start pose (START_FOOT).
    Writes <prefix>_motor1_deg.csv, <prefix>_motor2_deg.csv, <prefix>_roll_deg.csv (no header, dt spacing) and
    <prefix>_schedule.csv (pose number, label, hold window, displacements, expected foot X, Y, Z)."""
    leg = Leg()
    period = GAIT["period"] if period is None else period
    duty = GAIT["duty"] if duty is None else duty
    path, _, _, ph0 = gait_path(leg, n, stride, lift, duty, start_foot, start_phase)
    Fs = path[0]
    ev = evaluate(leg, path)
    gait = []
    for ph, label in ((0.0, "touchdown"), (duty / 2, "mid-stance"), (duty, "lift-off"), ((1 + duty) / 2, "top of swing")):
        k = int(round(((ph - ph0) % 1.0) * n)) % n
        gait.append((label, ph * period, ev["d1"][k], ev["d2"][k]))
    poses = []
    for label, tt, d1, d2 in gait:
        for r in (-roll_deg, 0.0, roll_deg):
            poses.append((label, tt, d1, d2, r))
    # key frames: (time, d1, d2, roll)
    keys = [(0.0, 0.0, 0.0, 0.0), (lead, 0.0, 0.0, 0.0)]
    t = lead
    sched = []
    for i, (label, tt, d1, d2, r) in enumerate(poses, 1):
        keys.append((t + move, d1, d2, r))
        keys.append((t + move + hold, d1, d2, r))
        sched.append((i, label, tt, t + move, t + move + hold, d1, d2, r))
        t += move + hold
    T = t
    ts = np.arange(0, T + 1e-9, dt)

    def val(time, col):
        for (t0, *a), (t1, *b) in zip(keys[:-1], keys[1:]):
            if t0 - 1e-9 <= time <= t1 + 1e-9:
                if t1 - t0 < 1e-9 or abs(a[col] - b[col]) < 1e-12:
                    return a[col]
                u = (time - t0) / (t1 - t0)
                if (t1 - t0) > hold - 1e-9 and abs(t1 - t0 - hold) < 1e-9:
                    return a[col]
                return a[col] + (b[col] - a[col]) * 0.5 * (1 - np.cos(np.pi * u))
        return keys[-1][col + 1]

    cols = {"motor1": 0, "motor2": 1, "roll": 2}
    for name, c in cols.items():
        with open(f"{prefix}_{name}_deg.csv", "w", newline="") as f:
            w = csv.writer(f, lineterminator="\r\n")
            for tm in ts:
                w.writerow([f"{clean(tm):.4f}", f"{clean(val(tm, c)):.4f}"])
    with open(f"{prefix}_schedule.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["pose", "gait_pose", "gait_time_s", "hold_start_s", "hold_end_s", "servo1_deg", "servo2_deg", "roll_deg",
                    "foot_X", "foot_Y", "foot_Z"])
        th0 = np.array(leg.ik(Fs))
        for (i, label, tt, h0, h1, d1, d2, r) in sched:
            th = th0 + np.radians([S1 * d1, S2 * d2])
            F = leg.fk(*th)["F"]
            P3 = roll_foot(F[0], F[1], ROLL_SIGN * np.radians(r))
            w.writerow([i, label, f"{tt:.1f}", f"{h0:.2f}", f"{h1:.2f}", f"{d1:.2f}", f"{d2:.2f}", f"{r:.1f}",
                        f"{P3[0]:.2f}", f"{P3[1]:.2f}", f"{P3[2]:.2f}"])
    return T, sched


def foot_force_tables(prefix, kgf, period=None, duty=None, cycles=2, dt=0.1, ramp=0.2, stride=None, lift=None, sway=30.0, n=800,
                      start_foot=None, start_phase=None):
    """P2 loading tables for the crawl (GAIT defaults) from the start pose. Writes <prefix>_force_N.csv (time, upward vertical
    foot force in newtons: full load during stance, 0 during swing, cosine ramps of `ramp` s at each end of the stance and
    at t = 0, because a mid-stance start is loaded) and
    <prefix>_expected_torque.csv: the static servo torques (N*m) that this force alone should produce, for the planar set
    and for the roll-sway set (leg weight, inertia and friction not included). Roll torque = force x lateral distance of
    the foot from the roll axis; servo 1 and 2 see only the force component in the leg plane (force x cos(roll))."""
    leg = Leg()
    period = GAIT["period"] if period is None else period
    duty = GAIT["duty"] if duty is None else duty
    G = 9.80665
    path, _, _, ph0 = gait_path(leg, n, stride, lift, duty, start_foot, start_phase)
    evs = {"planar": evaluate(leg, path, 0.0), "sway": evaluate(leg, path, sway)}

    def g(t):                                   # table time -> load factor (the table starts at gait phase ph0);
        w = stance_weight(t / period + ph0, duty, ramp / period)   # a mid-stance start is loaded, so ramp in over `ramp` s
        return w * (0.5 * (1 - np.cos(np.pi * t / ramp)) if t < ramp else 1.0)

    ts = np.arange(0, cycles * period + 1e-9, dt)
    F0 = kgf * G
    with open(f"{prefix}_force_N.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\r\n")
        for t in ts:
            w.writerow([f"{clean(t):.4f}", f"{clean(F0 * g(t)):.4f}"])
    with open(f"{prefix}_expected_torque.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["time_s", "force_N", "planar_servo1_Nm", "planar_servo2_Nm", "planar_roll_Nm",
                    "sway_servo1_Nm", "sway_servo2_Nm", "sway_roll_Nm"])
        peak = {k: np.zeros(3) for k in evs}
        for t in ts:
            k = int(round(((t % period) / period) * n)) % n
            Fn = F0 * g(t)
            row = [f"{t:.2f}", f"{Fn:.3f}"]
            for name, ev in evs.items():
                phi = ev["phi"][k]
                th = ev["th"][k]
                tq = static_torque_kgfcm(leg, th, Fn / G * np.cos(phi)) * 0.0980665
                zf = FOOT_Z + (sway * np.sin(2 * np.pi * k / n) if name == "sway" else 0.0)
                roll = Fn * (zf - ROLL_Z) / 1000.0
                vals = np.array([abs(tq[0]), abs(tq[1]), abs(roll)])
                peak[name] = np.maximum(peak[name], vals)
                row += [f"{abs(tq[0]):.3f}", f"{abs(tq[1]):.3f}", f"{abs(roll):.3f}"]
            w.writerow(row)
    return peak


def softstart_tables(prefix, ease=1.0, cycles=2, period=None, duty=None, stride=None, lift=None, sway=30.0, dt=0.04,
                     loads=None, ramp=0.2, n=800, start_foot=None, start_phase=None, history=None):
    """Soft-start versions of the baseline tables, so the solver never sees a velocity step. Real time t maps to gait time
    tau(t) = t^2/(2 ease) for t < ease and t - ease/2 afterwards (zero speed at t = 0, full speed from t = ease). The run lasts
    cycles*period + ease/2 seconds. Writes <prefix>_planar_motor1/motor2_deg.csv, <prefix>_sway_motor1/motor2/roll_deg.csv,
    <prefix>_roll_zero_deg.csv (roll held at zero) and <prefix>_force_<kgf>kgf_N.csv (force follows gait time and is
    eased in over `ease` s with the motion). Defaults: the decided crawl (GAIT), START_FOOT at mid-stance, FOOT_LOADS_KGF.
    history: (name, array) = a foot's vertical load in kgf over one cycle, sample j at gait phase j/len from touchdown
    (crawl_stability.run()["load"][leg]). Then the force table <prefix>_force_crawl_<name>_N.csv follows it instead of
    the constant loads, and <prefix>_expected_torque.csv gives the static motor torques (N*m, in each motor's +
    direction, foot force only) that this force puts on the planar and the sway set, row by row."""
    leg = Leg()
    period = GAIT["period"] if period is None else period
    duty = GAIT["duty"] if duty is None else duty
    loads = FOOT_LOADS_KGF if loads is None else loads
    path, _, _, ph0 = gait_path(leg, n, stride, lift, duty, start_foot, start_phase)
    evs = {"planar": evaluate(leg, path, 0.0), "sway": evaluate(leg, path, sway)}
    T = cycles * period + ease / 2
    ts = np.unique(np.append(np.arange(0, T, dt), T))      # last row exactly at the end of the run

    def tau(t):
        return t * t / (2 * ease) if t < ease else t - ease / 2

    def periodic(arr, tt):
        x = np.linspace(0, period, n + 1)
        y = np.concatenate([arr, [arr[0]]])
        return float(np.interp(tt % period, x, y))

    def write(name, f):
        with open(f"{prefix}_{name}.csv", "w", newline="") as fh:
            w = csv.writer(fh, lineterminator="\r\n")
            for t in ts:
                w.writerow([f"{clean(t):.4f}", f"{clean(f(t)):.4f}"])

    for setname, ev in evs.items():
        write(f"{setname}_motor1_deg", lambda t, e=ev: periodic(e["d1"], tau(t)))
        write(f"{setname}_motor2_deg", lambda t, e=ev: periodic(e["d2"], tau(t)))
    write("sway_roll_deg", lambda t: periodic(evs["sway"]["d3"], tau(t)))
    write("roll_zero_deg", lambda t: 0.0)

    def g(u):                                   # gait time from the start pose -> load factor
        return stance_weight(u / period + ph0, duty, ramp / period)

    def gf(t):                                  # force in real time: follows gait time, eased in with the motion
        return g(tau(t)) * (0.5 * (1 - np.cos(np.pi * t / ease)) if t < ease else 1.0)

    if history is None:
        for kgf in loads:
            tag = f"{kgf:g}".replace(".", "p")
            write(f"force_{tag}kgf_N", lambda t, k=kgf: k * 9.80665 * gf(t))
        return T
    hname, hist = history
    hist = np.asarray(hist, float)
    x = np.arange(len(hist) + 1) / len(hist)
    y = np.concatenate([hist, [hist[0]]])

    def hf(t):                                  # crawl load (N) at real time t, eased in with the motion
        e = 0.5 * (1 - np.cos(np.pi * t / ease)) if t < ease else 1.0
        return 9.80665 * float(np.interp((tau(t) / period + ph0) % 1.0, x, y)) * e
    write(f"force_crawl_{hname}_N", hf)
    th0 = np.array(leg.ik(np.array(START_FOOT if start_foot is None else start_foot, float)))
    with open(f"{prefix}_expected_torque.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["time_s", "force_N", "planar_servo1_Nm", "planar_servo2_Nm", "planar_roll_Nm",
                    "sway_servo1_Nm", "sway_servo2_Nm", "sway_roll_Nm"])
        for t in ts:
            Fn = hf(t)
            row = [f"{clean(t):.4f}", f"{Fn:.4f}"]
            for setname, ev in evs.items():
                d1, d2 = periodic(ev["d1"], tau(t)), periodic(ev["d2"], tau(t))
                r = periodic(ev["d3"], tau(t)) if setname == "sway" else 0.0
                th = th0 + np.radians([S1 * d1, S2 * d2])
                phi = ROLL_SIGN * np.radians(r)                 # right-hand roll about +X
                tq = static_torque_kgfcm(leg, th, Fn / 9.80665 * np.cos(phi)) * 0.0980665     # in-plane part, world angles
                P = roll_foot(*leg.fk(*th)["F"], phi)
                m_roll = -(P[2] - ROLL_Z) * Fn / 1000.0          # right-hand moment about +X of the upward force
                row += [f"{S1 * tq[0]:.4f}", f"{S2 * tq[1]:.4f}", f"{ROLL_SIGN * m_roll:.4f}"]
            w.writerow(row)
    return T


def foot_load_test(prefix, newtons=10.0, T=1.0, dt=0.05):
    """P3-3 c: all three motors held at the start pose (all-zero table, T s) with a constant upward force on F.
    Writes <prefix>_hold_zero.csv and returns the static torques (N*m) the load puts on each motor, in that motor's
    positive direction (servo 1, servo 2, roll). The motor holds the opposite. Vertical load: independent of FOOT_R."""
    ts = np.arange(0, T + 1e-9, dt)
    with open(f"{prefix}_hold_zero.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\r\n")
        for t in ts:
            w.writerow([f"{clean(t):.4f}", "0.0000"])
    leg = Leg()
    th = np.array(leg.ik(np.array(START_FOOT, float)))
    t = static_torque_kgfcm(leg, th, newtons / 9.80665) * 9.80665 / 100          # J^T R, world angles, N*m
    F = leg.fk(*th)["F"]
    m_roll = -(FOOT_Z - ROLL_Z) * newtons / 1000.0        # right-hand moment about +X of an upward force at F
    return T, np.array([S1 * t[0], S2 * t[1], ROLL_SIGN * m_roll]), F


def clean(x, nd=4):
    return round(float(x), nd) + 0.0           # +0.0 turns -0.0 into 0.0


def write_tables(leg, xc, depth, stride, lift, duty, period, cycles, samples, prefix, header=False, sway=0.0, k0=0):
    """k0: roll the path so that sample k0 of the D path (0 = touchdown) is the first table row (the start pose)."""
    path = np.roll(d_path(leg, samples, xc, depth, stride, lift, duty), -k0, axis=0)
    ev = evaluate(leg, path, sway)
    rows = []
    for c in range(cycles):
        for k in range(samples):
            rows.append((c * period + k * period / samples, ev["d1"][k], ev["d2"][k], ev["d3"][k]))
    rows.append((cycles * period, ev["d1"][0], ev["d2"][0], ev["d3"][0]))
    names = ((1, "motor1"), (2, "motor2")) + (((3, "roll"),) if sway else ())
    for idx, name in names:
        with open(f"{prefix}_{name}_deg.csv", "w", newline="") as f:
            w = csv.writer(f, lineterminator="\r\n")
            if header:
                w.writerow(["time_s", "displacement_deg"])
            for r in rows:
                w.writerow([f"{clean(r[0]):.4f}", f"{clean(r[idx]):.4f}"])
    with open(f"{prefix}_foot_path.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["sample", "X_mm", "Y_mm", "motor1_deg", "motor2_deg", "min_mu_deg", "knee_deg", "Z_mm", "roll_deg"])
        for k in range(samples):
            w.writerow([k, f"{path[k,0]:.2f}", f"{path[k,1]:.2f}", f"{clean(ev['d1'][k],3):.3f}",
                        f"{clean(ev['d2'][k],3):.3f}", f"{ev['mu'][k].min():.1f}", f"{ev['knee'][k]:.1f}",
                        f"{FOOT_Z + (sway * np.sin(2 * np.pi * k / samples) if sway else 0.0):.2f}", f"{clean(ev['d3'][k],3):.3f}"])
    return path, ev


def check(leg):
    p = {k: np.array(v) for k, v in PINS.items()}
    print("pair   from pins   stated")
    for k, s in STATED.items():
        print(f"{k:5s} {np.linalg.norm(p[k[0]]-p[k[1]]):9.2f} {s:8.2f}")


def selftest(leg):
    f = leg.fk(*leg.th0)
    print("reference foot error:", np.linalg.norm(f["F"] - leg.F0))
    r = leg.ik(leg.F0)
    print("IK at reference pose vs reference angles (deg):", np.degrees(np.array(r) - leg.th0))
    rng = np.random.default_rng(1); worst = 0; n = 0
    for _ in range(2000):
        t = leg.th0 + np.radians(rng.uniform(-15, 15, 2))
        pose = leg.fk(*t)
        if pose is None:
            continue
        r = leg.ik(pose["F"])
        if r is None:
            continue
        worst = max(worst, np.degrees(abs(np.angle(np.exp(1j*(r[0]-t[0]))))), np.degrees(abs(np.angle(np.exp(1j*(r[1]-t[1]))))))
        n += 1
    print(f"round trip: {n} poses, worst angle error {worst:.2e} deg")
    # roll transform round trip
    rw = 0.0
    for _ in range(1000):
        phi = np.radians(rng.uniform(-30, 30)); x = rng.uniform(-120, 120); y = rng.uniform(-230, -150)
        r = roll_ik(roll_foot(x, y, phi))
        rw = max(rw, abs(r[0] - phi) * 57.29578, np.linalg.norm(r[1] - np.array([x, y])))
    print(f"roll round trip: worst error {rw:.2e} (deg or mm)")
    # combined path: FK of the solved joints, then the roll, must land on the requested world target
    n3 = 80
    path3 = d_path(leg, n3, float(leg.F0[0] - leg.H[0]) - 57.5, float(leg.H[1] - leg.F0[1]), 115, 25, 0.75)
    e3 = evaluate(leg, path3, 30.0)
    w3 = 0.0
    for k in range(n3):
        pose = leg.fk(*e3["th"][k])
        got = roll_foot(pose["F"][0], pose["F"][1], e3["phi"][k])
        want = np.array([path3[k, 0], path3[k, 1], FOOT_Z + 30.0 * np.sin(2 * np.pi * k / n3)])
        w3 = max(w3, np.linalg.norm(got - want))
    print(f"3-DOF path check (sway 30 mm): worst foot error {w3:.2e} mm")
    # round foot (B-P3-15): vertical loads must not depend on its radius; horizontal loads must act foot_r below F
    wv = wh = 0.0
    for t in evaluate(leg, gait_path(leg, 40)[0])["th"]:
        wv = max(wv, np.abs(static_torque_kgfcm(leg, t, 1.0, foot_r=0.0) - static_torque_kgfcm(leg, t, 1.0, foot_r=9.0)).max())
        p0 = leg.fk(*t); arm = rot(np.array([0.0, -FOOT_R]), -ang(p0["F"] - p0["K"]))     # contact point, tibia frame
        for k in range(2):                                        # the same point tracked directly, central difference
            q = [leg.fk(*(t + s * 1e-5 * np.eye(2)[k])) for s in (1, -1)]
            c = [p["F"] + rot(arm, ang(p["F"] - p["K"])) for p in q]
            wh = max(wh, abs((c[0] - c[1])[0] / 2e-5 / 10.0 - static_torque_kgfcm(leg, t, 0.0, 1.0)[k]))
    print(f"round foot: vertical load, foot_r 0 against 9: worst torque difference {wv:.1e} kgf*cm per kgf; "
          f"horizontal load against the tracked contact point: {wh:.1e}")
    if wv > 1e-9 or wh > 1e-4:
        raise SystemExit("round foot check FAILED")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--softstart", action="store_true",
                    help="write soft-start gait, roll and force tables (1 s ease-in, no velocity step at t = 0)")
    ap.add_argument("--p2force", type=float, default=None, metavar="KGF",
                    help="write the P2 foot-force table (kgf per foot in stance) and the expected static torques")
    ap.add_argument("--poses", action="store_true",
                    help="write interference-inspection tables: 12 poses (4 gait poses x roll -20, 0, +20 deg), each held for 1 s")
    ap.add_argument("--footload", type=float, default=None, metavar="N",
                    help="P3-3 c: write an all-zero hold table and print the static motor torques for N newtons up at F")
    ap.add_argument("--signtest", action="store_true",
                    help="write a staged +10 deg test of the roll, servo 1 and servo 2 directions, plus the expected foot positions")
    ap.add_argument("--lift", type=float, default=None, help=f"foot lift (mm); default {GAIT['lift']:g}")
    ap.add_argument("--duty", type=float, default=None,
                    help=f"share of the cycle on the ground; default {GAIT['duty']:g} (the decided crawl), 0.5 in the stride search")
    ap.add_argument("--period", type=float, default=None,
                    help=f"cycle time (s); default {GAIT['period']:g}, 1.0 in the stride search")
    ap.add_argument("--cycles", type=int, default=None, help="cycles in the run; default 2 for the test tables, 3 for gait tables")
    ap.add_argument("--start-phase", choices=("mid", "touchdown"), default=None,
                    help=f"where the start foot sits in the gait; default {START_PHASE!r} (START_FOOT is mid-stance)")
    ap.add_argument("--loads", type=float, nargs="+", default=None, metavar="KGF",
                    help=f"--softstart foot-force tables, kgf per foot in stance; default {' '.join(f'{x:g}' for x in FOOT_LOADS_KGF)}")
    ap.add_argument("--roll-deg", type=float, default=20.0, help="--poses: roll angle visited each side (deg)")
    ap.add_argument("--ease", type=float, default=1.0, help="--softstart: ease-in time (s)")
    ap.add_argument("--crawl-load", choices=("FL", "FR", "RL", "RR"), default=None,
                    help="--softstart: foot force follows this foot's load in the crawl (crawl_stability.py) instead of --loads")
    ap.add_argument("--mass", type=float, default=4.5, help="--crawl-load: robot mass (kg)")
    ap.add_argument("--samples", type=int, default=50)
    ap.add_argument("--max-range", type=float, default=60.0, help="max total travel per servo (deg)")
    ap.add_argument("--mu-min", type=float, default=30.0, help="min joint transmission angle (deg)")
    ap.add_argument("--stride", type=float, default=None,
                    help=f"stance stroke (mm). Test tables: default {GAIT['stride']:g}. Gait tables: a fixed stride makes the path "
                         "START at the start foot, so t = 0 needs no re-posing; without it the longest stride is searched")
    ap.add_argument("--start-foot", type=float, nargs=2, default=None, metavar=("X", "Y"),
                    help="start the path at this foot position (leg frame mm) instead of START_FOOT")
    ap.add_argument("--sway", type=float, default=0.0,
                    help="lateral foot sway amplitude (mm, one sine per cycle); adds a roll table (<prefix>_roll_deg.csv)")
    ap.add_argument("--load-kgf", type=float, default=None,
                    help="vertical foot load (kgf) during stance; prints static servo torques along the path")
    ap.add_argument("--header", action="store_true", help="write a header row in the motor CSVs")
    ap.add_argument("--prefix", default="gait")
    a = ap.parse_args()
    leg = Leg()
    kw = dict(stride=a.stride, lift=a.lift, duty=a.duty, period=a.period, start_foot=a.start_foot, start_phase=a.start_phase)
    cyc = dict(cycles=a.cycles) if a.cycles is not None else {}
    if a.check:
        check(leg); raise SystemExit
    if a.selftest:
        selftest(leg); raise SystemExit
    if a.softstart:
        hist = None
        if a.crawl_load:
            import crawl_stability as CS
            r = CS.run(PINS["H"][1] - START_FOOT[1], START_FOOT[0] - PINS["H"][0] + (a.stride or GAIT["stride"]) / 2, a.duty or GAIT["duty"],
                       a.stride or GAIT["stride"], sway=a.sway or 25.0, mass=a.mass)
            hist = (a.crawl_load, r["load"][a.crawl_load])
            print(f"force follows the crawl load of foot {a.crawl_load} (crawl_stability, {a.mass:g} kg, sway {a.sway or 25.0:g} mm): "
                  f"peak {hist[1].max():.2f} kgf")
        T = softstart_tables(a.prefix, ease=a.ease, loads=a.loads, sway=a.sway or 30.0, history=hist, **kw, **cyc)
        print(f"soft-start tables written with prefix {a.prefix}; run the study for {T:.2f} s")
        raise SystemExit
    if a.p2force is not None:
        pk = foot_force_tables(a.prefix, a.p2force, sway=a.sway or 30.0, **kw, **cyc)
        print(f"P2 tables written with prefix {a.prefix} for {a.p2force:.2f} kgf per foot ({a.p2force*9.80665:.1f} N)")
        for name, v in pk.items():
            print(f"  {name:6s} peak static torque (foot force only), N*m: servo 1 {v[0]:.3f}, servo 2 {v[1]:.3f}, roll {v[2]:.3f}"
                  f"   (kgf*cm: {v[0]/0.0980665:.1f}, {v[1]/0.0980665:.1f}, {v[2]/0.0980665:.1f})")
        raise SystemExit
    if a.poses:
        T, sched = pose_hold_tables(a.prefix, roll_deg=a.roll_deg, **kw)
        print(f"pose tables written with prefix {a.prefix}; run the study for {T:.1f} s")
        for (i, label, tt, h0, h1, d1, d2, r) in sched:
            print(f"  pose {i:2d} {label:16s} hold {h0:5.2f}-{h1:5.2f} s  servo1 {d1:+6.2f}  servo2 {d2:+6.2f}  roll {r:+5.1f}")
        raise SystemExit
    if a.footload is not None:
        T, tq, F = foot_load_test(a.prefix, a.footload)
        print(f"hold table written: {a.prefix}_hold_zero.csv (all three motors); run the study for {T:.1f} s")
        print(f"  force {a.footload:g} N upward (+Y) at F = ({F[0]:.2f}, {F[1]:.2f}, {FOOT_Z:.2f}) model frame, roll 0, gravity off")
        for name, v in zip(("servo 1", "servo 2", "roll"), tq):
            print(f"  {name:7s} load torque {v:+.4f} N*m ({v / 0.0980665:+.2f} kgf*cm) in the motor's + direction; the motor holds {-v:+.4f}")
        raise SystemExit
    if a.signtest:
        T, out = sign_test(a.prefix)
        print(f"sign test written with prefix {a.prefix}; run the study for {T:.1f} s")
        for name, t, P3 in out:
            print(f"  {name:7s} +10 deg held at t = {t:.2f} s: expected foot (X, Y, Z) = {P3[0]:.2f}, {P3[1]:.2f}, {P3[2]:.2f}")
        raise SystemExit
    lift = GAIT["lift"] if a.lift is None else a.lift
    k0 = 0
    if a.stride is not None:
        duty = GAIT["duty"] if a.duty is None else a.duty
        period = GAIT["period"] if a.period is None else a.period
        stride = a.stride
        _, depth, xc, ph0 = gait_path(leg, a.samples, stride, lift, duty, a.start_foot, a.start_phase)
        k0 = int(round(ph0 * a.samples))
        ev = evaluate(leg, d_path(leg, 60, xc, depth, stride, lift, duty), a.sway)
        if ev is None:
            raise SystemExit("this stride is not reachable from the start foot")
    else:
        duty = 0.5 if a.duty is None else a.duty
        period = 1.0 if a.period is None else a.period
        b = search(leg, lift, duty, a.mu_min, 30.0, 150.0, a.max_range)
        if b is None:
            raise SystemExit("no feasible D path with these limits")
        stride, xc, depth, ev = b
    print(f"best stride {stride:.0f} mm  (stance centre {xc:+.0f} mm from hip, {depth:.0f} mm below hip, lift {lift:.0f} mm)")
    print(f"stride / femur = {stride / leg.Lf:.2f}")
    print(f"servo travel: motor1 {ev['range1']:.1f} deg, motor2 {ev['range2']:.1f} deg;  "
          f"min joint angle {ev['mu'].min():.0f} deg, max {ev['mu'].max():.0f} deg;  knee {ev['knee'].min():.0f}-{ev['knee'].max():.0f} deg")
    if a.sway:
        print(f"roll travel: {ev['d3'].min():+.1f} to {ev['d3'].max():+.1f} deg for a lateral foot sway of +/-{a.sway:.0f} mm")
    path, _ = write_tables(leg, xc, depth, stride, lift, duty, period, 3 if a.cycles is None else a.cycles, a.samples,
                           a.prefix, a.header, a.sway, k0)
    print(f"start pose: foot at X={path[0,0]:.1f}, Y={path[0,1]:.1f}, Z={FOOT_Z}")
    print(f"body speed at {1/period:.2f} cycles/s: {stride / (duty * period) / 1000:.3f} m/s")
    if a.load_kgf is not None:
        ns = int(round(duty * len(ev["th"])))
        tq = np.array([static_torque_kgfcm(leg, t, a.load_kgf) for t in ev["th"][:ns]])
        pk = np.abs(tq).max(0); rms = np.sqrt((tq**2).mean(0))
        print(f"static torque in stance at {a.load_kgf:.2f} kgf per foot: servo 1 peak {pk[0]:.1f} / rms {rms[0]:.1f} kgf*cm; "
              f"servo 2 peak {pk[1]:.1f} / rms {rms[1]:.1f} kgf*cm")
