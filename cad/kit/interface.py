"""STS3215 mount-kit interface: the single source of every number a hub / mount needs.

Frame: servo frame (= ST3215_SERVO.step and the kit parts): world = vendor + 25.5 X.
  X: servo length, horn end at -X (horn axis at world X 0); Y: output axis, +Y = drive disc side;
  Z: servo width. Use V(x_vendor) from lib.geom to get world X. All numbers below are VENDOR X.

Kit (MK-02 STS3215_MOUNT) = sleeve around the servo + 4 ears; the servo slides in from the horn end,
8 x supplied M2x6 self-tapping screws fix it (MK-03). The kit then drops into a hub pocket from +Y
and is bolted down through its 4 ears with M3 bolts (MK-04) into captive hex nuts (MK-05) in the hub.
"""
from kit import mk01_mount_cutter as k

# ---- kit sleeve envelope (vendor X, world Y/Z) -----------------------------------------------------
WALL = 2.5                                    # sleeve wall (drive face wall outer 0.6 below disc face)
SLEEVE_X0 = k.X_L - k.CLR                     # -35.812  open horn end
SLEEVE_X1 = k.X_R + k.CLR + WALL              #  12.312  closed end wall outer
SLEEVE_Z = k.Z_H + k.CLR + WALL               #  15.062  half width
SLEEVE_Y0 = k.Y_IN_B - WALL                   # -28.200  back wall outer face
SLEEVE_Y1 = k.Y_IN_F + WALL                   #   9.000  front (drive side) wall outer face

# ---- ears: in the drive-face wall plane, top flush with the wall face ------------------------------
EAR_T = 2.5                                   # = sleeve wall: ear underside flush with the wall inner
                                              # face, so the slide-in path never notches the ears
EAR_Y1 = SLEEVE_Y1                            #   9.000  ear top (bolt heads bear here)
EAR_Y0 = SLEEVE_Y1 - EAR_T                    #   6.500  ear underside = hub seating face
EAR_L = 7.0                                   # ear length beyond the sleeve end (X)
EAR_Z = 17.0                                  # ears reach |Z| 17.0 (beyond the sleeve, 15.062)
EAR_ZIN_HORN = 10.8                           # horn-end tabs only for |Z| >= 10.8: the U slot
                                              # (|Z| < 10.5) stays open for sliding the servo in
EAR_HOLE_D = 3.4                              # M3 clearance, PLA
EAR_HOLES = [(SLEEVE_X0 - EAR_L / 2, -13.9), (SLEEVE_X0 - EAR_L / 2, 13.9),
             (SLEEVE_X1 + EAR_L / 2, -13.9), (SLEEVE_X1 + EAR_L / 2, 13.9)]   # vendor X, Z
# -> bolt rectangle 55.124 (X) x 27.8 (Z)

# ---- M3 bolt + captive nut (hub side) ---------------------------------------------------------------
BOLT_L = 10.0                                 # M3x10 pan head (ISO 7045: dk 5.6, k 2.4 modelled 2.35)
BOLT_HEAD_D, BOLT_HEAD_K = 5.6, 2.35          # head top at Y 11.35
NUT_AF, NUT_T = 5.5, 2.4                      # ISO 4032 M3 hex nut
NUT_Y1 = EAR_Y0 - 3.0                         # 3.5: nut top face (hub keeps 3.0 of material under the ear)
NUT_Y0 = NUT_Y1 - NUT_T                       # 1.1 ; bolt tip at -1.0 (needs 2.1+ free below the nut)
NUT_POCKET_AF, NUT_POCKET_EXTRA = 5.7, 0.2    # printed pocket across flats, + depth margin

# ---- hub-side keep-outs below / around a kit (hub pockets must clear these) ------------------------
POCKET_CLR = 0.2                              # hub pocket around the sleeve
BACK_HEADS_Y = -29.0                          # M2 back screw heads reach Y -29.0 (0.8 below sleeve)
IDLER_SCREW_Y = -30.49                        # idler screw head (ST-12) reaches Y -30.49 on the horn axis
IDLER_DISC_R = 9.6                            # idler disc radius about the horn axis (Y -24.3..-27.65)
CABLE_WINDOW = (k.CONN[0], k.CONN[1], k.CONN[2])  # back window x0, x1, |z| (vendor X): plugs + cables
CABLE_DEPTH = 15.0                            # reserve this far below the sleeve back face for plugs

# ---- disc (output) data ----------------------------------------------------------------------------
HORN_X = k.HORN[0]                            # -25.5 vendor (world X 0), Z 0
DISC_D, DISC_FACE_Y = 19.2, 9.60              # drive disc, its bolting face
DISC_PCD, DISC_HOLE_D = 14.0, 3.0             # 4 holes at 0/90/180/270 (+-X, +-Z), M3 thread in the
                                              # aluminium disc; supplied M3x6 screws
HORN_SCREW_HEAD = (5.6, 2.35)                 # centre M3 screw head on the disc face (to Y 11.95)
FRONT_HEAD_TOP_Y = 9.80                       # kit M2 front screw heads top, at r 13.19 from the axis
SWEEP_R_FREE = 11.4                           # a part bolted to the disc must stay inside this radius
                                              # at Y < 9.8 (front screw heads)
