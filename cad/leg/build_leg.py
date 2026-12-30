"""Build the right front limb: parts -> STEP -> checks -> assemblies -> static / sweep / roll checks -> renders.

  python cad/leg/build_leg.py [-j 4]          everything, 4 stages at a time, then LEG_LOG.md
  python cad/leg/build_leg.py --stage S       one stage (STAGES below), e.g. limb:LG-04
  python cad/leg/build_leg.py --only LG-01    one part (its checks and its picture)
Outputs in out/07_leg/ (results in checks/*.json). Needs cadquery, shapely, python-fcl, matplotlib. Every number comes from cad/leg/leg_interface.py.
"""
import importlib, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from lib.common import export_part, write_assy, color, ROOT
from verify import verify_part
from leg import leg_interface as L

OUT = os.path.join(ROOT, "out", "07_leg")
PARTS = ["lg01_knee_crank", "lg02_short_link", "lg03_rocker", "lg04_long_link", "lg04b_long_link_623zz",
         "lg05_femur", "lg07_hip_spacer", "lg06_tibia", "lg08_foot", "lg09_bearing_retainer"]
RHO_PLA = 1.24e-3                      # g/mm3, solid PLA [assumed]
ANALYTIC = {"PLANE", "CYLINDER", "CONE", "TORUS"}
EXTRA_FACES = {"LG-08": {"SPHERE"}}    # the domed foot only (B-P3-15)


def label(m):
    return f"{m.PN}_{m.NAME}"


def z_cylinders(shape):
    """{(diameter, x, y)} of every full or partial cylinder face with its axis along Z."""
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    out = set()
    for f in shape.Faces():
        if f.geomType() != "CYLINDER":
            continue
        c = BRepAdaptor_Surface(f.wrapped).Cylinder()
        if abs(abs(c.Axis().Direction().Z()) - 1) < 1e-9:
            p = c.Location(); out.add((round(2 * c.Radius(), 3), round(p.X(), 5), round(p.Y(), 5)))
    return out


def check_part(m, s, path):
    """section 9.2 of the brief: re-import, analytic faces, pin holes on the pins, Z extents."""
    errs, nf, size = verify_part(path, label(m), m.MAT, s)
    back = cq.importers.importStep(path).val()
    bad = {t: n for t, n in nf.items() if t not in ANALYTIC | EXTRA_FACES.get(m.PN, set())}
    if bad:
        errs.append(f"non-analytic faces {bad}")
    cyl, worst = z_cylinders(back), 0.0
    for p in m.PINS_USED:
        d = min((((x - L.PINS[p][0]) ** 2 + (y - L.PINS[p][1]) ** 2) ** 0.5 for _, x, y in cyl), default=9.9)
        worst = max(worst, d)
    if m.PN == "LG-08":                        # the dome: sphere and equator on F, nothing else in the contact zone
        from leg import foot_checks as FC
        e, d = FC.dome(back, FC.contact_cone()[0][0])
        errs += e
        worst = max(d["centre_err"], d["equator_err"]) if d else 9.9
    if worst > 0.01:
        errs.append(f"pin hole off by {worst:.3f}")
    b = back.BoundingBox()
    if abs(b.zmin - m.Z_EXT[0]) > 1e-3 or abs(b.zmax - m.Z_EXT[1]) > 1e-3:
        errs.append(f"Z {b.zmin:.3f}..{b.zmax:.3f}, want {m.Z_EXT}")
    print(f"{'ok  ' if not errs else 'FAIL'} {label(m):24s} V={s.Volume():8.1f} mm3 m={s.Volume() * RHO_PLA:5.1f} g "
          f"size={size[0]:.2f} x {size[1]:.2f} x {size[2]:.2f} Z {b.zmin:.2f}..{b.zmax:.2f} pin err {worst:.4f} "
          f"faces={nf} {'; '.join(errs)}")
    return not errs


def build_hardware():
    """LF / LB / BR parts: export and re-import checks."""
    from leg import lf_hardware as H
    ok = True
    for h in H.ALL:
        s = h.build()
        p = export_part(s, label(h), h.MAT, os.path.join(OUT, "hardware", label(h) + ".step"))
        errs, nf, size = verify_part(p, label(h), h.MAT, s)
        if set(nf) - ANALYTIC:
            errs.append(f"faces {nf}")
        ok &= not errs
        print(f"{'ok  ' if not errs else 'FAIL'} {label(h):24s} size={size[0]:.2f} x {size[1]:.2f} x {size[2]:.2f} "
              f"{'; '.join(errs)}")
    return ok


