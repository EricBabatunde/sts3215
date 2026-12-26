"""Hidden-line renders: vendor body (top row) vs rebuilt part (bottom row), 4 views each.

usage: python render.py OUT.png  [vendor.brep|-]  [rebuilt.step|.brep|-]
Views (world frame of the vendor model): +Z top, -Y front, +X right, ISO.
"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GCPnts import GCPnts_QuasiUniformDeflection
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopoDS import TopoDS, TopoDS_Shape
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder

VIEWS = [("TOP +Z", (0, 0, 1), (1, 0, 0)), ("FRONT -Y", (0, -1, 0), (1, 0, 0)),
         ("RIGHT +X", (1, 0, 0), (0, 1, 0)), ("ISO", (1, -1, 1), (1, 1, 0))]


def load(p):
    if p.endswith(".brep"):
        s = TopoDS_Shape(); BRepTools.Read_s(s, p, BRep_Builder()); return s
    import cadquery as cq
    return cq.importers.importStep(p).val().wrapped


def edges(comp):
    out = []
    if comp is None or comp.IsNull():
        return out
    ex = TopExp_Explorer(comp, TopAbs_EDGE)
    while ex.More():
        c = BRepAdaptor_Curve(TopoDS.Edge_s(ex.Current()))
        d = GCPnts_QuasiUniformDeflection(c, 0.01)
        if d.IsDone() and d.NbPoints() > 1:
            out.append([(d.Value(i).X(), d.Value(i).Y()) for i in range(1, d.NbPoints() + 1)])
        ex.Next()
    return out


def hlr(shape, vdir, xdir):
    algo = HLRBRep_Algo(); algo.Add(shape)
    algo.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*vdir), gp_Dir(*xdir))))
    algo.Update(); algo.Hide(); h = HLRBRep_HLRToShape(algo)
    vis = edges(h.VCompound()) + edges(h.OutLineVCompound()) + edges(h.Rg1LineVCompound())
    hid = edges(h.HCompound()) + edges(h.OutLineHCompound())
    return vis, hid


def draw(ax, shape, vdir, xdir, title, hidden=True):
    vis, hid = hlr(shape, vdir, xdir)
    if hidden:
        for pl in hid:
            ax.plot(*zip(*pl), color="0.7", lw=0.4, ls="--")
    for pl in vis:
        ax.plot(*zip(*pl), color="k", lw=0.6)
    ax.set_aspect("equal"); ax.set_title(title, fontsize=8); ax.tick_params(labelsize=6)
    ax.grid(True, lw=0.2)


def render(out, shapes, labels, hidden=True):
    fig, axs = plt.subplots(len(shapes), 4, figsize=(20, 5 * len(shapes)), squeeze=False)
    for r, (s, lab) in enumerate(zip(shapes, labels)):
        for c, (vn, vd, xd) in enumerate(VIEWS):
            if s is not None:
                draw(axs[r][c], s, vd, xd, f"{lab}  {vn}", hidden)
    fig.tight_layout(); fig.savefig(out, dpi=90); plt.close(fig)


if __name__ == "__main__":
    out = sys.argv[1]
    shapes, labels = [], []
    for p, lab in zip(sys.argv[2:], ["VENDOR", "REBUILT"]):
        if p != "-":
            shapes.append(load(p)); labels.append(lab)
    render(out, shapes, labels)
