"""ST3215_SERVO assembly: every part at its world position, repeated parts as instances of one shape."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
from lib.common import OUT_ASSY, write_assy, color
from registry import load, label


def build(shapes=None):
    """shapes: optional {label: built shape} to skip rebuilding. Returns (assy, [(inst_name, shape_at_pos)])."""
    assy = cq.Assembly(name="ST3215_SERVO")
    placed = []
    for m, inst in load():
        lb = label(m)
        s = shapes[lb] if shapes and lb in shapes else m.build()
        for i, t in enumerate(inst):
            nm = lb if len(inst) == 1 else f"{lb}-{i + 1}"
            assy.add(s, name=nm, loc=cq.Location(cq.Vector(*t)), color=color(m.MAT))
            placed.append((nm, s.translate(cq.Vector(*t)), m))
    return assy, placed


def export(assy):
    return write_assy(assy, os.path.join(OUT_ASSY, "ST3215_SERVO.step"))


if __name__ == "__main__":
    a, p = build()
    print(export(a), len(p), "instances")
