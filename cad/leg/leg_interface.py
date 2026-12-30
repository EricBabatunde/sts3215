"""Right front limb (STS3215 rebuild): the single source of every number the leg parts need.

Every leg part script imports from here. Do not type pin positions, link lengths or layer heights into a
part script.

FRAME = LIMB FRAME = the frame of scripts/leg_model.py ("new frame", origin on the roll servo mount).
  X forward, along the roll axis. Y up. Z outboard (away from the body), so +Z is toward the viewer who
  faces the drive discs.
  Roll axis: the line Y 9.75, Z 10.0, parallel to X.
  The leg moves in planes Z = const. All pins below are (X, Y) at the REFERENCE POSE (the pose of
  leg_model.PINS, foot 9.75 above START_FOOT).
  Drawing convention for leg-plane pictures: look from +Z (facing the drive discs). The roll servo is on
  the left (-X), the 625 bearing end on the right (+X), servo 1 (hip) upper left, servo 2 (knee) lower right.

Hub frame -> limb frame (checked: kit A output axis lands on H, kit B on C, disc faces at Z 33.10):
  limb X = hub Y + 62.55, limb Y = 9.75 - hub X, limb Z = 10.0 + hub Z  -> HUB_TO_LIMB below.
Roll mount frame -> limb frame: limb = mount + (0, 9.75, 10.0)          -> MOUNT_TO_LIMB below.

Sources:
  pins: scripts/linkage_opt.py, run "joint45" (blueprint rev 1.3, B-P3-09 / B-P3-11, approved), solved
    with H held at the old rev4 H (95.15, 24.25), then translated by DELTA_H onto the new hub's H.
    Translating the whole leg leaves every kinematic and torque result unchanged (the gait path in
    leg_model is defined relative to H), but the body sits 3.50 mm lower for the same leg pose.
  Z stack: measured from cad/reference_24dec/rev4 limb assembly.STEP (old CLS6336 leg) and from the new
    hub assembly (out/05_motor_hub), December 2026. New stack = rev4 stack + DZ, except the parts that
    touch the new servo discs (hip spacer, knee crank), which are new.
Tags: [measured] read from a STEP, [model] computed, [Default] chosen here and not yet confirmed by Eric.
"""
import math, os, sys

_HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(_HERE, "..", ".."))
sys.path[:0] = [os.path.join(ROOT, "scripts"), os.path.join(ROOT, "cad")]
from leg_model import FOOT_R, FOOT_CROWN_R     # 9.0 round F in the leg plane (B-P3-15); 16.0 crown across the tread

# =====================================================================================================
# 1. PINS (limb frame, reference pose)                                                         [model]
# =====================================================================================================
DELTA_H = (-1.10, 3.50)          # new hub H (94.05, 27.75) minus rev4 H (95.15, 24.25)   [measured]
PINS_OLDH = dict(                # joint45 result as printed by linkage_opt.py (rev4 H held)
    H=(95.150, 24.250), C=(122.650, -11.750), A=(157.195, 12.670), Q=(127.475, 51.922),
    P=(64.969, 34.856), B=(-33.355, -63.410), K=(14.180, -77.450), F=(108.180, -178.680))
PINS = {k: (round(x + DELTA_H[0], 3), round(y + DELTA_H[1], 3)) for k, (x, y) in PINS_OLDH.items()}
# -> H (94.05, 27.75)   servo 1 (hip) axis = kit A output axis
#    C (121.55, -8.25)  servo 2 (knee drive) axis = kit B output axis
#    A crank pin, Q rocker pin (short link), P rocker pin (long link), B lever pin on the tibia,
#    K knee, F foot trace point (FOOT_Z_REF below)

# lengths between pins (centre to centre, mm) [model]; femur and tibia are unchanged from rev4
LENGTHS = dict(
    HC=45.30,        # servo axis spacing, fixed by the hub (27.5 x 36.0)
    CA=42.304,       # knee crank                           (rev4 Hobbypark horn arm 35.12)
    AQ=49.234,       # short link                           (rev4 '1^45mm link rod' 45.0)
    HQ=42.552,       # rocker Q arm                         (rev4 'Servo CAM offset mod' 43.0)
    HP=31.990,       # rocker P arm                         (rev4 43.23)
    PB=139.010,      # long link                            (rev4 'link rod_1' 131.0)
    KB=49.565,       # lever K->B on the tibia              (rev4 37.35)
    HK=129.996,      # femur                                (rev4 'RIGHT upper leg', unchanged)
    KF=138.143,      # tibia K -> foot trace point          (rev4 'realLegRIGHT Lower Leg', unchanged)
)
ANGLE_BKF = 149.3    # fixed angle between lever K->B and tibia K->F, deg (rev4 173.0)          [model]

