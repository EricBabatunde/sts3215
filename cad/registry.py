"""Part list and assembly instances (translations from each part's built, world-frame position)."""
import importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

O = (0.0, 0.0, 0.0)
PARTS = [
    # module, instances
    ("parts.st01_middle_case", [O]),
    ("parts.st02_top_cover", [O]),
    ("parts.st03_bottom_cover", [O]),
    ("parts.st04_drive_horn", [O]),
    ("parts.st05_idler_horn", [O]),
    ("parts.st06_output_shaft", [O]),
    ("parts.st07_connector_housing", [O, (0.0, 0.0, 9.90)]),
    ("parts.st08_connector_pin", [(0.0, 0.0, dz) for dz in (0.0, -2.4, -4.8, 9.9, 7.5, 5.1)]),
    ("parts.st11_screw_m3x4_pan", [O]),
    ("parts.st12_screw_m3x4_flange", [O]),
    ("parts.st13_screw_m2x25_pan", None),          # None -> module.instances()
]


def load():
    out = []
    for name, inst in PARTS:
        m = importlib.import_module(name)
        if inst is None:
            inst = m.instances()
        out.append((m, inst))
    return out


def label(m):
    return f"{m.PN}_{m.NAME}"
