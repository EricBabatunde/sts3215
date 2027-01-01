"""Hand check of the frame's load path: foot -> hub -> 625 bearing -> CH-03 -> rails of CH-01 / CH-02 -> RM-01 tabs (brief 5.1).

  python cad/chassis/frame_load.py
ASSUMPTIONS: one leg carries the largest foot load of crawl_stability.py (2.36 kgf) at the far end of its stance, where the
bearing takes the most, times a dynamic factor of 2; the other leg at that end carries nothing; the hub is a beam on two
simple supports, the roll disc and the bearing; vertical load only, no side force or hose pull; each pair of rails is a portal
with fixed ends at the core and a rigid bulkhead; the shear splits by bending stiffness; E 3500 MPa and a strength of 50 MPa
for solid PLA [assumed], no allowance for layers, holes or infill. FEA (P7) replaces all of this.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from chassis import robot_interface as R, ch01_bottom_half as ch01, ch02_top_half as ch02, ch03_bulkhead as ch03
from leg import leg_interface as L

E_PLA, S_PLA, FOOT, DYN = 3500.0, 50.0, 2.36 * 9.81, 2.0


def section(s, x):
    """area, centroid (y, z), I about z-axis (vertical bending) and about y-axis (sideways) and extreme fibres of a cut at X."""
    from OCP.GProp import GProp_GProps
    from OCP.BRepGProp import BRepGProp
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
    f = cq.Face.makePlane(400, 400, cq.Vector(x, 0, 0), cq.Vector(1, 0, 0))
    c = cq.Shape.cast(BRepAlgoAPI_Common(f.wrapped, s.wrapped).Shape())
    g = GProp_GProps(); BRepGProp.SurfaceProperties_s(c.wrapped, g)
    p, b = g.CentreOfMass(), c.BoundingBox()
    from OCP.gp import gp_Ax1, gp_Dir
    iz = g.MomentOfInertia(gp_Ax1(p, gp_Dir(0, 0, 1))); iy = g.MomentOfInertia(gp_Ax1(p, gp_Dir(0, 1, 0)))
    return dict(A=g.Mass(), y=p.Y(), Iv=iz, Il=iy, cv=max(b.ymax - p.Y(), p.Y() - b.ymin), cl=max(b.zmax, -b.zmin))


def main():
    xb, xd = sum(R.BR01["x"]) / 2, R.DISC_X
    x0 = L.PINS["H"][0] + L.GAIT["xc"]
    front, rear = x0 + L.GAIT["stride"] / 2, -(x0 - L.GAIT["stride"] / 2 + R.REAR_SHIFT)      # |X| of the foot, far ends
    share = {k: (x - xd) / (xb - xd) for k, x in (("front, touchdown", front), ("rear, end of stance", rear))}
    F = FOOT * DYN * max(share.values())
    print(f"foot {FOOT:.1f} N x {DYN:g}; bearing share " + ", ".join(f"{k} {v:.2f}" for k, v in share.items()) + f" -> bearing {F:.1f} N")
    # bulkhead: the upper strut alone as a cantilever from the top joint to the eye
    s3 = ch03.build()
    cut = lambda z: s3.intersect(cq.Solid.makeBox(20, 40, 0.02, cq.Vector(140, -7.5, z)))
    h = min(cut(z).Volume() / 0.02 / 6.0 for z in (26, 30, 34, 38, 42))
    l, b = R.ROLL_AXIS_Z - 10.5, 6.0
    sig, d = 6 * F * l / (b * h * h), F * l ** 3 / (3 * E_PLA * b * h ** 3 / 12)
    print(f"bulkhead, upper strut alone: {l:g} long, {h:.1f} x {b:g}: {sig:.1f} MPa (factor {S_PLA / sig:.0f}), eye moves {d:.2f} mm")
    t = min((section(ch02.build(), x) for x in (82.0, 100.0, 118.0)), key=lambda q: q["Iv"])
    o = min((section(ch01.build(), x) for x in (88.0, 100.0, 106.5, 118.0)), key=lambda q: q["Iv"])
    Lr, h = R.BULK_X[0] - R.TOP_DECK["x_core"], t["y"] - o["y"]
    V = {k: F * q["Iv"] / (t["Iv"] + o["Iv"]) for k, q in (("top", t), ("bottom", o))}
    N, H = F * Lr / 2 / h, F * R.ROLL_AXIS_Z / h
    print(f"rails: {Lr:.1f} long, {h:.1f} apart; torsion of the load at Z 53 as a sideways couple of {H:.1f} N")
    for k, q in (("top", t), ("bottom", o)):
        s = V[k] * Lr / 2 * q["cv"] / q["Iv"] + N / q["A"] + H * Lr / 2 * q["cl"] / q["Il"]
        print(f"  {k}: A {q['A']:.0f} mm2, I vertical {q['Iv']:.0f}, sideways {q['Il']:.0f} mm4, shear {V[k]:.1f} N -> {s:.1f} MPa (factor {S_PLA / s:.0f})")
    dv = F * Lr ** 3 / (12 * E_PLA * (t["Iv"] + o["Iv"])) + N * Lr / E_PLA * (1 / t["A"] + 1 / o["A"]) * Lr / h
    dl = H * Lr ** 3 / (12 * E_PLA) * (1 / t["Il"] + 1 / o["Il"])
    print(f"bulkhead moves {dv:.2f} mm vertically and twists {math.degrees(dl / h):.2f} deg ({dl / h * R.ROLL_AXIS_Z:.2f} mm at the eye); eye in all {d + dv + dl / h * R.ROLL_AXIS_Z:.2f} mm")


if __name__ == "__main__":
    main()
