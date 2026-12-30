"""LG-06 TIBIA - knee K -> foot F, with the drive lever K -> B on its inboard fork.
Old name: 'realLegRIGHT Lower Leg simple' (rev4 body 19).

LIMB FRAME, reference pose. STATED (leg_interface): Z 37.00..65.00, forks 37.00..44.00 and 58.00..65.00,
  lever 37.00..41.10 + pin boss to 41.40, ankle 43.00..59.00, knee screw M3x25 ISO 7046 with its head top at
  63.78, KF 138.143, KB 49.565 at 149.3 deg [model].
MEASURED (rev4 body 19): knee R12.0, ankle arc R7.0 centred (+1.94, +13.50) from F, ankle 17.9 wide, foot axis = -Y with
  K -> F at -47.1 deg (the same angle as the reference pose, so it is -Y here too), outside faces converging from 28.0 thick
  at the knee to 16.0 at the ankle, fork slot closed 29 from K.
CHOSEN [Default]: lever eye dia 15.0, lever step 20.0 from B, slot closed 22.0 from K, straight Z taper from 20
  to 85 along K -> F, screw recess dia 6.6, knee nut seat 41.40. Foot rail: T, head 13.0 x 2.5 with its underside in the
  plane through F, stem 9.0 wide, ankle shoulder 5.0 above F. Sensor pocket dia 8.4 x 1.6 in the rail, centred on F.

Features (build order):
  1 shank: knee arc, straight edges, R2 corner, R7.0 ankle arc, square shoulder 5.0 above F; Z 37.00..65.00
  2 lever plate: knee arc to the dia 15.0 eye at B; Z 37.00..44.00; R8 fillet where it meets the shank
  3 two wedge cuts: outside faces taper from 37.00 / 65.00 to 43.00 / 59.00
  4 fork slot Z 44.00..58.00, from the knee end to 22.0 past K
  5 lever step: down to 41.10 within 20.0 of B (clear of the long link), then the pin boss at B
  6 knee: dia 3.4 through both forks, 90 deg countersink + dia 6.6 recess on top, captive nut pocket below
    (seat 41.40)
  7 captive nut pocket at B (seat 39.50) + dia 3.4 hole
  8 0.5 x 45 chamfers on the outer edges
  9 T-rail for the sole (LG-08) under the ankle, along Z, 43.00..59.00
 10 insert hole dia 4.2 x 5.5 deep in the outboard ankle face, 9.5 above F (holds the ear of the sole)
 11 sensor pocket dia 8.4 x 1.6 in the rail underside, centred on F: Arc Center of its rim is the trace point
 12 cable channel 6.0 wide: 1.0 deep from the pocket to the inboard end of the rail, then 1.2 deep up the inboard ankle
    face to 16.0 above F
CHANGED FROM REV4: lever 49.6 long at 149.3 deg (rev4 37.3 at 173); planar tapers instead of the curved faces and
  spline bevels; real countersink and captive nut for the knee screw (rev4: plain dia 5.0 and 5.8 holes).
CHANGED FOR THE SLIDE-ON SOLE (30 December 2026): ankle only. Pad and vertical insert hole gone; T-rail, side insert hole,
  sensor pocket and cable channel new. Shank, forks, lever, K and B are as before.
PRINT: inboard face (37.00) on the bed; the slot, the tapered face and the ankle need support (as rev4).
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from leg import leg_interface as L, outline as O
from leg.leg_common import *

PN, NAME, MAT = "LG-06", "TIBIA", "pla_red"
PART, PINS_USED, OLD = "TIBIA", ("K", "B"), (19,)
Z_EXT = S["tibia"]
KNEE_R, LEVER_EYE_R = 12.0, 7.5
S_SLOT, S_T0, S_T1 = 22.0, 20.0, 85.0          # along K -> F: slot end, taper start and end
STEP_B = 20.0                                   # lever step, from B toward K
Z_KNEE_NUT = 41.40                              # knee nut 39.00..41.40: M3x25 tip at 38.78, 0.22 through it
RECESS_D = 6.6
# ankle and foot interface, relative to F (rev4)
ANKLE_C, ANKLE_R, ANKLE_HW = (1.942, 13.500), 7.0, 8.942
CH_FROM = 12.5                                  # the edges picked for the chamfer start this far above F
# foot rail, heights above F
SHOULDER_UP, HEAD_T, HEAD_HW, STEM_HW = 5.0, 2.5, 6.5, 4.5
RAIL_Z = S["tibia_ankle"]                       # 43.00..59.00
INSERT_D, INSERT_DEPTH, SCREW_UP = 4.2, 5.5, 9.5
POCKET_D, POCKET_T = 8.4, 1.6                   # takes a round FSR 400 (dia 7.62) or a 3.5 x 2.9 x 1.35 switch
CABLE_W, CABLE_T, CABLE_T2, CABLE_UP = 6.0, 1.0, 1.2, 16.0
K, B, F = PIN["K"], PIN["B"], PIN["F"]
at, LEN = O.frame(K, F)                         # s along K -> F, t to the left (toward the femur)
lv, LLEN = O.frame(B, K)                        # s from B along the lever
Y_SCREW = F[1] + SCREW_UP


def shank():
    """runs 5.0 past the ankle shoulder, which is then cut square, so the edge chamfers end on it."""
    x0, x1, yb = F[0] - ANKLE_HW, F[0] + ANKLE_HW, F[1] + SHOULDER_UP
    return O.belt_segments([(*K, KNEE_R, 1), (x0 - 2.0, F[1] + 12.5, 2.0, -1), (x0 + 1.0, yb - 4.0, 1.0, 1),
                            (x1 - 1.0, yb - 4.0, 1.0, 1), (F[0] + ANKLE_C[0], F[1] + ANKLE_C[1], ANKLE_R, 1)])


def rail_outline():
    """the T of the foot rail: head underside through F, stem run 1.0 into the ankle (the slot of LG-08 uses it too)."""
    p = [(-HEAD_HW, 0), (HEAD_HW, 0), (HEAD_HW, HEAD_T), (STEM_HW, HEAD_T), (STEM_HW, SHOULDER_UP + 1), (-STEM_HW, SHOULDER_UP + 1),
         (-STEM_HW, HEAD_T), (-HEAD_HW, HEAD_T)]
    p = [(F[0] + x, F[1] + y) for x, y in p]
    return [("L", a, b) for a, b in zip(p, p[1:] + p[:1])]


def lever():
    return O.belt_segments([(*B, LEVER_EYE_R, 1), (*K, KNEE_R, 1)])


def z_faces(p):
    """outer face heights (lower, upper) at a plan point."""
    s = (p[0] - K[0]) * (F[0] - K[0]) / LEN + (p[1] - K[1]) * (F[1] - K[1]) / LEN
    f = min(1.0, max(0.0, (s - S_T0) / (S_T1 - S_T0)))
    (a0, a1), (b0, b1) = S["tibia"], S["tibia_ankle"]
    return a0 + f * (b0 - a0), a1 + f * (b1 - a1)


def slab(s0, s1, t, z0, z1):
    """box in the K -> F frame."""
    return O.prism([("L", at(s0, -t), at(s1, -t)), ("L", at(s1, -t), at(s1, t)), ("L", at(s1, t), at(s0, t)),
                    ("L", at(s0, t), at(s0, -t))], z0, z1)


def wedge(z_out, z_knee, z_ankle):
    """everything outside one tapered outer face, as an extrusion across the shank."""
    e = 60.0
    prof = [(S_T0, z_knee), (S_T1, z_ankle), (S_T1 + e, z_ankle), (S_T1 + e, z_out), (S_T0, z_out)]
    pts = [cq.Vector(*at(s, -40.0), z) for s, z in prof]
    a, b = at(0, -40.0), at(0, 40.0)
    f = cq.Face.makeFromWires(cq.Wire.makePolygon(pts, close=True))
    return cq.Solid.extrudeLinear(f, cq.Vector(b[0] - a[0], b[1] - a[1], 0))


def chamfers(s):
    """outer top and bottom edges, down to the square ankle shoulder (cut before the rail goes on)."""
    seg_s, seg_l = O.wire(shank()), O.wire(lever())
    out = []
    for e in s.Edges():
        ps = [e.positionAt(t) for t in (0.0, 0.31, 0.5, 0.83, 1.0)]
        if max(p.y for p in ps) < F[1] + CH_FROM + 1e-4:
            continue
        flat = [cq.Vertex.makeVertex(p.x, p.y, 0) for p in ps]
        on_s = all(seg_s.distance(v) < 1e-4 for v in flat)
        on_l = all(seg_l.distance(v) < 1e-4 for v in flat)
        low = all(abs(p.z - z_faces((p.x, p.y))[0]) < 1e-4 for p in ps)
        high = all(abs(p.z - z_faces((p.x, p.y))[1]) < 1e-4 for p in ps)
        seat = all(abs(p.z - S["tibia_lever"][1]) < 1e-4 for p in ps)
        fil = e.geomType() == "CIRCLE" and abs(e.radius() - 8.0) < 1e-6
        if (on_s and (low or high)) or (on_l and (low or seat)) or (fil and low):
            out.append(e)
    return s.chamfer(CH, None, out)


def build():
    z0, z1 = S["tibia"]
    f0, f1 = S["tibia_lower_fork"][1], S["tibia_upper_fork"][0]
    seat = S["tibia_lever"][1]
    s = O.prism(shank(), z0, z1)
    s = s.cut(cq.Solid.makeBox(60, 40, 60, cq.Vector(F[0] - 30, F[1] + SHOULDER_UP - 40, L.Z_LEG_MID - 30)))
    s = s.fuse(O.prism(lever(), z0, f0)).clean()
    corner = [e for e in s.Edges() if e.geomType() == "LINE" and abs(e.tangentAt(0).z) > 0.999
              and 0.1 < math.dist((e.Center().x, e.Center().y), K) - KNEE_R < 1.5
              and abs(e.Length() - (f0 - z0)) < 1e-6]
    assert len(corner) == 1, len(corner)
    s = s.fillet(8.0, corner)
    (a0, a1), (b0, b1) = S["tibia"], S["tibia_ankle"]
    s = s.cut(wedge(a0 - 5, a0, b0)).cut(wedge(a1 + 5, a1, b1))
    s = s.cut(slab(-90.0, S_SLOT, 60.0, f0, f1))
    s = s.cut(O.prism([("L", lv(-20, -20), lv(STEP_B, -20)), ("L", lv(STEP_B, -20), lv(STEP_B, 20)),
                       ("L", lv(STEP_B, 20), lv(-20, 20)), ("L", lv(-20, 20), lv(-20, -20))], seat, f0 + 1))
    s = s.fuse(pin_boss("B", seat)).clean()
    zt = S["knee_screw"][1]                                      # 63.78 head top
    s = s.cut(cylz(M3_CLEAR, K, z0 - 1, z1 + 1))
    s = s.cut(conez(3.0, 5.5, K, zt - 0.40 - 1.25, zt - 0.40))   # 90 deg seat of the ISO 7046 head
    s = s.cut(cylz(RECESS_D, K, zt - 0.40, z1 + 1))
    s = s.cut(hexz(NUT_POCKET_AF, K, z0 - 1, Z_KNEE_NUT))
    s = cut_pin(s, "B", z0, Z_NUT_TOP_LEVER)
    s = chamfers(s)
    s = s.fuse(O.prism(rail_outline(), *RAIL_Z)).clean()
    s = s.cut(cylz(INSERT_D, (F[0], Y_SCREW), RAIL_Z[1] - INSERT_DEPTH, RAIL_Z[1] + 1))
    s = s.cut(cq.Solid.makeCylinder(POCKET_D / 2, POCKET_T + 1, cq.Vector(F[0], F[1] - 1, L.Z_LEG_MID), cq.Vector(0, 1, 0)))
    x = F[0] - CABLE_W / 2
    s = s.cut(cq.Solid.makeBox(CABLE_W, CABLE_T + 1, L.Z_LEG_MID - RAIL_Z[0] + 1, cq.Vector(x, F[1] - 1, RAIL_Z[0] - 1)))
    s = s.cut(cq.Solid.makeBox(CABLE_W, CABLE_UP + 1, CABLE_T2 + 1, cq.Vector(x, F[1] - 1, RAIL_Z[0] - 1)))
    return s


if __name__ == "__main__":
    s = build(); print(PN, NAME, "volume %.1f" % s.Volume(), "valid", s.isValid(), len(s.Solids()))
