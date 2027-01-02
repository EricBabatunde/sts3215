"""STEP assemblies (brief 0, 7.2) and the pictures.

Stages: asm:rear    RIGHT_REAR_LIMB_ASSEMBLY.step and LEFT_REAR_LIMB_ASSEMBLY.step, in the limb frame at the reference pose,
                    like the front limbs (out/07_leg, out/09_left; long link LG-04B)
        asm:robot   QUADRUPED_ROBOT_ASSEMBLY.step: everything, robot frame, start pose; sub-assemblies per limb, roll side,
                    frame, electronics, battery and covers; equal solids are stored once
        renders     pictures.py
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cadquery as cq
import numpy as np
from lib.common import write_assy, color
from left import mirror as MR
from chassis import robot as B, robot_interface as R
from chassis.build_chassis import OUT, say, save


def readback(path, want):
    s = cq.importers.importStep(path).val().Solids()
    return say(len(s) == want and all(x.isValid() for x in s),
               f"{os.path.basename(path)}: {len(s)} valid solids read back, want {want}, {os.path.getsize(path) / 1e6:.1f} MB")


def group(name, bodies, place, strip=""):
    """bodies -> assembly; the bodies of one kitted servo go into one sub-assembly."""
    a, kits = cq.Assembly(name=name), {}
    for b in bodies:
        n = b.name[len(strip):].lstrip("-") if strip and b.name.startswith(strip) else b.name
        k = re.match(r"(?:(A|B)|ROLL_(\w\w))-(.*)", n)
        tgt = a
        if k:
            t = f"KITTED_STS3215_{k.group(1) or 'ROLL_' + k.group(2)}"
            if t not in kits:
                kits[t] = cq.Assembly(name=t)
            tgt, n = kits[t], k.group(3)
        tgt.add(b.base, name=n, loc=MR.loc(place(b)), color=color(b.mod.MAT))
    for t, k in kits.items():
        a.add(k, name=t)
    return a


def stage_rear():
    ok = True
    for limb, name in (("RR", "RIGHT_REAR_LIMB_ASSEMBLY"), ("LR", "LEFT_REAR_LIMB_ASSEMBLY")):
        Ti = np.linalg.inv(B.to_robot(limb))
        bodies = B.limb_bodies(limb)
        a = group(name, bodies, lambda b: Ti @ b.p, limb)
        ok &= readback(write_assy(a, os.path.join(OUT, name + ".step")), len(bodies))
    return ok


def stage_robot():
    mv = {l: B.motion(l, B.start_pose()) for l in B.LIMBS}
    place = lambda b: b.p if b.group == "FIXED" else mv[b.limb][b.group] @ b.p
    top, n = cq.Assembly(name="QUADRUPED_ROBOT_ASSEMBLY"), 0
    long_ = dict(RF="RIGHT_FRONT_LIMB", LF="LEFT_FRONT_LIMB", RR="RIGHT_REAR_LIMB", LR="LEFT_REAR_LIMB")
    sets = [(long_[l], B.limb_bodies(l), l) for l in B.LIMBS]
    sets += [({"R": "RIGHT", "L": "LEFT"}[s] + "_ROLL_SERVO_ASSEMBLY", B.roll_side(s), s) for s in "RL"]
    ch = B.chassis_bodies()
    sets += [(k.upper(), [b for b in ch if b.kind == k], "") for k in ("frame", "electronics", "battery", "covers")]
    for name, bodies, strip in sets:
        if bodies:
            top.add(group(name, bodies, place, strip), name=name); n += len(bodies)
    path = write_assy(top, os.path.join(OUT, "QUADRUPED_ROBOT_ASSEMBLY.step"))
    ok = readback(path, n)
    return ok & say(os.path.getsize(path) < 30e6, "smaller than 30 MB")


def stage_asm(v):
    ok = {"rear": stage_rear, "robot": stage_robot}[v]()
    save(f"asm_{v}", dict(ok=ok))
    return ok


def stage_renders(_):
    from chassis import pictures
    return pictures.main()


RUN = dict(asm=stage_asm, renders=stage_renders)
STAGES = ["asm:rear", "asm:robot", "renders"]
