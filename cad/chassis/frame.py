"""The chassis frame: CH-01 to CH-05 in their places, with every frame screw and nut (brief 5.1).

bodies() -> [(name, part, cq.Location part frame -> robot frame, "frame")]. Parts are modelled at their front or only place,
so their locations are the identity or the 180 deg turn about Y. Fasteners: M3 button heads (ISO 7380-1) into captive
ISO 4032 nuts; lengths and grip are in JOINTS. The nuts for the electronics and cover holes belong to those modules.
"""
import importlib, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from chassis import robot_interface as R
from chassis.fasteners import screw, nut, along

UP, DOWN = (0, 1, 0), (0, -1, 0)
NUT = nut()
HERE = os.path.dirname(os.path.abspath(__file__))
_P = [importlib.import_module("chassis." + n) for n in
      ("ch01_bottom_half", "ch02_top_half", "ch03_bulkhead", "ch04_battery_tray", "ch05_lidar_stand")
      if os.path.exists(os.path.join(HERE, n + ".py"))]
BY = {m.PN: m for m in _P}
NEED = {}


def joints():
    """[(joint, needs PN, screw, [(head bearing point, outward direction, nut point (its face nearest the head), corner turn)])]
    The nut lies on the far side of that point, seen from the head."""
    J = []
    T1, B0 = R.TOP_Y[1], R.BOT_Y[0]
    tab = R.TAB_NUT[0]
    # corner turn 0: nut corners along robot Z (X flats); 90: corners along X
    J.append(("TAB_TOP", "CH-02", screw(8), [((x, T1, z), UP, (x, R.TAB_TOP_Y - tab, z), 0) for x, z in R.TAB_HOLES]))
    J.append(("TAB_BOT", "CH-01", screw(10), [((x, B0, z), DOWN, (x, R.TAB_BOT_Y + tab, z), 0) for x, z in R.TAB_HOLES]))
    t = 2.0                                                       # tongue floor between lap face and nut
    J.append(("LAP_TOP", "CH-02", screw(10), [((x, T1, z), UP, (x, R.TAB_TOP_Y - t, z), 90) for x, z in R.LAP_BOLTS_TOP]))
    J.append(("LAP_BOT", "CH-01", screw(10), [((x, B0, z), DOWN, (x, R.TAB_BOT_Y + t, z), 90) for x, z in R.LAP_BOLTS_BOT]))
    for s, end in ((1, "FRONT"), (-1, "REAR")):
        X = R.BULK_X[1]
        for k, pn, pts in (("TOP", "CH-02", R.BULK_BOLTS_TOP), ("BOT", "CH-01", R.BULK_BOLTS_BOT)):
            J.append((f"BULK_{k}_{end}", "CH-03", screw(12), [((s * X, y, z), (s, 0, 0), (s * (R.BULK_X[0] - 3.0), y, z), 0) for y, z in pts]))
    ty = R.TRAY["y"][0]
    J.append(("TRAY", "CH-04", screw(8), [((x, ty, z), DOWN, (x, B0 + 2.0, z), 90) for x, z in R.TRAY_BOLTS]))
    J.append(("STAND", "CH-05", screw(8), [((x, T1 + 3.0, z), UP, (x, 18.6, z), 90) for x, z in R.STAND_BOLTS]))
    return [j for j in J if j[1] in BY]


def bodies():
    out = []
    for pn, m in BY.items():
        lab = f"{m.PN}_{m.NAME}"
        places = R.FRONT_REAR if pn in ("CH-01", "CH-02", "CH-03") else [("", cq.Location())]
        out += [(lab + (f"-{t}" if t else ""), m, lc, "frame") for t, lc in places]
    for name, _, sc, pts in joints():
        for i, (p, d, n, turn) in enumerate(pts):
            out.append((f"{sc.PN}_{sc.NAME}-{name}-{i + 1}", sc, along(p, d), "frame"))
            q = tuple(a - R.M3_NUT_T * b for a, b in zip(n, d))   # the nut fills Z 0..t of its own frame, toward the head
            out.append((f"{NUT.PN}_{NUT.NAME}-{name}-{i + 1}", NUT, along(q, d, turn), "frame"))
    return out


def _parts():
    used, out = set(), list(_P)
    for _, m, _, _ in bodies():
        if m.NAME not in used and m.PN.startswith("CF"):
            out.append(m)
        used.add(m.NAME)
    return out


PARTS = _parts()

if __name__ == "__main__":
    for j, pn, sc, pts in joints():
        print(f"{j:16s} {len(pts)} x {sc.NAME}")
    print("frame", round(sum(m.build().Volume() * (getattr(m, 'RHO', 1.24e-3)) for _, m, _, _ in bodies()), 1), "g with fasteners")
