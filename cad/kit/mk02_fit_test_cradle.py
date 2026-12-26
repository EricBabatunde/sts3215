"""MK-02 STS3215_MOUNT - the kit body: sleeve around the servo + 4 ears (print in PLA).

The servo slides in from the horn end (-X) with both discs fitted and is fixed by the 8 supplied
M2x6 self-tapping screws (MK-03). The kit then drops into a hub pocket from +Y and bolts down through
its 4 ears (M3x10 MK-04 into captive nuts MK-05 in the hub), the way the old CLS6336 ears did.
All interface numbers: kit/interface.py.
Build: base extrude (sleeve box) -> boss extrudes (ears) -> cut (MK-01 body) -> 4 x hole (ears).
Print: on the drive-face side (ears down) - flat, no supports except the window bridges.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib.geom import V, ycyl
from lib.case import box_v
from kit import mk01_mount_cutter as k
from kit import interface as I

PN, NAME, MAT = "MK-02", "STS3215_MOUNT", "cover_plastic"
WALL = I.WALL


def build():
    s = box_v(I.SLEEVE_X0, I.SLEEVE_X1, I.SLEEVE_Y0, I.SLEEVE_Y1, -I.SLEEVE_Z, I.SLEEVE_Z)
    # closed-end ear: one plate across the full width
    s = s.fuse(box_v(I.SLEEVE_X1 - 0.01, I.SLEEVE_X1 + I.EAR_L, I.EAR_Y0, I.EAR_Y1, -I.EAR_Z, I.EAR_Z))
    # horn-end ears: two tabs outside the U slot
    for z0, z1 in ((I.EAR_ZIN_HORN, I.EAR_Z), (-I.EAR_Z, -I.EAR_ZIN_HORN)):
        s = s.fuse(box_v(I.SLEEVE_X0 - I.EAR_L, I.SLEEVE_X0 + 0.01, I.EAR_Y0, I.EAR_Y1, z0, z1))
    s = s.cut(k.build())
    for x, z in I.EAR_HOLES:
        s = s.cut(ycyl(I.EAR_HOLE_D, I.EAR_Y0 - 0.1, I.EAR_Y1 + 0.1, V(x)[0], z))
    return s.clean()


if __name__ == "__main__":
    s = build(); print(PN, NAME, "volume %.1f" % s.Volume(), "valid", s.isValid(), "solids", len(s.Solids()))