# =====================================================================================================
# 2. Z LAYER STACK (limb frame Z, mm)
# =====================================================================================================
DZ = 0.65            # every rev4 layer moves outboard by 0.65 so the rocker underside clears the kit
                     # ear bolt heads by 0.55 (rev4 rocker underside 34.75 + 0.65 = 35.40)

# ---- static, on the hub side (they do not move with the leg) ----------------------------- [measured]
Z_HUB_TOP = 30.00            # hub top face (ear seating plane)
Z_SLEEVE_TOP = 32.50         # kit sleeve drive-face wall and ear top faces
Z_DISC_FACE = 33.10          # both drive disc faces (H and C); disc dia 19.2, 2.5 thick (Z 30.60..33.10)
Z_DISC_UNDER = 30.60         # disc underside: no screw tip below this
DISC_R = 9.60                # disc radius; its top edge has a 0.2 chamfer (flat to r 9.40)
DISC_PCD, DISC_HOLE = 14.0, 3.0      # 4 x M3 tapped through the disc, at 0/90/180/270 deg on PCD 14
                                     # (in the limb frame: +-X and +-Y from the axis at the reference pose
                                     # of the servo; the disc turns with its servo)
Z_M2_HEAD = 33.30            # kit M2 front screw heads (dia 3.5): 4 per kit, centres r 13.19 from the
                             # kit's own axis, so they occupy r 11.44..14.94 around H and around C
Z_EAR_BOLT = 34.85           # kit M3 ear bolt heads (dia 5.6), positions in EAR_BOLTS
Z_HORN_SCREW = 35.45         # centre M3 horn screw head (dia 5.6) on each servo axis (H and C)
EAR_BOLTS = [                # (X, Y) centres of the 8 kit ear bolt heads at Z_EAR_BOLT
    (80.24, 41.65), (80.24, 13.85),       # kit A, horn end (r 19.6 from H)
    (135.36, 41.65), (135.36, 13.85),     # kit A, far end
    (135.36, -22.15), (135.36, 5.65),     # kit B, horn end (r 19.6 from C)
    (80.24, -22.15), (80.24, 5.65),       # kit B, far end
]
HUB_ENVELOPE = dict(x=(75.15, 140.45), y=(-26.25, 45.75), z=(-10.0, 30.0))   # body only
# roll boss X 72.15..75.15 (dia 22); 625 journal X 141.45..146.45 (dia 5) + BR-01 bearing OD 16

# ---- clearance rules ------------------------------------------------------------------- [Default]
CLR_Z_MOVING = 0.50          # min vertical gap from a moving part to a static head / face below it
CLR_Z_LAYER = 0.30           # min axial gap between two parts that move relative to each other
CLR_R_MIN = 0.40             # min radial gap between parts that move relative to each other
SPIGOT_R = 10.50             # anything bolted to a disc stays inside r 10.50 below Z_SPIGOT_TOP
Z_SPIGOT_TOP = Z_M2_HEAD + CLR_Z_MOVING     # 33.80
Z_SWEEP_MIN = Z_EAR_BOLT + CLR_Z_MOVING + 0.05   # 35.40: lowest underside of any part that sweeps over
                             # the hub outside r 10.50 of its own axis
SWEEP_MIN_EXCEPTIONS = {    # parts allowed below Z_SWEEP_MIN outside SPIGOT_R (closed flag F8, Eric, 27 Dec 2026)
    "LG-07": "hip spacer flange (dia 29) from Z_SPIGOT_TOP 33.80: inside r 14.5 of H it passes over the kit A "
             "M2 heads only (Z 33.30), 0.50 clear = CLR_Z_MOVING; the ear bolt heads start at r 16.8",
}
CENTRE_POCKET_D = 7.0        # pocket over the horn screw head in anything bolted to a disc,
Z_CENTRE_POCKET_TOP = 36.00  # reaching at least this Z (head top 35.45)

