"""ST-12 SCREW_M3x4_FLANGE - idler retaining screw, cross-recessed pan head with washer face.

Origin: world frame; axis = world Y, head toward -Y; bearing face on the XG idler boss end Y -28.20.
SOURCE: STS3215_c.step body "M3x4-Vis001" (remodel): d 3.0, L 4.0, washer face dia 7.50 x 0.70,
head height 2.29 overall. The dome under the washer face is simplified to a dia 5.6 pan (flag F-07).
Placement: bearing Y -28.20, shank Y -28.20..-24.20 into the XG boss; washer face (dia 7.5) retains
the idler horn (bore 6.05) with 0.55 axial play (horn outer face -27.65) - as in the vendor/remodel.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib.geom import pan_screw, place

PN, NAME, MAT = "ST-12", "SCREW_M3x4_FLANGE", "steel_black"
ORIGIN, YDIR = (0.0, -28.20, 0.0), (0, -1, 0)


def build():
    return place(pan_screw(3.0, 4.0, 5.60, 1.59, flange=(7.50, 0.70)), ORIGIN, YDIR).clean()


if __name__ == "__main__":
    s = build(); print(PN, NAME, "volume %.3f" % s.Volume(), "valid", s.isValid())
