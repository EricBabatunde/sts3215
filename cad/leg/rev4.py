"""The old rev4 leg bodies (cad/reference_24dec/rev4 limb assembly.STEP), for comparison only.

body(i) -> cq.Shape in the STEP's own START_FOOT pose; on_pins(i, part) -> the same body moved rigidly so
that its own pin pair lies on the new pins (first pin exact, second pin in direction)."""
import functools, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from leg import leg_interface as L

STEP = os.path.join(L.ROOT, "cad", "reference_24dec", "rev4 limb assembly.STEP")
PINS4 = dict(H=(95.150, 24.250), C=(115.150, -4.750), A=(147.290, 9.107), Q=(129.296, 50.353),
             P=(62.241, 51.895), B=(-0.044, -63.351), K=(28.238, -87.208), F=(122.237, -188.430))  # [measured]


@functools.lru_cache(None)
def _bodies():
    from measure.inspect_step import load_bodies
    return load_bodies(STEP)


def body(i):
    return cq.Shape.cast(_bodies()[i][1])


def pin_motion(a, b):
    """rev4 pose -> new reference pose, pin a onto pin a, a->b direction onto a->b direction."""
    p0, p1, q0, q1 = PINS4[a], PINS4[b], L.PINS[a], L.PINS[b]
    d = math.degrees(math.atan2(q1[1] - q0[1], q1[0] - q0[0]) - math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
    return cq.Location(cq.Vector(q0[0], q0[1], L.DZ)) * cq.Location(cq.Vector(), cq.Vector(0, 0, 1), d) \
        * cq.Location(cq.Vector(-p0[0], -p0[1], 0)), d


def on_pins(idx, part):
    a, b = L.PART_PINS[part]
    T, _ = pin_motion(a, b)
    s = [body(i).moved(T) for i in (idx if isinstance(idx, (tuple, list)) else (idx,))]
    return s[0] if len(s) == 1 else cq.Compound.makeCompound(s)
