"""ST-06 OUTPUT_SHAFT - visible top of the output shaft (vendor body GE_27, #5, above the cover).

Origin: world frame - axis = world Y axis.
Scope: only the part of the output gear shaft above the top cover's horn recess (Y >= 4.80)
is modelled (gear train out of scope). It sits on the SG recess floor at Y 4.80.
Build: base revolve (smooth dia 6.00 cylinder with bottom and top chamfers in the profile)
-> tapped hole M3 (drawn at nominal 3.0, thread cosmetic) -> 0.5x45 countersink.
SIMPLIFIED (user request, F-03): the vendor 25-tooth male spline is replaced by a smooth dia 6.00
cylinder (= vendor spline tip dia), line-to-line in the dia 6.00 bore of ST-04: one concentric
mate, horn free to rotate - suited to motion studies.

MEASURED (vendor GE_27):
  spline Y 4.70..8.10 (top face 8.10 touches the horn web underside), 25 teeth,
  tip dia 6.00; bottom chamfer cone R2.70@4.70 -> R3.00@5.00; top chamfer cone R3.00@7.60 -> R2.50@8.10
  tapped hole: minor dia 2.50 (cosmetic helix in the vendor model), countersink dia 4.0 @ 8.10, 45 deg
  Tapped hole drawn at nominal 3.0 so the M3 screw ST-11 fits line-to-line (flag F-05).
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib.geom import revolve_y, ycyl

PN, NAME, MAT = "ST-06", "OUTPUT_SHAFT", "steel"
Y0, Y1 = 4.80, 8.10
D = 6.00


def build():
    r = D / 2
    prof = [(0, Y0), (2.80, Y0), (r, 5.00), (r, 7.60), (2.50, Y1), (0, Y1)]   # chamfers as measured
    s = revolve_y(prof)
    s = s.cut(ycyl(3.0, Y0 - 0.1, Y1 + 0.1))
    s = s.cut(revolve_y([(0, 7.60), (1.50, 7.60), (2.01, Y1 + 0.01), (0, Y1 + 0.01)]))
    return s.clean()


if __name__ == "__main__":
    s = build(); print(PN, NAME, "volume %.3f" % s.Volume(), "valid", s.isValid())
