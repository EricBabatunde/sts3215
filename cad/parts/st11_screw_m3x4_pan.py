"""ST-11 SCREW_M3x4_PAN - drive-horn retaining screw, cross-recessed pan head (ISO 7045 type).

Origin: world frame; axis = world Y; head bearing face on the horn top face Y 9.60.
Simplified fastener: thread cosmetic (shank at nominal 3.0), cross recess as two slots.
SOURCE: STS3215_c.step body "M3x4-Vis" (remodel): d 3.0, L 4.0, head dia 5.60, k 2.35.
Placement: bearing Y 9.60 (horn top), shank Y 5.60..9.60 through the horn's dia 3.2 hole into the
M3 hole of ST-06 (Y 4.80..8.10).
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib.geom import pan_screw, place

PN, NAME, MAT = "ST-11", "SCREW_M3x4_PAN", "steel_black"
ORIGIN, YDIR = (0.0, 9.60, 0.0), (0, 1, 0)


def build():
    return place(pan_screw(3.0, 4.0, 5.60, 2.35), ORIGIN, YDIR).clean()


if __name__ == "__main__":
    s = build(); print(PN, NAME, "volume %.3f" % s.Volume(), "valid", s.isValid())
