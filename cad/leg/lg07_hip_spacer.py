"""LG-07 HIP_SPACER - between the hip disc and the femur; its top face carries the 61705 inner ring.
Old name: 'Upper leg bearing washer' (rev4 body 11).

LIMB FRAME, reference pose. STATED (leg_interface): spigot dia 21.0, Z 33.10..33.80; flange dia 29.0,
  Z 33.80..38.00; bore dia 7.0 (horn screw head dia 5.6 to Z 35.45); 4 holes on PCD 14.
MEASURED (rev4 body 11): plain washer dia 29.0 x 3.0, bore dia 7.0, 4 x dia 3.0 on PCD 14.14.
CHOSEN [Default]: holes dia 3.4 (M3 clearance).

Features (build order):
  1 flange dia 29.0, Z 33.80..38.00
  2 spigot dia 21.0, Z 33.10..33.80 (passes inside the kit M2 heads at r 11.44)
  3 bore dia 7.0 through
  4 4 x dia 3.4 on PCD 14
  5 0.5 x 45 chamfers on the outer edges. The top one takes the flange face in to r 14.0, so it stays off the
    61705 outer ring (inside dia 29.0)
CHANGED FROM REV4: spigot added, thicker (4.9 instead of 3.0) because the new disc face is lower; holes opened
  from 3.0 to 3.4.
PRINT: top face (38.00) on the bed, spigot up.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from leg import leg_interface as L
from leg.leg_common import *

PN, NAME, MAT = "LG-07", "HIP_SPACER", "pla_red"
PART, PINS_USED, OLD = "HIP_SPACER", ("H",), (11,)
Z_EXT = (S["spacer_spigot"][0], S["spacer_flange"][1])
FLANGE_D, SPIGOT_D = 29.0, 2 * L.SPIGOT_R


def build():
    H = PIN["H"]
    f0, f1 = S["spacer_flange"]
    s = cylz(FLANGE_D, H, f0, f1)
    s = s.fuse(cylz(SPIGOT_D, H, S["spacer_spigot"][0], f0 + 0.5)).clean()
    s = s.cut(cylz(L.CENTRE_POCKET_D, H, f0 - 5, f1 + 1))
    for p in disc_points("H"):
        s = s.cut(cylz(M3_CLEAR, p, f0 - 5, f1 + 1))
    s = chamfer_edges(s, [circle_wire(FLANGE_D, H)], (f0, f1))
    return chamfer_edges(s, [circle_wire(SPIGOT_D, H)], (S["spacer_spigot"][0],))


if __name__ == "__main__":
    s = build(); print(PN, NAME, "volume %.1f" % s.Volume(), "valid", s.isValid())