# ---- old rev4 stack (old names) and the new stack ----------------------------------------------------
# key: (rev4 Z min, rev4 Z max) [measured] -> new = rev4 + DZ unless stated in NEW_STACK
REV4_STACK = {
    "Servo CAM offset mod (rocker)": (34.75, 43.75),
    "w_61705 bearing": (37.35, 41.35),
    "RIGHT upper leg (femur) hub boss": (37.35, 55.35),
    "RIGHT upper leg (femur) plate": (45.35, 55.35),
    "1^45mm link rod (short link)": (40.75, 50.75),
    "link rod_1 (long link) end pads": (40.75, 50.75),
    "link rod_1 (long link) mid web": (41.75, 49.75),
    "realLegRIGHT Lower Leg (tibia)": (36.35, 64.35),
    "tibia B lever": (36.35, 40.75),
    "tibia lower fork": (36.35, 43.35),
    "tibia upper fork": (57.35, 64.35),
    "tibia ankle": (42.35, 58.35),
    "623 knee bearing, lower": (43.65, 47.65),
    "623 knee bearing, upper": (53.05, 57.05),
    "M3x30 knee screw": (33.13, 63.13),
    "Foot low profile": (41.42, 59.28),
    # replaced by new parts (not shifted):
    "Upper leg bearing washer": (34.35, 37.35),
    "Hobbypark 25T Servohorn mod": (29.55, 38.55),
    "servo2 rod washer": (36.55, 40.75),
}

def z(v):
    """rev4 Z -> new Z for every shifted layer."""
    return round(v + DZ, 3)

NEW_STACK = dict(
    # LG-07 HIP_SPACER (replaces 'Upper leg bearing washer'): bolted to the hip disc with the femur
    spacer_spigot=(Z_DISC_FACE, Z_SPIGOT_TOP),          # 33.10..33.80, dia <= 21.0
    spacer_flange=(Z_SPIGOT_TOP, z(37.35)),             # 33.80..38.00, dia 29.0 (= rev4 washer OD)
    # BR-03 61705 bearing (25 x 32 x 4) on the femur boss, outer ring in the rocker
    b61705=(z(37.35), z(41.35)),                        # 38.00..42.00
    # LG-03 ROCKER ('Servo CAM offset mod')
    rocker=(z(34.75), z(43.75)),                        # 35.40..44.40 (underside = Z_SWEEP_MIN)
    rocker_bearing_seat=z(37.35),                       # 38.00 seat shoulder (dia 30..32)
    rocker_top=z(41.35) - 0.10,                         # 41.90 top face round the bearing: 0.10 under the outer
                                                        # ring, so the retainer clamps the bearing     [Default]
    # LG-09 BEARING_RETAINER: screwed to the rocker, holds the 61705 outer ring (replaces the rev4 lip)
    retainer=(z(41.35), z(41.35) + 1.80),               # 42.00..43.80; M3 heads to 45.45, 0.55 under the femur
    rocker_link_seat=z(40.75) - CLR_Z_LAYER,            # 41.10 link seats at P and Q (+ PIN_BOSS to 41.40)
    # LG-05 FEMUR ('RIGHT upper leg')
    femur_boss=(z(37.35), z(55.35)),                    # 38.00..56.00, boss dia 24.85 through the 61705
    femur_shoulder=z(41.40),                            # 42.05, over the 61705 inner ring (0.05 gap)
    femur_plate=(z(45.35), z(55.35)),                   # 46.00..56.00, 10.0 thick, mid-plane 51.00
    femur_pocket_floor=z(53.35),                        # 54.00 (2.0 deep pocket, left blank)
    femur_knee_bore_floors=(z(47.65), z(53.05)),        # 48.30 / 53.70, dia 10 bores for the 623s
    # LG-02 SHORT_LINK and LG-04 LONG_LINK
    links=(z(40.75), z(50.75)),                         # 41.40..51.40, mid-plane 46.40
    long_link_web=(z(41.75), z(49.75)),                 # 42.40..50.40
    # LG-01 KNEE_CRANK (replaces 'Hobbypark 25T Servohorn mod' + 'servo2 rod washer')
    crank_spigot=(Z_DISC_FACE, Z_SPIGOT_TOP),           # 33.10..33.80, dia <= 21.0
    crank_arm=(Z_SWEEP_MIN, z(40.75) - CLR_Z_LAYER),    # 35.40..41.10 (5.70 thick) [Default]
    crank_pin_boss_top=z(40.75),                        # 41.40: dia 5.0 boss at A, touches only the
                                                        # inner ring of the short link's 623ZZ
    # LG-06 TIBIA ('realLegRIGHT Lower Leg')
    tibia=(z(36.35), z(64.35)),                         # 37.00..65.00
    tibia_lever=(z(36.35), z(40.75) - CLR_Z_LAYER),     # 37.00..41.10 under the long link at B (+ PIN_BOSS)
    tibia_lower_fork=(z(36.35), z(43.35)),              # 37.00..44.00
    tibia_upper_fork=(z(57.35), z(64.35)),              # 58.00..65.00
    tibia_ankle=(z(42.35), z(58.35)),                   # 43.00..59.00, mid-plane 51.00
    b623_knee=((z(43.65), z(47.65)), (z(53.05), z(57.05))),   # 44.30..48.30 / 53.70..57.70
    knee_screw=(z(63.13) - 25.0, z(63.13)),             # M3x25 ISO 7046, 38.78..63.78 (rev4: M3x30)
    # LG-08 FOOT ('Foot low profile')
    foot=(z(42.35), z(58.35) + 2.50),                   # 43.00..61.50: tread as wide as the ankle + outboard wall [Default]
)
Z_LEG_MID = z(50.35)         # 51.00: femur / tibia / foot mid-plane
FOOT_Z_REF = Z_LEG_MID       # 51.00: foot trace point = centre of the foot's curvature (B-P3-15; leg_model.FOOT_Z)
Z_LINK_MID = z(45.75)        # 46.40: link mid-plane

