"""LG-04B LONG_LINK_623ZZ - rocker pin P -> tibia lever pin B, one 623ZZ per eye.
Old name: 'link rod_1-8^link rod_1_leg_1' (rev4 body 22). Same web and theme as LG-04.

STATED (leg_interface): as LG-04; 623ZZ 3 x 10 x 4 [datasheet], sleeve LF-07 to the washer at 51.70.
CHOSEN [Default]: eyes dia 15.0 (2.5 wall round the dia 10.0 seat).

Features (build order):
  1 web (LG-04 outline with dia 15.0 eyes, chamfered), Z 42.40..50.40
  2 eye bosses at P and B, Z 41.40..51.40
  3 bearing seats dia 10.0 x 4.0 from the underside (flush), as LG-02
  4 dia 6.0 bores above the seats
  5 0.5 x 45 chamfers on the eyes
CHANGED FROM REV4: bearings instead of bushings; otherwise as LG-04.
PRINT: top eye faces on the bed, seats up; the web is 1.0 above the bed and needs support.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from leg import leg_interface as L
from leg.leg_common import *
from leg import lg04_long_link as base
from leg.lg02_short_link import bearing_eye, EYE_D

PN, NAME, MAT = "LG-04B", "LONG_LINK_623ZZ", "pla_grey"
PART, PINS_USED, OLD = "LONG_LINK", ("P", "B"), (22,)
Z_EXT = S["links"]


def build():
    s = base.body(EYE_D)
    for p in PINS_USED:
        s = bearing_eye(s, p)
    return base.finish(s, EYE_D)


if __name__ == "__main__":
    s = build(); print(PN, NAME, "volume %.1f" % s.Volume(), "valid", s.isValid())
