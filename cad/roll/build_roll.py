"""Build the roll servo mount: RM-01 -> STEP -> verify -> demo assembly (mount + 2 kitted STS3215) -> checks.

  ~/.venvs/cad/bin/python cad/roll/build_roll.py [--render DIR]
Outputs: out/06_roll_mount/RM-01_ROLL_SERVO_MOUNT.step, out/06_roll_mount/ROLL_SERVO_ASSEMBLY.step
Checks: part verify; interference between ALL parts (mount, both kits incl. bolts and nuts);
roll clearance (dummy hub at 0/+-30/+-60/+-90 deg about each roll axis + a radius-55 disc);
mount extent vs the hub sweep plane; nut / seat / bolt-tip numbers.
"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from lib.common import export_part, write_assy, color, ROOT, box
from verify import verify_part
from check_assy import interference, common_volume, TOL_V
from kit.kitted import build_kitted, place_shapes
from kit import interface as I
from roll import rm01_roll_servo_mount as rm

OUT = os.path.join(ROOT, "out", "06_roll_mount")
ANGLES = (0, 30, -30, 60, -60, 90, -90)


def dummy_hub(kind="plate"):
    """Hub stand-in in the SERVO frame: boss dia 22 x 3.0 from the disc face (Y 9.6, bore 6.5 for the
    centre horn screw head, which reaches Y 11.95) + 10 mm plate (75 x 70, centred) or disc r 55 from Y 12.6."""
    y0 = I.DISC_FACE_Y + 3.0                                   # 12.6 hub end face
    boss = cq.Solid.makeCylinder(11.0, 3.0, cq.Vector(0, I.DISC_FACE_Y, 0), cq.Vector(0, 1, 0))
    boss = boss.cut(cq.Solid.makeCylinder(3.25, 3.2, cq.Vector(0, I.DISC_FACE_Y - 0.1, 0), cq.Vector(0, 1, 0)))
    if kind == "plate":
        p = box(-37.5, 37.5, y0, y0 + 10, -35, 35)
    else:
        p = cq.Solid.makeCylinder(55.0, 10.0, cq.Vector(0, y0, 0), cq.Vector(0, 1, 0))
    return boss.fuse(p).clean()


def overlaps(sa, sb):
    a, b = sa.BoundingBox(), sb.BoundingBox()
    return not (a.xmax < b.xmin or b.xmax < a.xmin or a.ymax < b.ymin or b.ymax < a.ymin
                or a.zmax < b.zmin or b.zmax < a.zmin)


def main(render_dir=None):
    ok = True
    t0 = time.time()
    lb = f"{rm.PN}_{rm.NAME}"
    mount = rm.build()
    p = export_part(mount, lb, rm.MAT, os.path.join(OUT, lb + ".step"))
    errs, nf, size = verify_part(p, lb, rm.MAT, mount)
    ok &= not errs and "BSPLINE" not in nf
    print(f"{'ok  ' if not errs else 'FAIL'} {lb} V={mount.Volume():.1f} mm3 size={size[0]:.2f} x {size[1]:.2f} x "
          f"{size[2]:.2f} faces={nf} {'; '.join(errs)}")

    # ---- demo assembly -----------------------------------------------------------------------------
    assy = cq.Assembly(name="ROLL_SERVO_ASSEMBLY")
    assy.add(mount, name=lb, color=color(rm.MAT))
    placed = [(lb, mount, rm)]
    for tag, loc in (("R", rm.LOC_R), ("L", rm.LOC_L)):
        ka, kp = build_kitted(bolts=True, nuts=True)
        assy.add(ka, name=f"KITTED_STS3215_{tag}", loc=loc)
        placed += place_shapes(kp, loc, prefix=f"{tag}:")
    apath = write_assy(assy, os.path.join(OUT, "ROLL_SERVO_ASSEMBLY.step"))
    print("assembly:", os.path.relpath(apath, ROOT), f"({len(placed)} bodies)")
    for tag, loc in (("R", rm.LOC_R), ("L", rm.LOC_L)):
        (x, y, z), (rx, ry, rz) = loc.toTuple()
        print(f"  KITTED_STS3215_{tag}: translate ({x:.3f}, {y:.3f}, {z:.3f})  rot XYZ ({rx:.1f}, {ry:.1f}, {rz:.1f})")

    # ---- numbers -----------------------------------------------------------------------------------
    print("key numbers (mount frame):")
    for tag, loc in (("R", rm.LOC_R), ("L", rm.LOC_L)):
        d = cq.Vertex.makeVertex(0, I.DISC_FACE_Y, 0).moved(loc).toTuple()
        print(f"  {tag} disc face centre ({d[0]:.3f}, {d[1]:.3f}, {d[2]:.3f})")
    print(f"  ear seat X +-{rm.SEAT_X:.3f}, nut pocket X {rm.NUT_X0:.3f}..{rm.NUT_X1:.3f} (top 3.0 below seat: "
          f"{rm.SEAT_X - rm.NUT_X1:.3f}), bolt tip X {rm.OFF - 1.0:.3f}, hole free to X {rm.FL_X0 - 0.5:.2f}")
    print(f"  ear holes (Y, Z): {[(round(y, 3), z) for y, z in rm.EAR_HOLES_YZ]} at X +-{rm.SEAT_X}")
    print(f"  body holes (X, face Y, Z): {rm.BODY_HOLES}")
    bb = mount.BoundingBox()
    sweep_ok = bb.xmax <= rm.SWEEP_LIMIT_X + 1e-6 and -bb.xmin <= rm.SWEEP_LIMIT_X + 1e-6
    ok &= sweep_ok
    print(f"  {'ok  ' if sweep_ok else 'FAIL'} mount |X| max {max(bb.xmax, -bb.xmin):.3f} <= sweep limit "
          f"{rm.SWEEP_LIMIT_X:.3f} (servo Y 11.6)")

    # ---- interference: all pairs -------------------------------------------------------------------
    print("interference (all pairs with touching boxes):")
    rows = interference(placed)
    nbad = 0
    for a, b, v, fz in rows:
        bad = v is None or v > TOL_V
        nbad += bad
        if bad or lb in (a, b) or a[:2] != b[:2]:
            print(f"  {'FAIL' if bad else 'ok  '} {a} x {b}: {'boolean failed' if v is None else f'{v:.5f} mm3'}"
                  + (f" (fuzzy {fz})" if fz else ""))
    print(f"  {len(rows)} pairs checked, {nbad} clashes (pairs inside one kit printed only if they clash)")
    ok &= nbad == 0

    # ---- roll clearance ----------------------------------------------------------------------------
    print("roll clearance (dummy hub vs mount + both kits):")
    worst = 0.0
    for tag, loc in (("R", rm.LOC_R), ("L", rm.LOC_L)):
        for kind, angs in (("plate", ANGLES), ("disc55", (0,))):
            h0 = dummy_hub(kind)
            for ang in angs:
                h = h0.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), ang).moved(loc)
                hits = []
                for n, s, _ in placed:
                    if not overlaps(h, s):
                        continue
                    v, _ = common_volume(h, s)
                    if v is None or v > TOL_V:
                        hits.append((n, v))
                    worst = max(worst, v or 0.0)
                ok &= not hits
                print(f"  {'FAIL' if hits else 'ok  '} {tag} {kind:6s} {ang:+4d} deg: "
                      + (", ".join(f"{n} {v}" for n, v in hits) if hits else "no interference"))
    print(f"  max common volume {worst:.6f} mm3")
    print(f"time {time.time() - t0:.0f} s")
    print("ALL OK" if ok else "FAILURES")

    if render_dir:
        from render import render
        os.makedirs(render_dir, exist_ok=True)
        render(os.path.join(render_dir, "rm01_mount.png"), [mount.wrapped], ["RM-01 mount"])
        keep = ("RM-01", "MK-02", "ST-01", "ST-02", "ST-03", "ST-04", "ST-05", "MK-04", "ST-07")
        comp = cq.Compound.makeCompound([s for n, s, _ in placed if n.split(":")[-1].startswith(keep)])
        hub = dummy_hub("plate").rotate(cq.Vector(), cq.Vector(0, 1, 0), 30).moved(rm.LOC_R)
        render(os.path.join(render_dir, "roll_assembly.png"), [comp.wrapped,
               cq.Compound.makeCompound([comp, hub]).wrapped], ["assembly", "assembly + dummy hub R @30deg"])
        print("renders in", render_dir)
    return ok


if __name__ == "__main__":
    rd = sys.argv[sys.argv.index("--render") + 1] if "--render" in sys.argv else None
    sys.exit(0 if main(rd) else 1)