def build_parts(only=None, pictures=True):
    ok, built = True, {}
    for name in PARTS:
        m = importlib.import_module("leg." + name)
        if only and m.PN != only:
            continue
        s = m.build(); built[m.PN] = (m, s)
        p = export_part(s, label(m), m.MAT, os.path.join(OUT, label(m) + ".step"))
        ok &= check_part(m, s, p)
        if pictures and hasattr(m, "OLD"):
            from leg import pictures as P
            print("     picture:", os.path.relpath(P.part_sheet(m, s), ROOT))
    return ok, built


# ---- the limb: assemblies and checks 3 to 7 ------------------------------------------------------------------
STEP_NAME = {"LG-04": "RIGHT_FRONT_LIMB_ASSEMBLY", "LG-04B": "RIGHT_FRONT_LIMB_ASSEMBLY_LL623"}
MIN_GAP = L.CLR_Z_LAYER                # smallest gap allowed between two parts that move relative to each other


def save(stage, data):
    p = os.path.join(OUT, "checks", stage + ".json")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(data, open(p, "w"), indent=1)
    return data


def export_limb(variant):
    """hub + 2 kitted servos + BR-01 + leg, reference pose, limb frame."""
    from leg import limb as M
    from kit.kitted import build_kitted
    from hub import mh01_motor_hub as mh01, mh02_screw_m3x6 as mh02, br01_bearing_625 as br01
    T = L.hub_to_limb()
    kit, _ = build_kitted(bolts=True, nuts=True)
    a = cq.Assembly(name=STEP_NAME[variant])
    a.add(mh01.build(), name=label(mh01), color=color(mh01.MAT), loc=T)
    a.add(kit, name="KITTED_STS3215_A", loc=T * mh01.LOC_A)
    a.add(kit, name="KITTED_STS3215_B", loc=T * mh01.LOC_B)
    scr = mh02.build()
    for i, loc in enumerate(mh02.instances()):
        a.add(scr, name=f"{label(mh02)}-{i + 1}", loc=T * loc, color=color(mh02.MAT))
    a.add(br01.build(), name=label(br01), loc=T, color=color(br01.MAT))
    leg = M.leg_bodies(variant)
    for b in leg:
        loc = b.shape.location()
        a.add(b.shape.moved(loc.inverse), name=b.name.replace("@", "-"), loc=loc, color=color(b.mod.MAT))
    path = write_assy(a, os.path.join(OUT, STEP_NAME[variant] + ".step"))
    back = cq.importers.importStep(path)
    want = 1 + 2 * len(build_kitted(bolts=True, nuts=True)[1]) + len(mh02.instances()) + 1 + len(leg)
    n = len(back.val().Solids())
    ok = n == want and all(s.isValid() for s in back.val().Solids())
    print(f"{'ok  ' if ok else 'FAIL'} {STEP_NAME[variant]}.step: {n} valid solids read back, want {want}, "
          f"{os.path.getsize(path) / 1e6:.1f} MB")
    return ok


def check_limb(variant):
    """checks 3 (static), 4 (sweep) and 6 (hub rules) for one long-link variant."""
    from leg import limb as M
    leg = M.leg_bodies(variant)
    n, fails = M.static_check(leg)
    print(f"{'ok  ' if not fails else 'FAIL'} {variant} static, reference pose: {n} close pairs, {len(fails)} interferences {fails[:5]}")
    rows, clashes, nb = M.sweep(leg)
    tight = [(k, v[0]) for k, v in rows.items() if not v[2] and v[0] < MIN_GAP - 1e-3]
    ok = not fails and not clashes and not tight
    print(f"{'ok  ' if not clashes else 'FAIL'} {variant} sweep, {len(M.poses()) - 1} poses: {len(clashes)} interferences, "
          f"{nb} exact booleans, {len(rows)} pairs closer than 5 mm {clashes[:5]}")
    print(f"{'ok  ' if not tight else 'FAIL'} {variant} every free pair is at least {MIN_GAP:.2f} apart {tight[:5]}")
    hub = M.hub_rules(leg)
    # accepted exceptions (LG-07 flange, flag F8) come from leg_interface.SWEEP_MIN_EXCEPTIONS
    low = [(n_, z) for n_, _, z, _ in hub if z is not None and z < L.Z_SWEEP_MIN - 1e-6
           and not any(n_.startswith(k) for k in L.SWEEP_MIN_EXCEPTIONS)]
    wide = [(n_, r) for n_, _, _, r in hub if r > L.SPIGOT_R + 1e-6]
    crank = next(b for b in leg if b.name.startswith("LG-01"))
    core = cq.Solid.makeCylinder(3.0, 60.0, cq.Vector(*L.PINS["C"], 0), cq.Vector(0, 0, 1))
    pocket = crank.shape.intersect(core).BoundingBox().zmin
    good = not low and not wide and pocket >= 36.0 - 1e-3
    ok &= good
    print(f"{'ok  ' if good else 'FAIL'} {variant} hub rules: below {L.Z_SWEEP_MIN} outside r {L.SPIGOT_R}: {low or 'none, except ' + ', '.join(L.SWEEP_MIN_EXCEPTIONS) + ' (accepted, F8)'}; "
          f"spigots {'inside' if not wide else wide} r {L.SPIGOT_R}; crank centre pocket to {pocket:.2f}")
    save("limb_" + variant, dict(static_pairs=n, static_fails=fails, clashes=clashes, booleans=nb, ok=bool(ok),
         sweep=[[a, b, *v] for (a, b), v in sorted(rows.items(), key=lambda kv: kv[1][0])], hub=hub, pocket=pocket))
    return ok


