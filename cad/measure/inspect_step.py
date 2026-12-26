"""B-rep inspector for the vendor STEP (stands in for the drawing view extractor).

usage:
  python inspect_step.py STEP                    list leaf bodies: name, bbox, volume, face types
  python inspect_step.py STEP --dump N           dump analytic faces of body N (planes, cyl, cone, torus)
  python inspect_step.py STEP --section N AX V   section body N with plane AX=V (AX in x,y,z): lines/arcs
  python inspect_step.py STEP --save DIR         write each body as DIR/<i>_<name>.brep (world placement)

Bodies are numbered in XCAF traversal order; all coordinates are world mm.
"""
import sys, math, re, os, collections
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDF import TDF_LabelSequence
from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID, TopAbs_EDGE
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface, BRepAdaptor_Curve
from OCP.GeomAbs import (GeomAbs_Plane, GeomAbs_Cylinder, GeomAbs_Cone, GeomAbs_Torus,
                         GeomAbs_Sphere, GeomAbs_BSplineSurface, GeomAbs_Line, GeomAbs_Circle,
                         GeomAbs_SurfaceOfExtrusion, GeomAbs_SurfaceOfRevolution)
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.gp import gp_Pln, gp_Pnt, gp_Dir
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder

STYPE = {GeomAbs_Plane: "PLANE", GeomAbs_Cylinder: "CYL", GeomAbs_Cone: "CONE", GeomAbs_Torus: "TORUS",
         GeomAbs_Sphere: "SPHERE", GeomAbs_BSplineSurface: "BSPL",
         GeomAbs_SurfaceOfExtrusion: "EXTR", GeomAbs_SurfaceOfRevolution: "REV"}


def decode(s):
    """decode STEP \\X2\\....\\X0\\ unicode escapes"""
    def rep(m):
        h = m.group(1)
        return "".join(chr(int(h[i:i + 4], 16)) for i in range(0, len(h), 4))
    return re.sub(r"\\X2\\([0-9A-Fa-f]+)\\X0\\", rep, s)


def label_name(lab):
    n = TDataStd_Name()
    if lab.FindAttribute(TDataStd_Name.GetID_s(), n):
        return decode(n.Get().ToExtString())
    return "?"


def load_bodies(path):
    """-> list of (path_name, shape_in_world)"""
    doc = TDocStd_Document(TCollection_ExtendedString("XmlOcaf"))
    r = STEPCAFControl_Reader(); r.SetNameMode(True); r.SetColorMode(True)
    assert r.ReadFile(path) == 1, path
    r.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    out = []

    def walk(lab, loc, pname):
        if st.IsReference_s(lab):
            ref = TDF_Label_()
            st.GetReferredShape_s(lab, ref)
            walk(ref, loc.Multiplied(st.GetLocation_s(lab)), pname + "/" + label_name(lab))
            return
        if st.IsAssembly_s(lab):
            seq = TDF_LabelSequence(); st.GetComponents_s(lab, seq)
            for i in range(1, seq.Length() + 1):
                walk(seq.Value(i), loc, pname)
            return
        shp = st.GetShape_s(lab)
        nm = pname + "|" + label_name(lab)
        ex = TopExp_Explorer(shp, TopAbs_SOLID)
        k = 0
        while ex.More():
            out.append((nm + (f"#{k}" if k else ""), ex.Current().Moved(loc)))
            k += 1; ex.Next()

    from OCP.TDF import TDF_Label as TDF_Label_
    globals()["TDF_Label_"] = TDF_Label_
    roots = TDF_LabelSequence(); st.GetFreeShapes(roots)
    for i in range(1, roots.Length() + 1):
        walk(roots.Value(i), TopLoc_Location(), "")
    return out


def bbox(s):
    b = Bnd_Box(); BRepBndLib.AddOptimal_s(s, b, False, False)
    return b.Get()


def volume(s):
    g = GProp_GProps(); BRepGProp.VolumeProperties_s(s, g); return g.Mass()


def faces(s):
    ex = TopExp_Explorer(s, TopAbs_FACE)
    while ex.More():
        yield TopoDS.Face_s(ex.Current()); ex.Next()


def f3(p): return "(%.3f,%.3f,%.3f)" % (p.X(), p.Y(), p.Z())


def face_area(f):
    g = GProp_GProps(); BRepGProp.SurfaceProperties_s(f, g); return g.Mass()


