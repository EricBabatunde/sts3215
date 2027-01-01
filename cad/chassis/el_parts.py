"""EL-xx ELECTRONICS PLACEHOLDERS: space and mass only, one valid solid each (brief 5.3). No circuit, no wiring.

PART FRAME (all boards): board in the XZ plane, components up +Y, origin at the centre of the board's underside (or of the
body's base); X = long side. electronics.py places them.

Tags: [datasheet] the maker's or a shop's listing, URL given; [assumed] no published value: the envelope is about 20 %
over the nearest known one. Most makers' hosts are closed to this session, so these values were read from SEARCH RESULTS,
PAGE NOT OPENED, unless the line says "page read". Confirm against the real part before any print (blueprint P10).

PN     item                     size mm                         mass g    source
EL-01  Raspberry Pi 5 + Active  Pi 85 x 56 x 17 [datasheet]     53        element14 "Pi 5 technical specifications and mechanical drawings"
       Cooler + AI HAT+         (holes 58 x 49, dia 2.7)                   community.element14.com/products/raspberry-pi/b/blog/posts/raspberry-pi-5-technical-specifications-and-mechanical-drawings
                                                                           mass: conrad.com item 3369842 (Pi 5 16 GB, 0.053 kg); Raspberry Pi gives none
                                cooler 63.5 x 42.5 x 13.7       30        sharvielectronics.com/product/official-raspberry-pi-5-active-cooler/
                                HAT+ 65 x 56.5 x 5.5, on 16 mm  34        newegg.com/p/3D0-002E-000Z3 (size); waveshare.com/raspberry-pi-ai-hat-plus.htm (0.034 kg)
                                spacers
EL-02  ESP32-S3-DevKitC-1       62.74 x 25.4 [datasheet]        12 [assumed]   dl.espressif.com/dl/PCB_ESP32-S3-DevKitC-1_V1_20210312CB.pdf
                                height 17 [assumed], with pins             (no mounting holes: cradle on CH-13)
EL-03  Bus Servo Adapter (A)    42 x 33 [datasheet], holes 2.5  16        docs.waveshare.com/Bus_Servo_Adapter_A (page read); mass waveshare.com/bus-servo-adapter-a.htm
                                height 15.5 [assumed]
EL-04  buck converter 5 V 5 A   17.8 x 20.3 x 8.9 [datasheet]   3.0       pololu.com/product/2851/specs (D24V50F5, 6 to 38 V in); reference part, not in the bill
EL-05  BNO085 breakout          25.6 x 22.7 x 4.6 [datasheet]   2.5       adafruit.com/products/4754
EL-06  MLX90640 breakout, 55deg 25.7 x 17.7 x 16.0 [datasheet]  3.5       adafruit.com/product/4407; 55 x 35 deg: Adafruit guide (page read, core-electronics.com.au copy)
EL-07  Pi Camera Module 3       25 x 24 x 11.5 [datasheet]      4         elektor.com, element14 doc 27955; 66 x 41 deg: product brief
EL-08  US-100                   45 x 20 x 15 [datasheet]        9         core-electronics.com.au (ADA4019), forum.digikey.com/t/us-100-ultrasonic-sensor-from-adafruit/44562 (depth)
EL-09  MAX31856 breakout        25 x 22 x 3 [datasheet]         3.5       adafruit.com/products/3263; + 10 high screw terminal [assumed]
EL-10  ZE07-CO                  25.4 x 22.4 x 18.3 [datasheet]  10 [assumed]   winsen-sensor.com/product/ze07-co.html
EL-11  INA226 module            31 x 24 x 12 [assumed]          4 [assumed]    20 % over Adafruit's INA228 board of the same kind, 25.8 x 20.2 x 10.1, 3.3 g: core-electronics.com.au (ADA5832)
EL-12  voltage sensor 0-25 V    30 x 21 x 12 [datasheet]        12.4 (gross)   core-electronics.com.au/catalog/product/view/sku/DFR0051; mass tme.eu (DFR0051)
EL-13  bulk capacitor 2200 uF   dia 16 x 20 [datasheet]         8 [assumed]    uk.rs-online.com/web/p/aluminium-capacitors/1084768 (Panasonic EEU-FR1E222S, 25 V); value is an example
EL-14  fuse holder, inline      26.5 x 21.5 x 17 [assumed]      15 [assumed]   20 % over the callouts (22, 18, 14) of Littelfuse 0FHM0002ZXJ, 30 A 32 V: dtsheet.com/doc/1453932/datasheet
EL-15  master switch            bezel 45.97 x 24.51,            30 [assumed]   littelfuse.com/products/switches/rocker-switches/58312 (25 A at 12 V DC, panel 2.4 to 4.7 thick)
       (emergency stop)         cut-out 36.83 x 21.08 [datasheet]; 36 deep, rocker 7 proud [assumed]
EL-16  fan 40 mm                40 x 40 x 11, holes 32 x 32     15        noctua.at/products/nf-a4x10-5v/specifications (11 without pads)
EL-17  XT60 pair, mated         15.7 x 8.1 [datasheet], 41 long [assumed]  7.5   ifuturetech.org/product/amass-xt60h-female-connector-with-housing/ (21.0 long, 3.6 g each half); hobbyking.com xt60 (3.1 to 3.8 g)
EL-18  RPLIDAR C1               55.6 x 55.6 x 41.3 [datasheet]  110       slamtec.com/en/C1/Spec; holes 4 x M2.5, at most 4 deep: Slamtec datasheet v1.1;
                                43 x 43 pattern, scan plane 29.8 above the base: two community projects that quote the datasheet drawing [assumed until the drawing is read]
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from lib.common import box as _b, cyl

bx = lambda l, w, y0, y1, x=0.0, z=0.0: _b(x - l / 2, x + l / 2, y0, y1, z - w / 2, z + w / 2)   # l along X, w along Z
cy = lambda d, y0, y1, x=0.0, z=0.0: cyl(d, (x, y0, z), (0, 1, 0), y1 - y0)
PCB = 1.6

# ---- Pi stack numbers the layout needs -------------------------------------------------------------------------
PI_HOLES = [(-39.0, -24.5), (-39.0, 24.5), (19.0, -24.5), (19.0, 24.5)]     # X, Z from the board centre; USB end at +X
PI_TOP = PCB + 16.0 + 5.5                                                     # 23.1
LIDAR_HOLE, LIDAR_SCAN, LIDAR_H = 21.5, 29.8, 41.3


def fuse(*s):
    r = s[0].fuse(*s[1:]).clean()
    return r.Solids()[0] if r.ShapeType() != "Solid" and len(r.Solids()) == 1 else r


def drill(s, pts, d, y0=-1.0, y1=3.0):
    for x, z in pts:
        s = s.cut(cy(d, y0, y1, x, z))
    return s


def pi_stack():
    s = fuse(bx(85, 56, 0, PCB), bx(21.5, 53, PCB - 0.01, 17.6, 34.25),       # USB and Ethernet block, 2.5 over the end
             bx(63.5, 42.5, PCB - 0.01, PCB + 13.7, -9.5, 2.0),               # Active Cooler
             bx(51, 5, PCB - 0.01, PCB + 16.01, -10.0, -24.5),                # GPIO stacking header
             bx(65, 56.5, PCB + 16.0, PI_TOP, -10.0))                         # AI HAT+, flush with the SD-card end
    return drill(s, PI_HOLES, 2.7)


def board(l, w, blocks, holes=(), d=2.5, t=PCB):
    return lambda: drill(fuse(bx(l, w, 0, t), *[bx(a, b, t - 0.01, h, x, z) for a, b, h, x, z in blocks]), holes, d)


def esp32():                        # upside down on its cradle: module at the bottom, pins up; Y 0 = lowest face
    return fuse(bx(25.5, 18, 0, 3.41, -15.0), bx(9, 20, 0, 3.41, 26.9), bx(62.74, 25.4, 3.4, 5.0),
                bx(56, 2.5, 4.99, 17.0, 0, 11.4), bx(56, 2.5, 4.99, 17.0, 0, -11.4))


def camera():
    return fuse(bx(24, 25, 0, 1.0), bx(8.5, 8.5, 0.99, 11.5, -1.5))


def mlx():
    return fuse(bx(17.7, 25.7, 0, PCB), cy(9.5, PCB - 0.01, 16.0))


def us100():
    return fuse(bx(20, 45, 0, PCB), cy(16, PCB - 0.01, 15.0, 0, 13.0), cy(16, PCB - 0.01, 15.0, 0, -13.0))


def ze07():
    return fuse(bx(22.4, 25.4, 0, PCB), cy(20, PCB - 0.01, 18.3))


def capacitor():                    # lying, axis along X, on the plate
    return cyl(16, (-10, 8, 0), (1, 0, 0), 20)


def switch():                       # Y 0 = underside of the bezel (on the panel); body goes down through the cut-out
    return fuse(bx(24.51, 45.97, 0, 2.5), bx(21.0, 36.7, -36.0, 0.01), bx(18, 30, 2.49, 7.0))


def fan():                          # axis along Y, 11 thick
    s = bx(40, 40, 0, 11).cut(cy(38, -1, 12)).fuse(cy(17, 0, 11), _b(-20, 20, 0, 3, -1.5, 1.5)).clean()
    for x in (16, -16):
        for z in (16, -16):
            s = s.cut(cy(3.4, -1, 12, x, z))
    return s.Solids()[0]


def lidar():
    s = cq.Workplane("XZ").rect(55.6, 55.6).extrude(-20.0).edges("|Y").fillet(8.0).val()
    s = fuse(s, cy(54.0, 19.99, LIDAR_H))
    return drill(s, [(a * LIDAR_HOLE, b * LIDAR_HOLE) for a in (1, -1) for b in (1, -1)], 2.5, -1.0, 4.0)


class Part:
    def __init__(self, pn, name, mat, mass, fn):
        self.PN, self.NAME, self.MAT, self.MASS_G, self._fn, self._s = pn, name, mat, mass, fn, None

    def build(self):
        if self._s is None:
            s = self._fn()
            self._s = s.Solids()[0] if s.ShapeType() != "Solid" else s
        return self._s


_h = lambda a, b: [(sx * a, sz * b) for sx in (1, -1) for sz in (1, -1)]
PI = Part("EL-01", "PI5_AIHAT_COOLER", "pcb_green", 53.0 + 30.0 + 34.0, pi_stack)
ESP32 = Part("EL-02", "ESP32_S3_DEVKITC", "pcb_green", 12.0, esp32)
ADAPTER = Part("EL-03", "BUS_SERVO_ADAPTER_A", "pcb_green", 16.0, board(42, 33, [(36, 20, 15.5, 0, 0)], _h(18.5, 14.0)))
BUCK = Part("EL-04", "BUCK_5V_5A", "pcb_green", 3.0, board(20.3, 17.8, [(16, 13, 8.9, 0, 0)]))
BNO085 = Part("EL-05", "IMU_BNO085", "pcb_green", 2.5, board(25.6, 22.7, [(18, 12, 4.6, 0, 0)]))
MLX90640 = Part("EL-06", "THERMAL_MLX90640", "pcb_green", 3.5, mlx)
CAMERA = Part("EL-07", "PI_CAMERA_3", "pcb_green", 4.0, camera)
US100 = Part("EL-08", "ULTRASONIC_US100", "pcb_green", 9.0, us100)
MAX31856 = Part("EL-09", "THERMOCOUPLE_MAX31856", "pcb_green", 3.5, board(25, 22, [(8, 11, 11.5, 8, 0), (12, 14, 3.0, -4, 0)]))
ZE07 = Part("EL-10", "SMOKE_CO_ZE07", "pcb_green", 10.0, ze07)
INA226 = Part("EL-11", "POWER_MONITOR_INA226", "pcb_green", 4.0, board(31, 24, [(10, 18, 12.0, 10, 0)]))
VSENSE = Part("EL-12", "VOLTAGE_SENSOR", "pcb_green", 12.4, board(30, 21, [(9, 16, 12.0, 9, 0)]))
CAP = Part("EL-13", "BULK_CAPACITOR", "steel", 8.0, capacitor)
FUSE = Part("EL-14", "FUSE_HOLDER", "connector", 15.0, lambda: bx(26.5, 21.5, 0, 17))
SWITCH = Part("EL-15", "MASTER_SWITCH", "steel_black", 30.0, switch)
FAN = Part("EL-16", "FAN_40", "cover_plastic", 15.0, fan)
XT60 = Part("EL-17", "XT60_PAIR", "brass", 7.5, lambda: bx(41, 15.7, 0, 8.1))
LIDAR = Part("EL-18", "RPLIDAR_C1", "case_plastic", 110.0, lidar)
ALL = [PI, ESP32, ADAPTER, BUCK, BNO085, MLX90640, CAMERA, US100, MAX31856, ZE07, INA226, VSENSE, CAP, FUSE, SWITCH, FAN, XT60, LIDAR]

if __name__ == "__main__":
    for p in ALL:
        s = p.build(); b = s.BoundingBox()
        print(f"{p.PN} {p.NAME:24s} {b.xlen:6.2f} x {b.ylen:6.2f} x {b.zlen:6.2f} {p.MASS_G:6.1f} g", s.isValid(), len(s.Solids()))
    print("total one of each", sum(p.MASS_G for p in ALL))
