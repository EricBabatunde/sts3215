"""CV-05 ESTOP_SURROUND - red plate and guard ring round the master switch, which is the emergency stop for now (Eric, 1 Jan 2027) (PLA, x1).

ROBOT FRAME, its only place. STATED: red marking; lies on the panel of CH-12 (top Y 57.0, rear edge X -184.0, |Z| 29.0, 3.0 thick).
MEASURED: switch bezel X -180.3..-155.7, |Z| 23.0, rocker top Y 64.0.
CHOSEN [Default]: plate 1.8, ring to Y 62.0, so the rocker stands 2.0 proud: a flat hand still hits it, a brushing hose or finger less easily.
  No screws: a lip hooks under the rear edge of the panel, a tongue lies on the rear bulkhead under the hood CV-06, which locks it.

Features (build order): 1 plate with tongue; 2 guard ring; 3 rear skirt and lip; 4 opening; 5 0.5 x 45 chamfer on the ring.
PRINT: as placed needs support under the plate; better on its rear skirt (X -186.2 on the bed), ring and plate upright, no support.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from chassis.cover_common import *

PN, NAME, MAT = "CV-05", "ESTOP_SURROUND", "pla_red"
YP, T, YR = 57.0, 1.8, 62.0
XR, XS = -184.2, -186.2                                    # skirt
OPEN = (-181.5, -154.5, 24.2)
RING = (-184.0, -152.0, 26.6)


def build():
    pl = rounded([(XS, -28.8), (-150.9, -28.8), (-150.9, -23.5), (-143.2, -23.5), (-143.2, 23.5), (-150.9, 23.5), (-150.9, 28.8), (XS, 28.8)],
                 [2, 2, 1, 2, 2, 1, 2, 2])
    s = py(pl, YP, YP + T)
    ring = rect(RING[0], RING[1], -RING[2], RING[2], 3.0)
    s = s.fuse(py(ring, YP + 0.5, YR))
    s = s.fuse(block(XS, XR, 51.6, YP + T, -22.0, 22.0)).fuse(block(XS, -181.6, 51.6, 53.6, -22.0, 22.0))
    s = one(s).cut(py(rect(OPEN[0], OPEN[1], -OPEN[2], OPEN[2], 1.5), YP - 1, YR + 1))
    return chamfer_y(one(s), ring, (YR,))


if __name__ == "__main__":
    report(sys.modules[__name__])
