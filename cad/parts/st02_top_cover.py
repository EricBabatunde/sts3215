"""ST-02 TOP_COVER - output-side cover (vendor body SG-ZIJI_15, ST3215.step #1).

Origin: world frame (lib/geom.py). Numbers below are VENDOR coordinates (lib.case converts).
The output (drive) horn ST-04 sits above the left zone; the M2 case screws enter from this face.

Build (FeatureWorks order):
  1  base extrude, drafted 0.8 deg: case outline at Y -1.10 (X -35.5..9.5, Z +-12.25, left chamfer) to Y 4.90
  2  fillet the 6 vertical edges R2.0
  3  boss: spigot Y -2.20..-1.10 (lib.case.sg_spigot_outline)
  4  boss: raised block Y 4.90..7.50, trimmed by: outer slopes 22.5 deg, right end face 22.5 deg,
     conical left wall (15 deg, about the horn axis), rail end faces 21.8 deg
  5  cut: rail zone above Y 6.40 outside the plateau's 5 deg side walls (plateau Z +-7.00 @ 6.40)
  6  cut: right corner steps down to Y 4.90 (walls X 5.35 / Z +-8.10, inner arc R1.9 about the screw)
  7  boss: dia 3.5 bulges around the 4 mounting holes, Y 4.90..6.40
  8  cut: label recess 0.15 (X -11..5, Z +-5.5, R0.5 corners)
  9  holes: 4 x dia 1.6 mounting holes Y 6.40 -> 4.80 with 0.2x45 chamfer (M2 tap drill as drawn)
  10 cuts 0.10 deep in the left zone: horn recess dia 10.5, tick marks, screw seats dia 3.5 (+ sliver)
  11 holes: dia 2.2 case-screw clearance through (F-02); dia 2.2 x 0.1 recess at the right seats
  12 fillets R0.25 / R0.2 (top edges), last
STATED (Waveshare): mounting holes M2 at X -17.2 / 3.5 (18.41 / 20.7 / 6.11 from the ends), Z +-10.25
  (20.5) -> matches vendor exactly; horn dia 19.2 above the horn recess.
MEASURED (vendor SG filled, see MEASUREMENT_LOG): levels 4.80 / 4.90 / 6.40 / 7.35 / 7.50; spigot
  Y -2.20..-1.10; body draft 0.80 deg; slopes: outer 0.383y+0.924|z| = 13.115, right end
  0.924x+0.383y = 10.574, rail ends -0.928x+0.371y = 20.425, plateau sides 0.087y+0.996|z| = 7.531,
  cone R = 11.125 + (y-6.102) tan15 about (-25.5, 0).
DEVIATIONS: F-02 screw clearance holes through; F-06 sealed internal voids of the vendor body filled.
"""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from lib.geom import V, DX, ycyl
from lib.case import (plane, xz, prism, path, poly, circle, sg_spigot_outline, Y_SPIG0, Y_SPIG1,
                      CASE_SCREWS, prism_yz, prism_xy, cone_y, box_v, edges_where, try_fillet,
                      multi_fillet)

PN, NAME, MAT = "ST-02", "TOP_COVER", "case_plastic"

YB, YT = -1.10, 4.90             # body bottom / top (left zone)
Y_RAIL, Y_PLAT, Y_LABEL, Y_REC = 6.40, 7.50, 7.35, 4.80
DRAFT = 0.80
HORN = (-25.5, 0.0)
T15 = math.tan(math.radians(15))
MOUNT = [(-17.2, -10.25), (-17.2, 10.25), (3.5, -10.25), (3.5, 10.25)]
FILLET_LOG = []
T225 = math.tan(math.radians(22.5))
Z_EDGE = 12.25 - (YT - YB) * math.tan(math.radians(DRAFT))     # drafted side at Y 4.90: 12.1662
X_EDGE = 9.50 - (YT - YB) * math.tan(math.radians(DRAFT))      # drafted right end at Y 4.90: 9.4162


def cone_r(y):
    return 11.125 + (y - 6.102) * T15


def body_polygon():
    k = 45.148                                   # chamfer line z - x = 45.148 at Y -1.10
    pts = [(-35.5, -(k - 35.5)), (-(k - 12.25), -12.25), (9.5, -12.25), (9.5, 12.25),
           (-(k - 12.25), 12.25), (-35.5, k - 35.5)]
    return [xz(x, z) for x, z in pts]


