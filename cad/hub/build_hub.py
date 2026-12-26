"""Build the motor hub: parts -> STEP -> verify -> demo assembly -> interference / access / roll checks.

  ~/.venvs/cad/bin/python cad/hub/build_hub.py [--render DIR]
Outputs: out/05_motor_hub/ (MH-01, MH-02, BR-01 part STEPs, MOTOR_HUB_ASSEMBLY.step)
Assembly frame = hub frame = roll servo frame (see mh01_motor_hub docstring):
  MH-01 at identity, KITTED_STS3215_A at LOC_A, KITTED_STS3215_B at LOC_B, KITTED_STS3215_ROLL at identity,
  4 x MH-02 at mh02.instances(), BR-01 on the far-end journal (identity).
"""
import itertools, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from lib.common import export_part, write_assy, color, ROOT, box
from lib.geom import V, ycyl
from verify import verify_part
from check_assy import common_volume
from kit.kitted import build_kitted, place_shapes
from kit import interface as I
from hub import mh01_motor_hub as mh01, mh02_screw_m3x6 as mh02, br01_bearing_625 as br01

OUT = os.path.join(ROOT, "out", "05_motor_hub")
TOL = 1e-3
ROLL_ROTATING = ("ST-04_DRIVE_HORN", "ST-05_IDLER_HORN", "ST-06_OUTPUT_SHAFT",
                 "ST-11_SCREW_M3x4_PAN", "ST-12_SCREW_M3x4_FLANGE")


def bb_overlap(a, b):
    ba, bb = a.BoundingBox(), b.BoundingBox()
    return not (ba.xmax < bb.xmin or bb.xmax < ba.xmin or ba.ymax < bb.ymin or bb.ymax < ba.ymin
                or ba.zmax < bb.zmin or bb.zmax < ba.zmin)


def cross_pairs(ga, gb):
    """all pairs between two lists of (name, shape) with a bbox prefilter -> [(na, nb, vol)]"""
    rows = []
    for (na, sa), (nb, sb) in itertools.product(ga, gb):
        if bb_overlap(sa, sb):
            v, _ = common_volume(sa, sb)
            rows.append((na, nb, v))
    return rows


def judge(rows, title):
    ok = True
    print(f"-- {title}: {len(rows)} bbox-overlapping pairs checked")
    for na, nb, v in rows:
        if v is None:
            ok = False; print(f"  FAIL {na} x {nb}: boolean failed"); continue
        bad = v > TOL
        ok &= not bad
        if bad or v > 1e-6:
            print(f"  {'FAIL' if bad else 'ok  '} {na} x {nb}: {v:.5f} mm3")
    print(f"   -> {'ok' if ok else 'FAIL'}")
    return ok


