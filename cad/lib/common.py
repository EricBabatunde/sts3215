"""Shared helpers: primitives, colours, single-part XCAF STEP export, assembly export."""
import math, os
import cadquery as cq

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_PARTS = os.path.join(ROOT, "out", "01_STEP_parts")
OUT_ASSY = os.path.join(ROOT, "out", "03_STEP_assemblies")
REF = os.path.join(ROOT, "cad", "reference_sts3215")
VENDOR = os.path.join(REF, "ST3215.step")
VENDOR_C = os.path.join(REF, "STS3215_c.step")

# material -> RGB (0..1)
COLOURS = {
    "case_plastic": (0.12, 0.12, 0.13),      # black PA case
    "cover_plastic": (0.16, 0.16, 0.17),
    "aluminium": (0.80, 0.81, 0.83),         # horns
    "steel_black": (0.08, 0.08, 0.08),       # screws
    "steel": (0.55, 0.56, 0.58),
    "brass": (0.80, 0.64, 0.25),
    "connector": (0.95, 0.94, 0.90),         # white PA66 housing
    "copper": (0.85, 0.55, 0.35),
    "pla_red": (0.72, 0.13, 0.10),           # leg structure (femur, tibia, rocker, crank, spacer)
    "pla_grey": (0.30, 0.31, 0.33),          # leg links
    "tpu_white": (0.88, 0.87, 0.83),         # soft sole of the foot
    "pcb_green": (0.10, 0.35, 0.20),         # electronics placeholders
    "battery_blue": (0.12, 0.25, 0.60),      # battery placeholder
}


def cyl(d, p0, direction, length):
    """Cylinder of diameter d starting at p0 along direction for length."""
    v = cq.Vector(*direction).normalized()
    return cq.Solid.makeCylinder(d / 2.0, length, cq.Vector(*p0), v)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def pcd(n, d, start_deg=0.0):
    return [(d / 2 * math.cos(math.radians(start_deg + i * 360.0 / n)),
             d / 2 * math.sin(math.radians(start_deg + i * 360.0 / n))) for i in range(n)]


def as_shape(obj):
    if isinstance(obj, cq.Workplane):
        obj = obj.val() if len(obj.vals()) == 1 else cq.Compound.makeCompound(obj.vals())
    return obj


def single_solid(obj):
    s = as_shape(obj)
    s = s.clean() if hasattr(s, "clean") else s
    sols = s.Solids()
    assert len(sols) == 1, f"expected 1 solid, got {len(sols)}"
    sol = sols[0]
    assert sol.isValid(), "solid not valid"
    return sol


def _ap214():
    from OCP.Interface import Interface_Static
    Interface_Static.SetCVal_s("write.step.schema", "AP214IS")
    Interface_Static.SetCVal_s("write.step.unit", "MM")


def export_part(shape, label, mat, path=None):
    """single body -> STEP AP214 part document (SolidWorks opens it as a part)."""
    from OCP.TDocStd import TDocStd_Document
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorType
    from OCP.TDataStd import TDataStd_Name
    from OCP.Quantity import Quantity_Color, Quantity_TOC_RGB
    from OCP.STEPCAFControl import STEPCAFControl_Writer
    from OCP.STEPControl import STEPControl_AsIs
    from OCP.IFSelect import IFSelect_RetDone
    sol = single_solid(shape)
    path = path or os.path.join(OUT_PARTS, label + ".step")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    doc = TDocStd_Document(TCollection_ExtendedString("XmlOcaf"))
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    ct = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    lab = st.AddShape(sol.wrapped, False)
    TDataStd_Name.Set_s(lab, TCollection_ExtendedString(label))
    r, g, b = COLOURS[mat]
    ct.SetColor(lab, Quantity_Color(r, g, b, Quantity_TOC_RGB), XCAFDoc_ColorType.XCAFDoc_ColorSurf)
    _ap214()
    w = STEPCAFControl_Writer(); w.SetColorMode(True); w.SetNameMode(True)
    w.Transfer(doc, STEPControl_AsIs)
    assert w.Write(path) == IFSelect_RetDone, path
    assert "AUTOMOTIVE_DESIGN" in open(path, errors="ignore").read(4000).upper()
    return path


def write_assy(assy, path):
    _ap214()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    assy.export(path, "STEP", write_pcurves=True)
    assert "AUTOMOTIVE_DESIGN" in open(path, errors="ignore").read(4000).upper()
    return path


def color(mat):
    return cq.Color(*COLOURS[mat])
