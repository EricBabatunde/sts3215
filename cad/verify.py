"""Re-import an exported part STEP and check: AP214 header, one valid solid, product name, colour, bbox."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
from lib.common import COLOURS


def read_step(path):
    from OCP.STEPCAFControl import STEPCAFControl_Reader
    from OCP.TDocStd import TDocStd_Document
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorType, XCAFDoc_ColorTool
    from OCP.TDF import TDF_LabelSequence
    from OCP.TDataStd import TDataStd_Name
    from OCP.Quantity import Quantity_Color
    from OCP.IFSelect import IFSelect_RetDone
    doc = TDocStd_Document(TCollection_ExtendedString("XmlOcaf"))
    r = STEPCAFControl_Reader(); r.SetColorMode(True); r.SetNameMode(True)
    assert r.ReadFile(path) == IFSelect_RetDone, path
    r.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    ct = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    labs = TDF_LabelSequence(); st.GetFreeShapes(labs)
    out = []
    for i in range(1, labs.Length() + 1):
        lab = labs.Value(i)
        nm = TDataStd_Name()
        name = nm.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), nm) else ""
        col = Quantity_Color()
        has = XCAFDoc_ColorTool.GetColor_s(lab, XCAFDoc_ColorType.XCAFDoc_ColorSurf, col)
        if not has:                                   # colour may sit on the solid sub-shape
            sh = st.GetShape_s(lab)
            has = ct.GetColor(sh, XCAFDoc_ColorType.XCAFDoc_ColorSurf, col)
        rgb = (col.Red(), col.Green(), col.Blue()) if has else None
        out.append((name, rgb, cq.Shape.cast(st.GetShape_s(lab))))
    return out


def non_manifold_edges(shape):
    """edges not shared by exactly two faces (two bodies touching along a line). OCC still calls such a solid valid,
    but SolidWorks cannot knit it and imports it as a surface body, so FeatureWorks cannot run on it."""
    from OCP.TopExp import TopExp
    from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE
    from OCP.TopTools import TopTools_IndexedDataMapOfShapeListOfShape
    from OCP.BRep import BRep_Tool
    from OCP.TopoDS import TopoDS
    m = TopTools_IndexedDataMapOfShapeListOfShape()
    TopExp.MapShapesAndAncestors_s(shape.wrapped, TopAbs_EDGE, TopAbs_FACE, m)
    return sum(1 for i in range(1, m.Extent() + 1)
               if m.FindFromIndex(i).Size() != 2 and not BRep_Tool.Degenerated_s(TopoDS.Edge_s(m.FindKey(i))))


def verify_part(path, label, mat, built):
    errs = []
    head = open(path, errors="ignore").read(4000).upper()
    if "AUTOMOTIVE_DESIGN" not in head:
        errs.append("not AP214")
    items = read_step(path)
    if len(items) != 1:
        errs.append(f"{len(items)} top-level shapes")
    name, rgb, sh = items[0]
    sols = sh.Solids()
    if len(sols) != 1 or not sols[0].isValid():
        errs.append(f"solids={len(sols)} valid={[s.isValid() for s in sols]}")
    if name != label:
        errs.append(f"name {name!r}")
    want = COLOURS[mat]
    if rgb is None or max(abs(a - b) for a, b in zip(rgb, want)) > 0.02:
        errs.append(f"colour {rgb}")
    b0, b1 = built.BoundingBox(), sh.BoundingBox()
    d = max(abs(getattr(b0, k) - getattr(b1, k)) for k in ("xmin", "ymin", "zmin", "xmax", "ymax", "zmax"))
    if d > 0.01:
        errs.append(f"bbox moved {d:.3f}")
    dv = abs(built.Volume() - sh.Volume())
    if dv > 1e-3 * max(1.0, built.Volume()):
        errs.append(f"volume {built.Volume():.3f} -> {sh.Volume():.3f}")
    nm = non_manifold_edges(sh)
    if nm:
        errs.append(f"{nm} non-manifold edge(s): SolidWorks would import a surface body")
    nf = {}
    for f in sh.Faces():
        t = f.geomType(); nf[t] = nf.get(t, 0) + 1
    return errs, nf, (b1.xlen, b1.ylen, b1.zlen)
