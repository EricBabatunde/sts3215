"""LG-05 FEMUR - hip H -> knee K, bolted to the hip disc through LG-07.
Old name: 'RIGHT upper leg' (rev4 body 10).

LIMB FRAME, reference pose. STATED (leg_interface): plate Z 46.00..56.00, hub boss dia 24.85 from 38.00,
  shoulder 42.05, knee bore floors 48.30 / 53.70, pocket floor 54.00, HK 129.996 [model].
MEASURED (rev4 body 10): plate 10.0 thick, straight taper from R15.0 at H to R10.5 at K, 4.0 x 45 top bevel;
  bolt counterbores dia 6.6 with floor 51.35 (= 52.00 here), centre bore dia 5.7; web hole at K dia 4.5.
  FUNAAB engraved 2.0 deep, strokes 1.14.
CHOSEN [Default]: hub R13.8, knee eye R10.5 (rev4), waist on the long-link side, M3x20 ISO 7380-1 hip screws,
  knee web hole dia 6.0 (clear of the 623 inner ring, as in the links).

Features (build order):
  1 plate: hub arc R13.8, concave R20 waist on the long-link side 28.5 from H, R10.5 hip of the edge, knee
    arc R10.5, straight outer edge; Z 46.00..56.00
  2 shoulder dia 26.0, Z 42.05..46.00 (bears on the 61705 inner ring side), and hub boss dia 24.85, Z 38.00..42.05 (61705 bore)
  3 pocket 2.0 deep (floor 54.00), R2 corners, rim >= 2.0
  4 knee: dia 10.0 seats from both faces to 48.30 and 53.70, dia 6.0 through the web between them
  5 4 x dia 3.4 through the hub on PCD 14 + dia 6.6 counterbores, floor 50.70: M3x20 tip at 30.70, 2.40 in
    the disc
  6 0.5 x 45 chamfers on the plate outline and the boss lead-in
CHANGED FROM REV4: hub R15 -> R13.8 and the waist, because the shorter rocker P arm brings the long link close
  (eye 14.6 from the femur line at the lowest stand-up pose, link 18.4 from H at the highest); 0.5 chamfers
  instead of the 4.0 bevel (theme); no centre bore, which left 0.9 of wall to the counterbores; no FUNAAB
  letters, the pocket is left blank (Eric, 27 December 2026).
PRINT: neither face is flat all over (hub boss below, open pocket above): see LEG_LOG print notes.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from leg import leg_interface as L, outline as O
from leg.leg_common import *

PN, NAME, MAT = "LG-05", "FEMUR", "pla_red"
PART, PINS_USED, OLD = "FEMUR", ("H", "K"), (10,)
Z_EXT = S["femur_boss"]
HUB_R, SHOULDER_D, KNEE_R, EDGE_R = 13.8, 26.0, 10.5, 10.5
WAIST_S, WAIST_T, WAIST_R = 28.5, 6.0, 20.0     # waist: where along H->K, half width there, its radius
SCREW_L = 20.0
Z_CB = Z_DISC_TIP + SCREW_L                     # 50.70
at, LEN = O.frame(PIN["H"], PIN["K"])           # s from H toward K, t positive away from the long link


def outline():
    return O.belt_segments([(*at(0), HUB_R, 1), (*at(WAIST_S, -(WAIST_T + WAIST_R)), WAIST_R, -1),
                            (*at(50.0), EDGE_R, 1), (*at(LEN), KNEE_R, 1)])


def pocket():
    r = 2.0
    return O.belt_segments([(*at(45.5, 6.4), r, 1), (*at(45.5, -5.4), r, 1), (*at(50.0, -6.4), r, 1),
                            (*at(117.0, -6.4), r, 1), (*at(117.0, 6.4), r, 1)])


def build():
    z0, z1 = S["femur_plate"]
    H, K = PIN["H"], PIN["K"]
    seg = outline()
    s = O.prism(seg, z0, z1)
    s = s.fuse(cylz(SHOULDER_D, H, S["femur_shoulder"], z0 + 1))
    s = s.fuse(cylz(24.85, H, S["femur_boss"][0], z0 + 1)).clean()
    s = s.cut(O.prism(pocket(), S["femur_pocket_floor"], z1 + 1))
    lo, hi = S["femur_knee_bore_floors"]
    D = L.BEARINGS["623ZZ"]["D"]
    s = s.cut(cylz(D, K, z0 - 1, lo))
    s = s.cut(cylz(D, K, hi, z1 + 1))
    s = s.cut(cylz(LINK_BORE_D, K, z0 - 1, z1 + 1))
    for p in disc_points("H"):
        s = s.cut(cylz(M3_CLEAR, p, S["femur_boss"][0] - 1, z1 + 1))
        s = s.cut(cylz(CB_D, p, Z_CB, z1 + 1))
    s = chamfer_edges(s, [O.wire(seg)], (z0, z1))
    return chamfer_edges(s, [circle_wire(24.85, H)], (S["femur_boss"][0],))


if __name__ == "__main__":
    s = build(); print(PN, NAME, "volume %.1f" % s.Volume(), "valid", s.isValid(), len(s.Solids()))