def check_roll(variant):
    """check 5: the brief's poses (reference + gait extremes) at every 5 deg up to +-20, hub side at +-20."""
    from leg import limb as M
    leg = M.leg_bodies(variant)
    rows, clashes, nb = M.roll_check(leg, M.gait_extremes(), angles=[a for a in range(-20, 21, 5)])
    d = min(rows, key=lambda r: r[2] if r[2] is not None else 9e9)
    print(f"{'ok  ' if not clashes else 'FAIL'} {variant} roll -20..+20 deg, reference pose and gait extremes: {len(clashes)} "
          f"interferences, {nb} exact booleans; nearest {d[2]:.3f} at {d[0]:+d} deg, {d[1]}: {d[3]} | {d[4]}")
    save("roll_" + variant, dict(rows=rows, clashes=clashes, ok=not clashes))
    return not clashes


def check_roll_all(variant):
    """beyond the brief: every gait and stand-up pose at +-20 deg. Gait must be clear; a stand-up pose that is not
    is reported with the roll it can take (a flag for Eric, not a failure of check 5)."""
    from leg import limb as M
    leg = M.leg_bodies(variant)
    rows, clashes, nb = M.roll_check(leg, M.poses(), hub_at=())
    lim, at = [], dict(M.poses())
    for ang, pn, a, b, v in clashes:
        lim.append([pn, ang, a, b, v, M.roll_limit(leg, a, at[pn]), M.roll_limit(leg, a, at[pn], gap=0.5)])
    gait = [c for c in clashes if not c[1].startswith("stand")]
    print(f"{'ok  ' if not gait else 'FAIL'} {variant} roll +-20 deg, all {len(at) - 1} poses: gait {len(gait)} interferences; "
          f"stand-up {len(clashes) - len(gait)}")
    for r in lim:
        print(f"FLAG {r[0]} at {r[1]:+.0f} deg: {r[2]} in {r[3]} by {r[4]:.2f} mm3; free up to {r[5]:.2f} deg, 0.5 mm gap up to {r[6]:.2f} deg")
    save("rollall_" + variant, dict(rows=rows, limits=lim, ok=not gait))
    return not gait


def check_foot(_=None):
    """foot brief, checks 2 and 3: the dome as read back from its STEP, and the contact cone."""
    from leg import foot_checks as FC, lg08_foot as m
    rows = FC.contact_cone()
    back = cq.importers.importStep(os.path.join(OUT, label(m) + ".step")).val()
    errs, d = FC.dome(back, rows[0][0])
    new, old = back.Volume() * RHO_PLA, m.build_flat().Volume() * RHO_PLA
    print(f"{'ok  ' if not errs else 'FAIL'} LG-08 dome: R {d.get('radius', 0):.4f}, sphere centre {d.get('centre_err', 9):.1e} and equator "
          f"centre {d.get('equator_err', 9):.1e} from F, {d.get('hemisphere', 0):.6f} of a hemisphere; {new:.2f} g against {old:.2f} g flat {errs}")
    print(f"ok   contact cone, {len(rows)} pose and roll cases: largest polar angle {rows[0][0]:.2f} deg at {rows[0][1]}, roll "
          f"{rows[0][2]:+.0f} ({rows[1][2]:+.0f} is the same); with {FC.MARGIN:g} deg margin {rows[0][0] + FC.MARGIN:.2f}, "
          f"nearest other face {d.get('cone_gap', 0):.2f} mm outside that cone")
    save("foot", dict(cone=rows[:10], cases=len(rows), margin=FC.MARGIN, dome=d, mass=new, mass_flat=old, ok=not errs))
    return not errs


