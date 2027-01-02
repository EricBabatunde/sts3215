"""Chassis fasteners and bought small hardware: M3 and M2.5 button head screws, hex nuts, standoffs. Simple envelopes.

Axis on +Z at the origin, as leg/lf_hardware.py: a screw's head stands on Z 0 (bearing face) and its shank goes down to
-length; a nut fills Z 0..t with one corner along +X; a standoff fills Z 0..length. Threads are cosmetic (shank at
nominal, nut bore at nominal). Place them with along().
Sizes: ISO 7380-1 (M3 dk 5.7 k 1.65; M2.5 dk 4.7 k 1.45 as ISO 7380 style, makers' lists), ISO 4032 (M3 5.5 x 2.4, M2.5 5.0 x 2.0)
[datasheet]. Steel 7.85 g/cm3 [assumed]; nylon standoffs 1.14 g/cm3 [assumed].
"""
import functools, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from leg.leg_common import cylz, conez, hexz

O0 = (0.0, 0.0)
SIZE = {"M3": dict(d=3.0, dk=5.7, k=1.65, sock=2.0, af=5.5, t=2.4), "M2.5": dict(d=2.5, dk=4.7, k=1.45, sock=1.5, af=5.0, t=2.0),
        "M2": dict(d=2.0, dk=3.8, k=1.2, sock=1.3, af=4.0, t=1.6)}
RHO = {"steel": 7.85e-3, "steel_black": 7.85e-3, "nylon": 1.14e-3}


class _Part:
    def __init__(self, pn, name, mat, fn, rho):
        self.PN, self.NAME, self.MAT, self._fn, self.RHO = pn, name, mat, fn, rho

    @functools.cached_property
    def _shape(self):
        return self._fn()

    def build(self):
        return self._shape


@functools.lru_cache(None)
def screw(length, m="M3"):
    """button head screw, e.g. screw(8) = M3x8."""
    z = SIZE[m]

    def f():
        s = cylz(z["dk"], O0, 0, z["k"] / 3).fuse(conez(z["dk"], 0.56 * z["dk"], O0, z["k"] / 3, z["k"]))
        s = s.fuse(cylz(z["d"], O0, -float(length), 0.2)).clean()
        return s.cut(hexz(z["sock"], O0, 0.4 * z["k"], z["k"] + 1))
    return _Part("CF-01", f"SCREW_{m.replace('.', 'P')}x{length:g}_BUTTON", "steel_black", f, RHO["steel"])


@functools.lru_cache(None)
def nut(m="M3"):
    z = SIZE[m]
    return _Part("CF-02", f"NUT_{m.replace('.', 'P')}", "steel",
                 lambda: hexz(z["af"], O0, 0, z["t"]).cut(cylz(z["d"], O0, -1, z["t"] + 1)), RHO["steel"])


@functools.lru_cache(None)
def standoff(length, m="M2.5", af=5.0):
    """female-female hex standoff, nylon; the bore is at the nominal screw size."""
    return _Part("CF-03", f"STANDOFF_{m.replace('.', 'P')}x{length:g}", "connector",
                 lambda: hexz(af, O0, 0, float(length)).cut(cylz(SIZE[m]["d"], O0, -1, length + 1)), RHO["nylon"])


def along(p, d, turn=0.0):
    """Location: origin to p, +Z to direction d (a screw then enters along -d). turn: deg about the axis."""
    x = (0.0, 0.0, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.0, 0.0)
    return cq.Location(cq.Plane(origin=p, xDir=x, normal=d)) * cq.Location(cq.Vector(), cq.Vector(0, 0, 1), turn)
