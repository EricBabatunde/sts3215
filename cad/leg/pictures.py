"""Pictures for out/07_leg/renders: shaded 4-view part sheets (new beside rev4), assembly views, pin sections.

Shading uses VTK off screen (comes with CadQuery; on a machine without a display it needs libosmesa6)."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import cadquery as cq
from lib.common import COLOURS, ROOT

OUT = os.path.join(ROOT, "out", "07_leg", "renders")
VIEWS = [("from +Z (outboard)", (0, 0, 1), (0, 1, 0)), ("from -Z (hub side)", (0, 0, -1), (0, 1, 0)),
         ("from -Y", (0, -1, 0), (0, 0, 1)), ("isometric", (0.55, -0.9, 1.0), (0, 0, 1))]


def shot(items, view, up, size=(900, 700), zoom=1.0, focus=None, scale=None):
    """items [(shape, rgb)] -> RGB image, parallel projection."""
    import vtk
    from vtk.util.numpy_support import vtk_to_numpy
    ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1)
    for s, c in items:
        pd = s.toVtkPolyData(0.04, 0.15, True)
        m = vtk.vtkPolyDataMapper(); m.SetInputData(pd); m.ScalarVisibilityOff()
        a = vtk.vtkActor(); a.SetMapper(m); p = a.GetProperty()
        p.SetColor(*[min(1.0, 0.10 + 0.95 * v) for v in c]); p.SetAmbient(0.35); p.SetDiffuse(0.75); p.SetSpecular(0.1)
        ren.AddActor(a)
        pts, ca = vtk.vtkPoints(), vtk.vtkCellArray()         # B-rep edges as thin dark lines
        for e in s.Edges():
            n = 2 if e.geomType() == "LINE" else 24
            ca.InsertNextCell(n)
            for q in e.positions([i / (n - 1) for i in range(n)]):
                ca.InsertCellPoint(pts.InsertNextPoint(q.x, q.y, q.z))
        lp = vtk.vtkPolyData(); lp.SetPoints(pts); lp.SetLines(ca)
        lm = vtk.vtkPolyDataMapper(); lm.SetInputData(lp); lm.SetResolveCoincidentTopologyToPolygonOffset()
        la = vtk.vtkActor(); la.SetMapper(lm); la.GetProperty().SetColor(0.05, 0.05, 0.05)
        la.GetProperty().SetLineWidth(1.2); ren.AddActor(la)
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetSize(*size); w.SetMultiSamples(8); w.AddRenderer(ren)
    cam = ren.GetActiveCamera(); cam.ParallelProjectionOn()
    cam.SetFocalPoint(0, 0, 0); cam.SetPosition(*view); cam.SetViewUp(*up); ren.ResetCamera()
    if focus is not None:
        d = [a - b for a, b in zip(cam.GetPosition(), cam.GetFocalPoint())]
        cam.SetFocalPoint(*focus); cam.SetPosition(*[f + v for f, v in zip(focus, d)])
    if scale:
        cam.SetParallelScale(scale)
    cam.Zoom(zoom); ren.ResetCameraClippingRange(); w.Render()
    f = vtk.vtkWindowToImageFilter(); f.SetInput(w); f.ReadFrontBufferOff(); f.Update(); im = f.GetOutput()
    x, y, _ = im.GetDimensions()
    return vtk_to_numpy(im.GetPointData().GetScalars()).reshape(y, x, -1)[::-1].copy()


def sheet(path, rows, dpi=150):
    """rows [(label, [(shape, rgb)])] -> 4 views per row, one scale per column so sizes compare."""
    fig, ax = plt.subplots(len(rows), 4, figsize=(16, 3.4 * len(rows)), squeeze=False)
    for c, (vn, vd, up) in enumerate(VIEWS):
        diag = max(cq.Compound.makeCompound([s for s, _ in it]).BoundingBox().DiagonalLength for _, it in rows)
        for r, (lab, it) in enumerate(rows):
            ax[r][c].imshow(shot(it, vd, up, size=(760, 640), scale=diag * 0.47)); ax[r][c].axis("off")
            ax[r][c].set_title(f"{lab}: {vn}" if c == 0 else vn, fontsize=9)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fig.tight_layout(); fig.savefig(path, dpi=dpi); plt.close(fig)
    return path


def part_sheet(mod, solid, extra=()):
    from leg import rev4
    rows = [(f"{mod.PN} {mod.NAME}", [(solid, COLOURS[mod.MAT])])] + list(extra)
    if hasattr(mod, "PREVIOUS"):               # the version of this part that the current one replaced
        rows.append((mod.PREVIOUS[0], [(mod.PREVIOUS[1](), (0.80, 0.72, 0.52))]))
    if mod.OLD:                                # a new part has nothing to compare with
        old = rev4.on_pins(mod.OLD, mod.PART)
        rows.append(("rev4 " + "+".join(f"body {i}" for i in mod.OLD), [(old, (0.55, 0.60, 0.68))]))
    return sheet(os.path.join(OUT, f"{mod.PN}_{mod.NAME}.png"), rows)
