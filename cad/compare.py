"""Shape match of a rebuilt part against its vendor body (both in the world frame).

usage: python compare.py PARTMODULE VENDOR_INDEX [STEP]
  missing = vendor - rebuilt, extra = rebuilt - vendor; both should be ~0 unless a deliberate,
  logged change (flags) explains them. Prints where the differences are (bbox per lump).
"""
import os, sys, importlib.util
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
from lib.common import VENDOR
from lib.geom import DX

_cache = {}


def vendor_body(i, path=VENDOR):
    key = (path, i)
    if key not in _cache:
        from measure.inspect_step import load_bodies
        if path not in _cache:
            _cache[path] = load_bodies(path)
        nm, s = _cache[path][i]
        b = cq.Shape.cast(s).translate(cq.Vector(DX, 0, 0))
        if len(b.Shells()) > 1:              # fill sealed internal voids (flag F-06)
            from OCP.BRepClass3d import BRepClass3d
            b = cq.Solid.makeSolid(cq.Shell(BRepClass3d.OuterShell_s(b.wrapped)))
        _cache[key] = b
    return _cache[key]


def lumps(s, minvol=0.01):
    out = []
    for so in s.Solids():
        v = so.Volume()
        if v > minvol:
            bb = so.BoundingBox()
            out.append((v, (bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax)))
    return sorted(out, reverse=True)


def _safe(op):
    for t in (1e-4, None, 1e-3):
        try:
            r = op(t)
            if r is not None and not r.wrapped.IsNull():
                return r
        except Exception:
            pass
    return cq.Compound.makeCompound([])


def sample_compare(new, ref, n=150000, seed=1, tol=1e-3, show=10, cell=1.0):
    """Monte-Carlo symmetric difference: classify random points of the union bbox in both solids.
    Returns (missing_mm3, extra_mm3) estimates and prints clusters of differing points."""
    import random, collections
    from OCP.BRepClass3d import BRepClass3d_SolidClassifier
    from OCP.TopAbs import TopAbs_IN
    from OCP.gp import gp_Pnt
    b1, b2 = ref.BoundingBox(), new.BoundingBox()
    lo = [min(b1.xmin, b2.xmin), min(b1.ymin, b2.ymin), min(b1.zmin, b2.zmin)]
    hi = [max(b1.xmax, b2.xmax), max(b1.ymax, b2.ymax), max(b1.zmax, b2.zmax)]
    vol = (hi[0] - lo[0]) * (hi[1] - lo[1]) * (hi[2] - lo[2])
    cr, cn = BRepClass3d_SolidClassifier(ref.wrapped), BRepClass3d_SolidClassifier(new.wrapped)
    rnd = random.Random(seed); miss = extra = 0
    cells = collections.Counter()
    for _ in range(n):
        p = gp_Pnt(*[rnd.uniform(lo[i], hi[i]) for i in range(3)])
        cr.Perform(p, tol); cn.Perform(p, tol)
        a, b = cr.State() == TopAbs_IN, cn.State() == TopAbs_IN
        if a != b:
            if a: miss += 1
            else: extra += 1
            cells[("MISS" if a else "EXTRA", round(p.X() / cell) * cell, round(p.Y() / cell) * cell,
                   round(p.Z() / cell) * cell)] += 1
    k = vol / n
    print("sampled %d pts: vendor V=%.2f rebuilt V=%.2f  missing ~%.2f  extra ~%.2f mm3 (%.3f%%)  [1 pt = %.3f mm3]" % (
        n, ref.Volume(), new.Volume(), miss * k, extra * k, 100 * (miss + extra) * k / ref.Volume(), k))
    for key, c in cells.most_common(show):
        print("   %-5s ~%.2f mm3 near x %.1f y %.1f z %.1f (world)" % (key[0], c * k, *key[1:]))
    return miss * k, extra * k


def compare(new, ref, show=8):
    common = _safe(lambda t: ref.intersect(new, tol=t)).Volume()
    vm, ve = ref.Volume() - common, new.Volume() - common
    empty = cq.Compound.makeCompound([])
    miss = _safe(lambda t: ref.cut(new, tol=t)) if vm > 0.01 else empty
    extra = _safe(lambda t: new.cut(ref, tol=t)) if ve > 0.01 else empty
    print("vendor V=%.3f  rebuilt V=%.3f  missing %.3f  extra %.3f  (%.3f%% of vendor)" % (
        ref.Volume(), new.Volume(), vm, ve, 100 * (vm + ve) / ref.Volume()))
    for tag, s in (("MISSING", miss), ("EXTRA", extra)):
        for v, b in lumps(s)[:show]:
            print("  %-7s %8.3f mm3  bb x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % (tag, v, b[0], b[3], b[1], b[4], b[2], b[5]))
    return vm, ve


def load_module(path):
    spec = importlib.util.spec_from_file_location("part", path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


if __name__ == "__main__":
    m = load_module(sys.argv[1])
    new, ref = m.build(), vendor_body(int(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else VENDOR)
    if hasattr(m, "deliberate"):            # logged deviations: (cut_from_vendor, add_to_vendor)
        cut, add = m.deliberate()
        if cut is not None: ref = ref.cut(cut)
        if add is not None: ref = ref.fuse(add)
        ref = ref.Solids()[0] if len(ref.Solids()) == 1 else ref
        print("vendor reference adjusted by the part's logged deviations")
    if os.environ.get("BOOL"):
        compare(new, ref)
    sample_compare(new, ref, n=int(os.environ.get("N", "150000")))
