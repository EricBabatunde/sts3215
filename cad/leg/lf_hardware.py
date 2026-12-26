"""Leg hardware: LF-xx fasteners and sleeves, LB-01 bushing, BR-02 / BR-03 bearings (simple envelopes).

Each class: PN, NAME, MAT, build() (axis on +Z at the origin, lower face or bearing face at Z 0 as noted).
Threads are cosmetic: shanks at nominal 3.0, nut bores 3.0, as in the kit.
Sizes: ISO 7380-1, ISO 7046, ISO 7089, ISO 4032, SKF 623 and 61705 [datasheet, from leg_interface]; rev4
bushing and insert [measured]. Bearings are one solid annulus each, as BR-01; catalogue masses are in MASS_G.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from leg import leg_interface as L
from leg.leg_common import cylz, conez, hexz, SLEEVE_OD, SLEEVE_ID, WASHER_ID, WASHER_OD, WASHER_T

O0 = (0.0, 0.0)
RHO = {"steel": 7.85e-3, "steel_black": 7.85e-3, "brass": 8.4e-3}      # g/mm3 [assumed]
# catalogue masses, g [datasheet]: skf.com product pages, "product net weight" 0.0015 kg for 623 and 0.0079 kg
# for W 61705 (stainless; no page found for the plain 61705, same 25 x 32 x 4 size). The 623-2Z shields are
# not in the 623 figure.
MASS_G = {"BR-02": 1.5, "BR-03": 7.9}


def mass_g(cls, shape):
    return MASS_G.get(cls.PN) or shape.Volume() * RHO[cls.MAT]


def _button(length):
    """ISO 7380-1 M3: head on Z 0..1.65 (bearing face Z 0), shank down to -length, 2.0 AF socket."""
    d, k = L.M3["head_iso7380"]
    s = cylz(d, O0, 0, 0.55).fuse(conez(d, 3.2, O0, 0.55, k)).fuse(cylz(3.0, O0, -length, 0.2)).clean()
    return s.cut(hexz(2.0, O0, k - 1.04, k + 1))


class ScrewPin:
    PN, NAME, MAT = "LF-01", "SCREW_M3x16_ISO7380", "steel_black"
    build = staticmethod(lambda: _button(16.0))


class ScrewCrank:
    PN, NAME, MAT = "LF-02", "SCREW_M3x8_ISO7380", "steel_black"
    build = staticmethod(lambda: _button(8.0))


class ScrewHip:
    PN, NAME, MAT = "LF-03", "SCREW_M3x20_ISO7380", "steel_black"
    build = staticmethod(lambda: _button(20.0))


class ScrewKnee:
    """ISO 7046 M3x30: top of head at Z 0, total length 30 downward; dk 5.5, 0.40 rim, 90 deg cone."""
    PN, NAME, MAT = "LF-04", "SCREW_M3x30_ISO7046", "steel_black"
    DK, RIM = 5.5, 0.40

    @staticmethod
    def build():
        c = ScrewKnee
        s = cylz(c.DK, O0, -c.RIM, 0).fuse(conez(3.0, c.DK, O0, -c.RIM - (c.DK - 3.0) / 2, -c.RIM))
        return s.fuse(cylz(3.0, O0, -30.0, -c.RIM - 0.5)).clean()


class Washer:
    PN, NAME, MAT = "LF-05", "WASHER_M3_ISO7089", "steel"
    build = staticmethod(lambda: cylz(WASHER_OD, O0, 0, WASHER_T).cut(cylz(WASHER_ID, O0, -1, 2)))


class Nut:
    """ISO 4032 M3: Z 0..2.4, one corner along +X."""
    PN, NAME, MAT = "LF-06", "NUT_M3_ISO4032", "steel"
    build = staticmethod(lambda: hexz(L.M3["nut_af"], O0, 0, L.M3["nut_t"]).cut(cylz(3.0, O0, -1, 4)))


class Sleeve:
    """spacer from the top of a 623ZZ (45.40) to the washer (51.70): 6.30 long."""
    PN, NAME, MAT = "LF-07", "SPACER_5x3.2", "steel"
    H = round(L.Z_CAP_UNDER - (L.NEW_STACK["links"][0] + L.BEARINGS["623ZZ"]["B"]), 3)
    build = staticmethod(lambda: cylz(SLEEVE_OD, O0, 0, Sleeve.H).cut(cylz(SLEEVE_ID, O0, -1, 20)))


class Insert:
    """M3 x 4 threaded insert, OD 4.2 (rev4 body 20), for the foot; envelope annulus."""
    PN, NAME, MAT = "LF-08", "INSERT_M3x4", "brass"
    build = staticmethod(lambda: cylz(4.2, O0, 0, 4.0).cut(cylz(3.0, O0, -1, 5)))


class Bushing:
    PN, NAME, MAT = "LB-01", "BUSHING_5x3x10", "brass"

    @staticmethod
    def build():
        b = L.BUSHING
        return cylz(b["od"], O0, 0, b["length"]).cut(cylz(b["id"], O0, -1, b["length"] + 1))


def _bearing(key, c):
    b = L.BEARINGS[key]
    ri, ro, h = b["d"] / 2, b["D"] / 2, b["B"]
    pts = [(ri + c, 0), (ro - c, 0), (ro, c), (ro, h - c), (ro - c, h), (ri + c, h), (ri, h - c), (ri, c)]
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()


class Bearing623:
    PN, NAME, MAT = "BR-02", "BEARING_623ZZ", "steel"
    build = staticmethod(lambda: _bearing("623ZZ", 0.15))


class Bearing61705:
    PN, NAME, MAT = "BR-03", "BEARING_61705", "steel"
    build = staticmethod(lambda: _bearing("61705", 0.2))


ALL = [ScrewPin, ScrewCrank, ScrewHip, ScrewKnee, Washer, Nut, Sleeve, Insert, Bushing, Bearing623, Bearing61705]
