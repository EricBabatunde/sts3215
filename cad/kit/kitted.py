"""A kitted STS3215: servo assembly + MK-02 mount + 8 x MK-03 M2 screws (+ optionally 4 x M3 bolts and nuts).

build_kitted(bolts=True, nuts=True) -> (cq.Assembly "KITTED_STS3215", placed)
  placed = [(name, shape_in_servo_frame, module_or_class)], for interference checks.
place_shapes(placed, loc) -> same list moved by a cq.Location (to put a kitted servo into a hub / mount).
Nuts belong to the hub / mount they are captive in, but are included here (nuts=True) so a hub or mount
script gets them at the right place: kit frame NUT_Y0..NUT_Y1 under each ear hole.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from lib.common import color
from assy.build_assembly import build as build_servo
from kit import mk02_fit_test_cradle as mk02, mk03_screw_m2_self_tap as mk03
from kit.mk04_m3_fasteners import Bolt, Nut

_CACHE = {}


def _shape(m):
    key = getattr(m, "PN", id(m))
    if key not in _CACHE:
        _CACHE[key] = m.build()
    return _CACHE[key]


def build_kitted(bolts=True, nuts=True, name="KITTED_STS3215"):
    servo_assy, servo_placed = build_servo()
    assy = cq.Assembly(name=name)
    assy.add(servo_assy, name="ST3215_SERVO")
    placed = list(servo_placed)
    items = [(mk02, [cq.Location()]), (mk03, mk03.instances())]
    if bolts:
        items.append((Bolt, Bolt.instances()))
    if nuts:
        items.append((Nut, Nut.instances()))
    for m, inst in items:
        s = _shape(m)
        lb = f"{m.PN}_{m.NAME}"
        for i, t in enumerate(inst):
            loc = t if isinstance(t, cq.Location) else cq.Location(cq.Vector(*t))
            nm = lb if len(inst) == 1 else f"{lb}-{i + 1}"
            assy.add(s, name=nm, loc=loc, color=color(m.MAT))
            placed.append((nm, s.moved(loc), m))
    return assy, placed


def place_shapes(placed, loc, prefix=""):
    return [(prefix + n, s.moved(loc), m) for n, s, m in placed]
