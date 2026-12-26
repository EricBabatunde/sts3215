"""MK-03 SCREW_M2x6_SELF_TAP - the round-head 2x6 self-tapping screw supplied with the servo (x8).

Waveshare ST3215 FAQ: supplied fasteners include a round-head self-tapping screw 2x6 mm; a screw that
reaches too far into the servo adds drag and can burn it out -> every head seats UNDER_HEAD (2.0) from
the servo face (MK-01 counterbores), so the screw goes 4.0 into the dia 1.6 x 4.5 holes (flag F-12).
Model: JIS pan head dk 3.5, k 1.3; shank drawn at dia 1.6 = the pilot hole (threads cosmetic), so it
mates concentric and line-to-line. This part = front screw #1; instances() gives all 8 as Locations
(the 4 back ones turned over).
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from lib.geom import pan_screw, place, V
from kit import mk01_mount_cutter as k

PN, NAME, MAT = "MK-03", "SCREW_M2x6_SELF_TAP", "steel_black"
L = 6.0
Y_HEAD_F = k.Y_IN_F + k.UNDER_HEAD
Y_HEAD_B = k.Y_IN_B - k.UNDER_HEAD


def build():
    x, z = k.FRONT_HOLES[0]
    return place(pan_screw(1.6, L, 3.5, 1.3), (V(x)[0], Y_HEAD_F, z)).clean()


def instances():
    x0, z0 = k.FRONT_HOLES[0]
    p0 = cq.Vector(V(x0)[0], Y_HEAD_F, z0)
    locs = [cq.Location(cq.Vector(V(x)[0], Y_HEAD_F, z) - p0) for x, z in k.FRONT_HOLES]
    for x, z in k.BACK_HOLES:     # turn over about the screw's own X axis, then move to the back hole
        rot = cq.Location(p0, cq.Vector(1, 0, 0), 180)
        mv = cq.Location(cq.Vector(V(x)[0], Y_HEAD_B, z) - p0)
        locs.append(mv * rot * cq.Location(-p0))
    return locs
