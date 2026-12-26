"""ST-03 BOTTOM_COVER - connector-side cover (vendor body XG-ZIJI_16, ST3215.step #2).

Origin: world frame (lib/geom.py). Numbers are VENDOR coordinates (lib.case converts).
Outer face toward -Y: idler boss (ST-05 turns on it), connector bay, window shell, 4 x M2 mounting holes.

Build (FeatureWorks order):
  1  base extrude, drafted 0.8 deg: case outline at Y -14.10 down to Y -24.10; fillet 6 vertical edges R2
  2  boss: raised band Y -24.10 -> -25.60, 22.5 deg drafted outline (outer slopes / right end / R2 corners)
     trimmed by the rail end faces (21.8 deg), the conical wall about the idler axis (15 deg) and the
     notch X < -13.85, |Z| < 6.5
  3  boss: window shell Y -25.60 -> -27.50 (10 deg sides/right end, 38.7 deg left face up to Y -24.74,
     lip X -9.25..-8.25 up to Y -23.35), R0.2 bottom edges
  4  cut: shell inside (floor -26.10, 10/5 deg walls, inner left face 1.0 parallel to the outer one)
  5  cut: internal channel Y -24.10..-22.60 (X -13.85..8.0, |Z| <= 10.76, motor arc pocket R8.7),
     leaving the screw bosses dia 3.8 and the bay corner blocks
  6  cut: connector bay X -13.85..-9.25, |Z| <= 9.5 to Y -22.60 + chamfered entrance (Y -24.74..-25.60)
  7  boss: idler boss dia 10 x 0.2 + dia 6.0 to Y -28.20, R0.25 end round
  8  boss: dia 3.5 bulges around the mounting holes
  9  cuts: window recess 0.15; left-zone 0.1 recesses (ticks); stepped wire notch at the left end
  10 holes: 4 x M2 mounting dia 1.6 (as drawn) Y -25.60 -> -22.60, 0.2x45 chamfer; idler M3 hole drawn
     at nominal dia 3.0 (F-05) Y -28.20 -> -22.80; case-screw holes M2 at nominal dia 2.0 (F-02)
  11 cut: recess for the ZK spigot rim, Y -14.10 -> -15.10 (F-01); connector housing pockets (F-08)
  12 fillets R0.25 / R0.2 last
STATED (Waveshare back view): M2 holes at 18.41 from the left end and 24.45 apart (X -17.2 / 7.25),
  Z +-10.25 (20.5); 24.72 / 45.22 outline; 37.25 over the horns (with the idler boss end at -28.2).
MEASURED (vendor XG filled): see MEASUREMENT_LOG.
DEVIATIONS: F-01 rim recess; F-02 screw holes; F-05 M3 hole at nominal; F-06 voids filled;
            F-08 connector housing pockets.
"""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from lib.geom import V, DX, ycyl, revolve_y
from lib.case import (plane, xz, prism, path, poly, circle, zk_rim_outline, Y_RIM0, CASE_SCREWS,
                      prism_yz, prism_xy, cone_y, box_v, edges_where, multi_fillet, try_fillet)

PN, NAME, MAT = "ST-03", "BOTTOM_COVER", "case_plastic"

YT, YB = -14.10, -24.10            # top (mates ZK) / outer face of the left zone
Y_RAIL, Y_SHELL, Y_WIN = -25.60, -27.50, -27.35
Y_CEIL = -22.60
DRAFT = 0.80
IDLER = (-25.5, 0.0)
T15, T225 = math.tan(math.radians(15)), math.tan(math.radians(22.5))
TD = math.tan(math.radians(DRAFT))
Z_EDGE = 12.362 - (YT - YB) * TD           # 12.2224
X_EDGE = 9.612 - (YT - YB) * TD            # 9.4724
MOUNT = [(-17.2, -10.25), (-17.2, 10.25), (7.25, -10.25), (7.25, 10.25)]
SCREW_DEPTH = {xz_: -21.60 for xz_ in CASE_SCREWS}      # M2 tap drill at nominal, 1.4 past the M2x25 tips
CONN = [(-13.95, -9.05, -9.84, 9.90)]     # one pocket for both housings (no 0.06 sliver wall)
Y_CONN0, Y_CONN1 = -22.60, -16.60
FILLET_LOG = []


def body_polygon():
    k = 45.308                                 # chamfer z - x = 45.308 at Y -14.10
    pts = [(-35.612, -(k - 35.612)), (-(k - 12.362), -12.362), (9.612, -12.362), (9.612, 12.362),
           (-(k - 12.362), 12.362), (-35.612, k - 35.612)]
    return [xz(x, z) for x, z in pts]


def cone_r(y):
    return 11.067 + (-y - 24.757) * T15


