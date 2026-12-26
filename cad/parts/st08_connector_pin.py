"""ST-08 CONNECTOR_PIN - header contact pin, dia 0.70 (x6 in the assembly), brass/tin.

Origin: world frame, vendor coordinates; this part is pin #1 of housing #1 (X -12.10, Z -2.40).
Build: revolve (dia 0.70 shank, 0.15 x 45 chamfer at the mating tip).
Span Y -21.80 (tip, 0.80 above the mouth, as in the remodel: tip at remodel Y -11.2) to Y -16.60
(flush with the housing top).
MEASURED (remodel 'Spox Molex 3pin v002'): dia 0.70, Y -11.20..-2.50 (remodel), rounded ends.
DEVIATIONS: F-08 pin cut flush with the housing top: the remodel runs it 8.7 mm on into the case body,
  which is solid in the vendor model (no PCB modelled).
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib.geom import V, revolve_y
from parts.st07_connector_housing import PIN_X, Y_TOP

PN, NAME, MAT = "ST-08", "CONNECTOR_PIN", "brass"
Y_TIP = -21.80
Z0 = -2.40


def build():
    r, c = 0.35, 0.15
    prof = [(0, Y_TIP), (r - c, Y_TIP), (r, Y_TIP + c), (r, Y_TOP), (0, Y_TOP)]
    return revolve_y(prof, V(PIN_X)[0], Z0)


def deliberate():
    return None, None


if __name__ == "__main__":
    s = build()
    print(PN, NAME, "volume %.4f" % s.Volume(), "valid", s.isValid())
