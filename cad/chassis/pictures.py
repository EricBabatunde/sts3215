"""Shaded pictures of the robot (VTK off screen, as leg/pictures.py, but one mesh per distinct solid)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from lib.common import COLOURS
from chassis import robot as B
from chassis.build_chassis import OUT

RENDERS = os.path.join(OUT, "renders")
TINT = {"MH-01": (0.46, 0.47, 0.50), "RM-01": (0.46, 0.47, 0.50), "RM-01B": (0.46, 0.47, 0.50), "MK-02": (0.62, 0.64, 0.68)}     # dark parts, lightened to read
_PD = {}


def colour(b):
    return TINT.get(b.mod.PN) or COLOURS[b.mod.MAT]


def _data(b):
    """(surface, edge lines) of a body's solid, once per distinct solid."""
    import vtk
    k = id(b.geo)
    if k not in _PD:
        pd = b.base.toVtkPolyData(0.06, 0.2, True)
        pts, ca = vtk.vtkPoints(), vtk.vtkCellArray()
        for e in b.base.Edges():
            n = 2 if e.geomType() == "LINE" else 16
            ca.InsertNextCell(n)
            for q in e.positions([i / (n - 1) for i in range(n)]):
                ca.InsertCellPoint(pts.InsertNextPoint(q.x, q.y, q.z))
        lp = vtk.vtkPolyData(); lp.SetPoints(pts); lp.SetLines(ca)
        _PD[k] = pd, lp
    return _PD[k]


class Scene:
    """items [(body, 4x4, rgb or None, opacity)]; shot() from any direction, parallel projection."""

    def __init__(self, items, size=(1100, 800)):
        import vtk
        self.ren = vtk.vtkRenderer(); self.ren.SetBackground(1, 1, 1)
        self.win = vtk.vtkRenderWindow(); self.win.SetOffScreenRendering(1); self.win.SetMultiSamples(8)
        self.win.SetSize(*size); self.win.AddRenderer(self.ren)
        for b, T, rgb, op in items:
            m4 = vtk.vtkMatrix4x4()
            for r in range(4):
                for c in range(4):
                    m4.SetElement(r, c, float(T[r, c]))
            for i, pd in enumerate(_data(b)):
                mp = vtk.vtkPolyDataMapper(); mp.SetInputData(pd); mp.ScalarVisibilityOff()
                a = vtk.vtkActor(); a.SetMapper(mp); a.SetUserMatrix(m4); p = a.GetProperty()
                if i == 0:
                    p.SetColor(*[min(1.0, 0.10 + 0.95 * v) for v in (rgb or colour(b))])
                    p.SetAmbient(0.35); p.SetDiffuse(0.75); p.SetSpecular(0.1); p.SetOpacity(op)
                else:
                    if op < 1:
                        continue
                    mp.SetResolveCoincidentTopologyToPolygonOffset()
                    p.SetColor(0.05, 0.05, 0.05); p.SetLineWidth(1.0)
                self.ren.AddActor(a)

    def shot(self, view, up=(0, 1, 0), focus=None, scale=None, zoom=1.0):
        import vtk
        from vtk.util.numpy_support import vtk_to_numpy
        cam = self.ren.GetActiveCamera(); cam.ParallelProjectionOn()
        cam.SetFocalPoint(0, 0, 0); cam.SetPosition(*[1000.0 * v for v in view]); cam.SetViewUp(*up)
        self.ren.ResetCamera()
        if focus is not None:
            d = np.array(cam.GetPosition()) - np.array(cam.GetFocalPoint())
            cam.SetFocalPoint(*focus); cam.SetPosition(*(np.array(focus) + d))
        if scale:
            cam.SetParallelScale(scale)
        cam.Zoom(zoom); self.ren.ResetCameraClippingRange(); self.win.Render()
        f = vtk.vtkWindowToImageFilter(); f.SetInput(self.win); f.ReadFrontBufferOff(); f.Update(); im = f.GetOutput()
        x, y, _ = im.GetDimensions()
        return vtk_to_numpy(im.GetPointData().GetScalars()).reshape(y, x, -1)[::-1].copy()


def items(bodies=None, pose=None, skip=(), ghost=(), only=None):
    """skip / ghost: functions of a body, or kinds; ghosted bodies are drawn nearly transparent."""
    pose = pose or B.start_pose()
    mv = {l: B.motion(l, pose) for l in B.LIMBS}
    hit = lambda b, rule: any(r(b) if callable(r) else b.kind == r for r in rule)
    out = []
    for b in bodies or B.all_bodies():
        if hit(b, skip) or (only and not hit(b, only)):
            continue
        out.append((b, b.p if b.group == "FIXED" else mv[b.limb][b.group] @ b.p, None, 0.15 if hit(b, ghost) else 1.0))
    return out


