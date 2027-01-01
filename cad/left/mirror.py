"""The left front limb as the mirror of the right one, built from real parts wherever a part allows it.

LEFT LIMB FRAME: the right limb frame mirrored through the vertical plane of the roll axis, z -> 20 - z.
  X forward, Y up, as before; the roll axis stays at (Y 9.75, Z 10.0), the leg plane moves to Z -31.00
  (right: +51.00), so "outboard" is -Z. Eric's SolidWorks frame for the left (origin on the left roll axis,
  same axis directions) = left limb frame - (0, 9.75, 10): leg plane Z -41.00, H at (94.05, 18.00, -23.10).
  In the robot the two roll axes are 106.0 apart; this frame is only the left limb's own.

WHICH PARTS (symmetry measured by cad/left/build_left.py --stage sym, xor volume of part and its mirror):
  new left-hand parts (no plane of symmetry): LG-01L knee crank, LG-03L rocker, LG-05L femur, LG-06L tibia.
  the right part, turned: LG-02 short link, LG-04 / LG-04B long links (symmetric about the plane through
    their pins, so the left one is the right one turned over), LG-07 hip spacer (planes through H),
    LG-08 foot, FeatureWorks and print versions (the plane x = F_x), LG-09 retainer (its mid plane),
    MH-01 hub (its mid plane across the two kits: the left hub is the right one turned 180 deg about the
    roll axis), MK-02 kit (its mid plane), RM-01 roll mount (its mid plane between the discs), and all
    bought parts (screws, nuts, washers, inserts, bearings, bushings, sleeves).
  the servo is a bought part and is NOT symmetric (connectors, case details, xor up to 38 mm3 per body):
    each kitted servo is placed with the proper rotation that carries its kit onto the mirrored kit, and
    the checks are rerun on that real geometry.

For every placed body the left placement is  M * P * S,  P = the right placement, M = the frame mirror and
S = a mirror plane of the part itself (S maps the part onto itself), so M * P * S is a proper rotation.
"""
import functools, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
import cadquery as cq
from OCP.gp import gp_Trsf
from leg import leg_interface as L
from leg.leg_common import PIN

Z_MIRROR = 10.0                                    # mirror plane z = 10 (limb frame): the roll axis plane
LH_PNS = ("LG-01", "LG-03", "LG-05", "LG-06")      # parts that need a left-hand version


# ---- 4x4 helpers -------------------------------------------------------------------------------------
def mat(loc):
    t = loc.wrapped.Transformation()
    m = np.eye(4)
    for r in range(3):
        for c in range(4):
            m[r, c] = t.Value(r + 1, c + 1)
    return m


def loc(m):
    assert abs(np.linalg.det(m[:3, :3]) - 1.0) < 1e-9, "not a proper rotation"
    t = gp_Trsf()
    t.SetValues(*[float(m[r, c]) for r in range(3) for c in range(4)])
    return cq.Location(t)


def mirror_mat(normal, point):
    n = np.asarray(normal, float) / np.linalg.norm(normal)
    m = np.eye(4)
    m[:3, :3] -= 2 * np.outer(n, n)
    m[:3, 3] = 2 * np.dot(n, point) * n
    return m


M_FRAME = mirror_mat((0, 0, 1), (0, 0, Z_MIRROR))


def mirror_shape(s, normal=(0, 0, 1), point=(0, 0, Z_MIRROR)):
    return s.mirror(cq.Vector(*normal), cq.Vector(*point))


def xor(a, b):
    return a.Volume() + b.Volume() - 2 * a.intersect(b).Volume()


# ---- left-hand printed parts ---------------------------------------------------------------------------
class LeftPart:
    """mirror of a right leg part through z = 10; same pins in plan, Z extents mirrored."""

    def __init__(self, m):
        self.right = m
        self.PN, self.NAME, self.MAT = m.PN + "L", m.NAME + "_LEFT", m.MAT
        self.PINS_USED = m.PINS_USED
        self.Z_EXT = (2 * Z_MIRROR - m.Z_EXT[1], 2 * Z_MIRROR - m.Z_EXT[0])
        self.__doc__ = f"{self.PN} {self.NAME}: mirror of {m.PN} {m.NAME} through z = {Z_MIRROR} (left limb frame)."

    @functools.lru_cache(None)
    def build(self):
        s = mirror_shape(self.right.build())
        s = s if isinstance(s, cq.Solid) else cq.Solid(s.wrapped) if s.ShapeType() == "Solid" else s.Solids()[0]
        return s


def left_parts():
    from leg import lg01_knee_crank as a, lg03_rocker as b, lg05_femur as c, lg06_tibia as d
    return [LeftPart(m) for m in (a, b, c, d)]


@functools.lru_cache(None)
def _left_of():
    return {p.right.PN: p for p in left_parts()}


# ---- each part's own mirror plane (in the frame it is built in) ---------------------------------------
def own_plane(mod, s0):
    """a mirror plane (normal, point) that maps the built part s0 onto itself, or None."""
    pn = getattr(mod, "PN", "")
    if pn in ("LG-02", "LG-04", "LG-04B"):                       # through the two pins, parallel to Z
        a, c = [L.PINS[p] for p in mod.PINS_USED[:2]]
        return (-(c[1] - a[1]), c[0] - a[0], 0.0), (a[0], a[1], 0.0)
    if pn == "LG-07":
        return (0.0, 1.0, 0.0), (PIN["H"][0], PIN["H"][1], 0.0)
    if pn == "LG-08":
        return (1.0, 0.0, 0.0), (PIN["F"][0], 0.0, 0.0)
    if pn in ("MH-01", "BR-01", "MK-02"):                         # hub frame / servo frame mid planes
        return ((1.0, 0.0, 0.0) if pn != "MK-02" else (0.0, 0.0, 1.0)), (0.0, 0.0, 0.0)
    if pn == "RM-01":
        return (1.0, 0.0, 0.0), (0.0, 0.0, 0.0)
    b = s0.BoundingBox()                                         # hardware: a plane through its own axis
    c = ((b.xmin + b.xmax) / 2, (b.ymin + b.ymax) / 2, (b.zmin + b.zmax) / 2)
    for n in ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)):
        if xor_cached(mod, s0, n, c) < 1e-3:
            return n, c
    return None


_XOR = {}


def xor_cached(mod, s0, n, c):
    k = (getattr(mod, "PN", id(mod)), n)
    if k not in _XOR:
        _XOR[k] = xor(s0, mirror_shape(s0, n, c))
    return _XOR[k]


def left_location(p_loc, mod, s0):
    """proper placement of the real part s0 on the left: M * P * S."""
    plane = own_plane(mod, s0)
    if plane is None:
        raise ValueError(f"{getattr(mod, 'PN', mod)} has no plane of symmetry: it needs a left-hand part")
    return loc(M_FRAME @ mat(p_loc) @ mirror_mat(*plane))


SERVO_MIRROR = mirror_mat((0, 0, 1), (0, 0, 0))                  # servo frame z = 0: the kit's mid plane


def left_kit_location(p_loc):
    """kitted servo (servo frame) -> left limb frame, carrying the kit onto the mirror of the right kit."""
    return loc(M_FRAME @ mat(p_loc) @ SERVO_MIRROR)
