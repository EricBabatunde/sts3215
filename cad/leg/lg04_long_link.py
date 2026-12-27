"""LG-04 LONG_LINK - rocker pin P -> tibia lever pin B, on the rev4 bushings (LB-01).
Old name: 'link rod_1-8^link rod_1_leg_1' (rev4 body 22). Variant with bearings: LG-04B.

LIMB FRAME, reference pose. STATED (leg_interface): end pads Z 41.40..51.40, web 42.40..50.40, PB 139.010
  [model], bushing 5 x 3 x 10.
MEASURED (rev4 body 22): 131.0 between pins, end pads 7.0 wide with dia 5.0 bores, web 5.0 wide x 8.0.
CHOSEN [Default]: eyes dia 10.0 (2.5 wall round the dia 5.0 bore), web 6.0 wide, R20 fillets from eye to web.

Features (build order):
  1 web: line-and-arc outline through both eyes, Z 42.40..50.40, with
    its 0.5 x 45 edge chamfers (cut before the eyes are added, so they die into them)
  2 eye bosses at P and B, Z 41.40..51.40
  3 washer recess dia 7.8 x 0.30 in the top of each eye (see below)
  4 dia 5.0 bores, line to line on the bushing (the link turns on the clamped bushing; ream to a running fit)
  5 0.5 x 45 chamfers on the eyes
CHANGED FROM REV4: longer (new pins); round eyes concentric with the pins instead of square pads; web 1 mm
  wider for the longer free length.
WASHER RECESS (disagreement D1 in PROGRESS.md): the bushing is 10.0 long, so on the 41.40 pin boss it ends at
  51.40, not at the 51.70 washer height. The washer therefore sits at 51.40 on this variant, and the recess
  keeps 0.30 between it and the link.
PRINT: on one eye face; the web is 1.0 above the bed and needs support (as rev4).
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from leg import leg_interface as L, outline as O
from leg.leg_common import *

PN, NAME, MAT = "LG-04", "LONG_LINK", "pla_grey"
PART, PINS_USED, OLD = "LONG_LINK", ("P", "B"), (22,)
Z_EXT = S["links"]
EYE_D = L.BUSHING["od"] + 2 * WALL_EYE          # 10.0
WEB, FILLET_R, S_F = 3.0, 20.0, 16.0            # web half width, eye fillet, its position from the pin
RECESS_D, RECESS_H = WASHER_OD + 0.8, L.CLR_Z_LAYER
Z_WASHER = S["links"][0] + L.BUSHING["length"]  # 51.40: top of the bushing
at, LEN = O.frame(PIN["P"], PIN["B"])


def outline(eye_d):
    """web outline; its end arcs are 1.0 inside the eyes, so the web runs into the eye bosses at a clean edge."""
    r, t = eye_d / 2 - 1.0, FILLET_R + WEB
    return O.belt_segments([(*at(0), r, 1), (*at(S_F, -t), FILLET_R, -1), (*at(LEN - S_F, -t), FILLET_R, -1),
                            (*at(LEN), r, 1), (*at(LEN - S_F, t), FILLET_R, -1), (*at(S_F, t), FILLET_R, -1)])


def body(eye_d):
    z0, z1 = S["links"]
    seg = outline(eye_d)
    s = chamfer_edges(O.prism(seg, *S["long_link_web"]), [O.wire(seg)], S["long_link_web"])
    for p in PINS_USED:
        s = s.fuse(cylz(eye_d, PIN[p], z0, z1))
    return s.clean()


def finish(s, eye_d):
    return chamfer_edges(s, [circle_wire(eye_d, PIN[p]) for p in PINS_USED], S["links"])


def build():
    z0, z1 = S["links"]
    s = body(EYE_D)
    for p in PINS_USED:
        s = s.cut(cylz(RECESS_D, PIN[p], z1 - RECESS_H, z1 + 1))
        s = s.cut(cylz(L.BUSHING["od"], PIN[p], z0 - 1, z1 + 1))
    return finish(s, EYE_D)


if __name__ == "__main__":
    s = build(); print(PN, NAME, "volume %.1f" % s.Volume(), "valid", s.isValid())