def raised_block():
    y0, y1 = YT, Y_PLAT
    blk = box_v(-21.5, 9.7, y0, y1, -12.4, 12.4)
    # outer 22.5 deg slopes: keep 0.383 y + 0.924 |z| <= 13.115
    zs = lambda y: Z_EDGE - (y - YT) * T225          # foot exactly on the drafted side edge
    for sgn in (1, -1):
        blk = blk.cut(prism_yz([(y0 - 0.1, sgn * zs(y0 - 0.1)), (y1 + 0.1, sgn * zs(y1 + 0.1)),
                                (y1 + 0.1, sgn * 13.0), (y0 - 0.1, sgn * 13.0)], -22, 10))
    # right end 22.5 deg: keep 0.924 x + 0.383 y <= 10.574
    xs = lambda y: X_EDGE - (y - YT) * T225
    blk = blk.cut(prism_xy([(xs(y0 - 0.1), y0 - 0.1), (xs(y1 + 0.1), y1 + 0.1), (10.5, y1 + 0.1),
                            (10.5, y0 - 0.1)], -13, 13))
    # rail left ends 21.8 deg: keep -0.928 x + 0.371 y <= 20.425
    xl = lambda y: (0.371 * y - 20.425) / 0.928
    blk = blk.cut(prism_xy([(-22.5, y0 - 0.1), (xl(y0 - 0.1), y0 - 0.1), (xl(y1 + 0.1), y1 + 0.1),
                            (-22.5, y1 + 0.1)], -13, 13))
    # conical left wall about the horn axis
    blk = blk.cut(cone_y(HORN, cone_r(y0 - 0.1), y0 - 0.1, cone_r(y1 + 0.1), y1 + 0.1))
    return blk


def rail_cut():
    """material above Y 6.40 outside the plateau side walls (0.087 y + 0.996 |z| <= 7.531)."""
    zw = lambda y: (7.531 - 0.087 * y) / 0.996
    out = None
    for sgn in (1, -1):
        p = prism_yz([(Y_RAIL, sgn * zw(Y_RAIL)), (Y_PLAT + 0.1, sgn * zw(Y_PLAT + 0.1)),
                      (Y_PLAT + 0.1, sgn * 13.0), (Y_RAIL, sgn * 13.0)], -22, 10)
        out = p if out is None else out.fuse(p)
    return out


def corner_step(sgn):
    """right corner pocket down to Y 4.90: X > 5.35 and |Z| > 8.10, inner corner R1.9 about the screw."""
    c = (7.25, sgn * 10.0)
    if sgn > 0:
        segs = [('M', (5.35, 10.0)), ('A', c, (7.25, 8.10), True), ('L', (10.0, 8.10)),
                ('L', (10.0, 13.0)), ('L', (5.35, 13.0))]
    else:
        segs = [('M', (5.35, -13.0)), ('L', (10.0, -13.0)), ('L', (10.0, -8.10)), ('L', (7.25, -8.10)),
                ('A', c, (5.35, -10.0), True)]
    return prism(path(segs), YT, Y_PLAT + 0.1)


def label_recess():
    r = 0.5
    sk = cq.Workplane(plane()).center(*xz(-3.0, 0.0)).rect(16.0, 11.0).val()
    w = cq.Workplane(plane()).center(*xz(-3.0, 0.0)).sketch().rect(16.0, 11.0).vertices().fillet(r).finalize()
    return prism(w, Y_LABEL, Y_PLAT + 0.1)


def tick(c_r0, c_r1, ang_deg, width, y0, y1):
    """radial tick (rectangle) about the horn axis from radius r0 to r1 at angle (from +X toward +Z)."""
    a = math.radians(ang_deg); ux, uz = math.cos(a), math.sin(a); vx, vz = -uz, ux
    h = width / 2
    pts = [(HORN[0] + ux * r + vx * s, HORN[1] + uz * r + vz * s)
           for r, s in ((c_r0, -h), (c_r1, -h), (c_r1, h), (c_r0, h))]
    return prism(poly(pts), y0, y1)


def left_zone_cuts():
    cuts = [prism(circle(HORN, 10.5), Y_REC, YT + 0.1)]                        # horn recess
    cuts.append(prism(poly([(-25.75, 9.0), (-25.25, 9.0), (-25.25, 13.0), (-25.75, 13.0)]), Y_REC, YT + 0.1))
    cuts.append(prism(poly([(-25.75, -13.0), (-25.25, -13.0), (-25.25, -9.0), (-25.75, -9.0)]), Y_REC, YT + 0.1))
    cuts.append(prism(poly([(-16.5, -0.25), (-14.7, -0.25), (-14.7, 0.25), (-16.5, 0.25)]), Y_REC, YT + 0.1))
    cuts.append(prism(poly([(-36.0, -0.25), (-34.5, -0.25), (-34.5, 0.25), (-36.0, 0.25)]), Y_REC, YT + 0.1))
    for a in (45, -45):
        cuts.append(tick(8.76, 10.80, a, 0.5, Y_REC, YT + 0.1))
    for sgn in (1, -1):
        c = (-32.6, sgn * 9.35)
        cuts.append(prism(circle(c, 3.5), Y_REC, YT + 0.1))                     # screw seat
        # vendor sliver: the seat circle beyond the line -0.707x + 0.707|z| = 31.26, down to Y 3.40
        seg = prism(circle(c, 3.5), 3.40, Y_REC + 0.01)
        half = prism(poly([(-40, sgn * (31.26 / 0.70711 - 40)), (-20, sgn * (31.26 / 0.70711 - 20)),
                           (-20, sgn * 40), (-40, sgn * 40)]), 3.39, Y_REC + 0.02)
        cuts.append(seg.intersect(half))
    out = cuts[0]
    for c in cuts[1:]:
        out = out.fuse(c)
    return out


