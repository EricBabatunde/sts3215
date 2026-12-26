"""LG-03 ROCKER - plate that turns freely about the hip H on the 61705; carries Q (short link) and P (long link).
Old name: 'Servo CAM offset mod' (rev4 body 12).    *** v2: v1 opened up where the sweep needed it ***

LIMB FRAME, reference pose. STATED (leg_interface): Z 35.40..44.40, bearing seat 38.00, lip 42.00, pocket
  floor 39.40, link seats 41.10, pin bosses to 41.40; HQ 42.552, HP 31.990 [model].
MEASURED (rev4 body 12): bearing ring dia 39.0; eyes dia 18.0 at P and Q; concave flanks R40.5; crown arc
  R64.2 over P and Q; bore dia 30.0 below the seat, dia 32.0 seat, dia 29.0 lip opening 0.4 high then a cone to
  dia 32.0 at the top face; pocket rim 5.0 under the crown.
CHOSEN [Default]: link pockets dia 26.0 at P and dia 35.0 at Q (rev4 29.0); lip notch 12.50 from H towards 216
  deg; nut pockets and pin bosses (common pin rule); pocket corners R3.0.

Features (build order):
  1 plate: ring arc, two concave flanks, two eye arcs, crown arc, Z 35.40..44.40
  2 link pockets at P (dia 26.0) and Q (dia 35.0), floor 41.10
  3 long link notch: everything beyond the line 12.50 from H; floor 42.00 within r 18.5 of H, 41.10 outside it
  4 pocket between P and Q above H, floor 39.40
  5 pin bosses dia 5.0 at P and Q, 41.10..41.40
  6 bore dia 30.0 (35.40..38.00), 61705 seat dia 32.0 (38.00..42.00), lip dia 29.0 (42.00..42.40), cone to
    dia 32.0 at 44.40
  7 captive nut pockets at P and Q from the underside to 38.80 + dia 3.4 holes
  8 0.5 x 45 chamfers on the outline
CHANGED FROM REV4: arms 42.55 / 31.99 at 120 deg (rev4 43.0 / 43.2 at 102.6 deg); captive nuts; lip notch.
CHANGED FROM v1: (a) the long link web sweeps to 15.35 from H at stand dx67.5 h250 and cut 174 mm3 out of the
  bearing lip -> feature 3; (b) the short link cut the rim of the Q pocket at stand h160 and h170 -> pocket
  dia 29.0 to 35.0; (c) the wall between the P pocket and the bearing seat was 1.49 -> pocket dia 29.0 to 26.0.
ASSEMBLY: the 61705 is trapped between the seat shoulder and the lip (as in rev4), so it has to go in during
  the print: pause at Z 42.00, press the bearing in flush, resume.
PRINT: underside (35.40) on the bed.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from leg import leg_interface as L, outline as O
from leg.leg_common import *

PN, NAME, MAT = "LG-03", "ROCKER", "pla_red"
PART, PINS_USED, OLD = "ROCKER", ("H", "Q", "P"), (12,)
Z_EXT = S["rocker"]
B = L.BEARINGS["61705"]
RING_R, EYE_R, FLANK_R, CROWN_R = 19.5, 9.0, 40.5, 64.2
LINK_POCKET_R = dict(P=13.0, Q=17.5)
NOTCH_D, NOTCH_A = 12.5, 216.0          # long link notch: straight edge this far from H, on this side of it
NOTCH_KEEP = 18.5                         # radius round H that keeps floor 42.00: 2.5 of wall round the bearing
RIM = 5.0


def outline():
    H, P, Q = PIN["H"], PIN["P"], PIN["Q"]
    right = O.touching(H, RING_R + FLANK_R, Q, EYE_R + FLANK_R, left=False)
    left = O.touching(H, RING_R + FLANK_R, P, EYE_R + FLANK_R, left=True)
    crown = O.touching(P, CROWN_R - EYE_R, Q, CROWN_R - EYE_R, left=False)
    return O.belt_segments([(*H, RING_R, 1), (*right, FLANK_R, -1), (*Q, EYE_R, 1), (*crown, CROWN_R, 1),
                            (*P, EYE_R, 1), (*left, FLANK_R, -1)])


def notch(z0, keep=0.0):
    """half plane beyond the notch edge, from z0 up; `keep` = radius round H left standing."""
    a = math.radians(NOTCH_A)
    n, (x, y) = (math.cos(a), math.sin(a)), PIN["H"]
    at = lambda d, w: (x + d * n[0] - w * n[1], y + d * n[1] + w * n[0])
    c = [at(NOTCH_D, -60), at(60, -60), at(60, 60), at(NOTCH_D, 60)]
    s = O.prism([("L", c[i], c[(i + 1) % 4]) for i in range(4)], z0, Z_EXT[1] + 1)
    return s.cut(cylz(2 * keep, PIN["H"], z0 - 1, Z_EXT[1] + 2)) if keep else s


def pocket():
    """rounded quadrilateral between the link pockets, following P -> Q, clear of the bearing ring."""
    H, P, Q = PIN["H"], PIN["P"], PIN["Q"]
    pq, D = O.frame(P, Q)
    r = 3.0
    return O.belt_segments([(*pq(D - 23.0, 1.5), r, 1), (*pq(D - 23.0, 7.5), r, 1), (*pq(19, 7.5), r, 1),
                            (*pq(19, 3.5), r, 1), (*H, 18.5, -1)])


def build():
    z0, z1 = S["rocker"]
    seat = S["rocker_link_seat"]
    seg = outline()
    s = O.prism(seg, z0, z1)
    for p in "PQ":
        s = s.cut(cylz(2 * LINK_POCKET_R[p], PIN[p], seat, z1 + 1))
    s = s.cut(notch(S["rocker_lip"])).cut(notch(seat, NOTCH_KEEP))
    s = s.cut(O.prism(pocket(), S["rocker_pocket_floor"], z1 + 1))
    for p in "PQ":
        s = s.fuse(pin_boss(p, seat))
    s = s.clean()
    H = PIN["H"]
    s = s.cut(cylz(30.0, H, z0 - 1, S["rocker_bearing_seat"] + 0.5))
    s = s.cut(cylz(B["D"], H, S["rocker_bearing_seat"], S["rocker_lip"]))
    s = s.cut(cylz(B["outer_ring_id"], H, S["rocker_lip"] - 0.5, z1 + 1))
    s = s.cut(conez(B["outer_ring_id"], 32.0, H, S["rocker_lip"] + 0.4, z1))
    for p in "PQ":
        s = cut_pin(s, p, z0, Z_NUT_TOP)
    return chamfer_edges(s, [O.wire(seg)], (z0, seat, z1))


if __name__ == "__main__":
    s = build(); print(PN, NAME, "volume %.1f" % s.Volume(), "valid", s.isValid())
