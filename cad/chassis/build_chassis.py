"""Chassis build and checks (brief section 7), one stage per process.

  python cad/chassis/build_chassis.py --stage S       S = one of STAGES, e.g. static, sweep:RF, roll:LR, parts:frame
  python cad/chassis/build_chassis.py [-j 3]          every stage, j at a time (never more than 2 sweeps at once: robot.sweep_slot)
Results: out/10_chassis/checks/*.json, parts: out/10_chassis/<PN>_<NAME>.step. Numbers come from robot_interface.py.
Stage runners live in RUN; other files add theirs with `RUN["name"] = function(variant) -> bool` (see EXTRA).
"""
import importlib, json, os, subprocess, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from lib.common import ROOT, export_part
from verify import verify_part
from chassis import robot_interface as R

OUT = os.path.join(ROOT, "out", "10_chassis")
LIMBS = ("RF", "LF", "RR", "LR")
ANALYTIC = {"PLANE", "CYLINDER", "CONE", "TORUS"}
RHO_PLA = 1.24e-3                                    # g/mm3, solid PLA [assumed]
EXTRA = ("rear_checks", "mass_checks", "assembly")   # modules that register more stages in RUN, if they exist
STAGES = ["iface", "keepout", "parts:frame", "parts:electronics", "parts:covers", "static",
          *[f"sweep:{l}" for l in LIMBS], *[f"roll:{l}" for l in LIMBS], "legs"]
label = lambda m: f"{m.PN}_{m.NAME}"


def save(stage, data):
    p = os.path.join(OUT, "checks", stage.replace(":", "_") + ".json")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(data, open(p, "w"), indent=1, default=lambda o: float(o) if hasattr(o, "__float__") else str(o))


def say(good, text):
    print(f"{'ok  ' if good else 'FAIL'} {text}", flush=True)
    return bool(good)


# ---- stages -----------------------------------------------------------------------------------------------
def stage_iface(_):
    a = R.check()
    from chassis.robot import KEEPOUT
    return a and (not os.path.exists(KEEPOUT) or R.check_sweep())


def stage_keepout(_):
    import numpy as np
    from chassis import robot as B
    m = {}
    for l in ("RF", "RR"):                           # the left limbs are their mirror images to 0.0000 mm (out/09_left)
        m.update({f"{l}_{k}": v for k, v in B.keepout_map(l).items()})
    os.makedirs(os.path.dirname(B.KEEPOUT), exist_ok=True)
    np.savez_compressed(B.KEEPOUT, **m)
    return say(True, f"keep-out map {os.path.relpath(os.path.abspath(B.KEEPOUT), ROOT)}, {os.path.getsize(B.KEEPOUT) / 1e3:.0f} kB")


def check_part(m, printed):
    """brief 7.1: re-import; one valid solid, AP214, name, colour; printed parts also analytic faces and print size."""
    from leg.build_leg import exact_box
    s = m.build()
    s = s.val() if isinstance(s, cq.Workplane) else s
    path = export_part(s, label(m), m.MAT, os.path.join(OUT, label(m) + ".step"))
    errs, nf, _ = verify_part(path, label(m), m.MAT, s)
    b = exact_box(s); size = (b.xlen, b.ylen, b.zlen)
    if printed:
        if set(nf) - ANALYTIC:
            errs.append(f"non-analytic faces {nf}")
        if max(size) > R.PRINT_MAX + 1e-6:
            errs.append(f"longer than {R.PRINT_MAX:g}")
    mass = getattr(m, "MASS_G", None) or s.Volume() * getattr(m, "RHO", RHO_PLA)
    say(not errs, f"{label(m):34s} V={s.Volume():9.1f} mm3 m={mass:6.1f} g size={size[0]:.2f} x {size[1]:.2f} x {size[2]:.2f} faces={nf} {'; '.join(errs)}")
    return dict(part=label(m), volume=s.Volume(), mass_g=mass, size=size, faces=nf, errors=errs, ok=not errs)


def stage_parts(module):
    """every distinct part of one chassis module; PARTS in the module lists them, printed ones start CH- or CV-."""
    if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), module + ".py")):
        return say(True, f"{module}: not built yet")
    rows = [check_part(m, m.PN[:3] in ("CH-", "CV-")) for m in importlib.import_module("chassis." + module).PARTS]
    save("parts_" + module, rows)
    return all(r["ok"] for r in rows)


def stage_static(_):
    from chassis import robot as B
    bodies = B.all_bodies()
    n, clash, touch = B.static_check(bodies)
    ok = say(not clash, f"static, whole robot, start pose: {len(bodies)} bodies, {n} close pairs, {len(clash)} interferences {clash[:6]}")
    import re
    fam = {}
    base = lambda s: re.sub(r"-\d+$", "", re.sub(r"(^|-)(RF|LF|RR|LR|FRONT|REAR)(?=-|$)", "", s)).strip("-")
    for a, b in touch:
        fam.setdefault(" | ".join(sorted((base(a), base(b)))), []).append((a, b))
    print(f"     designed contacts: {len(touch)} pairs in {len(fam)} kinds")
    for k, v in sorted(fam.items()):
        print(f"       {len(v):3d} x {k}")
    save("static", dict(bodies=len(bodies), close_pairs=n, clashes=clash, contacts={k: len(v) for k, v in fam.items()}, ok=ok))
    return ok


