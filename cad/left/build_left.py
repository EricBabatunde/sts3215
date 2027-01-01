"""Build the left front limb from the right one: left-hand parts, placements, assemblies and the same checks.

  python cad/left/build_left.py --stage S      S = parts | bodies | asm | limb:LG-04 | limb:LG-04B | roll:LG-04B | pictures
  python cad/left/build_left.py                every stage in turn, each in its own process
Outputs in out/09_left/ (results in checks/*.json). Frame and part choices: cad/left/mirror.py.
"""
import functools, json, os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from lib.common import export_part, write_assy, color, ROOT
from leg import leg_interface as L
from left import mirror as MR

OUT = os.path.join(ROOT, "out", "09_left")
STEP_NAME = {"LG-04": "LEFT_FRONT_LIMB_ASSEMBLY", "LG-04B": "LEFT_FRONT_LIMB_ASSEMBLY_LL623"}
STAGES = ["parts", "bodies", "asm", "limb:LG-04B", "limb:LG-04", "roll:LG-04B", "roll:LG-04", "pictures"]
label = lambda m: f"{m.PN}_{m.NAME}"


def save(stage, data):
    p = os.path.join(OUT, "checks", stage.replace(":", "_") + ".json")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(data, open(p, "w"), indent=1, default=str)
    return data


# ---- bodies ------------------------------------------------------------------------------------------------
def _left_of(shape, mod):
    p = shape.location()
    s0 = shape.moved(p.inverse)
    return s0.moved(MR.left_location(p, mod, s0))


@functools.lru_cache(None)
def leg_bodies(variant="LG-04B"):
    from leg import limb as M
    lh = MR._left_of()
    out = []
    for b in M.leg_bodies(variant):
        pn = getattr(b.mod, "PN", "")
        if pn in lh:
            p = lh[pn]
            out.append(M.Body(b.name.replace(label(b.mod), label(p)), p.build(), b.group, p))
        else:
            out.append(M.Body(b.name, _left_of(b.shape, b.mod), b.group, b.mod))
    return out


@functools.lru_cache(None)
def hub_bodies():
    from leg import limb as M
    from kit.kitted import build_kitted, place_shapes
    from hub import mh01_motor_hub as mh01, mh02_screw_m3x6 as mh02, br01_bearing_625 as br01
    T = L.hub_to_limb()
    _, kit = build_kitted(bolts=True, nuts=True)
    static, disc = [], []
    for tag, lc, g in (("A", mh01.LOC_A, "HIP_DISC"), ("B", mh01.LOC_B, "KNEE_DISC")):
        for n, s, m in place_shapes(kit, MR.left_kit_location(T * lc)):
            b = M.Body(f"{tag}/{n}", s, g if n in M.DISC_BODIES else "STATIC", m)
            (disc if n in M.DISC_BODIES else static).append(b)
    static.append(M.Body("MH-01_MOTOR_HUB", _left_of(mh01.build().moved(T), mh01), "STATIC", mh01))
    static.append(M.Body("BR-01_BEARING_625_2Z", _left_of(br01.build().moved(T), br01), "STATIC", br01))
    scr = mh02.build()
    for i, lc in enumerate(mh02.instances()):
        static.append(M.Body(f"MH-02_SCREW_M3x6_PAN-{i + 1}", _left_of(scr.moved(T * lc), mh02), "STATIC", mh02))
    return static, disc


def roll_kit_locs():
    from roll import rm01_roll_servo_mount as rm
    T = L.mount_to_limb()
    return {"R": MR.left_kit_location(T * rm.LOC_R), "L": MR.left_kit_location(T * rm.LOC_L)}


@functools.lru_cache(None)
def roll_bodies():
    from leg import limb as M
    from kit.kitted import build_kitted, place_shapes
    from roll import rm01_roll_servo_mount as rm
    _, kit = build_kitted(bolts=True, nuts=True)
    out = [M.Body("RM-01_ROLL_SERVO_MOUNT", _left_of(rm.build().moved(L.mount_to_limb()), rm), "STATIC", rm)]
    for tag, lc in roll_kit_locs().items():
        for n, s, m in place_shapes(kit, lc):
            if tag == "R" and n in M.DISC_BODIES + ("ST-05_IDLER_HORN", "ST-12_SCREW_M3x4_FLANGE"):
                continue
            out.append(M.Body(f"{tag}/{n}", s, "STATIC", m))
    return out


def patch_limb():
    """the limb checks look up hub_bodies() / roll_bodies() by name: point them at the left side."""
    from leg import limb as M
    M.hub_bodies, M.roll_bodies = hub_bodies, roll_bodies
    return M


