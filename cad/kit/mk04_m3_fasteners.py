"""MK-04 BOLT_M3x10_PAN and MK-05 NUT_M3 - kit-to-hub fasteners (4 of each per kit).

Bolt: ISO 7045-style pan head M3x10 (dk 5.6, k 2.35 modelled), shank at nominal 3.0 (threads cosmetic).
  Head bears on the ear top (Y 9.00), tip at Y -1.00.
Nut: ISO 4032 M3 hex, AF 5.5, t 2.4, bore 3.0 (line-to-line with the bolt), top face at Y 3.50
  (captive in the hub, 3.0 of hub material under the ear). Flats parallel to X.
Parts are built at kit ear hole #1 (interface.EAR_HOLES[0]); instances() gives all 4 (translations).
"""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from lib.geom import pan_screw, place, V, ycyl
from kit import interface as I


def _instances():
    x0, z0 = I.EAR_HOLES[0]
    return [(V(x)[0] - V(x0)[0], 0.0, z - z0) for x, z in I.EAR_HOLES]


class Bolt:
    PN, NAME, MAT = "MK-04", "BOLT_M3x10_PAN", "steel_black"

    @staticmethod
    def build():
        x, z = I.EAR_HOLES[0]
        return place(pan_screw(3.0, I.BOLT_L, I.BOLT_HEAD_D, I.BOLT_HEAD_K), (V(x)[0], I.EAR_Y1, z)).clean()

    instances = staticmethod(_instances)


class Nut:
    PN, NAME, MAT = "MK-05", "NUT_M3", "steel"

    @staticmethod
    def build():
        x, z = I.EAR_HOLES[0]
        r = I.NUT_AF / math.sqrt(3)                      # hex corner radius
        pts = [(r * math.cos(math.radians(30 + 60 * i)), r * math.sin(math.radians(30 + 60 * i))) for i in range(6)]
        w = cq.Wire.makePolygon([cq.Vector(V(x)[0] + a, I.NUT_Y0, z + b) for a, b in pts], close=True)
        hexp = cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(0, I.NUT_T, 0))
        return hexp.cut(ycyl(3.0, I.NUT_Y0 - 0.1, I.NUT_Y1 + 0.1, V(x)[0], z)).clean()

    instances = staticmethod(_instances)
