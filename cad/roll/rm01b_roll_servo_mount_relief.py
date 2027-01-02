"""RM-01B ROLL_SERVO_MOUNT_RELIEF - RM-01 with a relief for the knee crank of the rear legs (flag C1, P3-4).

WHY: on a rear leg the knee crank (LG-01) is at the RM-01 end of the hub. When the foot swings inboard, the crank's flat
  underside tilts with the leg and meets RM-01's outboard bottom corner: free to 10.5 deg over the gait, 1.0 clear to 9.06.
  RM-01 stays as it is (cad/roll/rm01_...); robot_interface.ROLL_MOUNT chooses the one the robot is built with.
FRAME, tabs, seats, cavity, windows, holes and nut pockets: RM-01's, unchanged (see its docstring).

STATED: crank underside 25.40 outboard of the roll axis (leg_interface Z_SWEEP_MIN 35.40 - 10.0); eye dia 12.0, arm
  half width 6.0 at its waist (lg01_knee_crank); crank length 42.304; C at mount (-94.05, -18.00) on a rear leg.
MEASURED [model]: lowest crank angle over the 60 gait and stand-up poses -16.64 deg (foot 250 below, 67.5 ahead of the
  hip); in the gait -15.98. The mount kit's own ear and nut (MK-02, MK-05) come within 1.0 of the crank at 14.09 deg,
  so a larger relief would gain nothing.
CHOSEN: ROLL_DEG 14.0 of inboard roll (Eric); [Default]: GAP 1.0 to the crank; WALL_MIN 2.0.

Features added after RM-01's (the same at both ends, so one part serves the right and, turned 180 about Y, the left side):
  7 crank pocket: one sketch on a plane tilted 14 deg about X, 24.40 from the roll axis, cut outward. Outline = the crank at
    its lowest angle grown by 1.0: lower arm edge (line), eye arc R7.0, arc R49.3 about the servo 2 axis
  8 wall opening: the strip of the outboard wall that feature 7 leaves thinner than 2.0 is opened down to the cavity floor
  9 a 0.46 x 2.6 notch in that floor over the lower ear nut's slot, so no thin fin is left there
BOTH ENDS: only the rear legs need it; the front end has it too, so that one part still serves both sides. The front legs'
  smallest gap to the mount (0.989, long link) does not change.
WALLS: 1.20 left between the crank pocket and the lower outboard ear bolt hole (rule: 2.0), over the 3.0 under the ear seat.
  The bolt clamps that wall in compression. ROLL_DEG 12.5 would keep 2.13 there; Eric kept 14 deg, 1 January 2027.
PRINT: as RM-01, upright on one flange face. The tilted pocket floor stands vertical; the lower opening's end (6.4 wide) bridges.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from lib.common import box
from roll import rm01_roll_servo_mount as A

PN, NAME, MAT = "RM-01B", "ROLL_SERVO_MOUNT_RELIEF", "cover_plastic"

ROLL_DEG, GAP, WALL_MIN = 14.0, 1.0, 2.0
CRANK_L, EYE_R, UNDERSIDE, LOW_DEG = 42.304, 6.0, 25.40, -16.64
C_XY = (-94.05, -18.00)                     # servo 2 axis of a rear leg at roll 0, mount frame
ARM_S, ARM_R = 24.0, 6.4                    # half width of the arm 24 from C (waist 6.0 and its R40 flank)
X0 = 45.0                                   # inner end of the wall opening


def plane_z(y, deg=ROLL_DEG, gap=GAP):
    """mount Z of the pocket floor at height y."""
    a = math.radians(deg)
    return (UNDERSIDE - gap + y * math.sin(a)) / math.cos(a)


def plane_y(z, deg=ROLL_DEG, gap=GAP):
    a = math.radians(deg)
    return (z * math.cos(a) - UNDERSIDE + gap) / math.sin(a)


def cutter(deg=ROLL_DEG, gap=GAP, low=LOW_DEG):
    """feature 7 at the rear end (-X), mount frame: the crank's envelope above its underside, rolled inboard."""
    t = math.radians(low)
    ux, uy = math.cos(t), math.sin(t)                                     # along the arm, C -> A
    at = lambda s, o: (C_XY[0] + s * ux + o * uy, C_XY[1] + s * uy - o * ux)   # o > 0: below the arm
    r0, r1 = ARM_R + gap, EYE_R + gap
    k = math.asin((r0 - r1) / (CRANK_L - ARM_S))                          # slope of the lower edge (common tangent)
    tan = lambda s, r: at(s + r * math.sin(k), r * math.cos(k))
    R = CRANK_L + r1
    on = lambda d: (C_XY[0] + R * math.cos(math.radians(d)), C_XY[1] + R * math.sin(math.radians(d)))
    a = at(CRANK_L, 0)
    m = math.radians((low + math.degrees(math.atan2(tan(CRANK_L, r1)[1] - a[1], tan(CRANK_L, r1)[0] - a[0]))) / 2)
    mid = (a[0] + r1 * math.cos(m), a[1] + r1 * math.sin(m))
    V = lambda p: cq.Vector(p[0], p[1], UNDERSIDE - gap)
    e, l = on(60), cq.Edge.makeLine
    w = cq.Wire.assembleEdges([l(V(tan(ARM_S, r0)), V(tan(CRANK_L, r1))), cq.Edge.makeThreePointArc(V(tan(CRANK_L, r1)), V(mid), V(on(low))),
                               cq.Edge.makeThreePointArc(V(on(low)), V(on((low + 60) / 2)), V(e)),
                               l(V(e), V((tan(ARM_S, r0)[0], e[1]))), l(V((tan(ARM_S, r0)[0], e[1])), V(tan(ARM_S, r0)))])
    s = cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(0, 0, 20.0))
    return s.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), deg)           # + about X: the lower side swings inboard


