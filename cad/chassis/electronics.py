"""Electronics, battery and their mounts in the robot (brief 5.2, 5.3): where every placeholder sits.

bodies() -> [(name, part, cq.Location part frame -> robot frame, kind)], kind "electronics", "battery" or "frame" (CH-11 to CH-14 and
their fasteners). KEEPOUTS: named boxes for plugs and cables, not bodies; check_keepouts() tests them against the whole robot.
Places [Default]; sources of sizes and masses in el_parts.py and bt01_battery.py.

  deck bay : Pi stack (microSD end rear, USB end front), power plate beside it, exhaust fan behind the Pi, intake fan under the cover roof
  core bay : CH-13 under the deck, over the battery: servo adapter, IMU on the centreline, capacitor, MAX31856, fuse holder, ESP32
  battery  : on the tray; its XT60 stands in front of it, inside the tray opening
  nose     : CH-11: camera and thermal camera side by side, ultrasonic, CO sensor;  tail: CH-12 with the master switch
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from chassis import robot_interface as R, el_parts as E, bt01_battery as BT
from chassis import ch11_sensor_bracket as CH11, ch12_switch_bracket as CH12, ch13_core_plate as CH13, ch14_power_plate as CH14
from chassis import deck_holes
from chassis.fasteners import screw, nut, standoff, along

UP, DOWN = (0, 1, 0), (0, -1, 0)
AX = dict(x=(1, 0, 0), y=(0, 1, 0), z=(0, 0, 1))


def at(x, y, z, *turns):
    """Location: turns ('y', 90), ... applied first to last, then the move."""
    lc = cq.Location(cq.Vector(x, y, z))
    for a, d in turns[::-1]:
        lc = lc * cq.Location(cq.Vector(), cq.Vector(*AX[a]), d)
    return lc


DECK, PLATE = R.TOP_Y[1], CH13.Y1                         # 20.75, -7.0
PI_AT = (-0.5, DECK + 6.0, -13.0)                         # board underside on 6.0 standoffs
FAN_OUT = (-71.15, DECK + 0.5 + 20.0, -12.0)              # rear face, flush with the inside of a cover wall at X -73.15..-71.15
FAN_IN = (32.0, 56.0, -12.0)                              # Y 56..67, top flush with the inside of the cover roof at Y 67
LIDAR_AT = (R.LIDAR_X, R.LIDAR_BASE_Y, 0.0)
SCAN_Y = R.LIDAR_BASE_Y + E.LIDAR_SCAN                    # 96.8
PROBE_PORT = (182.0, -38.0, 0.0)                          # thermocouple port in the nose cover, axis X
CAM_S = 14.0                                              # camera centres this far up the tilted panel


def _face(s, z):
    """a board on the tilted nose panel: its +Y (components) looks along the panel's normal, its X runs down the panel."""
    x, y = CH11.on_tilt(s)
    return at(x, y, z, ("z", -90 - CH11.TILT))


def placed():
    L = []
    e = lambda tag, p, lc: L.append((f"{p.PN}_{p.NAME}{tag}", p, lc, "electronics"))
    e("", E.PI, at(*PI_AT))
    yb = CH14.Y1
    e("", E.VSENSE, at(-41.0, yb, 28.5)); e("", E.INA226, at(-6.5, yb, 28.5))
    e("-1", E.BUCK, at(23.0, yb, 28.5)); e("-2", E.BUCK, at(47.0, yb, 28.5))
    e("-OUT", E.FAN, at(*FAN_OUT, ("z", -90))); e("-IN", E.FAN, at(*FAN_IN))
    e("", E.LIDAR, at(*LIDAR_AT))
    e("", E.ADAPTER, at(CH13.ADAPTER_C[0], PLATE + CH13.BOSS, CH13.ADAPTER_C[1], ("y", 90)))
    e("", E.BNO085, at(CH13.IMU_C[0], PLATE + 3.0, CH13.IMU_C[1]))
    e("", E.MAX31856, at(CH13.MAX_C[0], PLATE + 2.0, CH13.MAX_C[1], ("y", 90)))
    e("", E.ESP32, at(CH13.ESP_C[0], PLATE, CH13.ESP_C[1]))
    e("", E.CAP, at(-9.0, PLATE, 20.2)); e("", E.FUSE, at(43.0, PLATE, -17.25))
    e("-BATTERY", E.XT60, at(67.4, -21.5, 0.0, ("z", -90)))
    e("-SERVO_RAIL", E.XT60, at(-163.0, 4.0, 0.0, ("y", 90)))
    e("", E.CAMERA, _face(CAM_S, -14.6)); e("", E.MLX90640, _face(CAM_S + 1.0, 14.6))
    e("", E.US100, at(CH11.XP, 5.0, 0.0, ("z", -90))); e("", E.ZE07, at(CH11.XP, -17.5, 0.0, ("z", -90)))
    e("", E.SWITCH, at(CH12.SWITCH_X, CH12.Y_TOP, 0.0))
    L.append((f"{BT.PN}_{BT.NAME}", BT, cq.Location(), "battery"))
    return L