def dump(s):
    rows = []
    for f in faces(s):
        a = BRepAdaptor_Surface(f); t = a.GetType(); bb = bbox(f)
        box = "bb[%.2f %.2f %.2f | %.2f %.2f %.2f]" % bb
        ar = face_area(f)
        if t == GeomAbs_Plane:
            p = a.Plane(); n = p.Axis().Direction(); o = p.Location()
            d = n.X() * o.X() + n.Y() * o.Y() + n.Z() * o.Z()
            rows.append(("PLANE", "n=(%.3f,%.3f,%.3f) d=%.3f A=%.2f %s" % (n.X(), n.Y(), n.Z(), d, ar, box)))
        elif t == GeomAbs_Cylinder:
            c = a.Cylinder(); ax = c.Axis()
            rows.append(("CYL", "D=%.3f axis=%s loc=%s A=%.2f %s" % (2 * c.Radius(), f3(ax.Direction()), f3(ax.Location()), ar, box)))
        elif t == GeomAbs_Cone:
            c = a.Cone(); ax = c.Axis()
            rows.append(("CONE", "Rref=%.3f half=%.2fdeg axis=%s loc=%s A=%.2f %s" % (c.RefRadius(), math.degrees(c.SemiAngle()), f3(ax.Direction()), f3(ax.Location()), ar, box)))
        elif t == GeomAbs_Torus:
            c = a.Torus(); ax = c.Axis()
            rows.append(("TORUS", "R=%.3f r=%.3f axis=%s loc=%s A=%.2f %s" % (c.MajorRadius(), c.MinorRadius(), f3(ax.Direction()), f3(ax.Location()), ar, box)))
        else:
            rows.append((STYPE.get(t, str(t)), "A=%.2f %s" % (ar, box)))
    rows.sort()
    for k, v in rows: print(k, v)


def section(s, ax, v):
    n = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[ax]
    pln = gp_Pln(gp_Pnt(*[v * c for c in n]), gp_Dir(*n))
    sec = BRepAlgoAPI_Section(s, pln); sec.Build()
    ex = TopExp_Explorer(sec.Shape(), TopAbs_EDGE); rows = set()
    while ex.More():
        e = TopoDS.Edge_s(ex.Current()); c = BRepAdaptor_Curve(e)
        p0, p1 = c.Value(c.FirstParameter()), c.Value(c.LastParameter())
        if c.GetType() == GeomAbs_Line:
            rows.add("L %s-%s len=%.3f" % (f3(p0), f3(p1), p0.Distance(p1)))
        elif c.GetType() == GeomAbs_Circle:
            ci = c.Circle(); ang = math.degrees(c.LastParameter() - c.FirstParameter())
            rows.add("A c=%s D=%.3f sweep=%.1f %s-%s" % (f3(ci.Location()), 2 * ci.Radius(), ang, f3(p0), f3(p1)))
        else:
            rows.add("C type=%s %s-%s" % (c.GetType(), f3(p0), f3(p1)))
        ex.Next()
    for r in sorted(rows): print(r)


if __name__ == "__main__":
    path = sys.argv[1]
    bodies = load_bodies(path)
    if len(sys.argv) == 2:
        for i, (nm, s) in enumerate(bodies):
            cnt = collections.Counter(STYPE.get(BRepAdaptor_Surface(f).GetType(), "OTHER") for f in faces(s))
            bb = bbox(s)
            print("%2d %-50s V=%9.2f bb=[%.2f %.2f %.2f | %.2f %.2f %.2f] size=(%.2f %.2f %.2f) %s" % (
                i, nm, volume(s), *bb, bb[3] - bb[0], bb[4] - bb[1], bb[5] - bb[2], dict(cnt)))
    elif sys.argv[2] == "--dump":
        dump(bodies[int(sys.argv[3])][1])
    elif sys.argv[2] == "--section":
        section(bodies[int(sys.argv[3])][1], sys.argv[4], float(sys.argv[5]))
    elif sys.argv[2] == "--save":
        os.makedirs(sys.argv[3], exist_ok=True)
        for i, (nm, s) in enumerate(bodies):
            safe = re.sub(r"[^A-Za-z0-9_.-]+", "_", nm.split("|")[-1]) or "body"
            BRepTools.Write_s(s, os.path.join(sys.argv[3], f"{i:02d}_{safe}.brep"))