# ---- stages -------------------------------------------------------------------------------------------------
def stage_parts(_=None):
    from leg.build_leg import check_part, rho
    ok, rows = True, []
    for p in MR.left_parts():
        s = p.build()
        path = export_part(s, label(p), p.MAT, os.path.join(OUT, label(p) + ".step"))
        good = check_part(p, s, path)
        r = p.right.build()
        d = MR.xor(s, MR.mirror_shape(r))
        same = abs(s.Volume() - r.Volume()) < 1e-6 * r.Volume() and d < 1e-3
        print(f"{'ok  ' if same else 'FAIL'} {label(p):26s} is the mirror of {label(p.right)}: volume {s.Volume():.2f} "
              f"(right {r.Volume():.2f}), xor with the mirrored right part {d:.4f} mm3")
        ok &= good and same
        rows.append(dict(part=label(p), right=label(p.right), volume=s.Volume(), mass_g=s.Volume() * rho(p), ok=bool(good and same)))
    save("parts", rows)
    return ok


def stage_bodies(_=None):
    """every left body against the exact mirror of its right body: zero for all but the servo parts."""
    from leg import limb as M
    rows, ok = [], True
    right = dict(leg=M.leg_bodies("LG-04B"), hub=sum(M.hub_bodies(), []), roll=M.roll_bodies())
    left = dict(leg=leg_bodies("LG-04B"), hub=sum(hub_bodies(), []), roll=roll_bodies())
    for k in right:
        assert len(right[k]) == len(left[k])
        base = lambda n: n.rsplit("-", 1)[0] if n.rsplit("-", 1)[-1].isdigit() else n
        for a, b in zip(right[k], left[k]):
            d = MR.xor(b.shape, MR.mirror_shape(a.shape))
            if d > 1e-3 and "/" in b.name:        # kit hardware: the mirror swaps instances (screw 1 <-> screw 2)
                tag = b.name.split("/")[0] + "/" + base(b.name.split("/")[1])
                d = min(MR.xor(b.shape, MR.mirror_shape(c.shape)) for c in right[k]
                        if c.name.split("/")[0] + "/" + base(c.name.split("/")[-1]) == tag)
            servo = "/ST-" in b.name
            rows.append((k, b.name, round(d, 4), servo))
            if d > 1e-3 and not servo:
                ok = False
                print(f"FAIL {k} {b.name}: xor with the mirrored right body {d:.4f} mm3")
    sv = [r for r in rows if r[3]]
    worst = sorted(sv, key=lambda r: -r[2])[:6]
    print(f"{'ok  ' if ok else 'FAIL'} {len(rows) - len(sv)} printed and bought non-servo bodies match the mirror exactly (xor < 0.001 mm3)")
    print(f"info {len(sv)} servo bodies are the real (unmirrored) servo; largest differences from a mirrored servo: {worst}")
    save("bodies", dict(rows=rows, ok=ok))
    return ok


def stage_asm(_=None):
    from kit.kitted import build_kitted
    from hub import mh01_motor_hub as mh01
    from roll import rm01_roll_servo_mount as rm
    kit, placed = build_kitted(bolts=True, nuts=True)
    T, ok = L.hub_to_limb(), True

    def add_body(a, b):
        lc = b.shape.location()
        a.add(b.shape.moved(lc.inverse), name=b.name.replace("@", "-").replace("/", "-"), loc=lc, color=color(b.mod.MAT))

    def readback(path, want):
        back = cq.importers.importStep(path)
        n = len(back.val().Solids())
        good = n == want and all(s.isValid() for s in back.val().Solids())
        print(f"{'ok  ' if good else 'FAIL'} {os.path.basename(path)}: {n} valid solids read back, want {want}, "
              f"{os.path.getsize(path) / 1e6:.1f} MB")
        return good

    static, _ = hub_bodies()
    hub_parts = [b for b in static if "/" not in b.name]               # MH-01, BR-01, MH-02 x4
    for variant, name in STEP_NAME.items():
        a = cq.Assembly(name=name)
        for b in hub_parts:
            add_body(a, b)
        a.add(kit, name="KITTED_STS3215_A", loc=MR.left_kit_location(T * mh01.LOC_A))
        a.add(kit, name="KITTED_STS3215_B", loc=MR.left_kit_location(T * mh01.LOC_B))
        leg = leg_bodies(variant)
        for b in leg:
            add_body(a, b)
        ok &= readback(write_assy(a, os.path.join(OUT, name + ".step")), len(hub_parts) + 2 * len(placed) + len(leg))
    a = cq.Assembly(name="LEFT_ROLL_SERVO_ASSEMBLY")
    back = L.mount_to_limb().inverse                                   # export in the roll mount frame, like out/06
    r0 = roll_bodies()[0]
    a.add(r0.shape.moved(r0.shape.location().inverse), name=label(rm), loc=back * r0.shape.location(), color=color(rm.MAT))
    for tag, lc in roll_kit_locs().items():
        a.add(kit, name=f"KITTED_STS3215_{tag}", loc=back * lc)
    ok &= readback(write_assy(a, os.path.join(OUT, "LEFT_ROLL_SERVO_ASSEMBLY.step")), 1 + 2 * len(placed))
    save("asm", dict(ok=ok))
    return ok