def band_solid():
    """22.5 deg drafted band: extrude the outline at Y -24.10 toward -Y with taper."""
    r = 2.0
    c = (X_EDGE - r, Z_EDGE - r)
    pl = cq.Plane(origin=(0, YB, 0), xDir=(1, 0, 0), normal=(0, -1, 0))   # local (u,v) = (X, Z)
    to = lambda x, z: (x + DX, z)
    s2 = math.sqrt(0.5)
    wp = (cq.Workplane(pl).moveTo(*to(-21.0, -Z_EDGE)).lineTo(*to(c[0], -Z_EDGE))
          .threePointArc(to(c[0] + r * s2, -c[1] - r * s2), to(X_EDGE, -c[1]))
          .lineTo(*to(X_EDGE, c[1]))
          .threePointArc(to(c[0] + r * s2, c[1] + r * s2), to(c[0], Z_EDGE))
          .lineTo(*to(-21.0, Z_EDGE)).close())
    b = wp.extrude(YB - Y_RAIL, taper=22.5).val()
    # rail left ends 21.8 deg: keep x >= (-27.556 - 0.371 y) / 0.928
    xl = lambda y: (-27.556 - 0.371 * y) / 0.928
    b = b.cut(prism_xy([(-23, YB + 0.1), (xl(YB + 0.1), YB + 0.1), (xl(Y_RAIL - 0.1), Y_RAIL - 0.1),
                        (-23, Y_RAIL - 0.1)], -13, 13))
    b = b.cut(cone_y(IDLER, cone_r(Y_RAIL - 0.1), Y_RAIL - 0.1, cone_r(YB + 0.1), YB + 0.1))
    b = b.cut(box_v(-23, -13.85, Y_RAIL - 0.1, YB + 0.1, -6.5, 6.5))
    return b


# window shell ------------------------------------------------------------------------------------
def x_left_out(y):   # outer left face  -0.625x - 0.781y = 25.097
    return (-25.097 - 0.781 * y) / 0.625


def x_left_in(y):    # inner left face  -0.625x - 0.781y = 24.097
    return (-24.097 - 0.781 * y) / 0.625


def shell_outer():
    yb = Y_SHELL
    # side walls 10 deg: |z| = (0.174 y + 13.547)/0.985 ; right end x = (8.585 + 0.174 y)/0.985
    zo = lambda y: (0.174 * y + 13.547) / 0.985
    xo = lambda y: (8.585 + 0.174 * y) / 0.985
    ytop = -24.74
    s = prism_xy([(x_left_out(ytop), ytop), (xo(ytop), ytop), (xo(yb), yb), (x_left_out(yb), yb)], -12, 12)
    s = s.cut(prism_yz([(ytop + 0.1, zo(ytop + 0.1)), (yb - 0.1, zo(yb - 0.1)), (yb - 0.1, 13), (ytop + 0.1, 13)], -12, 6))
    s = s.cut(prism_yz([(ytop + 0.1, -zo(ytop + 0.1)), (yb - 0.1, -zo(yb - 0.1)), (yb - 0.1, -13), (ytop + 0.1, -13)], -12, 6))
    # lip: X -9.25..-8.25 from -24.74 up to -23.35 (|Z| <= 9.5)  and the left face region up to -24.10
    s = s.fuse(box_v(-9.25, -8.25, -24.74, -23.35, -9.5, 9.5))
    return s


def shell_inner():
    zi = lambda y: (0.087 * y + 10.618) / 0.996        # 5 deg inner side walls
    xi = lambda y: (7.733 + 0.174 * y) / 0.985          # 10 deg inner right end
    yt, yb = YB + 0.01, -26.10
    s = prism_xy([(x_left_in(-24.26), -24.26), (xi(yt), yt), (xi(yb), yb), (x_left_in(yb), yb)], -12, 12)
    s = s.fuse(prism_xy([(-8.25, -23.30), (xi(yt), -23.30), (xi(yt), -24.26), (-8.25, -24.26)], -12, 12))
    s = s.cut(prism_yz([(-23.2, zi(-23.2)), (yb - 0.1, zi(yb - 0.1)), (yb - 0.1, 13), (-23.2, 13)], -12, 6))
    s = s.cut(prism_yz([(-23.2, -zi(-23.2)), (yb - 0.1, -zi(yb - 0.1)), (yb - 0.1, -13), (-23.2, -13)], -12, 6))
    return s


