"""ST-07 CONNECTOR_HOUSING - 3-pin wire-to-board header (x2 in the assembly), white PA.

Origin: world frame; numbers are VENDOR coordinates (lib.geom.V). Mouth faces -Y (cable side), flush
with the bottom-cover bay ceiling Y -22.60. This part is housing #1 (Z -9.84..0); housing #2 is the
same part moved +9.90 in Z (remodel STS3215_c.step places them so).

Build (FeatureWorks order):
  1  base extrude: 4.90 x 9.84 rectangle with a 1.5 x 45 polarising chamfer, Y -22.60 -> -16.60
  2  cut: mouth cavity 3.56 x 8.50, 4.0 deep, inner polarising chamfers 1.108 x 45 and 1.0 x 45, 2 key ribs
     (0.43 high, 0.70 base) on the -X wall at Z -3.6 / -6.0
  3  cut: 0.3 x 45 lead-ins on the two X walls at the mouth
  4  cut: lock windows through both Z walls (X 1.50 wide, from 1.0 above the mouth to the top;
     X 1.10 wide open to the mouth)
  5  cut: top step 0.67 x 1.0 on the +X side
  6  holes: 3 x dia 0.70 pin holes through the floor (pitch 2.40), line-to-line with ST-08
STATED: none (Waveshare shows two 3-pin ports at the cable end).
MEASURED (remodel STS3215_c.step body 3 'Spox Molex 3pin v1', remodel frame = vendor + (25.5, 9.6, 0)):
  envelope X 11.55..16.45, Y -12..-6, Z -9.84..0; walls 0.67; cavity X 12.22..15.78, Z -0.67..-9.17,
  depth 4.0; pin holes dia 0.67 at X 13.40, Z -2.4/-4.8/-7.2.
DEVIATIONS: F-08 housing moved 1.0 toward -Y vs the remodel so the mouth is flush with the vendor bay
  ceiling (remodel mouth sat 1.0 inside solid cover material); pin holes dia 0.70 (remodel 0.67) so the
  dia 0.70 pins fit line-to-line.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib.geom import V, ycyl
from lib.case import prism, poly, prism_xy, box_v

PN, NAME, MAT = "ST-07", "CONNECTOR_HOUSING", "connector"

DXR, DYR = -25.5, -10.6                 # remodel -> vendor (incl. the 1.0 shift, F-08)
Y_MOUTH, Y_TOP = -22.60, -16.60
Y_FLOOR = Y_MOUTH + 4.0
PITCH = 2.40
PINS_Z = [-2.4, -4.8, -7.2]
PIN_X = 13.40 + DXR
Z2_SHIFT = 9.90


def r(x):                               # remodel X -> vendor X
    return x + DXR


def build():
    x0, x1 = r(11.55), r(16.45)
    s = prism(poly([(x0, 0.0), (x1, 0.0), (x1, -9.84), (r(13.05), -9.84), (x0, -8.34)]), Y_MOUTH, Y_TOP)
    # mouth cavity with polarising chamfer and key ribs (CCW in X-Z)
    xa, xb = r(12.22), r(15.78)
    cav = poly([(r(13.22), -0.67), (xa, -1.67), (xa, -3.25), (r(12.65), -3.60), (xa, -3.95), (xa, -5.65), (r(12.65), -6.00),
                (xa, -6.35), (xa, -8.062), (r(13.328), -9.17), (xb, -9.17), (xb, -0.67)])
    s = s.cut(prism(cav, Y_MOUTH - 0.1, Y_FLOOR))
    # lead-ins 0.3 x 45 on the X walls
    for xw, sg in ((xa, -1), (xb, 1)):
        s = s.cut(prism_xy([(xw, Y_MOUTH + 0.3), (xw + sg * 0.3, Y_MOUTH), (xw + sg * 0.3, Y_MOUTH - 0.1),
                            (xw, Y_MOUTH - 0.1)], -9.17, -0.67))
    # lock windows through both Z walls
    for z0, z1 in ((-0.67 - 0.01, 0.01), (-9.85, -9.17 + 0.01)):
        s = s.cut(box_v(r(13.78), r(15.28), Y_MOUTH + 1.0, Y_TOP + 0.1, z0, z1))
        s = s.cut(box_v(r(14.18), r(15.28), Y_MOUTH - 0.1, Y_MOUTH + 1.0 + 0.01, z0, z1))
    # top step on +X side
    s = s.cut(box_v(xb, x1 + 0.1, Y_TOP - 1.0, Y_TOP + 0.1, -9.95, 0.1))
    for z in PINS_Z:
        s = s.cut(ycyl(0.70, Y_FLOOR - 0.1, Y_TOP + 0.1, V(PIN_X)[0], z))
    return s.clean()


def deliberate():
    return None, None


if __name__ == "__main__":
    s = build()
    print(PN, NAME, "volume %.3f" % s.Volume(), "valid", s.isValid(), "solids", len(s.Solids()))