def stage_limb(variant):
    """brief checks 3 (static) and 4 (sweep) on the left limb; the hub rules are mirror copies of the right ones."""
    from leg.build_leg import MIN_GAP
    M = patch_limb()
    leg = leg_bodies(variant)
    n, fails = M.static_check(leg)
    print(f"{'ok  ' if not fails else 'FAIL'} left {variant} static, reference pose: {n} close pairs, {len(fails)} interferences {fails[:5]}")
    rows, clashes, nb = M.sweep(leg)
    tight = [(k, v[0]) for k, v in rows.items() if not v[2] and v[0] < MIN_GAP - 1e-3]
    print(f"{'ok  ' if not clashes else 'FAIL'} left {variant} sweep, {len(M.poses()) - 1} poses: {len(clashes)} interferences, "
          f"{nb} exact booleans, {len(rows)} pairs closer than 5 mm {clashes[:5]}")
    print(f"{'ok  ' if not tight else 'FAIL'} left {variant} every free pair is at least {MIN_GAP:.2f} apart {tight[:5]}")
    ok = not fails and not clashes and not tight
    near = sorted(((k, v) for k, v in rows.items() if not v[2]), key=lambda kv: kv[1][0])[:8]
    for (a, b), v in near:
        print(f"     {v[0]:6.3f} mm  {a}  |  {b}  at {v[1]}")
    save("limb_" + variant, dict(static_pairs=n, static_fails=fails, clashes=clashes, booleans=nb, ok=bool(ok),
         sweep=[[a, b, *v] for (a, b), v in sorted(rows.items(), key=lambda kv: kv[1][0])]))
    return ok


def stage_roll(variant):
    """brief check 5 on the left limb: reference pose and gait extremes, roll -20..+20 deg in 5 deg steps."""
    M = patch_limb()
    leg = leg_bodies(variant)
    rows, clashes, nb = M.roll_check(leg, M.gait_extremes(), angles=[a for a in range(-20, 21, 5)])
    have = [r for r in rows if r[2] is not None]
    d = min(have, key=lambda r: r[2])
    print(f"{'ok  ' if not clashes else 'FAIL'} left {variant} roll -20..+20 deg, reference pose and gait extremes: {len(clashes)} "
          f"interferences, {nb} exact booleans; nearest {d[2]:.3f} at {d[0]:+d} deg (right-hand rotation about +X), {d[1]}: {d[3]} | {d[4]}")
    for ang in (-20, 20):
        r = min((x for x in have if x[0] == ang), key=lambda x: x[2])
        print(f"     at {ang:+d} deg: {r[2]:.3f} mm, {r[3]} | {r[4]} ({r[1]})")
    save("roll_" + variant, dict(rows=rows, clashes=clashes, ok=not clashes))
    return not clashes


def stage_pictures(_=None):
    import render as R
    from leg import limb as M
    rl = cq.Compound.makeCompound([b.shape for b in M.leg_bodies("LG-04B")] + [b.shape for b in sum(M.hub_bodies(), [])])
    ll = cq.Compound.makeCompound([b.shape for b in leg_bodies("LG-04B")] + [b.shape for b in sum(hub_bodies(), [])])
    os.makedirs(os.path.join(OUT, "renders"), exist_ok=True)
    R.render(os.path.join(OUT, "renders", "left_vs_right_limb.png"), [rl.wrapped, ll.wrapped], ["RIGHT front limb", "LEFT front limb"], hidden=False)
    print("ok   renders/left_vs_right_limb.png")
    return True


def run(stage):
    k, _, v = stage.partition(":")
    return dict(parts=stage_parts, bodies=stage_bodies, asm=stage_asm, limb=stage_limb, roll=stage_roll,
                pictures=stage_pictures)[k](v or "LG-04B")


if __name__ == "__main__":
    if "--stage" in sys.argv:
        sys.exit(0 if run(sys.argv[sys.argv.index("--stage") + 1]) else 1)
    ok = True
    for s in STAGES:
        print(f"== {s}", flush=True)
        ok &= subprocess.run([sys.executable, os.path.abspath(__file__), "--stage", s]).returncode == 0
    print("ALL PASS" if ok else "SOME CHECKS FAILED")
    sys.exit(0 if ok else 1)
