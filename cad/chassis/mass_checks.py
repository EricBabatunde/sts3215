"""Masses and centre of mass, crawl rerun, ground clearance and LiDAR view (brief 7.6 to 7.8, 5.3).

Stages: mass, crawl (reads the result of mass), ground, lidar. Each works with whatever chassis parts exist.
Masses: PLA 1.24 and steel 7.85 g/cm3 solid [assumed]; TPU sole as build_leg (1.15 [datasheet]); brass 8.4 [assumed];
bearings at catalogue mass [datasheet]: 623 1.5, 61705 7.9, 625 5.0 g; each servo 55 g [datasheet] at the centroid of its
solids (case, horns, shaft, connectors, its own screws); placeholders at MASS_G; fasteners by volume x RHO.
"""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from lib.common import ROOT
from leg import leg_interface as L, limb as M, lf_hardware as H
from leg.build_leg import RHO as RHO_LEG, RHO_PLA
from chassis import robot as B, robot_interface as R
from chassis.build_chassis import OUT, say, save

SERVO_G = 55.0
BEARING_G = {**H.MASS_G, "BR-01": 5.0}
RHO_MAT = {**H.RHO, **RHO_LEG, "aluminium": 2.70e-3}
DESIGN_G = 4500.0
BUDGET = {"4 limbs (hub, 2 kitted servos, leg)": 1510.0, "2 roll servo assemblies + frame": 547.0,
          "electronics + battery": 1000.0}                   # blueprint 5.6 (rev4 CAD; its chassis row holds the roll mounts and servos)


def mass_of(b):
    """(grams, centroid in the body's own frame) of one body that is not part of a servo."""
    v = b.base.Volume(); c = np.array(b.base.Center().toTuple())
    m = b.mod
    g = BEARING_G.get(m.PN) or getattr(m, "MASS_G", None) or v * (getattr(m, "RHO", None) or RHO_MAT.get(m.MAT, RHO_PLA))
    return g, c


_MASS = {}


def lumps():
    """[(group, item, grams, centroid in the robot frame at the start pose)]; each servo is one lump of 55 g."""
    mv = {l: B.motion(l, B.start_pose()) for l in B.LIMBS}
    out, servo = [], {}
    for b in B.all_bodies():
        T = b.p if b.group == "FIXED" else mv[b.limb][b.group] @ b.p
        k = id(b.geo), b.mod.PN, b.mod.NAME
        if k not in _MASS:
            _MASS[k] = mass_of(b)
        g, c = _MASS[k]
        c = T[:3, :3] @ c + T[:3, 3]
        grp = dict(limb=f"limb {b.limb}", roll=f"roll {b.name[0]}").get(b.kind, b.kind)
        s = re.match(r"(.*?)-ST-\d\d", b.name)
        if s:
            v = b.base.Volume()
            e = servo.setdefault((grp, s.group(1)), [0.0, np.zeros(3)])
            e[0] += v; e[1] += v * c
        else:
            fast = b.mod.PN[:2] in ("CF", "LF", "MK", "MH") and "steel" in b.mod.MAT or b.mod.PN == "CF-03"
            out.append((grp, "fasteners" if fast else f"{b.mod.PN}_{b.mod.NAME}", g, c))
    for (grp, tag), (v, s) in servo.items():
        out.append((grp, "STS3215 servo", SERVO_G, s / v))
    return out, len(servo)


def total(rows):
    m = sum(r[2] for r in rows)
    return m, (sum(r[2] * r[3] for r in rows) / m if m else np.zeros(3))


