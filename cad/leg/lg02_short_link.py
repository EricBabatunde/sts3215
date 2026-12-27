"""LG-02 SHORT_LINK - crank pin A -> rocker pin Q, one 623ZZ per eye.
Old name: '1^45mm link rod_leg_1_servo2' (rev4 body 18).

LIMB FRAME, reference pose. STATED (leg_interface): Z 41.40..51.40, AQ 49.234 [model], 623ZZ 3 x 10 x 4
  [datasheet], sleeve to 51.70.
MEASURED (rev4 body 18): 45.0 between pins, 10.0 thick, eyes dia 7.0 with dia 5.0 bores, plain bar 6.0 wide
  between square-shouldered ends, R0.5 edges.
CHOSEN [Default]: eyes dia 15.0 (2.5 wall round the dia 10.0 seat), waist 9.0 wide, flanks R40.

Features (build order):
  1 link body: stadium with two concave R40 flanks, Z 41.40..51.40
  2 bearing seats dia 10.0 x 4.0 from the underside at A and Q (bearing flush, Z 41.40..45.40)
  3 dia 6.0 bores above the seats to the top: 0.50 radial clearance to the dia 5.0 sleeve; the ring left
    round the bore bears on the outer ring only (623 inner ring OD 5.1)
  4 0.5 x 45 chamfers on the outline, top and bottom
CHANGED FROM REV4: 623ZZ bearings instead of bushings, so the eyes grow from 7 to 15; longer (new pins);
  tapered waist instead of the stepped bar.
PRINT: top face (51.40) on the bed, bearing seats up.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from leg import leg_interface as L, outline as O
from leg.leg_common import *

PN, NAME, MAT = "LG-02", "SHORT_LINK", "pla_grey"
PART, PINS_USED, OLD = "SHORT_LINK", ("A", "Q"), (18,)
Z_EXT = S["links"]
B623 = L.BEARINGS["623ZZ"]
EYE_D = B623["D"] + 2 * WALL_EYE                # 15.0
WAIST, FLANK_R = 4.5, 40.0
at, LEN = O.frame(PIN["A"], PIN["Q"])


def outline():
    return O.belt_segments([(*at(0), EYE_D / 2, 1), (*at(LEN / 2, -(FLANK_R + WAIST)), FLANK_R, -1),
                            (*at(LEN), EYE_D / 2, 1), (*at(LEN / 2, FLANK_R + WAIST), FLANK_R, -1)])


def bearing_eye(s, pin):
    """623ZZ seat from the underside (flush) + the dia 6.0 bore above it."""
    z0, z1 = S["links"]
    s = s.cut(cylz(B623["D"], PIN[pin], z0 - 1, z0 + B623["B"]))
    return s.cut(cylz(LINK_BORE_D, PIN[pin], z0 - 1, z1 + 1))


def build():
    z0, z1 = S["links"]
    seg = outline()
    s = O.prism(seg, z0, z1)
    for p in PINS_USED:
        s = bearing_eye(s, p)
    return chamfer_edges(s, [O.wire(seg)], (z0, z1))


if __name__ == "__main__":
    s = build(); print(PN, NAME, "volume %.1f" % s.Volume(), "valid", s.isValid())