def channel():
    zc = lambda y: (11.085 + 0.014 * y) / 1.0           # |Z| = 10.76 (0.8 deg)
    yt, yb = Y_CEIL, YB
    c = prism_yz([(yt, -zc(yt)), (-23.80, -zc(-23.80)), (yb, -10.63), (yb, 10.63), (-23.80, zc(-23.80)),
                  (yt, zc(yt))], -13.85, 8.0)
    # right end 8.0 with 21.8 deg chamfer to 7.88 at -24.10
    c = c.cut(prism_xy([(8.0, -23.80), (8.1, -23.80), (8.1, yb - 0.1), (7.88 - 0.04, yb - 0.1)], -12, 12))
    # motor arc pocket R8.7 about (0, -1.25), Y -23.35..-22.60
    arc = prism(circle((0.0, -1.25), 17.40), -23.35, yt).intersect(box_v(7.9, 9.0, -23.35, yt, -12, 12))
    c = c.fuse(arc)
    # keep the screw bosses dia 3.8 and the bay corner blocks
    for x, z in CASE_SCREWS[2:]:
        c = c.cut(ycyl(3.8, yb - 0.1, yt + 0.1, V(x)[0], z))
    # shell wall between bay and window: X -10.8..-8.25, |Z| <= 10.1, top at Y -23.35 (bay re-cut later)
    c = c.cut(box_v(-10.8, -8.25, yb - 0.1, -23.35, -10.1, 10.1))
    for zz in ((9.5, 10.1), (-10.1, -9.5)):                     # bay corner blocks, full height
        c = c.cut(box_v(-13.9, -10.8, yb - 0.1, yt + 0.1, *zz))
    return c


def bay():
    b = box_v(-13.85, -9.25, -26.0, Y_CEIL, -9.5, 9.5)
    # entrance chamfers between Y -24.74 and -25.60
    xl = lambda y: (4.876 + 0.631 * y) / 0.776
    zl = lambda y: (-0.813 * y - 14.575) / 0.583
    y0, y1 = -24.74, -25.70
    e = prism_xy([(xl(y0), y0), (x_left_out(y0), y0), (x_left_out(y1), y1), (xl(y1), y1)], -12, 12)
    e = e.intersect(prism_yz([(y0, -zl(y0)), (y0, zl(y0)), (y1, zl(y1)), (y1, -zl(y1))], -16, -6))
    return b.fuse(e)


def idler_boss():
    prof = [(0, -24.0), (5.0, -24.0), (5.0, -24.30), (3.0, -24.30), (3.0, -27.95), (2.75, -28.20), (0, -28.20)]
    return revolve_y(prof, V(IDLER[0])[0], IDLER[1])


def left_zone_cuts():
    yr = YB + 0.10
    def tickr(r0, r1, a):
        a = math.radians(a); ux, uz = math.cos(a), math.sin(a); vx, vz = -uz, ux
        pts = [(IDLER[0] + ux * r + vx * s, IDLER[1] + uz * r + vz * s) for r, s in ((r0, -.25), (r1, -.25), (r1, .25), (r0, .25))]
        return prism(poly(pts), YB - 0.1, yr)
    cuts = [prism(poly([(-25.75, 9.0), (-25.25, 9.0), (-25.25, 13.0), (-25.75, 13.0)]), YB - 0.1, yr),
            prism(poly([(-25.75, -13.0), (-25.25, -13.0), (-25.25, -9.0), (-25.75, -9.0)]), YB - 0.1, yr),
            prism(poly([(-16.5, -0.25), (-13.85, -0.25), (-13.85, 0.25), (-16.5, 0.25)]), YB - 0.1, yr),
            tickr(8.76, 10.80, 45), tickr(8.76, 10.80, -45)]
    # stepped wire notch at the left end, |Z| <= 1
    cuts.append(box_v(-36.0, -31.0, YB - 0.1, -23.30, -1.0, 1.0))
    cuts.append(box_v(-36.0, -31.7, -23.31, Y_CEIL, -1.0, 1.0))
    cuts.append(box_v(-36.0, -34.892, -22.61, -21.60, -1.0, 1.0))
    out = cuts[0]
    for c in cuts[1:]:
        out = out.fuse(c)
    return out


def window_recess():
    w = cq.Workplane(plane()).center(*xz(-1.0, 0.0)).sketch().rect(6.0, 12.0).vertices().fillet(0.5).finalize()
    return prism(w, Y_SHELL - 0.1, Y_WIN)


MOUNT_HOLE_DEPTH = 4.5   # F-12: vendor model 3.0 (cosmetic); >= 4.5 proven by a 1.5 mm plate + supplied M2x6


def mounting_holes():
    out = None
    for x, z in MOUNT:
        h = ycyl(1.6, Y_RAIL - 0.1, Y_RAIL + MOUNT_HOLE_DEPTH, V(x)[0], z)   # F-12
        ch = cq.Solid.makeCone(1.0, 0.8, 0.2, cq.Vector(V(x)[0], Y_RAIL, z), cq.Vector(0, 1, 0))
        h = h.fuse(ch).fuse(ycyl(2.0, Y_RAIL - 0.1, Y_RAIL, V(x)[0], z))
        out = h if out is None else out.fuse(h)
    return out