def stage_mass(_):
    rows, ns = lumps()
    ok = say(ns == 12, f"{ns} servos at {SERVO_G:g} g")
    order = ["limb RF", "limb LF", "limb RR", "limb LR", "roll R", "roll L", "frame", "electronics", "battery", "covers"]
    print(f"     {'group':14s} {'g':>8s} {'X':>8s} {'Y':>8s} {'Z':>8s}")
    G = {}
    for g in order:
        r = [x for x in rows if x[0] == g]
        m, c = total(r)
        G[g] = [m, *c]
        print(f"     {g:14s} {m:8.1f} {c[0]:8.2f} {c[1]:8.2f} {c[2]:8.2f}" if r else f"     {g:14s} {'none yet':>8s}")
    sums = {"4 limbs (hub, 2 kitted servos, leg)": sum(G[g][0] for g in order[:4]), "2 roll servo assemblies + frame": G["roll R"][0] + G["roll L"][0] + G["frame"][0],
            "electronics + battery": G["electronics"][0] + G["battery"][0], "covers": G["covers"][0]}
    for k, v in sums.items():
        w = BUDGET.get(k)
        print(f"     {k:38s} {v:7.1f} g" + (f"   blueprint 5.6: {w:.0f} g, {v - w:+.0f}" if w else "   blueprint 5.6: part of the 1440 g left"))
    items = {}
    for g, n, m, c in rows:
        e = items.setdefault((g, n), [0, 0.0]); e[0] += 1; e[1] += m
    for g in ("frame", "electronics", "battery", "covers"):
        for (gg, n), (k, m) in sorted(items.items(), key=lambda t: -t[1][1]):
            if gg == g:
                print(f"       {g:12s} {k:3d} x {n:36s} {m:7.1f} g")
    m, c = total(rows)
    d = lambda c: (c[0] - R.HIP_MID_X, c[2])
    left = DESIGN_G - m
    print(f"     total {m:.1f} g; left of {DESIGN_G:g} g for hose, nozzle, valve, wiring and what is not modelled: {left:.1f} g")
    print(f"     centre of mass X {c[0]:.2f}, Y {c[1]:.2f}, Z {c[2]:.2f} (robot frame, start pose)")
    print(f"     offset from the hips' midpoint (X {R.HIP_MID_X}, Z 0): {d(c)[0]:+.2f} fore-aft, {d(c)[1]:+.2f} sideways; from X 0: {c[0]:+.2f}; "
          f"{c[1] - R.GROUND_Y:.1f} above the ground   (P3-4 gate: 10 mm, Eric decides)")
    res = []
    for n, r in R.RESERVES.items():
        b = r["box"]; rc = np.array([(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2])
        mr, cr = total([("", "", m, c), ("", "", r["mass"], rc)])
        res.append((n, r["mass"], rc))
        if r["mass"]:
            print(f"     reserve {n:26s} {r['mass']:6.0f} g [assumed] would move it to X {cr[0]:.2f}, Z {cr[2]:.2f} ({d(cr)[0]:+.2f} / {d(cr)[1]:+.2f})")
    mr, cr = total([("", "", m, c)] + [("", n, g, rc) for n, g, rc in res if g])
    print(f"     with all reserves: {mr:.1f} g, X {cr[0]:.2f}, Y {cr[1]:.2f}, Z {cr[2]:.2f} ({d(cr)[0]:+.2f} / {d(cr)[1]:+.2f})")
    save("mass", dict(groups=G, sums=sums, budget=BUDGET, items=[[*k, *v] for k, v in items.items()], total_g=m, com=c.tolist(), left_g=left,
                      offset_hips=d(c), reserves=[[n, g, rc.tolist()] for n, g, rc in res], total_with_reserves_g=mr, com_with_reserves=cr.tolist(), ok=ok))
    return ok


# ---- crawl ---------------------------------------------------------------------------------------------------
def crawl_case(CS, com_x, com_y, mass, start, sway=25.0):
    r = CS.run(240.0, start, 0.8, 115.0, com_x=com_x, com_y=com_y, sway=sway, mass=mass)
    if r is None:
        return None
    z = CS.side_load(r, 0.0, 240.0, CS.L.FOOT_R)["Z"]
    return dict(margin=r["margin"], load=r["max_load"], s1=[float(r["peak"][0]), float(r["rms"][0])], s2=[float(r["peak"][1]), float(r["rms"][1])],
                roll=[float(z[0]), float(z[1])], joint=float(r["joint"]), start=start, com_x=com_x, com_y=com_y, mass=mass,
                feet={k: float(v.max()) for k, v in r["load"].items()})


def stage_crawl(_):
    """crawl_stability.py with the new hips (+-107.8 about their midpoint) and the centre of mass of the mass stage."""
    p = os.path.join(OUT, "checks", "mass.json")
    if not os.path.exists(p):
        return say(False, "run --stage mass first")
    D = json.load(open(p))
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import crawl_stability as CS
    half = (R.HIP_X[0] - R.HIP_X[1]) / 2
    CS.HIP_X.update(F=half, R=-half)
    cx, cy, m = D["com"][0] - R.HIP_MID_X, D["com"][2], D["total_g"] / 1000
    rx, ry, mr = D["com_with_reserves"][0] - R.HIP_MID_X, D["com_with_reserves"][2], D["total_with_reserves_g"] / 1000
    centred = 57.5 + cx                                   # stance runs start .. start - 115: its middle is start - 57.5 ahead of the hips
    cases = [("decided start 67.5, 4.5 kg", cx, cy, 4.5, 67.5), (f"decided start 67.5, {m:.2f} kg as modelled", cx, cy, m, 67.5),
             (f"start {centred:.1f} centres the footprint, 4.5 kg", cx, cy, 4.5, centred), (f"start {centred:.1f}, {m:.2f} kg", cx, cy, m, centred),
             ("start 67.5, 4.5 kg, no sway", cx, cy, 4.5, 67.5, 0.0), (f"with the reserves, {mr:.2f} kg, start 67.5", rx, ry, mr, 67.5),
             (f"with the reserves, {mr:.2f} kg, start {57.5 + rx:.1f}", rx, ry, mr, 57.5 + rx)]
    cases += [(f"start 67.5, 4.5 kg, centre of mass {e:+g} mm fore-aft", cx + e, cy, 4.5, 67.5) for e in (-10, -5, 5, 10, 15)]
    print(f"     hips +-{half:.2f} about X {R.HIP_MID_X}; centre of mass {cx:+.2f} fore-aft, {cy:+.2f} sideways of their midpoint; sway 25 ideal [model]")
    print(f"     {'case':60s} {'margin':>7s} {'foot':>6s}  {'servo 1':>12s} {'servo 2':>12s} {'roll':>12s}")
    out, ok = {}, True
    for n, *a in cases:
        r = crawl_case(CS, *a)
        out[n] = r
        if r is None:
            print(f"     {n:60s} out of the leg's reach"); continue
        f = lambda q: f"{q[0]:5.1f} / {q[1]:4.1f}"
        print(f"     {n:60s} {r['margin']:7.1f} {r['load']:6.2f}  {f(r['s1']):>12s} {f(r['s2']):>12s} {f(r['roll']):>12s}")
    base = out[cases[0][0]]
    lim = all(q[0] <= 24 and q[1] <= 10 for q in (base["s1"], base["s2"], base["roll"]))
    ok &= say(base["margin"] >= 15.0, f"margin {base['margin']:.1f} mm at 4.5 kg and the decided start (at least 15, blueprint P4)")
    ok &= say(lim, "servo limits 24 peak / 10 rms kgf*cm at 4.5 kg")
    cmd = [sys.executable, os.path.join(ROOT, "scripts", "crawl_stability.py"), "--sway", "25", f"--hip-front={half:.2f}", f"--hip-rear={-half:.2f}",
           f"--com-x={cx:.2f}", f"--com-y={cy:.2f}", "--mass", "4.5"]
    txt = subprocess.run(cmd, capture_output=True, text=True).stdout
    print("     the same from the command line: python scripts/crawl_stability.py " + " ".join(cmd[2:]) + "\n" + "\n".join("       " + l for l in txt.splitlines()[:3]))
    save("crawl", dict(com_x=cx, com_y=cy, mass_kg=m, hips=half, centred_start=centred, cases=out, command=" ".join(cmd[2:]), ok=ok))
    return ok


def stage_legmodel(_):
    """leg_model --check / --selftest pass, and crawl_stability without the new options prints what it did before them."""
    sc = lambda *a: [sys.executable, os.path.join(ROOT, "scripts", a[0])] + list(a[1:])
    ps = [subprocess.Popen(c, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
          for c in (sc("leg_model.py", "--check"), sc("leg_model.py", "--selftest"), sc("crawl_stability.py", "--sway", "25"))]
    t = [p.communicate()[0] for p in ps]
    d = [abs(float(a) - float(b)) for a, b in re.findall(r"^[HCAQPBKF]{2}\s+([\d.]+)\s+([\d.]+)\s*$", t[0], re.M)]
    ok = say(ps[0].returncode == 0 and d and max(d) <= 0.02, f"leg_model.py --check: {len(d)} lengths, largest difference {max(d, default=9):.3f} mm")
    e = [float(x) for x in re.findall(r"worst (?:angle |foot )?error ([\d.e+-]+)", t[1])]
    ok &= say(ps[1].returncode == 0 and e and max(e) < 1e-9, f"leg_model.py --selftest: worst round trip errors {e}")
    want = ["worst stability margin 19.6 mm; largest foot load 2.36 kgf",
            "servo 1 peak 10.1 / rms 5.3 kgf*cm; servo 2 peak 9.7 / rms 5.2 kgf*cm"]
    return ok & say(t[2].splitlines()[:2] == want, "crawl_stability.py --sway 25 with default hips: as in the handover (19.6 mm, 10.1 / 5.3, 9.7 / 5.2)")


# ---- ground and LiDAR -------------------------------------------------------------------------------------------
def stage_ground(_):
    """lowest point of every body but the feet at the start pose, above the ground plane Y -231."""
    mv = {l: B.motion(l, B.start_pose()) for l in B.LIMBS}
    low = {}
    for b in B.all_bodies():
        T = b.p if b.group == "FIXED" else mv[b.limb][b.group] @ b.p
        low[b.name] = (float(B.aabb(b.geo, T)[0][1]), b.kind, b.limb)
    feet = {n: y for n, (y, *_ ) in low.items() if "LG-08" in n}
    ok = say(len(feet) == 4 and max(abs(y - R.GROUND_Y) for y in feet.values()) < 0.1, f"4 feet on the ground, lowest points {[round(y, 2) for y in feet.values()]}")
    legs = min((v[0], n) for n, v in low.items() if v[1] == "limb" and "LG-08" not in n)
    body = sorted((v[0], n) for n, v in low.items() if v[1] != "limb")[:6]
    hub = min((v[0], n) for n, v in low.items() if "MH-01" in n)
    print(f"     lowest leg part except the sole: {legs[1]} {legs[0] - R.GROUND_Y:.1f} mm above the ground")
    print(f"     lowest hub: {hub[0] - R.GROUND_Y:.1f} mm")
    for y, n in body:
        print(f"     body: {n:44s} {y - R.GROUND_Y:6.1f} mm above the ground (Y {y:.2f})")
    ok &= say(body[0][0] > R.GROUND_Y and legs[0] > R.GROUND_Y, f"ground clearance under the body {body[0][0] - R.GROUND_Y:.1f} mm (blueprint 5.2: 193.25 for rev4's chassis)")
    save("ground", dict(body=[[n, y - R.GROUND_Y] for y, n in body], leg=[legs[1], legs[0] - R.GROUND_Y], hub=hub[0] - R.GROUND_Y, ok=ok))
    return ok


def stage_lidar(_):
    """highest point of everything but the LiDAR: chassis, reserves, and the limbs over all poses at roll -20..20."""
    try:
        from chassis import electronics as EL
    except ImportError:
        EL = None
    scan = getattr(EL, "SCAN_Y", None)
    tops = [(float(B.aabb(b.geo, b.p)[1][1]), b.name, "") for b in B.chassis_bodies() + B.roll_side("R") + B.roll_side("L") if "LIDAR_C1" not in b.name and "RPLIDAR" not in b.name]
    res = [(v["box"][3], n + " (reserve)", "") for n, v in R.RESERVES.items()]
    from scipy.spatial import ConvexHull
    P = M.poses() + [("start", B.start_pose())]
    limb = []
    for l in B.LIMBS:
        bodies = [(b, b.geo.v[ConvexHull(b.geo.v).vertices]) for b in B.limb_bodies(l)]
        best = (-1e9, "", "")
        for a in range(-20, 21, 5):
            for n, p in P:
                mv = B.motion(l, p, a)
                for b, v in bodies:
                    T = mv[b.group] @ b.p
                    y = float((v @ T[1, :3]).max() + T[1, 3])
                    if y > best[0]:
                        best = (y, b.name, f"{n}, roll {'outboard' if (a < 0) == (l[0] == 'R') and a else 'inboard' if a else '0'} {abs(a)}")
        limb.append(best)
    allt = sorted(tops + res + limb, key=lambda t: -t[0])
    for y, n, w in sorted(limb, key=lambda t: -t[0]):
        print(f"     highest limb point {y:6.2f}  {n}  {w}")
    for y, n, w in sorted(tops + res, key=lambda t: -t[0])[:6]:
        print(f"     highest body point {y:6.2f}  {n}")
    top, real = allt[0], max(tops + limb)
    print(f"     lowest scan plane that sees 360 deg: Y {real[0]:.2f} over what is modelled ({real[1]}), Y {top[0]:.2f} with the reserves ({top[1]}); "
          f"{top[0] - R.GROUND_Y:.0f} mm above the ground")
    ok = True
    if scan is not None:
        ok = say(scan > top[0], f"LiDAR scan plane at Y {scan:.2f}: {scan - real[0]:.2f} above everything modelled, {scan - top[0]:.2f} above the reserves")
    else:
        print("     no LiDAR placed yet")
    save("lidar", dict(scan=scan, lowest_modelled=real, lowest_with_reserves=top, limbs=limb, bodies=sorted(tops + res, key=lambda t: -t[0])[:12], ok=ok))
    return ok


RUN = dict(mass=stage_mass, crawl=lambda v: stage_mass(v) and stage_crawl(v), ground=stage_ground, lidar=stage_lidar, legmodel=stage_legmodel)
STAGES = ["crawl", "ground", "lidar", "legmodel"]                       # crawl runs mass first
