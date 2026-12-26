"""LG-01 KNEE_CRANK - servo 2 crank C -> A, bolted to the knee-drive disc.
Old names: 'Hobbypark 25T Servohorn mod' + 'servo2 rod washer' (rev4 bodies 8 and 30).

LIMB FRAME, reference pose (leg_interface). Disc axis C, crank pin A.
STATED (leg_interface): arm Z 35.40..41.10, pin boss dia 5.0 to 41.40, spigot dia 21.0 from 33.10, centre
  pocket dia 7.0 to Z 36.00, 4 x M3 on PCD 14, CA 42.304 [model].
MEASURED (rev4 body 8): horn hub dia 15.75, arm 3.0 thick with concave sides down to a dia 7.0 tip, arm length
  35.12; body 30: 5.5 square x 4.2 washer that lifted the link to its plane.
CHOSEN [Default]: hub dia 25.0 (2.2 wall outside the dia 6.6 counterbores), eye dia 12.0 at A (2.7 round the
  nut pocket corners), arm waist 12.0 wide, M3x8 ISO 7380-1 disc screws.

Features (build order):
  1 arm: tangent line-and-arc outline (hub arc, two concave R40 flanks, eye arc), Z 35.40..41.10
  2 spigot dia 21.0, Z 33.10..35.40. It stays dia 21 up to 35.40 (not 33.80), so nothing outside r 10.50
    is below 35.40 (hub rule)
  3 pin boss dia 5.0 at A, Z 41.10..41.40 (touches only the 623ZZ inner ring)
  4 arm pocket 2.0 deep, stadium with 2.0 rim, along C -> A
  5 centre pocket dia 7.0, Z 33.10..36.00 (horn screw head top 35.45)
  6 4 x dia 3.4 on PCD 14 + dia 6.6 counterbores, floor 38.70: M3x8 tip at 30.70, 2.40 in the disc
  7 captive M3 nut pocket at A from the underside to 38.80, dia 3.4 hole through
  8 0.5 x 45 chamfers on the arm outline (top and bottom) and the spigot edge
CHANGED FROM REV4: one part instead of horn + square washer; bolted to the disc instead of splined; longer
  arm (new pins); 5.7 thick instead of 3.0 so the nut is captive inside it; the row of 5 link holes is gone
  (one pin position only).
PRINT: neither face is flat (spigot below, 0.3 pin boss above): see LEG_LOG print notes.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from leg import leg_interface as L, outline as O
from leg.leg_common import *

PN, NAME, MAT = "LG-01", "KNEE_CRANK", "pla_red"
PART, PINS_USED, OLD = "KNEE_CRANK", ("C", "A"), (8, 30)
Z_EXT = (S["crank_spigot"][0], S["crank_pin_boss_top"])
HUB_D, EYE_D, SPIGOT_D = 25.0, 12.0, 2 * L.SPIGOT_R
WAIST, FLANK_R = 6.0, 40.0                      # half width and flank radius
SCREW_L = 8.0
Z_CB = Z_DISC_TIP + SCREW_L                     # 38.70
at, LEN = O.frame(PIN["C"], PIN["A"])


def outline():
    sm = 29.0                                   # narrowest section, from C
    return O.belt_segments([(*at(0), HUB_D / 2, 1), (*at(sm, -(FLANK_R + WAIST)), FLANK_R, -1),
                            (*at(LEN), EYE_D / 2, 1), (*at(sm, FLANK_R + WAIST), FLANK_R, -1)])


def build():
    z0, z1 = S["crank_arm"]
    seg = outline()
    s = O.prism(seg, z0, z1)
    s = s.fuse(cylz(SPIGOT_D, PIN["C"], L.Z_DISC_FACE, z0 + 0.5))
    s = s.fuse(pin_boss("A", z1)).clean()
    r = WAIST - 2.0                             # pocket half width: 2.0 rim at the waist
    s = s.cut(O.prism(O.belt_segments([(*at(19.0), r, 1), (*at(29.0), r, 1)]), z1 - 2.0, z1 + 1))
    s = s.cut(cylz(L.CENTRE_POCKET_D, PIN["C"], L.Z_DISC_FACE - 1, L.Z_CENTRE_POCKET_TOP))
    for p in disc_points("C"):
        s = s.cut(cylz(M3_CLEAR, p, L.Z_DISC_FACE - 1, z1 + 1))
        s = s.cut(cylz(CB_D, p, Z_CB, z1 + 1))
    s = cut_pin(s, "A", z0, Z_NUT_TOP)
    s = chamfer_edges(s, [O.wire(seg)], (z0, z1))
    return chamfer_edges(s, [circle_wire(SPIGOT_D, PIN["C"])], (L.Z_DISC_FACE,))


if __name__ == "__main__":
    s = build(); b = s.BoundingBox()
    print(PN, NAME, "volume %.1f" % s.Volume(), "valid", s.isValid(), "Z %.2f..%.2f" % (b.zmin, b.zmax))
