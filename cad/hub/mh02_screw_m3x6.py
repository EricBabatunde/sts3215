"""MH-02 SCREW_M3x6_PAN - the M3x6 pan head screw supplied with the servo, hub -> roll drive disc (x4).

Model: lib.geom.pan_screw(3.0, 6.0, 5.6, 2.35) (shank at nominal 3.0, threads cosmetic).
Inserted from inside the hub: head bearing face on the MH-01 boss top at hub Y 12.60, head toward +Y,
tip at Y 6.60 (3.0 through the boss, 2.5 through the disc, 0.5 below the disc into free space).
The disc holes are drawn dia 2.5 (tap drill, flag F-05) -> the 3.0 shank overlaps the disc by the
thread engagement annulus (expected, reported separately by build_hub.py).
This part = screw at disc hole (+7, 0); instances() gives all 4 as translations.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from lib.geom import pan_screw, place
from hub import mh01_motor_hub as H

PN, NAME, MAT = "MH-02", "SCREW_M3x6_PAN", "steel_black"
L = 6.0


def build():
    x, z = H.ROLL_HOLES[0]
    return place(pan_screw(3.0, L, 5.6, 2.35), (x, H.Y0, z)).clean()


def instances():
    x0, z0 = H.ROLL_HOLES[0]
    return [cq.Location(cq.Vector(x - x0, 0.0, z - z0)) for x, z in H.ROLL_HOLES]


if __name__ == "__main__":
    s = build(); print(PN, NAME, "volume %.2f" % s.Volume(), "valid", s.isValid())
