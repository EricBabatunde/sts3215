"""LG-05 FEMUR - hip H -> knee K, bolted to the hip disc through LG-07. Carries the FUNAAB inscription.
Old name: 'RIGHT upper leg' (rev4 body 10).

LIMB FRAME, reference pose. STATED (leg_interface): plate Z 46.00..56.00, hub boss dia 24.85 from 38.00,
  shoulder 42.05, knee bore floors 48.30 / 53.70, pocket floor 54.00, HK 129.996 [model].
MEASURED (rev4 body 10): plate 10.0 thick, straight taper from R15.0 at H to R10.5 at K, 4.0 x 45 top bevel;
  bolt counterbores dia 6.6 with floor 51.35 (= 52.00 here), centre bore dia 5.7; web hole at K dia 4.5.
  FUNAAB: 6 letters engraved 2.0 deep, height 12.70, strokes 1.14 (along the text) and 1.30 (across), overall
  length 66.5, centred on the H-K line, reading from K toward H, tops toward the long link; F starts 34.4 from K.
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
  6 FUNAAB, one boss extrude from 54.00 to 56.00 (own function, so it can be left out and re-cut on the left)
  7 0.5 x 45 chamfers on the plate outline and the boss lead-in
CHANGED FROM REV4: hub R15 -> R13.8 and the waist, because the shorter rocker P arm brings the long link close
  (eye 14.6 from the femur line at the lowest stand-up pose, link 18.4 from H at the highest); 0.5 chamfers
  instead of the 4.0 bevel (theme); no centre bore, which left 0.9 of wall to the counterbores; letters moved
  18.2 toward the knee, past the waist, and raised from a pocket as briefed (rev4 has them engraved 2.0 deep).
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
# ---- inscription [measured on rev4 body 10] -----------------------------------------------------------
LET_H, SV, SH = 12.70, 1.14, 1.30               # letter height, stroke along the text, stroke across it
F_START = 16.2                                  # start of the F, from K (rev4 34.4)
LET_X = dict(F=0.0, U=8.466, N=19.864, A1=31.906, A2=45.27, B=59.59)        # letter starts from the F stem


def outline():
    return O.belt_segments([(*at(0), HUB_R, 1), (*at(WAIST_S, -(WAIST_T + WAIST_R)), WAIST_R, -1),
                            (*at(50.0), EDGE_R, 1), (*at(LEN), KNEE_R, 1)])


def pocket():
    r = 2.0
    return O.belt_segments([(*at(45.5, 6.4), r, 1), (*at(45.5, -5.4), r, 1), (*at(50.0, -6.4), r, 1),
                            (*at(117.0, -6.4), r, 1), (*at(117.0, 6.4), r, 1)])


def letters():
    """[(outer loop, [inner loops])]: lines and arcs only, one closed profile per letter; local x along the
    text, y up."""
    h = LET_H

    def pl(*p):
        return [("L", p[i], p[(i + 1) % len(p)]) for i in range(len(p))]

    out = []
    x = LET_X["F"]
    out.append((pl((x, 0), (x + SV, 0), (x + SV, 6.19), (x + 6.19, 6.19), (x + 6.19, 6.19 + SH),
                   (x + SV, 6.19 + SH), (x + SV, h - SH), (x + 6.19, h - SH), (x + 6.19, h), (x, h)), []))
    x, w = LET_X["U"], 8.14
    R, r, c = w / 2, w / 2 - SV, w / 2
    out.append(([("L", (x, h), (x, c)), ("A", (x, c), (x + c, c - R), (x + w, c)), ("L", (x + w, c), (x + w, h)),
                 ("L", (x + w, h), (x + w - SV, h)), ("L", (x + w - SV, h), (x + w - SV, c)),
                 ("A", (x + w - SV, c), (x + c, c - r), (x + SV, c)), ("L", (x + SV, c), (x + SV, h)),
                 ("L", (x + SV, h), (x, h))], []))
    x, w, d = LET_X["N"], 9.77, 2.2
    out.append((pl((x, 0), (x + SV, 0), (x + SV, h - d), (x + w - SV, 0), (x + w, 0), (x + w, h),
                   (x + w - SV, h), (x + w - SV, d), (x + SV, h), (x, h)), []))
    w, a, f, y0 = 12.05, 0.75, 1.40, 4.07       # A: width, half apex, foot width, crossbar underside
    k = (w / 2 - a) / h                         # slope of the outer edge
    xi = lambda y: f + k * y                    # inner edge of the left stroke
    yt = (w / 2 - f) / k                        # height where the two inner edges meet
    for key in ("A1", "A2"):
        x = LET_X[key]
        out.append((pl((x, 0), (x + f, 0), (x + xi(y0), y0), (x + w - xi(y0), y0), (x + w - f, 0), (x + w, 0),
                       (x + w / 2 + a, h), (x + w / 2 - a, h)),
                    [pl((x + xi(y0 + SH), y0 + SH), (x + w - xi(y0 + SH), y0 + SH), (x + w / 2, yt))]))
    x, xa, y1 = LET_X["B"], 3.45, 6.90          # B: straight part, joint height of the two bowls
    r0, r1 = y1 / 2, (h - y1) / 2
    ym0, ym1 = y1 - SH / 2, y1 + SH / 2

    def bowl(yb, yt_):
        rr = (yt_ - yb) / 2
        return [("L", (x + SV, yb), (x + xa, yb)), ("A", (x + xa, yb), (x + xa + rr, yb + rr), (x + xa, yt_)),
                ("L", (x + xa, yt_), (x + SV, yt_)), ("L", (x + SV, yt_), (x + SV, yb))]
    out.append(([("L", (x, 0), (x + xa, 0)), ("A", (x + xa, 0), (x + xa + r0, r0), (x + xa, y1)),
                 ("A", (x + xa, y1), (x + xa + r1, y1 + r1), (x + xa, h)), ("L", (x + xa, h), (x, h)),
                 ("L", (x, h), (x, 0))], [bowl(SH, ym0), bowl(ym1, h - SH)]))
    return out


def inscription(z0, z1):
    """the six letters as solids, placed on the femur: text runs K -> H, centred on the H-K line."""
    to = lambda p: at(LEN - F_START - p[0], -(p[1] - LET_H / 2))
    mv = lambda loop: [(s[0],) + tuple(to(p) for p in s[1:]) for s in loop]
    return [O.prism(mv(outer), z0, z1, [mv(i) for i in inner]) for outer, inner in letters()]


def build(with_text=True):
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
    if with_text:
        s = s.fuse(*inscription(S["femur_pocket_floor"], z1))
    s = chamfer_edges(s, [O.wire(seg)], (z0, z1))
    return chamfer_edges(s, [circle_wire(24.85, H)], (S["femur_boss"][0],))


if __name__ == "__main__":
    s = build(); print(PN, NAME, "volume %.1f" % s.Volume(), "valid", s.isValid(), len(s.Solids()))
