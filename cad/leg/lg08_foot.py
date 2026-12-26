"""LG-08 FOOT - round pad screwed to the tibia pad at F.
Old name: 'Foot low profile' (rev4 body 21).

LIMB FRAME, reference pose; axis along Y through F at Z 51.00. STATED (brief): round pad dia 17.87 with 2.2
  slots, on the tibia pad, M3 insert LF-08 in the tibia. Contact face at F (Y -175.18), 8.0 below the pad face.
MEASURED (rev4 body 21): dia 18.0 (17.87 across the slots) x 8.0 high, four rim slots 2.2 wide, a waist groove and
  ten different edge radii (24 torus faces), screw recess dia 6.0 x 4.0, hole dia 2.2, contact ring from r 3.0 to 3.42.
CHOSEN [Default]: straight side 4.0 high, one R4.0 edge, slots 1.0 deep and full height, screw recess dia 6.6 x 4.0,
  hole dia 3.4, screw M3x8 ISO 7380-1 (LF-02): 4.0 of thread, the full length of the insert.

Features (build order):
  1 disc dia 17.87 x 8.0
  2 R4.0 fillet round the contact face
  3 four rim slots 2.2 wide, 1.0 deep
  4 screw recess dia 6.6 x 4.0 from the contact face, dia 3.4 hole through
CHANGED FROM REV4: plain profile so FeatureWorks can rebuild it; hole 2.2 -> 3.4 because an M3 screw does not pass
  through 2.2; contact ring from r 3.3 to 4.9.
PRINT: tibia side on the bed, no support. Material open: solid PLA mass is given for comparison.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from leg import leg_interface as L
from leg.leg_common import *
from leg.lg06_tibia import Y_PAD

PN, NAME, MAT = "LG-08", "FOOT", "pla_grey"
PART, PINS_USED, OLD = "FOOT", (), (21,)
OD, EDGE_R, SLOT_W, SLOT_T = 17.87, 4.0, 2.2, 1.0
RECESS_D, RECESS_H = 6.6, 4.0
AXIS = (PIN["F"][0], L.Z_LEG_MID)
Y0 = PIN["F"][1]                                    # contact face
Y_HEAD = Y0 + RECESS_H                              # screw head bearing face
Z_EXT = (AXIS[1] - OD / 2, AXIS[1] + OD / 2)


def cyly(d, y0, y1):
    return cq.Solid.makeCylinder(d / 2, y1 - y0, cq.Vector(AXIS[0], y0, AXIS[1]), cq.Vector(0, 1, 0))


def build():
    s = cyly(OD, Y0, Y_PAD)
    rim = [e for e in s.Edges() if e.geomType() == "CIRCLE" and abs(e.Center().y - Y0) < 1e-6]
    s = s.fillet(EDGE_R, rim)
    r, h = OD / 2 - SLOT_T, Y_PAD - Y0
    for i in range(4):
        b = cq.Solid.makeBox(5, h + 2, SLOT_W, cq.Vector(r, Y0 - 1, -SLOT_W / 2))
        s = s.cut(b.rotate(cq.Vector(), cq.Vector(0, 1, 0), 45 + 90 * i).moved(cq.Location(cq.Vector(AXIS[0], 0, AXIS[1]))))
    return s.cut(cyly(RECESS_D, Y0 - 1, Y_HEAD)).cut(cyly(M3_CLEAR, Y0 - 1, Y_PAD + 1))


if __name__ == "__main__":
    s = build(); print(PN, NAME, "volume %.1f" % s.Volume(), "valid", s.isValid())
