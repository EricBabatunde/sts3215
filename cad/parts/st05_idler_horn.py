"""ST-05 IDLER_HORN - aluminium idler disc on the connector side (vendor body 金属舵盘(从动), #7).

Origin: world frame - axis = world Y axis; turns on the XG idler boss, retained by ST-12.
Build: base revolve (disc + hub + bore with chamfers) -> 4 x cut holes on PCD 14.

STATED (Waveshare): disc dia 19.2, PCD 14, 37.25 over both horn faces (with ST-04).
MEASURED (vendor STEP):
  disc dia 19.20, Y -27.65..-25.45 (2.20 thick), 0.2x45 chamfer both edges
  hub dia 8.92, Y -25.45..-24.30 (toward the case)
  bore dia 6.05 through (Y -27.35..-24.30), 0.3x45 chamfer at the outer face (R3.325 @ -27.65)
  4 x M3 tapped holes on PCD 14 at 0/90/180/270 deg, drawn at nominal 3.0 (vendor 2.5 tap drill, F-05)
  Check: drive horn top 9.60 - idler outer face -27.65 = 37.25 = STATED.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib.geom import revolve_y, ycyl

PN, NAME, MAT = "ST-05", "IDLER_HORN", "aluminium"


def build():
    prof = [(3.325, -27.65), (9.40, -27.65), (9.60, -27.45), (9.60, -25.65),
            (9.40, -25.45), (4.46, -25.45), (4.46, -24.30), (3.025, -24.30),
            (3.025, -27.35)]
    s = revolve_y(prof)
    for x, z in ((7, 0), (-7, 0), (0, 7), (0, -7)):
        s = s.cut(ycyl(3.0, -27.8, -25.3, x, z))   # M3 tapped, nominal (F-05)
    return s.clean()


def deliberate():
    """PCD holes drawn at nominal M3 3.0 instead of the vendor 2.5 tap drill (F-05)."""
    cut = None
    for x, z in ((7, 0), (-7, 0), (0, 7), (0, -7)):
        c = ycyl(3.0, -27.8, -25.3, x, z)
        cut = c if cut is None else cut.fuse(c)
    return cut, None


if __name__ == "__main__":
    s = build(); print(PN, NAME, "volume %.3f" % s.Volume(), "valid", s.isValid())
