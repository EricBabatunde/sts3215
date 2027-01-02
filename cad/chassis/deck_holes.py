"""Holes for the electronics in CH-02 TOP_HALF: written by the electronics layout, cut by the frame.

(X, Z, diameter) in the robot frame, for the whole deck. TOP_HALF is one part used twice, so each half gets the holes of
both: the frame maps rear points with robot_interface.half_xz. Two holes must coincide or stay 6 mm apart after that
mapping, 5 mm off the edges of ribs, and clear of LAP_BOLTS_TOP, STAND_BOLTS and TAB_HOLES by 7 mm (checked below).
"""
import itertools, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from chassis import robot_interface as R

HOLES = [(x, z, 2.9) for x in (18.5, -39.5) for z in (11.5, -37.5)]                                      # EL-01 Pi standoffs, M2.5
HOLES += [(x, z, R.M3_CLEAR_D) for x, z in ((-61.5, 21.0), (-24.5, 21.0), (-24.5, -21.0), (24.5, -21.0), (61.5, -21.0))]   # CH-13 posts
HOLES += [(x, z, R.M3_CLEAR_D) for x, z in ((-36.0, 22.5), (40.0, 22.5))]                                # CH-14 bosses


def half_holes():
    """the union on the FRONT half, duplicates merged."""
    out = []
    for x, z, d in HOLES:
        p = (*R.half_xz(x, z), d)
        if not any(math.dist(p[:2], q[:2]) < 1e-6 for q in out):
            out.append(p)
    return out


def check():
    h, bad = half_holes(), []
    for a, b in itertools.combinations(h, 2):
        if math.dist(a[:2], b[:2]) < 6.0:
            bad.append((a, b))
    for a in h:
        for n, pts in (("lap", R.LAP_BOLTS_TOP), ("stand", R.STAND_BOLTS), ("tab", R.TAB_HOLES)):
            for p in pts:
                if math.dist(a[:2], R.half_xz(*p)) < 7.0:
                    bad.append((a, n, p))
    return bad


if __name__ == "__main__":
    b = check(); print("ok" if not b else b); sys.exit(bool(b))