def mounts():
    L = [(f"{m.PN}_{m.NAME}", m, cq.Location(), "frame") for m in (CH11, CH12, CH13, CH14)]
    n3, n25 = nut(), nut("M2.5")

    def f(tag, i, p, lc):
        L.append((f"{p.PN}_{p.NAME}-{tag}-{i}", p, lc, "frame"))
    pi = [(x, z) for x, z, d in deck_holes.HOLES if d < 3.0]
    for i, (x, z) in enumerate(pi, 1):                                        # M2.5x8 from below into a 6 mm standoff
        f("PI", i, standoff(6), along((x, DECK, z), UP)); f("PI", i, screw(8, "M2.5"), along((x, R.TOP_Y[0], z), DOWN))
    for i, (x, z) in enumerate(CH13.POSTS, 1):
        f("CORE", i, screw(10), along((x, DECK, z), UP)); f("CORE", i, n3, along((x, CH13.NUT_Y[1] - R.M3_NUT_T, z), UP, 90))
    for i, (x, z) in enumerate(CH14.BOLTS, 1):
        f("POWER", i, screw(12), along((x, R.TOP_Y[0], z), DOWN)); f("POWER", i, n3, along((x, CH14.Y1 - 2.6, z), UP, 90))
    for i, (x, z) in enumerate(CH13.ADAPTER_HOLES, 1):
        f("ADAPTER", i, screw(10, "M2.5"), along((x, CH13.Y0, z), DOWN)); f("ADAPTER", i, n25, along((x, PLATE + CH13.BOSS + E.PCB, z), UP, 90))
    xi, xo = R.BULK_X
    for sx, tag, pts in ((1, "SENSOR", R.BULK_BRACKET), (-1, "SWITCH", CH12.BOLTS)):
        for i, (y, z) in enumerate(pts, 1):                                   # nut on the floor of the bulkhead's pocket, 2.6 deep
            f(tag, i, screw(8), along((sx * (xo + 2.0), y, z), (sx, 0, 0)))
            f(tag, i, n3, along((sx * (xi + 2.6), y, z), (-sx, 0, 0), NUT_TURN))
    for i, (a, b) in enumerate([(1, 1), (1, -1), (-1, 1), (-1, -1)], 1):       # LiDAR: heads in the roof's counterbores, 3.5 into the C1
        f("LIDAR", i, screw(6, "M2.5"), along((R.LIDAR_X + a * E.LIDAR_HOLE, R.STAND["roof"][0] + 1.5, b * E.LIDAR_HOLE), DOWN))
    return L


NUT_TURN = 90.0                                              # corner direction of the bulkhead's accessory pockets (CH-03)


def bodies():
    return placed() + mounts()


# ---- plugs and cables: (x0, x1, y0, y1, z0, z1), [assumed] ----------------------------------------------------
KEEPOUTS = {
    "PI_USB_ETHERNET_PLUGS": (44.6, 71.0, 27.0, 45.0, -41.0, 14.0),          # 26 long: straight short plugs or right-angle ones
    "ESP32_USB_PLUG": (66.6, 92.0, -9.5, 2.0, 8.8, 19.5),
    "SERVO_BUS_AND_POWER_LEADS": (-65.0, -32.0, -4.0, 6.0, 14.2, 15.8),
    "ADAPTER_LEADS_REAR": (-90.0, -66.2, -6.0, 2.5, -12.0, 12.0),
    "FUSE_LEADS": (29.8, 56.0, -7.0, 8.0, -6.3, -0.5),
    "XT60_PULL_OUT": (67.0, 76.5, -56.0, -42.2, -10.0, 10.0),                # the lead drops out through the tray opening, tray off
    "SWITCH_TERMINALS": (-178.0, -158.0, 13.5, 20.9, -18.0, 18.0),
    "CAMERA_FFC_AND_SENSOR_LEADS": (152.2, 160.5, -5.0, 40.0, -28.0, 28.0),
}


def check_keepouts(bodies_=None, tol=0.5):
    """keep-outs against every chassis body (common volume), listing what is in the way."""
    from chassis import robot as B
    from check_assy import common_volume
    from lib.common import box
    bad = []
    for n, b in KEEPOUTS.items():
        s = box(*b)
        for o in bodies_ or B.chassis_bodies():
            if n == "XT60_PULL_OUT" and o.name.startswith(("CH-04", "BT-01")):
                continue                                                      # used with the tray out
            g = o.shape(); q = g.BoundingBox()
            if q.xmin < b[1] and q.xmax > b[0] and q.ymin < b[3] and q.ymax > b[2] and q.zmin < b[5] and q.zmax > b[4]:
                v, _ = common_volume(s, g)
                if v is None or v > tol:
                    bad.append((n, o.name, None if v is None else round(v, 1)))
    return bad


def _parts():
    out, seen = [], set()
    for _, m, _, _ in bodies():
        if m.NAME not in seen:
            seen.add(m.NAME); out.append(m)
    return out


PARTS = _parts()

if __name__ == "__main__":
    m = sx = sz = sy = 0.0
    for n, p, lc, k in bodies():
        s = p.build().moved(lc); g = getattr(p, "MASS_G", None) or s.Volume() * getattr(p, "RHO", 1.24e-3); c = s.Center()
        if p.PN[:2] in ("EL", "BT", "CH"):
            b = s.BoundingBox()
            print(f"{k:11s} {n:34s} {g:6.1f} g  X {b.xmin:7.1f}..{b.xmax:7.1f}  Y {b.ymin:6.1f}..{b.ymax:6.1f}  Z {b.zmin:6.1f}..{b.zmax:6.1f}")
        m += g; sx += g * c.x; sy += g * c.y; sz += g * c.z
    print(f"total {m:.1f} g, centre of mass X {sx / m:.2f} Y {sy / m:.2f} Z {sz / m:.2f}")
