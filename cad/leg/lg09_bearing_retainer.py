"""LG-09 BEARING_RETAINER - open ring with three screw ears that holds the 61705 in the rocker (LG-03).
New part: in rev4 this was a lip printed in one piece with the rocker.

LIMB FRAME, reference pose; moves with the rocker. STATED (leg_interface): Z 42.00..43.80, inside dia 29.0 (= the
  61705 outer ring inside dia, so it never touches the inner ring).
CHOSEN [Default]: 1.80 thick, outside dia 37.0, ears R4.0 (2.3 of wall round the hole) on the rocker's screw points,
  opening 12.50 from H towards 216 deg, three M3x8 ISO 7380-1 (LF-02) into captive M3 nuts (LF-06).

Features (build order):
  1 ring dia 37.0 with three ears R4.0 on tangent lines, Z 42.00..43.80
  2 bore dia 29.0
  3 opening: straight cut 12.50 from H, for the long link, which sweeps to 15.35 from H at stand dx67.5 h250
  4 3 x dia 3.4
  5 R1.0 on the four corners of the opening
FIT: the ring bears on the bearing (42.00) and stays 0.10 off the rocker (41.90), so the screws clamp the outer ring.
PRINT: flat, either face on the bed, no support.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from leg import leg_interface as L, outline as O
from leg.leg_common import *
from leg.lg03_rocker import retainer_points

PN, NAME, MAT = "LG-09", "BEARING_RETAINER", "pla_red"
PART, PINS_USED, OLD = "ROCKER", ("H",), ()
Z_EXT = S["retainer"]
RING_R, EAR_R = 18.5, 4.0
OPEN_D, OPEN_A = 12.5, 216.0            # opening: straight edge this far from H, on this side of it


def outline():
    H = PIN["H"]
    return O.belt_segments([c for p in retainer_points() for c in ((*p, EAR_R, 1), (*H, RING_R, 1))])


def opening():
    a, (x, y) = math.radians(OPEN_A), PIN["H"]
    n = (math.cos(a), math.sin(a))
    c = [(x + d * n[0] - w * n[1], y + d * n[1] + w * n[0]) for d, w in ((OPEN_D, -40), (40, -40), (40, 40), (OPEN_D, 40))]
    return [("L", c[i], c[(i + 1) % 4]) for i in range(4)]


def build():
    z0, z1 = Z_EXT
    s = O.prism(outline(), z0, z1)
    s = s.cut(cylz(L.BEARINGS["61705"]["outer_ring_id"], PIN["H"], z0 - 1, z1 + 1)).cut(O.prism(opening(), z0 - 1, z1 + 1))
    for p in retainer_points():
        s = s.cut(cylz(M3_CLEAR, p, z0 - 1, z1 + 1))
    a, (x, y) = math.radians(OPEN_A), PIN["H"]
    on_cut = lambda p: abs((p.x - x) * math.cos(a) + (p.y - y) * math.sin(a) - OPEN_D) < 1e-6
    tips = [e for e in s.Edges() if e.geomType() == "LINE" and abs(e.startPoint().z - e.endPoint().z) > 1 and on_cut(e.Center())]
    assert len(tips) == 4
    return s.fillet(1.0, tips)


if __name__ == "__main__":
    s = build(); print(PN, NAME, "volume %.1f" % s.Volume(), "valid", s.isValid(), len(s.Solids()))
