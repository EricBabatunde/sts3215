"""ST-01 MIDDLE_CASE - black middle housing (vendor body ZK_122, ST3215.step #0).

Origin: world frame (lib/geom.py: vendor X + 25.5; output axis = world Y).
Coordinates below are VENDOR coordinates (converted with V()), so they copy from the STEP.

Build (FeatureWorks order):
  1. base extrude, drafted: sharp polygon at Y -14.00 (bottom), up 12.80 to Y -1.20, 0.5013 deg draft
  2. fillet the 6 vertical edges R2.0 (vendor: draft-then-fillet, tilted R2 cylinders)
  3. boss extrude: bottom spigot rim Y -14.00 -> -15.10 (outline = base outline offset 0.75 in)
  4. cut extrudes: rim pockets P1 (main + motor arc), P2, P3 (corner webs), 1.10 deep
  5. screw holes dia 2.2 through (clearance for the M2 case screws ST-13), 4x
  6. cut: top recess for the SG spigot (line-to-line), Y -1.20 -> -2.20   (flag F-01)
  (vendor locating pip dia 1.0 x 0.30 on the pocket floor not modelled: F-01b)

STATED (Waveshare): 45.22 x 24.72 body outline (bottom edge of the drafted body).
MEASURED (vendor ZK, sections at Y -1.21 / -13.99 / -14.5):
  body Y -14.00..-1.20; bottom outline X -35.612..9.612, Z +-12.362; top X -35.500..9.500, Z +-12.250
  (0.112 per side over 12.80 -> draft 0.5013 deg); right corners R2.0; left corners: 45 deg chamfer
  between two R2.0 arcs (arc centres (-32.118, +-10.362), (-33.612, +-8.868) at the bottom)
  rim Y -15.10..-14.00: outer X -34.862..8.862, Z +-11.612, corner arcs R1.25 (same centres), not drafted
  rim inner: X -34.00 wall; Z +-10.75 walls; bosses R1.90 at (-32.6, +-9.35) and (7.25, +-10.0);
  ribs X -3.25..-2.25; motor arcs R8.525 and R9.65 about (0.0, -1.25); straight X 8.00 segments
  holes dia 2.20 at (-32.6, +-9.35), (7.25, +-10.0) (vendor: 1.1 deep in the rim only)
  pip dia 1.00, Y -14.00..-14.30, R0.10 round, at (-6.90, 6.60)
CHECK: top face Y -1.20, rim and pocket floors Y -14.00 (12.80 down), spigot tip Y -15.10 (13.90 down).
DEVIATIONS: F-01b vendor pip (dia 1.0 x 0.30, R0.10 round, at (-6.90, 6.60)) left out: no function, and
            its sliver faces sat on the pocket floor that FeatureWorks re-derived 0.10 high (30 Dec 2026);
            F-01 top recess for the SG spigot (vendor parts overlap 1006.9 mm3);
            F-02 screw holes made through (vendor: blind 1.1 in the rim, top face solid).
"""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from lib.geom import V, DX, ycyl

PN, NAME, MAT = "ST-01", "MIDDLE_CASE", "case_plastic"

YB, YT = -14.00, -1.20            # body bottom / top
YR = -15.10                       # rim bottom
DRAFT = math.degrees(math.atan(0.112 / 12.80))


from lib.case import (plane, xz, prism, path, case_outline, MOTOR, zk_rim_outline,
                      sg_spigot_outline, Y_SPIG0, CASE_SCREWS)

R17, R19 = 17.05 / 2, 19.30 / 2


def body_polygon():
    c = 45.308 - 35.612                       # chamfer line z - x = 45.308 (bottom)
    pts = [(-35.612, -c), (-32.946, -12.362), (9.612, -12.362), (9.612, 12.362),
           (-32.946, 12.362), (-35.612, c)]
    return [xz(x, z) for x, z in pts]


def pocket_main():
    """P1: main rim pocket (vendor section Y -14.5), traced CCW in X-Z."""
    bL1, bL2 = (-32.6, -9.35), (-32.6, 9.35)
    bR1 = (7.25, -10.0)
    return path([
        ('M', (-34.000, -8.065)),
        ('A', bL1, (-31.315, -10.750), False),
        ('L', (-3.250, -10.750)), ('L', (-3.250, -9.131)),
        ('A', MOTOR, (-2.250, -9.473), True),
        ('L', (-2.250, -10.750)), ('L', (2.250, -10.750)), ('L', (2.250, -9.473)),
        ('A', MOTOR, (5.097, -8.083), True),
        ('L', (7.265, -8.100)),
        ('A', bR1, (8.000, -8.254), False),
        ('L', (8.000, -4.195)),
        ('A', MOTOR, (2.250, 6.973), True),
        ('L', (2.250, 10.750)), ('L', (-2.250, 10.750)), ('L', (-2.250, 6.973)),
        ('A', MOTOR, (-3.250, 6.631), True),
        ('L', (-3.250, 10.750)), ('L', (-31.315, 10.750)),
        ('A', bL2, (-34.000, 8.065), False),
    ])


def pocket_ur():
    """P2: upper-right (+Z) corner pocket between the R9.65 arc, X 8.0 and the boss."""
    return path([
        ('M', (3.250, 7.836)),
        ('A', MOTOR, (8.000, 4.147), False),
        ('L', (8.000, 8.254)),
        ('A', (7.25, 10.0), (5.504, 10.750), False),
        ('L', (3.250, 10.750)),
    ])


def pocket_lr():
    """P3: lower-right (-Z) corner pocket."""
    return path([
        ('M', (3.245, -10.750)),
        ('L', (5.504, -10.750)),
        ('A', (7.25, -10.0), (5.556, -9.140), False),
        ('A', MOTOR, (3.179, -10.361), False),
    ])


def build():
    # 1. drafted base extrude
    base = (cq.Workplane(plane(YB))
            .polyline(body_polygon()).close().extrude(YT - YB, taper=DRAFT))
    # 2. R2 corner fillets on the 6 vertical (drafted) edges
    base = base.edges(cq.selectors.BoxSelector((-20, YB + 1, -30), (60, YT - 1, 30))).fillet(2.0)
    s = base.val()
    # 3. bottom spigot rim
    s = s.fuse(prism(zk_rim_outline(), YR, YB))
    # 4. rim pockets
    for p in (pocket_main(), pocket_ur(), pocket_lr()):
        s = s.cut(prism(p, YR - 0.01, YB))
    # 5. clearance holes for the case screws, through
    for x, z in CASE_SCREWS:
        s = s.cut(ycyl(2.2, YR - 0.1, YT + 0.1, V(x)[0], z))
    # 6. top recess for the SG spigot (outline from lib, line-to-line)
    s = s.cut(prism(sg_spigot_outline(), Y_SPIG0, YT + 0.01))
    return s.clean()


def deliberate():
    """Logged deviations (F-01, F-02) as (cut, add) applied to the vendor body for comparison."""
    cut = prism(sg_spigot_outline(), Y_SPIG0, YT + 0.01)
    for x, z in CASE_SCREWS:
        cut = cut.fuse(ycyl(2.2, YR - 0.1, YT + 0.1, V(x)[0], z))
    cut = cut.fuse(ycyl(1.2, -14.40, YB + 0.01, V(-6.90)[0], 6.60))      # F-01b: vendor pip left out
    return cut, None


if __name__ == "__main__":
    s = build(); print(PN, NAME, "volume %.3f" % s.Volume(), "valid", s.isValid())
