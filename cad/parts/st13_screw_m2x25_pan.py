"""ST-13 SCREW_M2x25_PAN - case screw, cross-recessed pan head JIS B1111 (x4 in the assembly).

Origin: world frame; axis = world Y, head toward +Y. This part is instance #1 at vendor (7.25, -10.0),
bearing on the top-cover corner pocket floor Y 4.90. Threads cosmetic: shank at nominal dia 2.0.
Instances (vendor x, z, bearing Y): (7.25, -10.0, 4.90), (7.25, 10.0, 4.90),
  (-32.6, -9.35, 4.80), (-32.6, 9.35, 4.80)   (left heads sit in the dia 3.5 x 0.1 seats).
Path: dia 2.2 clearance through ST-02 and ST-01, tapped dia 2.0 hole in ST-03 (top Y -14.10,
  bottom Y -21.60); tips at Y -20.10 (right) / -20.20 (left) -> 6.0 mm thread engagement in ST-03.
STATED: none (Waveshare shows the 4 heads on the horn side).
MEASURED: vendor seats dia 3.5 (left) / R1.9 corner pockets (right) -> head dia 3.5 (JIS M2 pan:
  dk 3.5, k 1.3). Remodel STS3215_c uses M2x4 / M2x6 with dia 4.0 heads that only reach the middle case.
DEVIATIONS: F-09 length 25 and head dia 3.5 chosen (not in any source) - see the log.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib.geom import pan_screw, place, V

PN, NAME, MAT = "ST-13", "SCREW_M2x25_PAN", "steel_black"
SEATS = [(7.25, -10.0, 4.90), (7.25, 10.0, 4.90), (-32.6, -9.35, 4.80), (-32.6, 9.35, 4.80)]
L = 25.0


def build():
    x, z, y = SEATS[0]
    return place(pan_screw(2.0, L, 3.5, 1.3), (V(x)[0], y, z)).clean()


def instances():
    """Translations from the built position to every instance."""
    x0, z0, y0 = SEATS[0]
    return [(x - x0, y - y0, z - z0) for x, z, y in SEATS]


if __name__ == "__main__":
    s = build(); print(PN, NAME, "volume %.3f" % s.Volume(), "valid", s.isValid())
