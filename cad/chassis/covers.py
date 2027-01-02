"""The covers CV-01 to CV-06 in their places, with every cover screw and nut (brief 5.4).

bodies() -> [(name, part, cq.Location part frame -> robot frame, "covers")]. Nuts sit in the pockets that the frame parts have for them.
Order on:  CV-05 (hook the lip under the rear edge of CH-12, swing the tongue down) -> CV-06 rear and front (from above) -> CV-03 and CV-04
(along X, M3x10 through CV-06 at the top, M3x8 below) -> CV-02 x2 (from below) -> CV-01 (from above, over the unplugged LiDAR). Off: reverse.
The battery tray CH-04 comes out without touching any of them, and CV-01 alone gives access to the electronics.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from chassis import robot_interface as R
from chassis import (cv01_top_cover as CV01, cv02_belly_pan as CV02, cv03_nose_cover as CV03, cv04_rear_cover as CV04,
                     cv05_estop_surround as CV05, cv06_shoulder_hood as CV06)
from chassis.fasteners import screw, nut, along
from chassis.cover_common import csk_part

UP, DOWN, NUT = (0, 1, 0), (0, -1, 0), nut()
CSK8, CSK16 = csk_part(8), csk_part(16)


def covers():
    L = [(f"{m.PN}_{m.NAME}", m, cq.Location()) for m in (CV01, CV03, CV04, CV05)]
    return L + [(f"{m.PN}_{m.NAME}-{t}", m, lc) for m in (CV02, CV06) for t, lc in R.FRONT_REAR]


def fasteners():
    """[(name, part, Location)]: nut points are the nut face nearest the head, as in frame.joints()."""
    J = [("TOP", CSK8, [((x, CV01.Y1, z), UP, (x, 65.0, z), 90) for x, z in R.STAND_COVER_BOLTS])]
    J.append(("BELLY", screw(8), [((x, CV02.Y_HEAD, z), DOWN, (x, R.BOT_Y[0] + 2.0, z), 90) for x, z in R.BELLY_BOLTS]))
    for s, tag in ((1, "NOSE"), (-1, "TAIL")):
        xb, seat = R.BULK_X[1], s * (R.BULK_X[0] + 2.6)
        J.append((tag + "_UP", screw(10), [((s * (xb + 4.0), y, z), (s, 0, 0), (seat, y, z), 90) for y, z in R.BULK_COVER[:2]]))
        J.append((tag + "_LOW", screw(8), [((s * (xb + 2.0), y, z), (s, 0, 0), (seat, y, z), 90) for y, z in R.BULK_COVER[2:]]))
    yi, xo = CV01.YI, CV01.XO
    J.append(("FAN_IN", CSK16, [((x, CV01.Y1, z), UP, (x, yi - 11.0, z), 90) for x, z in CV01.FAN_IN_SCREWS]))
    J.append(("FAN_OUT", CSK16, [((-xo, y, z), (-1, 0, 0), (-xo + 2.0 + 11.0, y, z), 90) for y, z in CV01.FAN_OUT_SCREWS]))
    out = []
    for name, sc, pts in J:
        for i, (p, d, n, turn) in enumerate(pts, 1):
            out.append((f"{sc.PN}_{sc.NAME}-{name}-{i}", sc, along(p, d)))
            out.append((f"{NUT.PN}_{NUT.NAME}-{name}-{i}", NUT, along(tuple(a - R.M3_NUT_T * b for a, b in zip(n, d)), d, turn)))
    return out


def bodies():
    return [(n, m, lc, "covers") for n, m, lc in covers() + fasteners()]


PARTS = [CV01, CV02, CV03, CV04, CV05, CV06, CSK8, CSK16]           # the other fasteners are exported with the frame

if __name__ == "__main__":
    t = 0.0
    for n, m, lc in covers():
        s = m.build().moved(lc); g = s.Volume() * 1.24e-3; c = s.Center(); t += g
        print(f"{n:28s} {g:6.1f} g   centre X {c.x:7.1f} Y {c.y:6.1f} Z {c.z:5.1f}")
    f = sum(m.build().Volume() * m.RHO for _, m, _ in fasteners())
    print(f"covers {t:.1f} g, fasteners {f:.1f} g")
