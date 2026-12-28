"""ST-02 TOP_COVER - output-side cover (vendor body SG-ZIJI_15, ST3215.step #1).

Origin: world frame (lib/geom.py). Numbers below are VENDOR coordinates (lib.case converts).
The output (drive) horn ST-04 sits above the left zone; the M2 case screws enter from this face.

SIMPLIFIED FOR FEATUREWORKS (F-11, 28 Dec 2026). The first rebuild copied the vendor's moulding
detail (0.8 deg draft, 22.5 / 21.8 / 15 / 5 deg walls, R0.25 rounds on drafted edges) and
FeatureWorks left the body "Imported". Every face is now a plane on the axes, a cylinder on the
Y axis, or one short fillet chain. Kept exactly: mating face and spigot, levels 4.90 / 6.40 / 7.50,
mounting holes, case-screw holes and seats, corner screw steps, horn axis.

Build (FeatureWorks order):
  1  base extrude Y -1.10 -> 4.90: case outline (X -35.5..9.5, Z +-12.25, 45 deg left chamfers),
     R2.0 corners drawn in the sketch (no draft)
  2  boss: spigot Y -2.20..-1.10 (lib.case.sg_spigot_outline)
  3  boss: rails Y 4.90 -> 6.40, X -19.75..8.79, Z +-11.55, R1.4 right corners in the sketch
  4  boss: plateau Y 6.40 -> 7.50, X -19.75..8.79, Z +-7.00
  5  cut: dia 22.4 about the horn axis, Y 4.90 up (rail / plateau left ends)
  6  cut: right corner steps down to Y 4.90 (walls X 5.35 / Z +-8.10, inner arc R1.9 about the screw)
  7  boss: dia 3.5 bulges around the 4 mounting holes, Y 4.90..6.40
  8  holes: 4 x dia 1.6 mounting holes, 4.5 deep from Y 6.40 (F-12), 0.2x45 lead-in chamfer
  9  cuts 0.10 deep in the left zone: horn recess dia 10.5, case-screw seats dia 3.5
  10 holes: dia 2.2 case-screw clearance through (F-02); dia 2.2 x 0.1 recess at the right seats
  11 fillet R0.25 around the plateau top (the only fillet feature)
STATED (Waveshare): mounting holes M2 at X -17.2 / 3.5 (18.41 / 20.7 / 6.11 from the ends), Z +-10.25
  (20.5) -> matches vendor exactly; horn dia 19.2 above the horn recess.
SIMPLIFIED (vendor value -> now): draft 0.8 deg -> none (outline is the mating-face outline, so the
  sides stand up to 0.08 proud of the vendor's at Y 4.90); rail outer slopes 22.5 deg -> vertical at
  their top edge (Z 11.55, X 8.79); plateau walls 5 deg -> vertical at Z 7.00; rail left ends 21.8 deg
  -> X -19.75; conical wall about the horn (R 10.80..11.21) -> cylinder R 11.20; R0.25 / R0.2 rounds
  on the outer, rail and plateau-side edges, label recess, tick marks and screw-seat sliver -> removed.
  Within the MK-01 cutter envelope (case + 0.2, plateau groove +0.3).
DEVIATIONS: F-02 screw clearance holes through; F-06 sealed internal voids of the vendor body filled;
  F-11 simplification above; F-12 mounting holes 4.5 deep.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from lib.geom import V, ycyl
from lib.case import (plane, xz, prism, path, circle, sg_spigot_outline, Y_SPIG0, CASE_SCREWS, box_v,
                      edges_where, try_fillet)

PN, NAME, MAT = "ST-02", "TOP_COVER", "case_plastic"

YB, YT = -1.10, 4.90             # body bottom (mates ST-01) / top of the left zone
Y_RAIL, Y_PLAT, Y_REC = 6.40, 7.50, 4.80
HORN = (-25.5, 0.0)
MOUNT = [(-17.2, -10.25), (-17.2, 10.25), (3.5, -10.25), (3.5, 10.25)]
X_RL, X_RR, Z_RAIL, R_RAIL = -19.75, 8.79, 11.55, 1.4      # rails
Z_PLAT = 7.00                                                # plateau half width
R_HORN_WALL = 11.20                                          # rail / plateau left ends about the horn
R_BASE, R_PLAT_EDGE = 2.0, 0.25
FILLET_LOG = []


def body_sketch():
    k = 45.148                                   # chamfer line z - x = 45.148
    pts = [(-35.5, -(k - 35.5)), (-(k - 12.25), -12.25), (9.5, -12.25), (9.5, 12.25),
           (-(k - 12.25), 12.25), (-35.5, k - 35.5)]
    return (cq.Workplane(plane()).sketch().polygon([xz(x, z) for x, z in pts + pts[:1]])
            .vertices().fillet(R_BASE).finalize())


def rail_sketch():
    pts = [(X_RL, -Z_RAIL), (X_RR, -Z_RAIL), (X_RR, Z_RAIL), (X_RL, Z_RAIL)]
    return (cq.Workplane(plane()).sketch().polygon([xz(x, z) for x, z in pts + pts[:1]])
            .vertices(">X").fillet(R_RAIL).finalize())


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


def left_zone_cuts():
    out = prism(circle(HORN, 10.5), Y_REC, YT + 0.1)                           # horn recess
    for sgn in (1, -1):
        out = out.fuse(prism(circle((-32.6, sgn * 9.35), 3.5), Y_REC, YT + 0.1))   # screw seats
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
    s = prism(body_sketch(), YB, YT)
    s = s.fuse(prism(sg_spigot_outline(), Y_SPIG0, YB))
    s = s.fuse(prism(rail_sketch(), YT, Y_RAIL))
    s = s.fuse(box_v(X_RL, X_RR, Y_RAIL, Y_PLAT, -Z_PLAT, Z_PLAT))
    s = s.cut(ycyl(2 * R_HORN_WALL, YT, Y_PLAT + 0.1, V(HORN[0])[0], HORN[1]))
    for sgn in (1, -1):
        s = s.cut(corner_step(sgn))
    for x, z in MOUNT:
        s = s.fuse(ycyl(3.5, YT, Y_RAIL, V(x)[0], z))
    s = s.clean()
    s = s.cut(mounting_holes())
    s = s.cut(left_zone_cuts())
    s = s.cut(screw_holes())
    for x, z in CASE_SCREWS[2:]:
        s = s.cut(ycyl(2.2, Y_REC, YT + 0.01, V(x)[0], z))
    s = s.clean()
    if fillets:
        top = edges_where(s, lambda x, y, z, b: abs(b[1] - Y_PLAT) < 0.01 and abs(b[4] - Y_PLAT) < 0.01)
        s = try_fillet(s, R_PLAT_EDGE, top, "plateau top edges R0.25", FILLET_LOG)
    return s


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