def _pass(stage, limb, cases, leg, hub, note):
    from chassis import robot as B
    fixed = B.chassis_bodies()
    t = time.time()
    rows, clash, nb = B.pass_check(limb, cases, B.movers(limb, leg=leg, hub=hub), fixed)
    near = sorted(rows.items(), key=lambda kv: kv[1][0])
    ok = say(not clash, f"{limb} {note}: {len(cases)} cases against {len(fixed)} chassis bodies, {len(clash)} interferences, {nb} exact booleans, "
                        f"{time.time() - t:.0f} s {clash[:6]}")
    tight = [(k, v) for k, v in near if v[0] < R.CLEAR - 1e-3]
    ok &= say(not tight, f"{limb} {note}: every pair at least {R.CLEAR:g} apart {tight[:6]}")
    for (a, b), v in near[:6]:
        print(f"     {v[0]:7.3f} mm  {a}  |  {b}  at {v[1]}")
    save(f"{stage}_{limb}", dict(cases=len(cases), fixed=len(fixed), clashes=clash, rows=[[*k, *v] for k, v in near], ok=ok))
    return ok


def stage_sweep(limb):
    """brief 7.4: 60 gait and stand-up poses (and the start pose) at roll 0, leg bodies against the chassis."""
    from chassis import robot as B
    return _pass("sweep", limb, B.sweep_cases(limb), True, False, "sweep, roll 0")


def stage_roll(limb):
    """brief 7.5: roll -20..20 in 5 deg steps at the reference pose and the gait extremes: hub side, cable zones and leg."""
    from chassis import robot as B
    return _pass("roll", limb, B.roll_cases(limb), True, True, "roll +-20 deg")


def stage_legs(_):
    """extra: front leg against rear leg of one side, every pair of the 40 gait poses, both at the same inboard roll."""
    import numpy as np
    from chassis import robot as B
    P = [(n, p) for n, p in B.M.poses() if n.startswith("gait")]
    out, ok = [], True
    with B.sweep_slot():
        for roll in (0, 9, 20):                       # deg inboard: right-hand about +X on the right side
            side = []
            for l in ("RF", "RR"):
                bs = [b for b in B.movers(l, leg=True, hub=False) if b.mod.PN[:2] in ("LG", "LF")]
                side.append([(b, n, m[b.group] @ b.p) for n, m in ((n, B.motion(l, p, roll)) for n, p in P) for b in bs])
            bx = [[np.array(v) for v in zip(*(B.aabb(b.geo, t) for b, _, t in s))] for s in side]
            g = np.linalg.norm(np.maximum(0, np.maximum(bx[0][0][:, None] - bx[1][1][None], bx[1][0][None] - bx[0][1][:, None])), axis=2)
            best = (np.inf,)
            for k in np.argsort(g, axis=None):
                i, j = np.unravel_index(k, g.shape)
                if g[i, j] >= best[0]:
                    break
                a, c = side[0][i], side[1][j]
                d = B.mesh_distance(a[0], a[2], c[0], c[2])
                if d < best[0]:
                    best = (d, a[0].name, a[1], c[0].name, c[1])
            ok &= say(best[0] >= R.CLEAR, f"front against rear leg, {roll} deg inboard: at least {best[0]:.2f} mm, {best[1]} ({best[2]}) | {best[3]} ({best[4]})")
            out.append([roll, *best])
    save("legs", dict(rows=out, ok=ok))
    return ok


RUN = dict(legs=stage_legs, iface=stage_iface, keepout=stage_keepout, parts=stage_parts, static=stage_static, sweep=stage_sweep, roll=stage_roll)


def load_extra():
    for n in EXTRA:
        if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), n + ".py")):
            m = importlib.import_module("chassis." + n)
            RUN.update(m.RUN)
            STAGES.extend(s for s in m.STAGES if s not in STAGES)


def run(stage):
    k, _, v = stage.partition(":")
    return RUN[k](v)


def main():
    load_extra()
    arg = lambda f, d=None: sys.argv[sys.argv.index(f) + 1] if f in sys.argv else d
    if arg("--stage"):
        return run(arg("--stage"))
    from concurrent.futures import ThreadPoolExecutor
    if not subprocess.run([sys.executable, os.path.abspath(__file__), "--stage", "keepout"]).returncode == 0:
        return False

    def one(s):
        p = subprocess.run([sys.executable, os.path.abspath(__file__), "--stage", s], capture_output=True, text=True)
        print(f"---- {s}\n{p.stdout}" + (p.stderr[-2000:] if p.returncode and p.stderr else ""), flush=True)
        flags.extend(l for l in p.stdout.splitlines() if l.startswith("FLAG"))
        return p.returncode == 0
    flags = []
    with ThreadPoolExecutor(int(arg("-j", 3))) as ex:
        res = dict(zip([s for s in STAGES if s != "keepout"], ex.map(one, [s for s in STAGES if s != "keepout"])))
    bad = [k for k, v in res.items() if not v]
    print("FAILED: " + ", ".join(bad) if bad else "ALL PASS, EXCEPT THE FLAGGED FAILURES BELOW" if flags else "ALL PASS")
    print("\n".join(flags))
    return all(res.values())


if __name__ == "__main__":
    sys.modules.setdefault("chassis.build_chassis", sys.modules["__main__"])
    sys.exit(0 if main() else 1)