def screw_holes():
    out = None
    for (x, z), yb in SCREW_DEPTH.items():
        h = ycyl(2.0, yb, Y_RIM0 + 0.01 + 1.0, V(x)[0], z)
        out = h if out is None else out.fuse(h)
    return out


def conn_pockets():
    out = None
    for x0, x1, z0, z1 in CONN:
        b = box_v(x0, x1, Y_CONN0 - 0.01, Y_CONN1, z0, z1)
        out = b if out is None else out.fuse(b)
    return out


def build(fillets=True):
    FILLET_LOG.clear()
    base = cq.Workplane(cq.Plane(origin=(0, YT, 0), xDir=(1, 0, 0), normal=(0, -1, 0)))
    pts = [(x, -v) for x, v in body_polygon()]          # this plane: local v = +Z
    base = base.polyline(pts).close().extrude(YT - YB, taper=DRAFT)
    base = base.edges(cq.selectors.BoxSelector((-20, YB + 0.5, -30), (60, YT - 0.5, 30))).fillet(2.0)
    s = base.val()
    s = s.fuse(band_solid())
    s = s.fuse(shell_outer())
    s = s.cut(shell_inner())
    s = s.cut(channel())
    s = s.cut(bay())
    s = s.fuse(idler_boss())
    for x, z in MOUNT:
        s = s.fuse(ycyl(3.5, Y_RAIL, YB, V(x)[0], z))
    s = s.clean()
    if fillets:
        s = add_fillets(s)
    s = s.cut(window_recess())
    s = s.cut(left_zone_cuts())
    s = s.cut(mounting_holes())
    s = s.cut(ycyl(3.0, -28.30, -22.80, V(IDLER[0])[0], IDLER[1]))
    s = s.cut(prism(zk_rim_outline(), Y_RIM0, YT + 0.01))
    s = s.cut(screw_holes())
    s = s.cut(conn_pockets())
    return s.clean()


def add_fillets(s):
    eps = 0.02
    at = lambda yy: (lambda x, y, z, b: abs(b[1] - yy) < eps and abs(b[4] - yy) < eps)
    A = edges_where(s, lambda x, y, z, b: at(YB)(x, y, z, b) and b[3] < -19.9 and (
        abs(z) > 11.9 or x < -34.8 or (x < -32.0 and abs(z) > 8.5)))
    B = edges_where(s, lambda x, y, z, b: b[1] < Y_RAIL + eps and b[4] > YB - eps and -20.2 < x < -19.3
                    and abs(z) > 11.3)
    C = edges_where(s, lambda x, y, z, b: at(Y_RAIL)(x, y, z, b) and (x < -14.6 and abs(z) > 6.6 or
                    (x > 4.3 and not (abs(abs(z) - 10.25) < 1.9 and x < 9.0 and x > 5.3)) or abs(z) > 11.0))
    E = edges_where(s, lambda x, y, z, b: at(Y_SHELL)(x, y, z, b))
    R = edges_where(s, lambda x, y, z, b: at(Y_RAIL)(x, y, z, b) and 5.3 < x < 9.0 and abs(abs(z) - 10.25) < 1.9)
    s2 = multi_fillet(s, [(0.25, A + B + C), (0.20, E + R)], "outer edges", FILLET_LOG)
    if s2 is s:
        FILLET_LOG.append("fallback: per-group fillets")
        s2 = try_fillet(s, 0.2, E, "shell bottom edges", FILLET_LOG)
        s2 = try_fillet(s2, 0.25, edges_where(s2, lambda x, y, z, b: at(Y_RAIL)(x, y, z, b) and abs(z) > 11.0),
                        "rail outer edges", FILLET_LOG)
    return s2


def deliberate():
    """Logged deviations as (cut, add) on the vendor body for the comparison."""
    cut = prism(zk_rim_outline(), Y_RIM0, YT + 0.01).fuse(screw_holes()).fuse(conn_pockets())
    cut = cut.fuse(ycyl(3.0, -28.30, -22.80, V(IDLER[0])[0], IDLER[1]))
    for x, z in MOUNT:                                              # F-12
        cut = cut.fuse(ycyl(1.6, Y_RAIL, Y_RAIL + MOUNT_HOLE_DEPTH, V(x)[0], z))
    return cut, None


if __name__ == "__main__":
    s = build(fillets="nofillet" not in sys.argv)
    print(PN, NAME, "volume %.3f" % s.Volume(), "valid", s.isValid(), "solids", len(s.Solids()))
    for l in FILLET_LOG: print("  FILLET:", l)