# ---- pin joints A, Q, P, B (one rule for all four) ----------------------------------------- [Default]
# The link floats: CLR_Z_LAYER (0.30) below it to the seat and above it to the washer. The clamped stack
# (623ZZ inner ring at A and Q, rev4 bushing at P and B) stands on a PIN_BOSS on the seat and is capped
# by an M3 washer + bolt head; the bolt ends in a captive M3 nut pocketed in the underside of the seat
# part, its tip no lower than that underside (the crank and rocker sweep over the hub heads).
# Exception (closed flag F9, Eric, 27 Dec 2026): at B the standard M3x16 tip shows 0.80 below the tibia lever
# (Z 36.20); allowed because B never passes over the hub, and the tip stays above Z_SWEEP_MIN.
PIN_BOSS_D = 5.0                                  # = 623 inner ring OD region / bushing OD
PIN_BOSS_TOP = NEW_STACK["links"][0]              # 41.40 = link underside
Z_CAP_UNDER = NEW_STACK["links"][1] + CLR_Z_LAYER # 51.70 washer underside over every link pin

# =====================================================================================================
# 3. BOUGHT-OUT PARTS                                                                        [datasheet]
# =====================================================================================================
BEARINGS = {
    "623ZZ": dict(d=3.0, D=10.0, B=4.0, inner_ring_od=5.1, outer_ring_id=7.9),    # A, Q, knee (+ P, B in LG-04B)
    "61705": dict(d=25.0, D=32.0, B=4.0, inner_ring_od=27.35, outer_ring_id=29.0),  # rocker on the femur boss
    "625-2Z": dict(d=5.0, D=16.0, B=5.0),                                          # hub journal (BR-01, done)
}
# rev4 bushings [measured]: OD 5.0, ID 3.0, length 10.0, flush with both link faces. Used at P and B by
# LG-04 LONG_LINK; the variant LG-04B LONG_LINK_623ZZ uses a 623ZZ per eye instead (same stack as A and Q)
BUSHING = dict(od=5.0, id=3.0, length=10.0)
M3 = dict(clear=3.4, head_iso7380=(5.7, 1.65), head_iso4762=(5.5, 3.0), nut_af=5.5, nut_t=2.4,
          standard_lengths=(6, 8, 10, 12, 16, 20, 25, 30))

# =====================================================================================================
# 4. POSES AND PLACEMENT
# =====================================================================================================
# gait and stand-up sweeps used by the optimiser (scripts/linkage_opt.py), relative to H
GAIT = dict(depth=240.0, xc=10.0, stride=115.0, lift=25.0, duty=0.8)
STAND = [(dx, d) for dx in (20.0, 67.5) for d in range(160, 251, 10)]      # foot at (H.x + dx, H.y - d)

# which pin pair carries each moving part (the first pin is the part's pivot)
PART_PINS = dict(KNEE_CRANK=("C", "A"), SHORT_LINK=("A", "Q"), ROCKER=("H", "Q"), LONG_LINK=("P", "B"),
                 FEMUR=("H", "K"), HIP_SPACER=("H", "K"), HIP_DISC=("H", "K"), KNEE_DISC=("C", "A"),
                 TIBIA=("K", "F"), FOOT=("K", "F"))


def leg():
    import leg_model as L
    return L.Leg(PINS)


