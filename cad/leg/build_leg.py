"""Build the right front limb: parts -> STEP -> checks -> assemblies -> static / sweep / roll checks -> renders.

  python cad/leg/build_leg.py                 everything
  python cad/leg/build_leg.py --only LG-01    one part (its checks and its picture)
Outputs in out/07_leg/. Every number comes from cad/leg/leg_interface.py.
"""
import importlib, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from lib.common import export_part, ROOT
from verify import verify_part
from leg import leg_interface as L

OUT = os.path.join(ROOT, "out", "07_leg")
PARTS = ["lg01_knee_crank", "lg02_short_link", "lg03_rocker", "lg04_long_link", "lg04b_long_link_623zz",
         "lg05_femur", "lg07_hip_spacer", "lg06_tibia"]
RHO_PLA = 1.24e-3                      # g/mm3, solid PLA [assumed]
ANALYTIC = {"PLANE", "CYLINDER", "CONE", "TORUS"}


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
    bad = {t: n for t, n in nf.items() if t not in ANALYTIC}
    if bad:
        errs.append(f"non-analytic faces {bad}")
    cyl, worst = z_cylinders(back), 0.0
    for p in m.PINS_USED:
        d = min((((x - L.PINS[p][0]) ** 2 + (y - L.PINS[p][1]) ** 2) ** 0.5 for _, x, y in cyl), default=9.9)
        worst = max(worst, d)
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


if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    ok, _ = build_parts(only)
    if not only or only == "HW":
        ok &= build_hardware()
    print("ALL OK" if ok else "FAILURES")
    sys.exit(0 if ok else 1)
