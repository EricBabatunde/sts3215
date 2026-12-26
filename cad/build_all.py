"""Rebuild everything: parts -> STEP -> re-import verify -> assembly -> checks -> MEASUREMENT_LOG.md.

  ~/.venvs/cad/bin/python cad/build_all.py            # build, verify, assemble, check, log
  ~/.venvs/cad/bin/python cad/build_all.py --compare  # also re-run the vendor shape comparison (slow)
"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib.common import export_part, OUT_PARTS, ROOT
from registry import load, label
from verify import verify_part, read_step
import check_assy
from assy.build_assembly import build as build_assy, export as export_assy
import make_log


def main(compare=False):
    t0 = time.time()
    shapes, results = {}, []
    for m, inst in load():
        lb = label(m)
        s = m.build()
        path = export_part(s, lb, m.MAT, os.path.join(OUT_PARTS, lb + ".step"))
        errs, nf, size = verify_part(path, lb, m.MAT, s)
        shapes[lb] = s
        results.append(dict(m=m, label=lb, path=path, errs=errs, faces=nf, size=size, n=len(inst),
                            vol=s.Volume(), log=list(getattr(m, "FILLET_LOG", []))))
        print(f"{'ok  ' if not errs else 'FAIL'} {lb:28s} x{len(inst)}  V={s.Volume():10.3f}  "
              f"faces={nf}  {'; '.join(errs)}")
    assy, placed = build_assy(shapes)
    apath = export_assy(assy)
    names = sorted({n for n, _, _ in read_step_names(apath)})
    print("assembly:", os.path.relpath(apath, ROOT), f"({len(placed)} instances, {len(names)} names read back)")
    ok, lines = check_assy.report(placed)
    print("\n".join(lines))
    cmp = make_log.run_compares() if compare else make_log.load_compares()
    make_log.write(results, lines, ok, apath, cmp)
    good = ok and all(not r["errs"] for r in results)
    print("ALL OK" if good else "FAILURES", f"({time.time() - t0:.0f} s)")
    return good


def read_step_names(path):
    """Instance / product names found in the assembly file."""
    import re
    txt = open(path, errors="ignore").read()
    return [(n, None, None) for n in re.findall(r"PRODUCT\('([^']*)'", txt)]


if __name__ == "__main__":
    sys.exit(0 if main(compare="--compare" in sys.argv) else 1)
