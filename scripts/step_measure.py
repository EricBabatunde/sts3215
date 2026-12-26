#!/usr/bin/env python3
"""
List every part in a STEP assembly with its volume, solid mass, position and Z-axis holes.
Needs: pip install cadquery-ocp   (needs version 8, tested with 8.0.1.1.0, Python 3.11 to 3.14)

    python scripts/step_measure.py "cad/reference_24dec/rev4 limb assembly.STEP"
    python scripts/step_measure.py part.STEP --density 1.24 --holes --match "CAM|link|leg"

Mass is volume x density for a SOLID part; it is not a sliced print mass. Bought parts (servos, bearings, screws)
must be given their real mass instead. Coordinates are in the assembly frame of the file.
Holes: centres (X, Y) and radii of cylindrical faces whose axis is parallel to Z (mm). Outer rounds are listed too.
"""
import argparse
import re

from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepGProp import BRepGProp
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.GProp import GProp_GProps
from OCP.collections import Sequence_TDF_Label
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_Label
from OCP.TDocStd import TDocStd_Document
from OCP.TopAbs import TopAbs_FACE
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool


def name_of(label):
    n = TDataStd_Name()
    return n.Get().ToExtString() if label.FindAttribute(TDataStd_Name.GetID_s(), n) else "?"


def walk(label, loc, path, out):
    """Collect (path, shape placed in the assembly frame) for every simple part below a label."""
    ref = TDF_Label()
    if XCAFDoc_ShapeTool.IsReference_s(label):
        loc = loc.Multiplied(XCAFDoc_ShapeTool.GetLocation_s(label))
        XCAFDoc_ShapeTool.GetReferredShape_s(label, ref)
        label = ref
    path = path + [name_of(label)]
    if XCAFDoc_ShapeTool.IsAssembly_s(label):
        kids = Sequence_TDF_Label()
        XCAFDoc_ShapeTool.GetComponents_s(label, kids)
        for i in range(1, kids.Length() + 1):
            walk(kids.Value(i), loc, path, out)
    else:
        out.append((path, XCAFDoc_ShapeTool.GetShape_s(label).Moved(loc)))


def load(fn):
    doc = TDocStd_Document(TCollection_ExtendedString("doc"))
    r = STEPCAFControl_Reader()
    r.SetNameMode(True)
    if r.ReadFile(fn) != IFSelect_RetDone:
        raise SystemExit(f"cannot read {fn}")
    r.Transfer(doc)
    tool = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    free, out = Sequence_TDF_Label(), []
    tool.GetFreeShapes(free)
    for i in range(1, free.Length() + 1):
        walk(free.Value(i), TopLoc_Location(), [], out)
    return doc, out


def volume(shape):
    g = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, g)
    return abs(g.Mass()), g.CentreOfMass()


def bbox(shape):
    b = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape, b, False, False)
    lo, hi = b.CornerMin(), b.CornerMax()
    return (lo.X(), lo.Y(), lo.Z()), (hi.X(), hi.Y(), hi.Z())


def z_cylinders(shape):
    found = set()
    ex = TopExp_Explorer(shape, TopAbs_FACE)
    while ex.More():
        s = BRepAdaptor_Surface(TopoDS.Face(ex.Current()))
        if s.GetType() == GeomAbs_Cylinder:
            c = s.Cylinder()
            d, p = c.Axis().Direction(), c.Axis().Location()
            if abs(d.Z()) > 0.9999:
                found.add((round(p.X(), 2) + 0.0, round(p.Y(), 2) + 0.0, round(c.Radius(), 2)))
        ex.Next()
    return sorted(found, key=lambda h: (h[2], h[0], h[1]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--density", type=float, default=1.24, help="g/cm3 (PLA 1.24)")
    ap.add_argument("--match", default="", help="regular expression on the part path")
    ap.add_argument("--holes", action="store_true", help="also list cylinders parallel to Z")
    a = ap.parse_args()
    _doc, parts = load(a.file)
    print(f"{'cm3':>7} {'g solid':>8}  {'X min..max':>16} {'Y min..max':>16} {'Z min..max':>16}  part")
    for path, shape in parts:
        p = " / ".join(path)
        if a.match and not re.search(a.match, p, re.I):
            continue
        v, _ = volume(shape)
        lo, hi = bbox(shape)
        span = " ".join(f"{l:7.1f}..{h:7.1f}" for l, h in zip(lo, hi))
        print(f"{v/1000:7.2f} {v/1000*a.density:8.1f}  {span}  {p}")
        if a.holes:
            for x, y, r in z_cylinders(shape):
                print(f"{'':18}cylinder  X {x:8.2f}  Y {y:8.2f}  r {r:.2f}")
