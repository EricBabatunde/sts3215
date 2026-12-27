"""LG-03 ROCKER - plate that turns freely about the hip H on the 61705; carries Q (short link) and P (long link).
Old name: 'Servo CAM offset mod' (rev4 body 12).    *** v3: open bearing seat with a screwed retainer (LG-09) ***

LIMB FRAME, reference pose. STATED (leg_interface): Z 35.40..44.40, bearing seat 38.00, top face round the
  bearing 41.90, link seats 41.10, pin bosses to 41.40; HQ 42.552, HP 31.990 [model].
MEASURED (rev4 body 12): bearing ring dia 39.0; eyes dia 18.0 at P and Q; concave flanks R40.5; crown arc
  R64.2 over P and Q; bore dia 30.0 below the seat, dia 32.0 seat, one-piece lip dia 29.0 over the bearing.
CHOSEN [Default]: retainer screws on r 21.5 from H at 30, 130 and 290 deg; lug R5.3 for the 290 deg screw, which
  falls outside the bearing ring; crown rib 6.0 outside the line P-Q; link pockets dia 26.0 at P and dia 35.0 at Q
  (rev4 29.0); nut pockets and pin bosses (common pin rule).

Features (build order):
  1 plate: ring arc with the screw lug, two concave flanks, two eye arcs, crown arc, Z 35.40..44.40
  2 top face cut to 41.90 everywhere inside the line 6.0 outside P-Q; the crown rib stays at 44.40
  3 link pockets at P (dia 26.0) and Q (dia 35.0), floor 41.10
  4 pin bosses dia 5.0 at P and Q, 41.10..41.40
  5 bore dia 30.0 (35.40..38.00) and 61705 seat dia 32.0 (38.00..41.90), open at the top
  6 captive nut pockets from the underside to 38.80 + dia 3.4 holes: P, Q and the three retainer screws
  7 0.5 x 45 chamfers on the outline
CHANGED FROM REV4: arms 42.55 / 31.99 at 120 deg (rev4 43.0 / 43.2 at 102.6 deg); captive nuts; the lip is now a
  separate screwed ring, so the bearing goes in after printing and can be replaced.
CHANGED FROM v2: lip, lip notch and the pocket between P and Q removed; top face lowered to 41.90; screw holes and
  lug added. (v2 opened v1 up where the sweep found the links cutting the lip and the Q pocket rim.)
ASSEMBLY: press the 61705 in from the top, put LG-09 on it, three M3x8 (LF-02) into M3 nuts from below. Do this
  before the femur goes on: the femur covers the screws.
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
SCREW_R, SCREW_A = 21.5, (30.0, 130.0, 290.0)    # retainer screws round H, angles at the reference pose
LUG_R = 5.3                                      # 2.0 of wall round the nut pocket corners
RIB_T = 6.0                                      # crown rib starts this far outside the line P-Q


def retainer_points():
    x, y = PIN["H"]
    return [(x + SCREW_R * math.cos(math.radians(a)), y + SCREW_R * math.sin(math.radians(a))) for a in SCREW_A]


def outline():
    H, P, Q = PIN["H"], PIN["P"], PIN["Q"]
    right = O.touching(H, RING_R + FLANK_R, Q, EYE_R + FLANK_R, left=False)
    left = O.touching(H, RING_R + FLANK_R, P, EYE_R + FLANK_R, left=True)
    crown = O.touching(P, CROWN_R - EYE_R, Q, CROWN_R - EYE_R, left=False)
    return O.belt_segments([(*H, RING_R, 1), (*retainer_points()[2], LUG_R, 1), (*H, RING_R, 1), (*right, FLANK_R, -1), (*Q, EYE_R, 1), (*crown, CROWN_R, 1),
                            (*P, EYE_R, 1), (*left, FLANK_R, -1)])


def low_zone():
    """rectangle covering everything on the H side of the line RIB_T outside P-Q."""
    pq, D = O.frame(PIN["P"], PIN["Q"])
    c = [pq(-40, -80), pq(D + 40, -80), pq(D + 40, RIB_T), pq(-40, RIB_T)]
    return [("L", c[i], c[(i + 1) % 4]) for i in range(4)]


def build():
    z0, z1 = S["rocker"]
    seat, top, H = S["rocker_link_seat"], S["rocker_top"], PIN["H"]
    seg = outline()
    s = O.prism(seg, z0, z1).cut(O.prism(low_zone(), top, z1 + 1))
    for p in "PQ":
        s = s.cut(cylz(2 * LINK_POCKET_R[p], PIN[p], seat, z1 + 1)).fuse(pin_boss(p, seat))
    s = s.clean()
    s = s.cut(cylz(30.0, H, z0 - 1, S["rocker_bearing_seat"] + 0.5))
    s = s.cut(cylz(B["D"], H, S["rocker_bearing_seat"], z1))
    for p in "PQ":
        s = cut_pin(s, p, z0, Z_NUT_TOP)
    for p in retainer_points():
        s = s.cut(hexz(NUT_POCKET_AF, p, z0 - 1, Z_NUT_TOP)).cut(cylz(M3_CLEAR, p, z0 - 1, z1))
    return chamfer_edges(s, [O.wire(seg)], (z0, seat, top, z1))


if __name__ == "__main__":
    s = build(); print(PN, NAME, "volume %.1f" % s.Volume(), "valid", s.isValid())