def gait_poses(n=40):
    """n poses along the crawl foot path (stance + swing) as leg_model.fk dicts."""
    import leg_model as L
    lg = leg()
    path = L.d_path(lg, n, GAIT["xc"], GAIT["depth"], GAIT["stride"], GAIT["lift"], GAIT["duty"])
    return [_pose(lg, F) for F in path]


def stand_poses():
    """the stand-up sweep: foot 160..250 below H at two fore-aft positions."""
    lg = leg()
    return [_pose(lg, (lg.H[0] + dx, lg.H[1] - d)) for dx, d in STAND]


def _pose(lg, F):
    th = lg.ik(F)
    if th is None:
        raise ValueError(f"foot {F} unreachable")
    return lg.fk(*th)


def ref_pose():
    import numpy as np
    return {k: np.array(v, float) for k, v in PINS.items()}


def placement(part, pose):
    """cq.Location that moves a part modelled at the reference pose to `pose` (rotation about Z through
    the part's pivot pin, then the pivot's translation)."""
    import cadquery as cq
    a, b = PART_PINS[part]
    r0 = (PINS[a], PINS[b])
    r1 = (tuple(pose[a]), tuple(pose[b]))
    t0 = math.atan2(r0[1][1] - r0[0][1], r0[1][0] - r0[0][0])
    t1 = math.atan2(r1[1][1] - r1[0][1], r1[1][0] - r1[0][0])
    d = math.degrees(t1 - t0)
    # rotate about the reference pivot, then translate the pivot to its new place
    rot = cq.Location(cq.Vector(*r0[0], 0)) * cq.Location(cq.Vector(), cq.Vector(0, 0, 1), d) \
        * cq.Location(cq.Vector(-r0[0][0], -r0[0][1], 0))
    move = cq.Location(cq.Vector(r1[0][0] - r0[0][0], r1[0][1] - r0[0][1], 0))
    return move * rot


def hub_to_limb():
    import cadquery as cq
    return cq.Location(cq.Plane(origin=(62.55, 9.75, 10.0), xDir=(0, -1, 0), normal=(0, 0, 1)))


def mount_to_limb():
    import cadquery as cq
    return cq.Location(cq.Vector(0, 9.75, 10.0))


def roll_about_axis(deg):
    """cq.Location for a roll of `deg` about the roll axis (Y 9.75, Z 10.0, along +X)."""
    import cadquery as cq
    o = cq.Vector(0, 9.75, 10.0)
    return cq.Location(o) * cq.Location(cq.Vector(), cq.Vector(1, 0, 0), deg) * cq.Location(-o)


# =====================================================================================================
if __name__ == "__main__":
    import numpy as np
    import leg_model as L
    lg = leg()
    print("pins (limb frame):", PINS)
    for k, (a, b) in dict(HC="HC", CA="CA", AQ="AQ", HQ="HQ", HP="HP", PB="PB", KB="KB", HK="HK").items():
        d = float(np.hypot(*(np.array(PINS[b]) - np.array(PINS[a]))))
        assert abs(d - LENGTHS[k]) < 0.01, (k, d)
    # hub frame check: kit A / B output axes (hub (-18, 31.5) / (18, 59.0)) land on H / C
    import cadquery as cq
    T = hub_to_limb()
    for pin, hp in (("H", (-18.0, 31.5, 23.10)), ("C", (18.0, 59.0, 23.10))):
        v = cq.Vertex.makeVertex(*hp).moved(T).Center()
        assert abs(v.x - PINS[pin][0]) < 1e-6 and abs(v.y - PINS[pin][1]) < 1e-6 and abs(v.z - Z_DISC_FACE) < 1e-6
    # IK/FK round trip at the reference pose and over the sweeps
    th = lg.ik(PINS["F"]); p = lg.fk(*th)
    err = max(float(np.hypot(*(p[k] - np.array(PINS[k])))) for k in "HCAQPBKF")
    g, s = gait_poses(), stand_poses()
    # placement maps each part's pin pair exactly
    worst = 0.0
    for pose in g + s:
        for part, (a, b) in PART_PINS.items():
            T = placement(part, pose)
            for pin in (a, b):
                v = cq.Vertex.makeVertex(*PINS[pin], 0).moved(T).Center()
                worst = max(worst, math.hypot(v.x - pose[pin][0], v.y - pose[pin][1]))
    print(f"lengths ok; ref pose FK/IK error {err:.1e} mm; {len(g)} gait + {len(s)} stand-up poses; "
          f"placement error {worst:.1e} mm")
    print("new stack:")
    for k, v in NEW_STACK.items():
        print(f"  {k:24s} {v}")
