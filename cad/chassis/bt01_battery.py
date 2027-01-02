"""BT-01 BATTERY_3S_5500 - placeholder for the reference pack, not yet bought (blueprint 5.7, B-P3-19).

STATED: Gens Ace 5500 mAh 3S 60C hard case, 138.5 x 46.9 x 38.8 mm [datasheet, from search results, pages not opened]:
  wheelspinmodels.co.uk/i/gens-ace-hard-case-gtech-lipo-3s-11.1v-5500mah-358025/ (138.5 x 46.9 x 38.8, 379 g);
  gensace.de (the maker's German shop): about 138 x 46 x 38, 379 g on the product page and 376 g on the 3S hard case page;
  mdron.pl/10360: 376 g. Used: 376 g (brief, robot_interface.PACK). 3 g of spread moves nothing.
ROBOT FRAME, on the tray at robot_interface.PACK_BOX. Plain box with R3 long edges; the leads leave the front end.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from lib.common import box
from chassis import robot_interface as R

PN, NAME, MAT, MASS_G = "BT-01", "BATTERY_3S_5500", "battery_blue", R.PACK["mass"]


def build():
    return cq.Workplane().add(box(*R.PACK_BOX)).edges("|X").fillet(3.0).val()


if __name__ == "__main__":
    s = build(); b = s.BoundingBox()
    print(PN, NAME, "valid", s.isValid(), f"{b.xlen:.1f} x {b.ylen:.1f} x {b.zlen:.1f}")