def main(render_dir=None):
    ok = True
    hub = mh01.build()
    scr = mh02.build()
    brg = br01.build()
    # ---- parts ----
    for m, s in ((mh01, hub), (mh02, scr), (br01, brg)):
        lb = f"{m.PN}_{m.NAME}"
        p = export_part(s, lb, m.MAT, os.path.join(OUT, lb + ".step"))
        errs, nf, size = verify_part(p, lb, m.MAT, s)
        ok &= not errs
        print(f"{'ok  ' if not errs else 'FAIL'} {lb:24s} V={s.Volume():9.2f} size={size[0]:.2f} x {size[1]:.2f} x "
              f"{size[2]:.2f} faces={nf} {'; '.join(errs)}")
        if m is mh01 and any(t not in ("PLANE", "CYLINDER", "CONE") for t in nf):
            ok = False; print("FAIL hub has non plane/cylinder faces:", nf)
    bb = hub.BoundingBox()
    hi = bb.zmax <= mh01.Z_TOP + 1e-6
    ok &= hi
    print(f"{'ok  ' if hi else 'FAIL'} hub top Z {bb.zmax:.3f} <= seating plane {mh01.Z_TOP:.2f} (nothing above the discs)")
    low = hub.intersect(box(-50, 50, 0, mh01.Y0 - 1e-3, -50, 50))
    lb_ = low.BoundingBox()
    r_low = max(abs(lb_.xmin), abs(lb_.xmax), abs(lb_.zmin), abs(lb_.zmax))
    good = r_low <= mh01.BOSS_D / 2 + 1e-6 and lb_.ymin >= mh01.Y_BOSS - 1e-6
    ok &= good
    print(f"{'ok  ' if good else 'FAIL'} only the boss (r {r_low:.2f}, Y >= {lb_.ymin:.2f}) is below the roll end face Y {mh01.Y0}")

    # ---- assembly ----
    kit_assy, kit_placed = build_kitted(bolts=True, nuts=True)
    assy = cq.Assembly(name="MOTOR_HUB_ASSEMBLY")
    assy.add(hub, name=f"{mh01.PN}_{mh01.NAME}", color=color(mh01.MAT))
    assy.add(kit_assy, name="KITTED_STS3215_A", loc=mh01.LOC_A)
    assy.add(kit_assy, name="KITTED_STS3215_B", loc=mh01.LOC_B)
    assy.add(kit_assy, name="KITTED_STS3215_ROLL", loc=cq.Location())
    screws = []
    for i, loc in enumerate(mh02.instances()):
        nm = f"{mh02.PN}_{mh02.NAME}-{i + 1}"
        assy.add(scr, name=nm, loc=loc, color=color(mh02.MAT))
        screws.append((nm, scr.moved(loc)))
    assy.add(brg, name=f"{br01.PN}_{br01.NAME}", color=color(br01.MAT))
    apath = write_assy(assy, os.path.join(OUT, "MOTOR_HUB_ASSEMBLY.step"))
    print("assembly:", os.path.relpath(apath, ROOT))

    G = {"HUB": [(f"{mh01.PN}_{mh01.NAME}", hub)],
         "A": [("A/" + n, s) for n, s, _ in place_shapes(kit_placed, mh01.LOC_A)],
         "B": [("B/" + n, s) for n, s, _ in place_shapes(kit_placed, mh01.LOC_B)],
         "R": [("R/" + n, s) for n, s, _ in kit_placed],
         "S": screws,
         "BRG": [(f"{br01.PN}_{br01.NAME}", brg)]}
    # ---- static interference: every pair between different groups ----
    rows = []
    for ga, gb in itertools.combinations(G, 2):
        rows += cross_pairs(G[ga], G[gb])
    rows += cross_pairs(screws[:1], screws[1:]) + cross_pairs(screws[1:2], screws[2:]) + cross_pairs(screws[2:3], screws[3:])
    ok &= judge(rows, "interference hub / kit A / kit B / roll kit / disc screws")

    # ---- keep-outs against the hub ----
    ko = []
    for tag, loc in (("A", mh01.LOC_A), ("B", mh01.LOC_B)):
        x0, x1, zc = I.CABLE_WINDOW
        plug = box(V(x0)[0], V(x1)[0], I.SLEEVE_Y0 - I.CABLE_DEPTH, I.SLEEVE_Y0, -zc, zc)
        ko.append((f"{tag}/cable plug zone (15 below sleeve)", plug.moved(loc)))
        for j, (x, z) in enumerate(I.EAR_HOLES):
            tail = ycyl(3.0, I.EAR_Y1 - I.BOLT_L - 0.5, I.EAR_Y1 - I.BOLT_L, V(x)[0], z)
            ko.append((f"{tag}/bolt {j + 1} tail +0.5", tail.moved(loc)))
        idl = ycyl(2 * I.IDLER_DISC_R, I.IDLER_SCREW_Y - 0.5, I.SLEEVE_Y0, V(I.HORN_X)[0], 0)
        ko.append((f"{tag}/idler disc+screw zone (to y -30.99)", idl.moved(loc)))
        heads = box(V(I.SLEEVE_X0)[0], V(I.SLEEVE_X1)[0], I.BACK_HEADS_Y - 0.5, I.SLEEVE_Y0, -I.SLEEVE_Z, I.SLEEVE_Z)
        ko.append((f"{tag}/back M2 heads zone (to y -29.5)", heads.moved(loc)))
    ok &= judge(cross_pairs(G["HUB"], ko), "keep-out zones vs hub")
    # tip of the disc screws: 0.5 below the disc must be free space (screw vs roll servo already above)
    tips = [(n + " tip", s.intersect(box(-20, 20, 0, I.DISC_FACE_Y - 2.5, -20, 20))) for n, s in screws]
    for n, t in tips:
        b = t.BoundingBox(); print(f"   {n}: Y {b.ymin:.2f}..{b.ymax:.2f} (below the disc, Y 7.10)")

    # ---- screwdriver access: dia 6.5 along +Y from the screw head seat to beyond the hub ----
    acc = []
    for x, z in mh01.ROLL_HOLES:
        acc.append((f"driver path dia 6.5 / 4.5 at X {x:+.0f} Z {z:+.0f}",
                    ycyl(6.5, mh01.Y0 + 0.01, mh01.YMID, x, z).fuse(ycyl(4.5, mh01.YMID, mh01.Y1 + 30, x, z))))
    ok &= judge(cross_pairs(G["HUB"], acc), "screwdriver access (hub alone, kits not yet fitted)")
    hd = cross_pairs(acc, [(n, s) for n, s in screws])
    for na, nb, v in hd:
        print(f"   {na} meets {nb}: {v:.3f} mm3 (the head itself, = path reaches the head)")

    # ---- roll motion ----
    rot_names = {"R/" + n for n in ROLL_ROTATING}
    moving0 = G["HUB"] + G["A"] + G["B"] + G["S"] + [(n, s) for n, s in G["R"] if n in rot_names]
    static = [(n, s) for n, s in G["R"] if n not in rot_names]
    for ang in (-60, -30, 30, 60):
        loc = cq.Location(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), ang)
        mv = [(n, s.moved(loc)) for n, s in moving0]
        r = [row for row in cross_pairs(mv, static)]
        ok &= judge(r, f"roll {ang:+d} deg: hub + both kitted servos + disc screws + roll output vs roll kitted servo")

    print("ALL OK" if ok else "FAILURES")

    if render_dir:
        from render import render
        os.makedirs(render_dir, exist_ok=True)
        render(os.path.join(render_dir, "hub.png"), [hub.wrapped], ["MH-01 MOTOR_HUB"])
        keep = [s for g in G.values() for n, s in g if "PIN" not in n]
        comp = cq.Compound.makeCompound(keep)
        render(os.path.join(render_dir, "assembly.png"), [comp.wrapped], ["MOTOR_HUB_ASSEMBLY"], hidden=False)
        print("renders in", render_dir)
    return ok


if __name__ == "__main__":
    rd = sys.argv[sys.argv.index("--render") + 1] if "--render" in sys.argv else None
    sys.exit(0 if main(rd) else 1)
