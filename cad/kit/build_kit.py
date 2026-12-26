"""Build the STS3215 mount kit: parts -> STEP -> verify -> demo assembly (servo in cradle) -> checks.

  ~/.venvs/cad/bin/python cad/kit/build_kit.py
Outputs: out/04_mount_kit/
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from lib.common import export_part, write_assy, color, ROOT
from verify import verify_part
from check_assy import interference
from assy.build_assembly import build as build_servo
from kit import mk01_mount_cutter as mk01, mk02_fit_test_cradle as mk02
from kit import mk03_screw_m2_self_tap as mk03
from kit.mk04_m3_fasteners import Bolt, Nut

OUT = os.path.join(ROOT, "out", "04_mount_kit")


def main():
    ok = True
    parts = [(mk01, [(0, 0, 0)]), (mk02, [(0, 0, 0)]), (mk03, mk03.instances()),
             (Bolt, Bolt.instances()), (Nut, Nut.instances())]
    shapes = {}
    for m, inst in parts:
        lb = f"{m.PN}_{m.NAME}"
        s = m.build()
        p = export_part(s, lb, m.MAT, os.path.join(OUT, lb + ".step"))
        errs, nf, size = verify_part(p, lb, m.MAT, s)
        ok &= not errs
        shapes[lb] = (s, m, inst)
        print(f"{'ok  ' if not errs else 'FAIL'} {lb:32s} x{len(inst)} V={s.Volume():9.2f} "
              f"size={size[0]:.2f} x {size[1]:.2f} x {size[2]:.2f} faces={nf} {'; '.join(errs)}")
    # demo assembly: the servo assembly + cradle + 8 screws (cutter left out: it is a tool body)
    _, servo = build_servo()
    assy = cq.Assembly(name="STS3215_MOUNT_KIT_DEMO")
    sub, _ = build_servo()
    assy.add(sub, name="ST3215_SERVO")
    placed = list(servo)
    for lb, (s, m, inst) in shapes.items():
        if m is mk01:
            continue
        for i, t in enumerate(inst):
            nm = lb if len(inst) == 1 else f"{lb}-{i + 1}"
            loc = t if isinstance(t, cq.Location) else cq.Location(cq.Vector(*t))
            assy.add(s, name=nm, loc=loc, color=color(m.MAT))
            placed.append((nm, s.moved(loc), m))
    apath = write_assy(assy, os.path.join(OUT, "STS3215_MOUNT_KIT_DEMO.step"))
    print("demo assembly:", os.path.relpath(apath, ROOT))
    kit_names = {n for n, _, m in placed if m in (mk02, mk03, Bolt, Nut)}
    rows = [r for r in interference(placed) if r[0] in kit_names or r[1] in kit_names]
    for a, b, v, fz in rows:
        bad = v is None or v > 1e-3
        ok &= not bad
        print(f"  {'FAIL' if bad else 'ok  '} {a} x {b}: {'boolean failed' if v is None else f'{v:.5f} mm3'}")
    print("ALL OK" if ok else "FAILURES")
    return ok


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