def check_ground(variant):
    """foot brief, check 4: only the dome touches the ground; and the straight driver path to the foot screw."""
    from leg import foot_checks as FC
    rows = FC.ground(variant)
    ok = rows[0][0] >= FC.CLEAR
    nxt = next(r for r in rows if not r[1].startswith("LG-08"))
    print(f"{'ok  ' if ok else 'FAIL'} {variant} ground, {len(list(FC.cases()))} cases: lowest face except the dome {rows[0][0]:.2f} mm above it "
          f"({rows[0][1]}, {rows[0][2]}, roll {rows[0][3]:+.0f}); next body {nxt[0]:.2f} ({nxt[1]}, {nxt[2]}, roll {nxt[3]:+.0f}); limit {FC.CLEAR:.1f}")
    own, n, of, best = FC.driver_path(variant)
    good = own > 0.2 and n > 0
    print(f"{'ok  ' if good else 'FAIL'} {variant} driver dia 6 x 100 on the foot screw: {own:.2f} clear in the ankle, free in {n} of {of} "
          f"poses; most room at {best[1]} ({best[0]:.1f} mm)")
    save("ground_" + variant, dict(rows=rows, driver=[own, n, of, best], ok=bool(ok and good)))
    return ok and good


def masses():
    """check 7: solid PLA masses, new and rev4, and both variants with their hardware."""
    from leg import limb as M, rev4, lf_hardware as H
    part, old = {}, {}
    for name in PARTS:
        m = importlib.import_module("leg." + name)
        part[m.PN] = m.build().Volume() * RHO_PLA
        old[m.PN] = sum(rev4.body(i).Volume() for i in m.OLD) * RHO_PLA
    out = dict(part=part, rev4=old, variant={})
    for v in M.VARIANTS:
        n = {}
        for b in M.leg_bodies(v):
            if b.name[:2] != "LG":
                e = n.setdefault(b.label, [0, H.mass_g(b.mod, b.shape)]); e[0] += 1
        out["variant"][v] = n
        pr = sum(g for k, g in part.items() if not (k.startswith("LG-04") and k != v))
        hw = sum(c * g for c, g in n.values())
        print(f"ok   {v}: printed {pr:.1f} g + hardware {hw:.1f} g = {pr + hw:.1f} g")
    save("masses", out)
    return True


STAGES = ["parts", "HW", "masses", "asm:LG-04", "asm:LG-04B", "limb:LG-04", "limb:LG-04B", "roll:LG-04", "roll:LG-04B",
          "rollall:LG-04", "rollall:LG-04B", "foot", "ground:LG-04", "ground:LG-04B", "pictures"]


def run(stage):
    k, _, v = stage.partition(":")
    if k == "parts":
        return build_parts()[0]
    if k == "pictures":
        from leg import limb_pictures
        return limb_pictures.main(v or None)
    return dict(HW=lambda _: build_hardware(), masses=lambda _: masses(), asm=export_limb, limb=check_limb,
                roll=check_roll, rollall=check_roll_all, foot=check_foot, ground=check_ground)[k](v)


if __name__ == "__main__":
    arg = lambda f: sys.argv[sys.argv.index(f) + 1] if f in sys.argv else None
    if arg("--only") and arg("--only") != "HW":
        ok = build_parts(arg("--only"))[0]
    elif arg("--stage") or arg("--only"):
        ok = run(arg("--stage") or "HW")
    else:
        import subprocess                                   # each stage in its own process, `-j N` at a time
        jobs, ok, live = [("interface", [os.path.join(os.path.dirname(__file__), "leg_interface.py")])], True, []
        jobs += [(s, [os.path.abspath(__file__), "--stage", s]) for s in STAGES]
        width = int(arg("-j") or 1)
        while jobs or live:
            while jobs and len(live) < width and not (live and live[0][0] in ("interface", "parts")):
                s, cmd = jobs.pop(0)
                live.append((s, subprocess.Popen([sys.executable] + cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)))
            s, p = live.pop(0)
            txt, _ = p.communicate(); ok &= p.returncode == 0
            print(f"---- {s}\n" + "\n".join(l for l in txt.splitlines() if "vtk" not in l.lower() and l.strip()), flush=True)
        from leg import leg_log
        print("log:", os.path.relpath(leg_log.write(), ROOT))
    print("ALL OK" if ok else "FAILURES")
    sys.exit(0 if ok else 1)
