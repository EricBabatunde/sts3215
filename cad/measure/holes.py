"""Coaxial cylinder/cone table of one body (.brep or STEP body index).

usage: python holes.py BODY.brep [axis]     axis in x,y,z (default: all)
Groups cylindrical/conical faces by axis line; prints per group the axis position, and each
face's diameter, extent along the axis, convex (boss) or concave (hole), and sweep angle.
"""
import sys, math, collections
import os; _d = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_d, os.path.dirname(_d)]
from render import load
from inspect_step import faces, face_area
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Cone
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.TopAbs import TopAbs_REVERSED
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib


def info(s, only=None):
    groups = collections.defaultdict(list)
    for f in faces(s):
        a = BRepAdaptor_Surface(f); t = a.GetType()
        if t not in (GeomAbs_Cylinder, GeomAbs_Cone):
            continue
        g = a.Cylinder() if t == GeomAbs_Cylinder else a.Cone()
        ax = g.Axis(); d = ax.Direction(); p = ax.Location()
        v = [d.X(), d.Y(), d.Z()]
        k = max(range(3), key=lambda i: abs(v[i]))
        if abs(abs(v[k]) - 1) > 1e-6:
            name = "skew"; key = ("skew", round(v[0], 3), round(v[1], 3), round(v[2], 3))
        else:
            name = "xyz"[k]
            others = [round([p.X(), p.Y(), p.Z()][i], 2) for i in range(3) if i != k]
            key = (name, *others)
        if only and name != only:
            continue
        b = Bnd_Box(); BRepBndLib.Add_s(f, b); bb = b.Get()
        lo, hi = (bb[k], bb[k + 3]) if name != "skew" else (0, 0)
        # concave (hole) if face normal points toward the axis
        u0, u1, v0, v1 = a.FirstUParameter(), a.LastUParameter(), a.FirstVParameter(), a.LastVParameter()
        from OCP.gp import gp_Pnt, gp_Vec
        P = gp_Pnt(); D1u = gp_Vec(); D1v = gp_Vec()
        um, vm = (u0 + u1) / 2, (v0 + v1) / 2
        a.D1(um, vm, P, D1u, D1v)
        n = D1u.Crossed(D1v)
        if f.Orientation() == TopAbs_REVERSED: n.Reverse()
        # vector from axis to point
        ap = gp_Vec(p, P); along = gp_Vec(d); ap = ap - along * ap.Dot(along)
        kind = "BOSS" if n.Dot(ap) > 0 else "HOLE"
        sweep = math.degrees(u1 - u0)
        if t == GeomAbs_Cylinder:
            desc = "CYL D=%.3f" % (2 * g.Radius())
        else:
            desc = "CONE Rref=%.3f half=%.1f" % (g.RefRadius(), math.degrees(g.SemiAngle()))
        groups[key].append((lo, hi, desc, kind, sweep))
    for key in sorted(groups, key=lambda k: (k[0], k[1:])):
        print(key)
        for lo, hi, desc, kind, sw in sorted(groups[key]):
            print("    %-28s %-4s span %.3f..%.3f  sweep %.0f" % (desc, kind, lo, hi, sw))


if __name__ == "__main__":
    info(load(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else None)
