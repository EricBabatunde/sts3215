"""RM-01 against RM-01B: a linear-elastic comparison (screening only, not the P7 FEA).

  python cad/roll/relief_fea.py [element size mm] [RM-01 | RM-01B]       needs scikit-fem and gmsh (pip) and libGLU

Model: quadratic tetrahedra, PLA E 3500 MPa, nu 0.35 [assumed], solid and isotropic (a print is weaker across its layers).
Held: the four body-tab bearing faces. Loaded: one end, through the four ear seats, which the bolted-on kit holds as one rigid
plate. Loads at that end (the kit is not modelled otherwise, so RM-01 looks softer than it is):
  roll torque 2.94 N.m (servo stall, 30 kgf.cm [datasheet]); 63 N vertical at the roll disc (2.36 kgf on the foot x 2 dynamic
  [assumed] x 1.36 lever of the hub between disc and bearing); 14 N sideways (30 % of the foot load [assumed]).
Result: movement and turn of the ear plate, and the stress 1.5 mm away from holes and held faces (99.9th percentile).
"""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
import cadquery as cq
import scipy.sparse as sp
from scipy.sparse.linalg import splu
from roll import rm01_roll_servo_mount as A, rm01b_roll_servo_mount_relief as B

E, NU = 3500.0, 0.35
LOADS = {"roll torque 2.94 N.m": (0, 0, 0, 2940.0, 0, 0), "vertical 63 N": (0, 63.0, 0, 0, 0, 0), "sideways 14 N": (0, 0, 14.0, 0, 0, 0)}


def mesh(shape, h):
    import gmsh
    from skfem import MeshTet
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "a.step"); cq.exporters.export(cq.Workplane(obj=shape), p)
        gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
        gmsh.model.occ.importShapes(p); gmsh.model.occ.synchronize()
        gmsh.option.setNumber("Mesh.MeshSizeMax", h); gmsh.option.setNumber("Mesh.MeshSizeMin", h / 3)
        gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 8)
        gmsh.model.mesh.generate(3)
        tag, xyz, _ = gmsh.model.mesh.getNodes(); _, _, en = gmsh.model.mesh.getElements(3)
        gmsh.finalize()
    idx = np.zeros(int(tag.max()) + 1, int); idx[tag.astype(int)] = np.arange(len(tag))
    t = idx[en[0].astype(int)].reshape(-1, 4); p = xyz.reshape(-1, 3)
    use = np.unique(t); m = np.zeros(len(p), int); m[use] = np.arange(len(use))
    return MeshTet(p[use].T, m[t].T)


def solve(shape, h, end=1):
    from skfem import Basis, ElementTetP2, ElementVector, asm
    from skfem.models.elasticity import linear_elasticity, lame_parameters
    ms = mesh(shape, h)
    lam, mu = lame_parameters(E, NU)
    b = Basis(ms, ElementVector(ElementTetP2()), intorder=2)
    K = asm(linear_elasticity(lam, mu), b).tocsc()
    X = b.doflocs                                                       # (3, ndofs): place of each dof
    comp = np.zeros(K.shape[0], int)
    for i in range(3):
        comp[b.nodal_dofs[i]] = i
        comp[b.edge_dofs[i]] = i
    tab = (np.abs(X[2] + 15) <= 5.01) & (np.abs(np.abs(X[0]) - 50) <= 5.01) & \
          ((np.abs(X[1] - A.TOP_FACE) < 1e-6) | (np.abs(X[1] - A.BOT_FACE) < 1e-6))
    seat = np.zeros(len(tab), bool)
    for y, z in A.EAR_HOLES_YZ:
        seat |= (np.abs(X[0] - end * A.SEAT_X) < 1e-6) & (np.hypot(X[1] - y, X[2] - z) < 4.0)
    free = np.where(~tab & ~seat)[0]; s = np.where(seat)[0]
    c = np.array([end * B.A.DISC_X, 0.0, 0.0])                         # loads act at the roll disc centre
    r = X[:, s] - c[:, None]; k = comp[s]
    G = np.zeros((len(s), 6)); G[np.arange(len(s)), k] = 1             # rigid plate: u = U + W x r
    G[:, 3] = np.where(k == 1, -r[2], np.where(k == 2, r[1], 0)); G[:, 4] = np.where(k == 0, r[2], np.where(k == 2, -r[0], 0))
    G[:, 5] = np.where(k == 0, -r[1], np.where(k == 1, r[0], 0))
    n = len(free)
    T = sp.bmat([[sp.csr_matrix((np.ones(n), (free, np.arange(n))), shape=(K.shape[0], n)),
                  sp.csr_matrix((G.ravel(), (np.repeat(s, 6), np.tile(np.arange(6), len(s)))), shape=(K.shape[0], 6))]]).tocsc()
    lu = splu((T.T @ K @ T).tocsc())
    keep = np.ones(ms.t.shape[1], bool); ce = ms.p[:, ms.t].mean(1)
    for y, z in A.EAR_HOLES_YZ:
        keep &= ~((np.abs(np.abs(ce[0]) - 65) < 6) & (np.hypot(ce[1] - y, ce[2] - z) < 1.7 + 1.5 + 2.5))
    keep &= ~((np.abs(ce[2] + 15) < 6.5) & (np.abs(np.abs(ce[0]) - 50) < 6.5))
    out = {}
    for name, F in LOADS.items():
        q = lu.solve(np.r_[np.zeros(n), F]); u = T @ q
        g = b.interpolate(u).grad; e = 0.5 * (g + np.swapaxes(g, 0, 1)); tr = np.trace(e)
        sg = 2 * mu * e; [sg[i, i].__iadd__(lam * tr) for i in range(3)]
        dv = sg - np.trace(sg) / 3 * np.eye(3)[:, :, None, None]
        vm = np.sqrt(1.5 * (dv ** 2).sum((0, 1))).mean(1)
        out[name] = (np.linalg.norm(q[n:n + 3]), np.degrees(np.linalg.norm(q[n + 3:])), np.percentile(vm[keep], 99.9), ce[:, keep][:, vm[keep].argmax()].round(0))
    return ms.t.shape[1], out


if __name__ == "__main__":
    h = float(sys.argv[1]) if len(sys.argv) > 1 else 3.0
    for m in (A, B):
        if len(sys.argv) > 2 and m.PN not in sys.argv[2:]:
            continue
        nt, o = solve(m.build(), h)
        print(f"{m.PN}: {nt} tetrahedra, size {h:g}")
        for k, (u, a, s, at) in o.items():
            print(f"   {k:22s} disc centre moves {u:.4f} mm, turns {a:.4f} deg; stress {s:.2f} MPa (highest near {at})", flush=True)