def build(deg=ROLL_DEG, gap=GAP):
    s, c = A.build(), cutter(deg, gap)
    y_open = plane_y(A.CAV_Z + WALL_MIN, deg, gap)                         # below this the wall would be under WALL_MIN
    y_nut = min(y for y, _ in A.EAR_HOLES_YZ)
    for sx in (1, -1):
        X = lambda a, b: sorted((sx * a, sx * b))
        s = s.cut(c if sx < 0 else c.mirror("YZ"))
        s = s.cut(box(*X(X0, A.SEAT_X + 0.1), A.CAV_Y0, y_open, A.CAV_Z - 0.5, A.TUBE_Z + 1))
        s = s.cut(box(*X(A.NUT_X0, A.NUT_X1), y_nut + A.I.NUT_POCKET_AF / 2 - 0.01, A.CAV_Y0 + 0.01, A.CAV_Z, A.TUBE_Z + 1))
    return s.clean()


if __name__ == "__main__":
    a, s = A.build(), build(); b = s.BoundingBox()
    print(PN, NAME, "volume %.1f (RM-01 %.1f)" % (s.Volume(), a.Volume()), "valid", s.isValid(), "solids", len(s.Solids()),
          "bbox X %.2f..%.2f Y %.2f..%.2f Z %.2f..%.2f" % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))
    # what is left round the lower ear bolt and its nut
    y, z = min(A.EAR_HOLES_YZ)[0], 13.9
    for n, t in (("bolt hole", A.xcyl(3.4, -69.05, -66.05, y, z)), ("ear nut MK-05", A.hex_prism("x", (y, z), 5.5, -66.05, -63.65)),
                 ("ear (|Z| 17.0)", box(-69.05, -69.0, -44.8, -38.1, 10, 17.0))):
        print(f"   crank pocket to {n}: {cutter().distance(t):.2f}, common {cutter().intersect(t).Volume():.3f} mm3")
