"""MK-01 STS3215_MOUNT_CUTTER - reusable keep-out body for mounting an STS3215 in any printed part.

USE (SolidWorks): insert this part at the origin of the servo (same frame as ST3215_SERVO.step),
then Insert > Features > Combine > Subtract it from your hub / mount body. What remains is a pocket
the servo slides into like a drawer, from the horn end (-X), held by 8 x M2 screws through the
two side walls into the servo's front and back mounting holes.

Frame: servo world frame (vendor + 25.5 X): output axis = world Y (+Y = drive horn side), case
from X -10.11 to 35.11 world (vendor -35.61..9.61), rails at Y 6.40 (front) / -25.60 (back).

Features (all boxes / cylinders, FeatureWorks friendly):
  1 core pocket: case outline 45.22 x 24.72 + CLR per side, between the rail faces + CY each;
    extended SLIDE beyond the horn end so the servo can slide in along +X
  2 front groove for the drive-side plateau (vendor X -16.75..8.79, Z +-7.0, up to Y 7.50) + CP
  3 back groove for the window shell (vendor X -8.16..4.19, Z +-9.23, down to Y -27.50) + CP
  4 horn and idler openings: dia HOLE_D through each wall, extended to the open end as a U slot so the
    output shaft stub (to Y 8.10) and the idler boss (to Y -28.20) pass, and the horns can stay fitted
  5 connector window through the back wall (bay X -13.85..-9.25 vendor + margin), extended OUT as the
    start of a cable path toward the body; plug the cables in after the servo is screwed in
  6 8 x dia SCREW_D clearance holes for M2 on the servo hole axes, with dia CB_D counterbores that
    leave exactly UNDER_HEAD of wall under each head whatever the wall thickness, so the supplied
    M2x6 self-tapping screws always reach 4.0 into the servo (holes >= 4.5 deep, flag F-12)
STATED (Waveshare): front M2 holes X 18.41 / 20.70 apart, Z 20.5 apart; back M2 holes 24.45 / 20.5;
  32.0 rail to rail.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib.geom import V, ycyl
from lib.case import box_v

PN, NAME, MAT = "MK-01", "STS3215_MOUNT_CUTTER", "connector"

# ---- parameters (mm) ---------------------------------------------------------------------------
CLR = 0.20          # side clearance around the case (X and Z), PLA FDM
CY = 0.10           # clearance at each rail face (pocket 32.20 wide)
CP = 0.30           # clearance around the plateau / shell grooves
HOLE_D = 21.0       # horn / idler opening (horn dia 19.2 -> 0.9 radial)
SCREW_D = 2.4       # M2 clearance (printed PLA holes come out undersize)
CB_D = 4.2          # counterbore for the M2 pan head (dk 3.5)
UNDER_HEAD = 2.0    # wall left under every screw head: supplied M2x6 -> 4.0 into the servo
                    # (= Feetech 2.0 mm brackets; Waveshare warns a longer reach can damage the servo)
SLIDE = 25.0        # slide path beyond the horn end
OUT = 25.0          # how far openings / holes reach out of the walls

# ---- servo geometry (vendor coordinates, from the rebuilt parts) ---------------------------------
X_L, X_R, Z_H = -35.612, 9.612, 12.362
Y_FRONT, Y_BACK = 6.40, -25.60
HORN = (-25.5, 0.0)
FRONT_HOLES = [(-17.2, -10.25), (-17.2, 10.25), (3.5, -10.25), (3.5, 10.25)]
BACK_HOLES = [(-17.2, -10.25), (-17.2, 10.25), (7.25, -10.25), (7.25, 10.25)]
PLATEAU = (-16.75, 8.79, 7.00, 7.50)        # x0, x1, |z|, top Y
SHELL = (-8.16, 4.19, 9.23, -27.50)         # x0, x1, |z|, bottom Y
CONN = (-14.80, -8.30, 10.60)               # x0, x1, |z| of the connector window

X_OPEN = X_L - CLR - SLIDE
Y_IN_F, Y_IN_B = Y_FRONT + CY, Y_BACK - CY  # pocket faces = wall inner faces


def build():
    s = box_v(X_OPEN, X_R + CLR, Y_IN_B, Y_IN_F, -Z_H - CLR, Z_H + CLR)
    x0, x1, zp, yt = PLATEAU
    s = s.fuse(box_v(X_OPEN, x1 + CP, Y_IN_F - 0.01, yt + CP, -zp - CP, zp + CP))
    x0, x1, zs, yb = SHELL
    s = s.fuse(box_v(X_OPEN, x1 + CP, yb - CP, Y_IN_B + 0.01, -zs - CP, zs + CP))
    r = HOLE_D / 2
    hx = V(HORN[0])[0]
    for y0, y1 in ((Y_IN_F - 0.01, Y_IN_F + OUT), (Y_IN_B - OUT, Y_IN_B + 0.01)):
        s = s.fuse(ycyl(HOLE_D, y0, y1, hx, HORN[1]))
        s = s.fuse(box_v(X_OPEN, HORN[0], y0, y1, HORN[1] - r, HORN[1] + r))
    cx0, cx1, cz = CONN
    s = s.fuse(box_v(cx0, cx1, Y_IN_B - OUT, Y_IN_B + 0.01, -cz, cz))
    for x, z in FRONT_HOLES:
        s = s.fuse(ycyl(SCREW_D, Y_IN_F - 0.01, Y_IN_F + OUT, V(x)[0], z))
        s = s.fuse(ycyl(CB_D, Y_IN_F + UNDER_HEAD, Y_IN_F + OUT, V(x)[0], z))
    for x, z in BACK_HOLES:
        s = s.fuse(ycyl(SCREW_D, Y_IN_B - OUT, Y_IN_B + 0.01, V(x)[0], z))
        s = s.fuse(ycyl(CB_D, Y_IN_B - OUT, Y_IN_B - UNDER_HEAD, V(x)[0], z))
    return s.clean()


if __name__ == "__main__":
    s = build(); print(PN, NAME, "volume %.1f" % s.Volume(), "valid", s.isValid(), "solids", len(s.Solids()))
