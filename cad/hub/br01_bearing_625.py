"""BR-01 BEARING_625_2Z - SKF 625 deep groove ball bearing (bought out), roll support at the hub's far end.

STATED (SKF 625): d 5, D 16, B 5, chamfer r 0.3; shaft abutment da min 7.0, housing Da max 14.0.
Model: simplified envelope, one solid annulus (rings + shields merged) with 0.3 x 45 chamfers on all
four edges. Placed on the MH-01 journal: inner-ring face on the hub shoulder at hub Y 78.90, outer face
at Y 83.90 (flush with the journal tip). The outer ring goes into the chassis shoulder (not modelled yet).
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from lib.geom import revolve_y
from hub import mh01_motor_hub as H

PN, NAME, MAT = "BR-01", "BEARING_625_2Z", "steel"
C = 0.3


def build():
    ri, ro, y0, y1 = H.BRG_D / 2, H.BRG_OD / 2, H.Y_J0, H.Y_J0 + H.BRG_B
    prof = [(ri + C, y0), (ro - C, y0), (ro, y0 + C), (ro, y1 - C), (ro - C, y1),
            (ri + C, y1), (ri, y1 - C), (ri, y0 + C)]
    return revolve_y(prof).clean()


if __name__ == "__main__":
    s = build(); b = s.BoundingBox()
    print(PN, NAME, "volume %.2f" % s.Volume(), "valid", s.isValid(), "Y %.2f..%.2f" % (b.ymin, b.ymax))