MOUNT_HOLE_DEPTH = 4.5   # F-12: vendor model 1.6 (cosmetic); >= 4.5 proven by a 1.5 mm plate + supplied M2x6


def mounting_holes():
    out = None
    for x, z in MOUNT:
        h = ycyl(1.6, Y_RAIL - MOUNT_HOLE_DEPTH, Y_RAIL + 0.1, V(x)[0], z)   # F-12
        ch = cq.Solid.makeCone(0.8, 1.0, 0.2, cq.Vector(V(x)[0], Y_RAIL - 0.2, z), cq.Vector(0, 1, 0))
        ch = ch.fuse(ycyl(2.0, Y_RAIL, Y_RAIL + 0.1, V(x)[0], z))
        h = h.fuse(ch)
        out = h if out is None else out.fuse(h)
    return out


def screw_holes():
    out = None
    for x, z in CASE_SCREWS:
        h = ycyl(2.2, Y_SPIG0 - 0.1, Y_PLAT, V(x)[0], z)
        out = h if out is None else out.fuse(h)
    return out


def build(fillets=True):
    FILLET_LOG.clear()
    base = cq.Workplane(plane(YB)).polyline(body_polygon()).close().extrude(YT - YB, taper=DRAFT)
    base = base.edges(cq.selectors.BoxSelector((-20, YB + 0.5, -30), (60, YT - 0.5, 30))).fillet(2.0)
    s = base.val()
    s = s.fuse(prism(sg_spigot_outline(), Y_SPIG0, YB))
    s = s.fuse(raised_block())
    s = s.cut(rail_cut())
    for sgn in (1, -1):
        s = s.cut(corner_step(sgn))
    for x, z in MOUNT:
        s = s.fuse(ycyl(3.5, YT, Y_RAIL, V(x)[0], z))
    s = s.clean()
    if fillets:                       # fillets before the shallow cuts (the cuts run through them)
        s = add_fillets(s)
    s = s.cut(label_recess())
    s = s.cut(mounting_holes())
    s = s.cut(left_zone_cuts())
    s = s.cut(screw_holes())
    for x, z in CASE_SCREWS[2:]:
        s = s.cut(ycyl(2.2, Y_REC, YT + 0.01, V(x)[0], z))
    return s.clean()


def add_fillets(s):
    eps = 0.02
    at = lambda yy: (lambda x, y, z, b: abs(b[1] - yy) < eps and abs(b[4] - yy) < eps)
    # A: left-zone outer top edge (Y 4.90), up to the rail ends
    A = edges_where(s, lambda x, y, z, b: at(YT)(x, y, z, b) and b[3] < -19.9 and (
        abs(z) > 11.9 or x < -34.8 or (x < -32.0 and abs(z) > 8.5)))
    # B: rail end / outer slope edges rising from 4.90 to 6.40
    B = edges_where(s, lambda x, y, z, b: b[1] < YT + eps and b[4] > Y_RAIL - eps and -20.2 < x < -19.3
                    and abs(z) > 11.3)
    # C: convex top edges at the rail level 6.40 (all but the concave foot of the plateau walls)
    C = edges_where(s, lambda x, y, z, b: at(Y_RAIL)(x, y, z, b) and not (abs(abs(z) - 7.0) < 0.06))
    # D: plateau top edges 7.50 - ends R0.25, sides R0.2
    D1 = edges_where(s, lambda x, y, z, b: at(Y_PLAT)(x, y, z, b) and (x > 8.0 or x < -13.5))
    D2 = edges_where(s, lambda x, y, z, b: at(Y_PLAT)(x, y, z, b) and abs(abs(z) - 6.92) < 0.06
                     and -13.5 < x < 8.0)
    s2 = multi_fillet(s, [(0.25, A + B + C + D1), (0.20, D2)], "all top edges", FILLET_LOG)
    if s2 is s:                      # fall back: without the left-zone chain
        FILLET_LOG.append("fallback: left-zone chain (A+B) not filleted")
        s2 = multi_fillet(s, [(0.25, C + D1), (0.20, D2)], "rail+plateau edges", FILLET_LOG)
    return s2


def deliberate():
    """Logged deviations (F-02 screw clearance holes, F-12 mounting holes 4.5 deep) as (cut, add)."""
    cut = screw_holes()
    for x, z in MOUNT:
        cut = cut.fuse(ycyl(1.6, Y_RAIL - MOUNT_HOLE_DEPTH, Y_RAIL, V(x)[0], z))
    return cut, None


if __name__ == "__main__":
    s = build(fillets="nofillet" not in sys.argv)
    print(PN, NAME, "volume %.3f" % s.Volume(), "valid", s.isValid(), "solids", len(s.Solids()))
    for l in FILLET_LOG: print("  FILLET:", l)
