"""ST-03 BOTTOM_COVER - connector-side cover (vendor body XG-ZIJI_16, ST3215.step #2).

Origin: world frame (lib/geom.py). Numbers are VENDOR coordinates (lib.case converts).
Outer face toward -Y: idler boss (ST-05 turns on it), connector bay, window shell, 4 x M2 mounting holes.

SIMPLIFIED FOR FEATUREWORKS (F-11, 28 Dec 2026). The first rebuild copied the vendor's moulding
detail (0.8 deg draft, 22.5 / 21.8 / 15 / 10 / 5 deg walls, R0.25 rounds on drafted edges, hollow
interior) and FeatureWorks left the body "Imported". Every face is now a plane on the axes, one
sloped plane (shell left face), a cylinder or cone on the Y axis, or one short fillet chain.
Kept exactly: mating face and rim recess, levels -24.10 / -25.60 / -27.50, mounting holes,
case-screw holes, idler boss and its M3 hole, connector housing seat, cable bay, shell left face.

Build (FeatureWorks order):
  1  base extrude Y -14.10 -> -24.10: case outline (X -35.612..9.612, Z +-12.362, 45 deg left
     chamfers), R2.0 corners drawn in the sketch (no draft)
  2  boss: rails Y -24.10 -> -25.60, X -19.75..8.85, Z +-11.60, R1.4 right corners in the sketch
  3  cut: dia 22.6 about the idler axis, Y -24.10 down (rail left ends)
  4  cut: notch X < -13.95, |Z| < 6.5 in the rails
  5  boss: window shell Y -25.60 -> -27.50: X up to 4.19, Z +-9.23, left face sloped 38.7 deg
     (-0.625x - 0.781y = 25.097)
  6  boss: dia 3.5 bulges around the mounting holes, Y -24.10 -> -25.60
  7  revolve: idler boss dia 10 x 0.2 + dia 6.0 to Y -28.20, 0.25x45 end chamfer
  8  cut: connector bay and housing seat in one, X -13.95..-9.05, Z -9.84..9.90, Y -25.70 -> -16.60
  9  cut: wire notch at the left end, X < -31.0, |Z| <= 1, Y -24.10 -> -23.30
  10 holes: 4 x M2 mounting dia 1.6, 4.5 deep from Y -25.60 (F-12), 0.2x45 lead-in; idler M3 hole at
     nominal dia 3.0 (F-05) Y -28.20 -> -22.80; case-screw holes M2 at nominal dia 2.0 (F-02)
  11 cut: recess for the ZK spigot rim, Y -14.10 -> -15.10 (F-01)
  12 fillet R0.2 around the shell bottom (the only fillet feature)
STATED (Waveshare back view): M2 holes at 18.41 from the left end and 24.45 apart (X -17.2 / 7.25),
  Z +-10.25 (20.5); 24.72 / 45.22 outline; 37.25 over the horns (with the idler boss end at -28.2).
SIMPLIFIED (vendor value -> now): draft 0.8 deg -> none (outline is the mating-face outline, up to
  0.14 proud of the vendor's at Y -24.10); rail slopes 22.5 deg -> vertical at their outer-face edge
  (Z 11.60, X 8.85); rail left ends 21.8 deg -> X -19.75; conical wall about the idler (R 10.89..11.29)
  -> cylinder R 11.30; shell sides / right end 10 deg -> vertical at their top edge (Z 9.23, X 4.19);
  hollow interior (channel, window cavity, screw bosses, bay corner blocks) filled; bay entrance
  flares removed; bay widened to the housing seat (X -13.85..-9.25 / Z +-9.5 -> X -13.95..-9.05 /
  Z -9.84..9.90) so bay and seat are one cut; stepped wire notch -> its outer step only; window
  recess, tick marks, R0.25 / R0.2 rounds on the outer and rail edges -> removed.
  Within the MK-01 cutter envelope (case + 0.2, shell groove +0.3).
DEVIATIONS: F-01 rim recess; F-02 screw holes; F-05 M3 hole at nominal; F-06 voids filled;
            F-08 connector housing seat; F-11 simplification above; F-12 mounting holes 4.5 deep.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from lib.geom import V, ycyl, revolve_y
from lib.case import (plane, xz, prism, zk_rim_outline, Y_RIM0, CASE_SCREWS, prism_xy, box_v,
                      edges_where, try_fillet)

PN, NAME, MAT = "ST-03", "BOTTOM_COVER", "case_plastic"

YT, YB = -14.10, -24.10            # top (mates ZK) / outer face of the left zone
Y_RAIL, Y_SHELL = -25.60, -27.50
IDLER = (-25.5, 0.0)
MOUNT = [(-17.2, -10.25), (-17.2, 10.25), (7.25, -10.25), (7.25, 10.25)]
SCREW_DEPTH = {xz_: -21.60 for xz_ in CASE_SCREWS}      # M2 tap drill at nominal, 1.4 past the M2x25 tips
X_RL, X_RR, Z_RAIL, R_RAIL = -19.75, 8.85, 11.60, 1.4    # rails
R_IDLER_WALL = 11.30                                      # rail left ends about the idler
NOTCH = (-13.95, 6.5)                                     # rail notch: X < -13.95, |Z| < 6.5
SHELL_XR, SHELL_Z = 4.19, 9.23
CONN = (-13.95, -9.05, -9.84, 9.90)       # bay + seat for both housings (ST-07 at Z 0 and +9.90)
Y_CONN1 = -16.60
R_BASE, R_SHELL_EDGE = 2.0, 0.20
FILLET_LOG = []


def body_sketch():
    k = 45.308                                 # chamfer z - x = 45.308
    pts = [(-35.612, -(k - 35.612)), (-(k - 12.362), -12.362), (9.612, -12.362), (9.612, 12.362),
           (-(k - 12.362), 12.362), (-35.612, k - 35.612)]
    return (cq.Workplane(plane()).sketch().polygon([xz(x, z) for x, z in pts + pts[:1]])
            .vertices().fillet(R_BASE).finalize())


def rail_sketch():
    pts = [(X_RL, -Z_RAIL), (X_RR, -Z_RAIL), (X_RR, Z_RAIL), (X_RL, Z_RAIL)]
    return (cq.Workplane(plane()).sketch().polygon([xz(x, z) for x, z in pts + pts[:1]])
            .vertices(">X").fillet(R_RAIL).finalize())


def x_left_out(y):   # shell left face  -0.625x - 0.781y = 25.097
    return (-25.097 - 0.781 * y) / 0.625


def shell():
    y0, y1 = Y_RAIL + 0.5, Y_SHELL                       # starts inside the rails so the boss fuses
    return prism_xy([(x_left_out(y0), y0), (SHELL_XR, y0), (SHELL_XR, y1), (x_left_out(y1), y1)],
                    -SHELL_Z, SHELL_Z)


def idler_boss():
    prof = [(0, -24.0), (5.0, -24.0), (5.0, -24.30), (3.0, -24.30), (3.0, -27.95), (2.75, -28.20), (0, -28.20)]
    return revolve_y(prof, V(IDLER[0])[0], IDLER[1])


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


def conn_cut():
    x0, x1, z0, z1 = CONN
    return box_v(x0, x1, Y_RAIL - 0.1, Y_CONN1, z0, z1)


def build(fillets=True):
    FILLET_LOG.clear()
    s = prism(body_sketch(), YB, YT)
    s = s.fuse(prism(rail_sketch(), Y_RAIL, YB))
    s = s.cut(ycyl(2 * R_IDLER_WALL, Y_RAIL - 0.1, YB, V(IDLER[0])[0], IDLER[1]))
    s = s.cut(box_v(-23.0, NOTCH[0], Y_RAIL - 0.1, YB, -NOTCH[1], NOTCH[1]))
    s = s.fuse(shell())
    for x, z in MOUNT:
        s = s.fuse(ycyl(3.5, Y_RAIL, YB, V(x)[0], z))
    s = s.fuse(idler_boss())
    s = s.clean()
    s = s.cut(conn_cut())
    s = s.cut(box_v(-36.0, -31.0, YB - 0.1, -23.30, -1.0, 1.0))           # wire notch
    s = s.cut(mounting_holes())
    s = s.cut(ycyl(3.0, -28.30, -22.80, V(IDLER[0])[0], IDLER[1]))
    s = s.cut(prism(zk_rim_outline(), Y_RIM0, YT + 0.01))
    s = s.cut(screw_holes())
    s = s.clean()
    if fillets:
        bot = edges_where(s, lambda x, y, z, b: abs(b[1] - Y_SHELL) < 0.01 and abs(b[4] - Y_SHELL) < 0.01)
        s = try_fillet(s, R_SHELL_EDGE, bot, "shell bottom edges R0.2", FILLET_LOG)
    return s


def deliberate():
    """Logged deviations as (cut, add) on the vendor body for the comparison."""
    cut = prism(zk_rim_outline(), Y_RIM0, YT + 0.01).fuse(screw_holes())
    x0, x1, z0, z1 = CONN
    cut = cut.fuse(box_v(x0, x1, -22.60, Y_CONN1, z0, z1))                 # F-08 housing seat
    cut = cut.fuse(ycyl(3.0, -28.30, -22.80, V(IDLER[0])[0], IDLER[1]))
    for x, z in MOUNT:                                                     # F-12
        cut = cut.fuse(ycyl(1.6, Y_RAIL, Y_RAIL + MOUNT_HOLE_DEPTH, V(x)[0], z))
    return cut, None


if __name__ == "__main__":
    s = build(fillets="nofillet" not in sys.argv)
    print(PN, NAME, "volume %.3f" % s.Volume(), "valid", s.isValid(), "solids", len(s.Solids()))
    for l in FILLET_LOG: print("  FILLET:", l)
