"""LG-08 FOOT - domed foot: a sphere of R 9.0 centred on F, screwed to the tibia pad from the tibia side.
Old name: 'Foot low profile' (rev4 body 21).

LIMB FRAME, reference pose; axis along Y through F at Z 51.00. STATED (brief foot_dome_brief.md, blueprint B-P3-15):
  spherical contact R 9.0 centred on F, equator in the plane through F normal to the axis, tangent dia 18.0 side up to the
  tibia pad 8.0 above F, M3 fixing with nothing in the contact zone, room for a later sensor (D-08).
MEASURED (rev4 body 21): dia 18.0 x 8.0 high, four rim slots, M3 screw from the contact face into an insert in the tibia.
CHOSEN [Default]: axis kept on -Y; pocket dia 14.0 x 3.0 in the top face (rim 2.0 wide); insert LF-08 in the pocket floor,
  hole dia 4.2 x 4.5; screw M3x16 ISO 7380-1 (LF-01) with its head bearing 17.0 above F inside the ankle: the tip ends
  flush with the insert, 4.0 of thread.

Features (build order):
  1 revolve about the foot axis: R 9.0 quarter arc from the lowest point to the equator, 8.0 straight side, top face
  2 sensor pocket dia 14.0 x 3.0 from the top face
  3 insert hole dia 4.2 x 4.5 deep from the pocket floor; it stops 0.5 above F, 9.5 from the lowest point of the dome
CHANGED FROM FLAT LG-08: dome instead of the flat face, because the flat one tilts -6 to -31 deg over each stance and ran on
  its R4 rim; 17.0 high instead of 8.0; the screw goes in from the ankle and the insert moved from the tibia to the foot,
  because the contact zone covers the bottom; rim slots left out, they would only break the round side.
SENSOR: the pocket leaves a ring 5.3 wide round the screw. A 3.5 x 2.9 x 1.35 SMD switch fits [datasheet, Panasonic EVQ-P7];
  a round FSR 400, dia 7.62, does not. The wire leaves through the slot in the ankle (LG-06).
ASSEMBLY: set the insert flush with the pocket floor, put the foot on the pad, screw from above with a 2.0 hex driver along
  the foot axis. The foot is round about its axis, so a turned foot changes nothing.
PRINT: top face on the bed, dome up. Only the pocket ceiling (dia 14.0, 3.0 above the bed) bridges. Material open (F12):
  solid PLA mass is given for comparison.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from leg import leg_interface as L
from leg.leg_common import *
from leg.lg06_tibia import Y_PAD

PN, NAME, MAT = "LG-08", "FOOT", "pla_grey"
PART, PINS_USED, OLD = "FOOT", (), (21,)
R = L.FOOT_R
POCKET_D, POCKET_H = 14.0, 3.0
INSERT_D, INSERT_DEPTH, INSERT_L = 4.2, 4.5, 4.0
AXIS = (PIN["F"][0], L.Z_LEG_MID)
Y_F = PIN["F"][1]                                   # sphere centre = trace point; the equator lies at this height
Y_POCKET = Y_PAD - POCKET_H                         # pocket floor = insert top
Z_EXT = S["foot"]


def cyly(d, y0, y1):
    return cq.Solid.makeCylinder(d / 2, y1 - y0, cq.Vector(AXIS[0], y0, AXIS[1]), cq.Vector(0, 1, 0))


def build():
    x, z = AXIS
    V = lambda r, y: cq.Vector(x + r, y, z)
    c = R * math.sqrt(0.5)
    w = cq.Wire.assembleEdges([cq.Edge.makeThreePointArc(V(0, Y_F - R), V(c, Y_F - c), V(R, Y_F)),
                               cq.Edge.makeLine(V(R, Y_F), V(R, Y_PAD)), cq.Edge.makeLine(V(R, Y_PAD), V(0, Y_PAD)),
                               cq.Edge.makeLine(V(0, Y_PAD), V(0, Y_F - R))])
    s = cq.Solid.revolve(cq.Face.makeFromWires(w), 360.0, V(0, 0), V(0, 1))
    s = s.cut(cyly(POCKET_D, Y_POCKET, Y_PAD + 1))
    return s.cut(cyly(INSERT_D, Y_POCKET - INSERT_DEPTH, Y_POCKET + 1))


def build_flat():
    """the flat LG-08 this one replaces (27 December 2026), only for the comparison picture and mass."""
    s = cyly(17.87, Y_F, Y_PAD)
    s = s.fillet(4.0, [e for e in s.Edges() if e.geomType() == "CIRCLE" and abs(e.Center().y - Y_F) < 1e-6])
    for i in range(4):
        b = cq.Solid.makeBox(5, 10, 2.2, cq.Vector(17.87 / 2 - 1.0, Y_F - 1, -1.1))
        s = s.cut(b.rotate(cq.Vector(), cq.Vector(0, 1, 0), 45 + 90 * i).moved(cq.Location(cq.Vector(AXIS[0], 0, AXIS[1]))))
    return s.cut(cyly(6.6, Y_F - 1, Y_F + 4.0)).cut(cyly(M3_CLEAR, Y_F - 1, Y_PAD + 1))


PREVIOUS = ("flat LG-08 (replaced)", build_flat)

if __name__ == "__main__":
    s = build(); print(PN, NAME, "volume %.1f" % s.Volume(), "valid", s.isValid(), [f.geomType() for f in s.Faces()])
