"""Assembly checks: pairwise interference, Waveshare envelope and interface dimensions."""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
from lib.geom import DX

TOL_V = 1e-3          # mm3: anything above is an interference
TOL_D = 0.15          # mm: Waveshare dims


def common_volume(a, b):
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
    from OCP.TopTools import TopTools_ListOfShape
    for fz in (0.0, 1e-5, 1e-4):
        op = BRepAlgoAPI_Common()
        la, lb = TopTools_ListOfShape(), TopTools_ListOfShape()
        la.Append(a.wrapped); lb.Append(b.wrapped)
        op.SetArguments(la); op.SetTools(lb)
        if fz: op.SetFuzzyValue(fz)
        op.Build()
        if op.IsDone():
            return cq.Shape.cast(op.Shape()).Volume(), fz
    return None, None


def interference(placed):
    rows = []
    for (na, sa, _), (nb, sb, _) in itertools.combinations(placed, 2):
        ba, bb = sa.BoundingBox(), sb.BoundingBox()
        if (ba.xmax < bb.xmin or bb.xmax < ba.xmin or ba.ymax < bb.ymin or bb.ymax < ba.ymin
                or ba.zmax < bb.zmin or bb.zmax < ba.zmin):
            continue
        v, fz = common_volume(sa, sb)
        rows.append((na, nb, v, fz))
    return rows


def hole_centres(shape, d, tol=0.01):
    out = set()
    for f in shape.Faces():
        if f.geomType() != "CYLINDER":
            continue
        from OCP.BRepAdaptor import BRepAdaptor_Surface
        c = BRepAdaptor_Surface(f.wrapped).Cylinder()
        if abs(2 * c.Radius() - d) < tol:
            p = c.Location(); ax = c.Axis().Direction()
            if abs(abs(ax.Y()) - 1) < 1e-6:
                out.add((round(p.X() - DX, 3), round(p.Z(), 3)))
    return sorted(out)


def dims(placed):
    by = {n: s for n, s, _ in placed}
    case = by["ST-01_MIDDLE_CASE"].fuse(by["ST-02_TOP_COVER"]).fuse(by["ST-03_BOTTOM_COVER"])
    bb = case.BoundingBox()
    hd, hi = by["ST-04_DRIVE_HORN"].BoundingBox(), by["ST-05_IDLER_HORN"].BoundingBox()
    sg = hole_centres(by["ST-02_TOP_COVER"], 1.6)
    xg = hole_centres(by["ST-03_BOTTOM_COVER"], 1.6)
    horn_pcd = hole_centres(by["ST-04_DRIVE_HORN"], 3.0)
    xl = bb.xmin - DX
    rows = [
        ("case length X", 45.22, bb.xlen),
        ("case width Z", 24.72, bb.zlen),
        ("height rail to rail (32): SG Y 6.40 / XG Y -25.60 faces", 32.00, 6.40 - (-25.60)),
        ("height over covers (35): SG Y 7.50 / XG Y -27.50 faces", 35.00, 7.50 - (-27.50)),
        ("over horns (37.25)", 37.25, hd.ymax - hi.ymin),
        ("drive horn dia", 19.20, hd.xlen),
        ("idler horn dia", 19.20, hi.xlen),
        ("horn axis from left end (10.11)", 10.11, -25.5 - xl),
    ]
    # the two heights above use the cover faces: confirm those faces exist
    ys = sorted({round(f.Center().y, 3) for n in ("ST-02_TOP_COVER", "ST-03_BOTTOM_COVER")
                 for f in by[n].Faces() if f.geomType() == "PLANE" and abs(abs(f.normalAt().y) - 1) < 1e-6})
    for y in (6.40, -25.60, 7.50, -27.50):
        assert any(abs(y - v) < 1e-3 for v in ys), f"no cover face at Y {y}"
    xs_sg = sorted({x for x, _ in sg}); zs_sg = sorted({z for _, z in sg})
    xs_xg = sorted({x for x, _ in xg}); zs_xg = sorted({z for _, z in xg})
    rows += [
        ("front M2 holes: first from left end (18.41)", 18.41, xs_sg[0] - xl),
        ("front M2 holes: X pitch (20.7)", 20.70, xs_sg[-1] - xs_sg[0]),
        ("front M2 holes: right one to right end (6.11)", 6.11, (bb.xmax - DX) - xs_sg[-1]),
        ("front M2 holes: Z pitch (20.5)", 20.50, zs_sg[-1] - zs_sg[0]),
        ("back M2 holes: X pitch (24.45)", 24.45, xs_xg[-1] - xs_xg[0]),
        ("back M2 holes: Z pitch (20.5)", 20.50, zs_xg[-1] - zs_xg[0]),
        ("horn PCD (14)", 14.00, max(abs(x + 25.5) for x, _ in horn_pcd) * 2),
    ]
    return rows, dict(sg=sg, xg=xg, pcd=horn_pcd)


def report(placed):
    lines, ok = [], True
    rows = interference(placed)
    lines.append("## Interference (pairs whose boxes touch)")
    for a, b, v, fz in rows:
        bad = v is None or v > TOL_V
        ok &= not bad
        lines.append(f"  {'FAIL' if bad else 'ok  '} {a} x {b}: "
                     + ("boolean failed" if v is None else f"{v:.5f} mm3") + (f" (fuzzy {fz})" if fz else ""))
    dm, holes = dims(placed)
    lines.append("## Waveshare dimensions")
    for name, want, got in dm:
        bad = abs(want - got) > TOL_D
        ok &= not bad
        lines.append(f"  {'FAIL' if bad else 'ok  '} {name}: stated {want:.2f}  model {got:.3f}")
    lines.append(f"  front holes {holes['sg']}  back holes {holes['xg']}")
    return ok, lines


if __name__ == "__main__":
    from assy.build_assembly import build
    _, placed = build()
    ok, lines = report(placed)
    print("\n".join(lines)); print("ALL OK" if ok else "FAILURES")
