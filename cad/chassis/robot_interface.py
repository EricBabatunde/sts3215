"""Chassis build (P3-4): robot frame, placements, interface numbers, bays and keep-outs. The single source of every
number that the frame, the electronics, the battery and the covers share (docs/tasks/chassis_brief.md sections 3 to 5).

ROBOT FRAME: origin on the robot centreline, at the height of the roll axes, midway between the front and rear roll disc
faces (= the RM-01 centre). X forward, Y up, Z to the robot's right. Right roll axis Y 0, Z +53; left Y 0, Z -53.

  python cad/chassis/robot_interface.py      checks itself: hips, BR-01, hub turn, RM-01 numbers, bays against each other

Tags: [measured] read from the CAD, [model] computed, [Default] chosen here, Eric may change it, [brief] given.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq

T = lambda x, y, z: cq.Location(cq.Vector(x, y, z))
ROT_Y180 = cq.Location(cq.Vector(), cq.Vector(0, 1, 0), 180)      # front <-> rear copy of a symmetric frame part

# =====================================================================================================
# 1. PLACEMENTS                                                                                  [brief]
# =====================================================================================================
ROLL_AXIS_Z = 53.0                         # right +, left - (spacing 106.0, blueprint 5.2)
REAR_SHIFT = -215.60                       # rear limb = front limb (hub turned) moved by this in X
LIMB_TO_ROBOT = dict(RF=T(0, -9.75, 43.0), LF=T(0, -9.75, -63.0),
                     RR=T(REAR_SHIFT, -9.75, 43.0), LR=T(REAR_SHIFT, -9.75, -63.0))
# roll servo mount the robot is built with: "RM-01B" = RM-01 with the relief for the rear knee cranks (flag C1),
# "RM-01" = the original, then the rear legs take 9 deg of inboard roll. One word switches the whole robot back.
ROLL_MOUNT = os.environ.get("STS_ROLL_MOUNT", "RM-01B")
REAR_INBOARD_MAX = {"RM-01B": 14.0, "RM-01": 9.0}[ROLL_MOUNT]      # deg of inboard roll that leave about 1.0 mm   [model]
ROLL_TO_ROBOT = dict(R=T(0, 0, ROLL_AXIS_Z), L=T(0, 0, -ROLL_AXIS_Z))      # RM-01 mount frame -> robot
# the rear hub = MH-01 turned 180 deg about the axis through its top face: parallel to Z through limb (107.80, 9.75)
TURN_AXIS = (107.80, 9.75)
REAR_HUB_TURN = T(*TURN_AXIS, 0) * cq.Location(cq.Vector(), cq.Vector(0, 0, 1), 180) * T(-TURN_AXIS[0], -TURN_AXIS[1], 0)
TURNED_PNS = ("MH-01", "BR-01", "MH-02")

HIP_X = (94.05, -121.55)                   # front, rear hip axes [model]
HIP_MID_X = (HIP_X[0] + HIP_X[1]) / 2      # -13.75
HIP_Y = 18.00
GROUND_Y = -231.0                          # start pose: F at -222.00, foot radius 9.0
DISC_X = 72.15                             # roll disc faces at +-

# =====================================================================================================
# 2. EXISTING INTERFACES (robot frame, right side; mirror Z for the left)                     [measured]
# =====================================================================================================
RM01 = dict(x=(-69.05, 69.05), y=(-48.25, 18.25), z=(33.00, 71.50))
RM01_CLEAR_Z = 33.0                        # clear half width between the two RM-01s
TAB_HOLES = [(sx * 50.0, sz * 38.0) for sx in (1, -1) for sz in (1, -1)]   # (X, Z) of the 4 top and the 4 bottom tabs
TAB_TOP_Y, TAB_BOT_Y = 16.75, -48.25       # bearing faces; tab faces X +-45..55, |Z| 33..43
RM01_FLANGE = dict(x=(60.0, 69.05), y=(-45.812, 18.25), z=(34.5, 71.5))    # reaches 1.5 above the top tab face
RM01_TUBE = dict(y=(-41.012, 13.512), z=(34.5, 71.5))                      # between the flanges
TAB_BOLT_MAX = dict(top=4.5, bottom=9.5)   # longest bolt = plate thickness + this
TAB_NUT = (2.0, 4.6)                       # depth of the captive nut pocket below the bearing face
HUB_X = (72.15, 146.45)                    # roll boss face .. journal end; the hub end face is at 140.45
HUB_END_X = 140.45
BR01 = dict(x=(141.45, 146.45), od=16.0, bore=5.0)   # 625-2Z on the journal, axis Y 0, Z +-53; rear: negative X
HUB_ROLLED = dict(z_min=22.24, y=(-40.90, 40.90), x_min=75.15)   # hub box at +-20 deg of roll
ROLL_RANGE = 20.0
CLEAR = 2.0                                # least distance of frame and covers to anything that moves       [brief]

# ---- fasteners -------------------------------------------------------------------------------------------
M3_CLEAR_D, M3_NUT_AF, M3_NUT_T, M3_NUT_POCKET_AF = 3.4, 5.5, 2.4, 5.7     # as the kit and the hub
PRINT_MAX = 180.0                          # every printed part fits a cube of this size                 [Default]

# =====================================================================================================
# 3. FRAME LAYOUT: the numbers every frame, electronics and cover part shares                   [Default]
# =====================================================================================================
# Two equal halves below and two equal halves above (front part = rear part turned 180 about Y), each in one piece
# from the core to the shoulder, lapped at X 0 where RM-01 itself bridges the joint; a bulkhead at each end holds the
# two 625 bearings; a tray under the bottom halves carries the battery; a stand on the top halves carries the LiDAR.
#
#   Y  67 .. 63   CH-05 LIDAR_STAND roof                       covers: |Z| <= 54 up to Y 69 (legs pass at |Z| 57 rolled)
#   Y  63 .. 20.75   DECK_BAY: Pi stack, ESP32, servo adapter, fans
#   Y  20.75 .. 16.75   CH-02 TOP_HALF deck plate (ribs below, to Y RIB_TOP_Y0)
#   Y  16.75 .. -11.5  CORE_BAY: hanging boards, fuse, capacitor
#   Y -13.95 .. -52.75  battery
#   Y -48.25 .. -52.75  CH-01 BOTTOM_HALF deck plate (ribs above, to Y BOT_RIB_Y1)
#   Y -52.75 .. -55.75  CH-04 BATTERY_TRAY plate
BULK_X = (HUB_END_X + CLEAR, HUB_END_X + CLEAR + 6.0)           # CH-03 BULKHEAD, 142.45 .. 148.45 (rear: -X)
BEARING_SEAT = dict(d=16.0, x=(BULK_X[0], BR01["x"][1]))        # seat 142.45..146.45: 4.0 of the 5.0 ring
BEARING_LIP = dict(d=13.0, x=(BR01["x"][1], BULK_X[1]))         # 2.0 lip outside; dia 13 <= SKF Da max 14.0
BULK_Y = (-52.75, 57.0)
BULK_EYE_R = 11.0                                               # round the roll axis, so it rolls clear of the leg
TOP_Y = (TAB_TOP_Y, TAB_TOP_Y + 4.0)                            # 16.75 .. 20.75 deck plate; M3x8: 4.0 into the tab
BOT_Y = (TAB_BOT_Y - 4.5, TAB_BOT_Y)                            # -52.75 .. -48.25
RIB_TOP_Y0 = 2.75                                               # lowest rib / beam of the top half
BOT_RIB_Y1 = -43.00                                             # highest rib of the bottom half: 2.10 under the rolled hub
# top half outline: |X| <= 58 -> |Z| <= 50; |X| <= 72 -> |Z| <= 32 (clear of the RM-01 flange tops, Y 18.25);
# beyond 72 the beam, |Z| <= 12.5, to the bulkhead
TOP_DECK = dict(x_wide=58.0, z_wide=50.0, x_core=72.0, z_core=32.0)
BEAM_Z = 12.5                                                   # cable keep-outs roll in to |Z| 15.5 at X 100..116
LAP_X = 16.0                                                    # lap tongue reaches this far past X 0
LAP_BOLTS_TOP = [(-s * 8.0, s * z) for s in (1, -1) for z in (10.0, 22.0)]   # (X, Z): the front half's tongue is at Z > 0,
# the rear half's at Z < 0, so each side has one row
LAP_BOLTS_BOT = [(-s * 8.0, s * z) for s in (1, -1) for z in (34.0, 44.0)]
# bulkhead joints: M3 along X from outside into nuts captive in the end blocks of the halves; (Y, Z)
END_BLOCK = dict(x=9.0, z_top=16.0, z_bot=31.0)                # solid ends of the halves: X (142.45 - 9)..142.45
BULK_BOLTS_TOP = [(y, s * 10.5) for y in (15.85, 7.65) for s in (1, -1)]      # nut flats normal to Y: 2.05 walls
BULK_BOLTS_BOT = [(-47.87, s * z) for z in (10.0, 25.0) for s in (1, -1)]
# accessory holes in the bulkhead (both ends the same): nut pocket on the inner face, bolt from outside; (Y, Z)
BULK_BRACKET = [(y, s * 18.0) for y in (36.0, -14.0) for s in (1, -1)]  # front: sensor bracket; rear: switch and hose bracket
BULK_COVER = [(50.0, s * 34.0) for s in (1, -1)] + [(-30.0, s * 40.0) for s in (1, -1)]   # nose cover / rear cover

# ---- battery (brief 5.2) --------------------------------------------------------------------------------
PACK = dict(l=138.5, w=46.9, h=38.8, mass=376.0)                # Gens Ace 5500 3S 60C hard case [datasheet, retailer]
PACK_X = -3.5                                                   # as far back as the rear hubs allow (they start at -75.15)
PACK_Y0 = BOT_Y[0]                                              # stands on the tray
PACK_BOX = (PACK_X - 69.25, PACK_X + 69.25, PACK_Y0, PACK_Y0 + 38.8, -23.45, 23.45)
BAY = (PACK_X - 70.5, PACK_X + 70.5, PACK_Y0, PACK_Y0 + 41.0, -24.5, 24.5)   # 141 x 41 x 49 interior
DECK_OPENING = dict(x=77.0, z=27.0)                             # half sizes, symmetric, through both bottom halves
TRAY = dict(x=81.0, z=30.0, ear_z=37.5, y=(BOT_Y[0] - 3.0, BOT_Y[0]), stop_y1=-43.3)     # stops at the pack ends stay under the hub
TRAY_BOLTS = [(sx * x, sz * 33.5) for x in (26.0, 68.0) for sx in (1, -1) for sz in (1, -1)]   # (X, Z), from below
BELLY_BOLTS = [(sx * x, sz * z) for x, z in ((27.0, 45.0), (112.0, 22.0)) for sx in (1, -1) for sz in (1, -1)]

# ---- LiDAR stand and top cover --------------------------------------------------------------------------
LIDAR_X = -24.0
STAND = dict(x=(LIDAR_X - 32.0, LIDAR_X + 32.0), z=48.0, roof=(63.0, 67.0), leg_z=(44.0, 48.0))   # legs at the 4 corners
STAND_BOLTS = [(LIDAR_X + sx * 15.0, sz * 45.0) for sx in (1, -1) for sz in (1, -1)]   # into the top halves, nuts below
STAND_COVER_BOLTS = [(LIDAR_X + sx * 27.0, sz * 39.0) for sx in (1, -1) for sz in (1, -1)]   # top cover onto the roof
LIDAR_BASE_Y = STAND["roof"][1]

# ---- zones for the electronics (x0, x1, y0, y1, z0, z1) ---------------------------------------------------
DECK_BAY = (-72.0, 72.0, TOP_Y[1], STAND["roof"][1], -49.0, 49.0)            # minus the stand: roof Y 63..67 over X -56..8, legs, feet
CORE_BAY = (-66.0, 66.0, -11.5, TOP_Y[0], -28.0, 28.0)                       # minus the lap zone |X| < 17, Y > 11
NOSE = (BULK_X[1], 205.0, -50.0, 57.0, -50.0, 50.0)
TAIL = (-195.0, -BULK_X[1], -50.0, 57.0, -50.0, 50.0)
COVER_MAX = dict(z=54.0, y1=69.0, y0=-61.0)                                  # outermost cover faces

# ---- reserves: named empty envelopes, no part yet (brief 5.3) ---------------------------------------------
RESERVES = {
    "NOZZLE_MOUNT_ZONE": dict(box=(85.0, 200.0, 69.0, 88.0, -25.0, 25.0), mass=150.0),      # below the scan plane (Y 96.8)
    "HOSE_CORRIDOR": dict(box=(-195.0, 85.0, 69.0, 87.0, 33.0, 51.0), mass=0.0),            # hose outside the covers
    "HOSE_ENTRY_STRAIN_RELIEF": dict(box=(-195.0, -150.0, 57.0, 87.0, 30.0, 54.0), mass=40.0),
    "PUMP": dict(box=(-192.0, -152.0, -48.0, 0.0, -38.0, 38.0), mass=120.0),                # open in the bill; tail, under the switch
    "BATTERY_TEMPERATURE_SENSOR": dict(box=(-6.0, 6.0, -13.9, -9.4, -5.0, 5.0), mass=3.0),  # on top of the pack, under CH-13
    "FLAME_SENSOR": dict(box=(150.5, 182.0, 46.5, 56.5, -18.0, 18.0), mass=5.0),            # nose, above the cameras
    "AI_HAT_DETAILS": dict(box=(-43.0, 22.0, 49.9, 55.9, -41.0, 15.0), mass=10.0),          # taller module or heatsink on the HAT
}

# copies of a symmetric half / end part: front as modelled, rear turned 180 about Y
FRONT_REAR = [("FRONT", cq.Location()), ("REAR", ROT_Y180)]


def roll_mount():
    """the module of the mount in use."""
    from roll import rm01_roll_servo_mount as a, rm01b_roll_servo_mount_relief as b
    return {"RM-01": a, "RM-01B": b}[ROLL_MOUNT]


def half_xz(x, z):
    """a point of the whole deck -> the same point on the FRONT half part (rear points turn 180 about Y)."""
    return (x, z) if x > 0 else (-x, -z)


def boxes_overlap(a, b, m=0.0):
    return all(a[i] < b[i + 1] + m and b[i] < a[i + 1] + m for i in (0, 2, 4))


# =====================================================================================================
def check():
    """section 9 of the brief: hips, BR-01, hub turn, RM-01 and the layout against the real CAD."""
    from leg import leg_interface as L, limb as M
    from hub import mh01_motor_hub as mh01, br01_bearing_625 as br01
    from roll import rm01_roll_servo_mount as rm
    from left import mirror as MR
    bb = lambda s: (lambda b: (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax))(s.BoundingBox())
    ok = True

    def say(name, got, want, tol=1e-3):
        nonlocal ok
        good = all(abs(g - w) <= tol for g, w in zip(got, want))
        ok &= good
        print(f"{'ok  ' if good else 'FAIL'} {name}: {', '.join(f'{g:.3f}' for g in got)}" + ("" if good else f"  want {want}"))

    H = cq.Vertex.makeVertex(*L.PINS["H"], L.Z_DISC_FACE)
    for k, xh in (("RF", HIP_X[0]), ("LF", HIP_X[0]), ("RR", HIP_X[1]), ("LR", HIP_X[1])):
        h = H if k[0] == "R" else cq.Vertex.makeVertex(*L.PINS["H"], 20.0 - L.Z_DISC_FACE)
        c = h.moved(LIMB_TO_ROBOT[k]).Center()
        say(f"{k} hip axis X, Y, disc face Z", (c.x, c.y, c.z), (xh, HIP_Y, (1 if k[0] == "R" else -1) * 76.10))
    hub, brg = mh01.build().moved(L.hub_to_limb()), br01.build().moved(L.hub_to_limb())
    zs = (45.0, 61.0)
    say("front BR-01 box", bb(brg.moved(LIMB_TO_ROBOT["RF"])), (*BR01["x"], -8, 8, *zs))
    rb = brg.moved(REAR_HUB_TURN).moved(LIMB_TO_ROBOT["RR"])
    say("rear BR-01 box", bb(rb), (-BR01["x"][1], -BR01["x"][0], -8, 8, *zs))
    fh, rh = hub.moved(LIMB_TO_ROBOT["RF"]), hub.moved(REAR_HUB_TURN).moved(LIMB_TO_ROBOT["RR"])
    say("front hub box", bb(fh), (*HUB_X, -36, 36, 33, 73))
    say("rear hub box", bb(rh), (-HUB_X[1], -HUB_X[0], -36, 36, 33, 73))
    say(f"{ROLL_MOUNT} right box", bb(roll_mount().build().moved(ROLL_TO_ROBOT["R"])), (*RM01["x"], *RM01["y"], *RM01["z"]))
    # MH-01 turned = MH-01 but for its ends: the two kit pockets coincide, so the kits stay where they are
    mid = lambda s: s.intersect(cq.Solid.makeBox(44.0, 200, 200, cq.Vector(107.8 - 22.0, -100, -100)))
    t = hub.moved(REAR_HUB_TURN)
    d = mid(hub).Volume() + mid(t).Volume() - 2 * mid(hub).intersect(mid(t)).Volume()
    print(f"info hub turned vs not, xor over the middle 44 mm (kit pockets, without the cable channel end): {d:.1f} mm3")
    # layout
    P = PACK_BOX
    sh = lambda b: dict(l=b[1] - b[0], h=b[3] - b[2], w=b[5] - b[4])
    say("pack size", (sh(P)["l"], sh(P)["w"], sh(P)["h"]), (PACK["l"], PACK["w"], PACK["h"]))
    say("bay size (at least 141 x 49 x 41)", (sh(BAY)["l"], sh(BAY)["w"], sh(BAY)["h"]), (141, 49, 41))
    import itertools
    pts = {"lap top": [(p, 2.85) for p in LAP_BOLTS_TOP], "stand": [(p, 2.85) for p in STAND_BOLTS], "tab": [(p, 2.85) for p in TAB_HOLES]}
    low = {"lap bottom": [(p, 2.85) for p in LAP_BOLTS_BOT], "tray": [(p, 2.85) for p in TRAY_BOLTS], "belly": [(p, 2.85) for p in BELLY_BOLTS],
           "tab": [(p, 2.85) for p in TAB_HOLES]}
    for deck, g in (("top", pts), ("bottom", low)):             # nut pockets (corner r 3.29) with 2.0 of wall between them
        q = [(k, half_xz(*p)) for k, v in g.items() for p, _ in v]
        d = min(math.dist(a[1], b[1]) for a, b in itertools.combinations(sorted(set(q)), 2))
        good = d >= 2 * 3.29 + 2.0; ok &= good
        print(f"{'ok  ' if good else 'FAIL'} {deck} deck: bolts at least {d:.2f} apart on the half part (at least 8.58)")
    gapx = HUB_ROLLED["x_min"] + P[0]
    for n, v, lim in (("pack end to the rolled rear hub", gapx, CLEAR), ("pack side to RM-01", RM01_CLEAR_Z - P[5], 0.5),
                      ("bottom rib to the rolled hub", -HUB_ROLLED["y"][1] - BOT_RIB_Y1, CLEAR),
                      ("bulkhead to the hub end face", BULK_X[0] - HUB_END_X, CLEAR),
                      ("core bay above the pack", CORE_BAY[2] - P[3], 1.0)):
        good = v >= lim - 1e-9; ok &= good
        print(f"{'ok  ' if good else 'FAIL'} {n}: {v:.2f} (at least {lim:g})")
    return ok


def check_sweep():
    """the layout zones against the keep-out map of the moving limbs (build_chassis.py --stage keepout makes it)."""
    from chassis.robot import free_z
    ok = True
    for n, (x0, x1, y0, y1, z) in {
            "top beam": (72.0, 142.45, RIB_TOP_Y0, TOP_Y[1], BEAM_Z), "top deck, core": (-72.0, 72.0, *TOP_Y, TOP_DECK["z_core"]),
            "top deck, wide": (-58.0, 58.0, *TOP_Y, TOP_DECK["z_wide"]), "bottom half": (-142.0, 142.0, BOT_Y[0], BOT_RIB_Y1, 50.0),
            "tray": (-81.0, 81.0, *TRAY["y"], TRAY["ear_z"]), "stand": (*STAND["x"], TOP_Y[1], 67.0, STAND["z"]),
            "deck bay": DECK_BAY[:4] + (DECK_BAY[5],), "nose": (152.0, 205.0, NOSE[2], NOSE[3], NOSE[5]),
            "tail": (-195.0, -152.0, TAIL[2], TAIL[3], TAIL[5]), "bulkhead top": (143.0, BULK_X[1], 40.0, 57.0, 45.0),
            "covers over the core": (-72.0, 72.0, 22.0, 69.0, COVER_MAX["z"]), "covers over the hubs": (-205.0, 205.0, 43.5, 69.0, COVER_MAX["z"]),
            "belly": (-142.0, 142.0, COVER_MAX["y0"], BOT_Y[0], COVER_MAX["z"])}.items():
        f = free_z(x0, x1, y0, y1)
        good = f >= z - 1e-6; ok &= good
        print(f"{'ok  ' if good else 'FAIL'} {n}: |Z| {z:g}, the limbs leave {f:.1f} (2.0 clear, 1 mm grid)")
    return ok


if __name__ == "__main__":
    a = check()
    from chassis.robot import KEEPOUT
    b = check_sweep() if os.path.exists(KEEPOUT) else print("no keep-out map yet: run build_chassis.py --stage keepout") or True
    print("INTERFACE OK" if a and b else "FAILURES")
    sys.exit(0 if a and b else 1)
