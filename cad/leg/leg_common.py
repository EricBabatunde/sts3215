"""Shared feature helpers for the leg parts: pin seats, nut pockets, disc bolt pattern, outer-edge chamfers.

All numbers come from leg_interface (L). Values that leg_interface does not hold and that several parts share
are chosen here, tagged [Default], and listed in out/07_leg/LEG_LOG.md.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from leg import leg_interface as L

S = L.NEW_STACK
PIN = L.PINS
M3_CLEAR = L.M3["clear"]                 # 3.4
CH = 0.5                                 # edge chamfer (theme)
WALL_EYE = 2.5                           # eye wall round the bore (theme)
NUT_POCKET_AF = L.M3["nut_af"] + 0.2     # 5.7, as the mount kit's pockets                        [Default]
# ---- pin joints: one M3x16 ISO 7380-1 + ISO 7089 washer at A, Q, P and B ------------------------ [Default]
WASHER_OD, WASHER_ID, WASHER_T = 7.0, 3.2, 0.5       # ISO 7089 M3 [datasheet]
PIN_BOLT_L = 16.0
Z_PIN_HEAD = L.Z_CAP_UNDER + WASHER_T                # 52.20 head bearing face
Z_PIN_TIP = Z_PIN_HEAD - PIN_BOLT_L                  # 36.20 bolt tip (>= 35.40)
Z_NUT_TOP = 38.80                                    # nut seat in crank and rocker: nut 36.40..38.80, fully
                                                     # threaded, 2.30 of PLA + the pin boss above it
Z_NUT_TOP_LEVER = 39.50                              # nut seat in the thinner tibia lever: 1.60 + boss above
LINK_BORE_D = 6.0                                    # link bore above a 623ZZ (brief)
SLEEVE_OD, SLEEVE_ID = 5.0, 3.2                      # spacer sleeve LF-07
# ---- disc joints: heads in counterbores ---------------------------------------------------------- [Default]
Z_DISC_TIP = 30.70                                   # screw tip: 2.40 in the disc, 0.10 above its underside
CB_D = 6.6                                           # counterbore for an ISO 7380-1 M3 head (5.7), as rev4


def cylz(d, xy, z0, z1):
    return cq.Solid.makeCylinder(d / 2.0, z1 - z0, cq.Vector(xy[0], xy[1], z0), cq.Vector(0, 0, 1))


def conez(d0, d1, xy, z0, z1):
    return cq.Solid.makeCone(d0 / 2.0, d1 / 2.0, z1 - z0, cq.Vector(xy[0], xy[1], z0), cq.Vector(0, 0, 1))


def hexz(af, xy, z0, z1, corner_deg=0.0):
    """hexagonal prism; one corner points along corner_deg."""
    r = af / math.sqrt(3)
    pts = [cq.Vector(xy[0] + r * math.cos(math.radians(corner_deg + 60 * i)),
                     xy[1] + r * math.sin(math.radians(corner_deg + 60 * i)), z0) for i in range(6)]
    w = cq.Wire.makePolygon(pts, close=True)
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), cq.Vector(0, 0, z1 - z0))


def disc_points(axis):
    """the 4 tapped disc holes at the reference pose: +-X and +-Y from the axis on PCD 14."""
    r = L.DISC_PCD / 2
    x, y = PIN[axis]
    return [(x + r, y), (x, y + r), (x - r, y), (x, y - r)]


def pin_boss(pin, seat):
    """dia 5.0 boss from the link seat up to the clamped stack."""
    return cylz(L.PIN_BOSS_D, PIN[pin], seat - 0.5, L.PIN_BOSS_TOP)


def cut_pin(s, pin, underside, nut_top, corner_deg=0.0):
    """captive nut pocket from the underside, then the M3 clearance hole."""
    s = s.cut(hexz(NUT_POCKET_AF, PIN[pin], underside - 1.0, nut_top, corner_deg))
    return s.cut(cylz(M3_CLEAR, PIN[pin], underside - 1.0, L.PIN_BOSS_TOP + 1.0))


def edges_on(solid, wires, zs, tol=1e-4):
    """edges of `solid` that lie on one of the outline wires (compared in plan) at one of the heights zs."""
    flat = [w.translate(cq.Vector(0, 0, -w.Center().z)) for w in wires]
    out = []
    for e in solid.Edges():
        ps = [e.positionAt(t) for t in (0.0, 0.31, 0.5, 0.83, 1.0)]
        if not any(all(abs(p.z - z) < tol for p in ps) for z in zs):
            continue
        for w in flat:
            if all(w.distance(cq.Vertex.makeVertex(p.x, p.y, 0)) < tol for p in ps):
                out.append(e); break
    return out


def chamfer_edges(solid, wires, zs, c=CH):
    """0.5 x 45 chamfer on every outer edge (last feature)."""
    ed = edges_on(solid, wires, zs)
    assert ed, "no outline edges found"
    return solid.chamfer(c, None, ed)


def circle_wire(d, xy):
    return cq.Wire.makeCircle(d / 2.0, cq.Vector(xy[0], xy[1], 0), cq.Vector(0, 0, 1))