def sheet(name, shots, cols=2, dpi=150, width=14.0, title=None):
    rows = -(-len(shots) // cols)
    h, w = shots[0][1].shape[:2]
    fig, ax = plt.subplots(rows, cols, figsize=(width, width / cols * h / w * rows * 1.04 + 0.4), squeeze=False)
    for a in ax.ravel():
        a.axis("off")
    for a, (t, im) in zip(ax.ravel(), shots):
        a.imshow(im); a.set_title(t, fontsize=10)
    if title:
        fig.suptitle(title, fontsize=12)
    os.makedirs(RENDERS, exist_ok=True)
    p = os.path.join(RENDERS, name + ".png")
    fig.tight_layout(); fig.savefig(p, dpi=dpi); plt.close(fig)
    return p


VIEWS4 = [("right side (from +Z)", (0, 0, 1), (0, 1, 0)), ("front (from +X)", (1, 0, 0), (0, 1, 0)),
          ("top (from +Y), front to the right", (0, 1, 0), (0, 0, -1)), ("front right, above", (0.75, 0.55, 0.9), (0, 1, 0))]


def near(x0, x1, y0=-999, y1=999):
    """rule: the chassis body's box reaches into this window."""
    def f(b):
        if b.kind in ("limb", "roll"):
            return False
        lo, hi = B.aabb(b.geo, b.p)
        return hi[0] > x0 and lo[0] < x1 and hi[1] > y0 and lo[1] < y1
    return f


def main():
    out, have = [], {b.kind for b in B.chassis_bodies()}
    s = Scene(items())
    out.append(sheet("ROBOT_VIEWS", [(n, s.shot(v, u, zoom=1.5 if sum(map(bool, v)) == 1 else 1.28)) for n, v, u in VIEWS4], title="Four-leg robot at the start pose"))
    ex = [("rear right, above", (-0.75, 0.55, 0.9), (0, 1, 0)), ("from below", (0.45, -1.0, 0.55), (0, 1, 0))]
    if "covers" in have:
        s2 = Scene(items(skip=("covers",)))
        out.append(sheet("ROBOT_COVERS_OFF", [(n, s2.shot(v, u, zoom=1.5 if sum(map(bool, v)) == 1 else 1.28)) for n, v, u in VIEWS4[:1] + VIEWS4[2:] + ex[:1]], title="Covers off"))
    out.append(sheet("ROBOT_REAR_AND_BELOW", [(n, s.shot(v, u, zoom=1.5 if sum(map(bool, v)) == 1 else 1.28)) for n, v, u in ex]))
    chassis = lambda b: b.kind in ("frame", "electronics", "battery")
    roll = lambda b: b.kind == "roll"
    s3 = Scene(items(only=(chassis, roll), ghost=("roll",)))
    out.append(sheet("CORE", [("front right, above", s3.shot((0.7, 0.7, 0.9), focus=(0, 10, 0), scale=95)), ("rear left, above", s3.shot((-0.7, 0.7, -0.9), focus=(0, 10, 0), scale=95)),
                              ("right side", s3.shot((0, 0, 1), focus=(0, 10, 0), scale=95)), ("top", s3.shot((0, 1, 0), (0, 0, -1), focus=(0, 10, 0), scale=95))],
                     title="Core: frame, electronics and battery; roll servo assemblies ghosted, covers off"))
    s4 = Scene(items(only=(lambda b: b.kind != "covers" and near(135, 260)(b), lambda b: b.kind == "covers" and near(150, 260)(b)), ghost=("covers",)))
    out.append(sheet("NOSE", [(n, s4.shot(v, u, focus=(170, 0, 0), scale=75)) for n, v, u in (("front right", (0.9, 0.3, 0.7), (0, 1, 0)), ("front", (1, 0, 0), (0, 1, 0)),
                              ("right side", (0, 0, 1), (0, 1, 0)), ("top", (0, 1, 0), (0, 0, -1)))], title="Nose: sensors on their bracket, cover ghosted"))
    low = lambda b: b.kind == "battery" or (b.kind == "frame" and near(-95, 95, -70, -40)(b) and B.aabb(b.geo, b.p)[1][1] < -30) or "XT60" in b.name or "FUSE" in b.name
    s5 = Scene(items(only=(low, lambda b: b.mod.PN[:5] == "RM-01"), ghost=("roll",)))
    out.append(sheet("BATTERY_BAY", [("from below, front right", s5.shot((0.5, -1, 0.7), focus=(0, -45, 0), scale=95)), ("above, front right", s5.shot((0.6, 0.9, 0.8), focus=(0, -45, 0), scale=95)),
                                     ("below", s5.shot((0, -1, 0), (0, 0, 1), focus=(0, -45, 0), scale=95)), ("front", s5.shot((1, 0, 0), focus=(0, -30, 0), scale=60))],
                     title="Battery bay: pack on its tray, which comes out downwards"))
    for p in out:
        print("ok  ", os.path.relpath(p, os.path.join(OUT, "..", "..")), f"{os.path.getsize(p) / 1e3:.0f} kB")
    return True
