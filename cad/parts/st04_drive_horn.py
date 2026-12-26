"""ST-04 DRIVE_HORN - aluminium output horn (vendor body 金属舵盘(驱动), ST3215.step #6).

Origin: world frame (lib/geom.py) - horn axis = world Y axis; seats on the output shaft ST-06.
Build: base revolve (hub + disc + smooth dia 6.0 bore + bores, chamfers in the profile)
-> 4 x cut holes on PCD 14.
SIMPLIFIED (user request, F-03): the vendor 25-tooth internal spline is replaced by a smooth
dia 6.00 bore, line-to-line with the dia 6.00 shaft ST-06, for easy concentric mates and motion
studies. Mate in SolidWorks: concentric (bore / shaft) + coincident (web underside Y 8.10 / shaft top).

STATED (Waveshare ST3215 size drawing): disc dia 19.2; hole PCD 14 (4 holes).
MEASURED (vendor STEP, faces/sections):
  disc dia 19.20, Y 7.10..9.60 (2.50 thick), 0.2x45 chamfer both edges
  hub dia 10.60, Y 5.10..7.10, 0.2x45 chamfer at the bottom edge
  (vendor, not modelled) internal spline 25 teeth Y 5.60..7.30: tip arcs R2.600 (+-2.0356 deg), straight flanks,
  root chords R3.025 at +-6.2316..8.1684 deg, tooth 0 centred on +Z; entry chamfer
  R3.10@Y5.10 -> R2.60@Y5.60 (45 deg)
  relief bore dia 6.20, Y 7.30..8.10; screw hole dia 3.20, Y 8.10..9.60 (M3 clearance)
  4 x M3 tapped holes through the disc on PCD 14.00 at 0/90/180/270 deg (+-X, +-Z): vendor draws
    the 2.5 tap drill; drawn at nominal 3.0 so the supplied M3x6 screws fit line-to-line (flag F-05)
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib.geom import revolve_y, ycyl

BORE_D = 6.00          # smooth bore, = ST-06 shaft dia (line-to-line)

PN, NAME, MAT = "ST-04", "DRIVE_HORN", "aluminium"


def build():
    rb = BORE_D / 2
    prof = [(3.10, 5.10), (5.10, 5.10), (5.30, 5.30), (5.30, 7.10),
            (9.40, 7.10), (9.60, 7.30), (9.60, 9.40), (9.40, 9.60),
            (1.60, 9.60), (1.60, 8.10), (3.10, 8.10), (3.10, 7.30),
            (rb, 7.30), (rb, 5.10 + (3.10 - rb))]       # bore + 45 deg entry chamfer from R3.10
    s = revolve_y(prof)
    for x, z in ((7, 0), (-7, 0), (0, 7), (0, -7)):
        s = s.cut(ycyl(3.0, 7.0, 9.7, x, z))      # M3 tapped, nominal (F-05)
    return s.clean()


def deliberate():
    """Vendor horn with its spline teeth turned out to the smooth bore (F-03), PCD holes at 3.0 (F-05)."""
    cut = ycyl(BORE_D, 5.0, 7.30)
    for x, z in ((7, 0), (-7, 0), (0, 7), (0, -7)):
        cut = cut.fuse(ycyl(3.0, 7.0, 9.7, x, z))
    return cut, None


if __name__ == "__main__":
    s = build(); print(PN, NAME, "volume %.3f" % s.Volume(), "valid", s.isValid())
