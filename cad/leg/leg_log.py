"""Writes out/07_leg/LEG_LOG.md: part notes from the module docstrings, tables from out/07_leg/checks/*.json."""
import importlib, json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib.common import ROOT
from leg import leg_interface as L
from leg.build_leg import PARTS, OUT

FLAGS = """
| # | Flag | Recommendation |
|---|---|---|
| F1 | **Decided by Eric, 27 December 2026: LG-04B** (blueprint B-P3-12), 623ZZ at pivots P and B. | Closed. LG-04B has the same joint as A and Q, no reamed running fit and 0.30 clear on both faces. It costs {dm:.1f} g and two more parts per leg, and leaves {fb:.2f} instead of {fa:.2f} to the femur. |
| F2 | **Roll near full reach.** At the highest stand-up pose (foot 250 below H, dx 67.5) the long link touches RM-01 when the leg is rolled 20 deg with the foot inboard. It is free up to {r0:.2f} deg, and has 0.5 mm left at {r5:.2f} deg. Every other gait and stand-up pose is clear at 20 deg both ways. A coarse grid beyond the listed poses gives the same 18.75 deg wherever the leg is close to straight (for example 240 below H, dx 85). The brief does not list these poses for the roll check, so check 5 passes. | **Decided by Eric, 27 December 2026** (blueprint B-P3-13): inboard roll at most 15 deg when the foot is more than 240 below H or more than 67.5 ahead of it. No part change. |
| F3 | **Decided by Eric, 27 December 2026: screwed retaining ring.** LG-09 BEARING_RETAINER replaces the one-piece lip: three ears, three M3x8 into captive nuts in the rocker (LG-03 v3). | Closed. The 61705 goes in after printing and can be replaced. Fit the ring before the femur, which covers its screws. |
| F4 | **Decided by Eric, 27 December 2026: knee screw M3x25** instead of the rev4 M3x30, which ended 3.22 below the fork. | Closed. Its tip is at 38.78: 0.22 through the captive nut and 1.78 inside the fork. |
| F5 | **Decided by Eric, 27 December 2026: no bearing bosses in the tibia.** 0.30 bosses would leave no clearance to slide the femur in (slot 14.0, bearings 13.4 over both). The forks stay 0.30 off each 623ZZ, so the femur can float 0.60 sideways, as in rev4. | Assembly note: tighten the knee screw only until the head seats and the knee still swings freely. Tightened hard, the forks press on both bearing rings and the knee rubs. A snug screw can work loose, so secure it at the build stage. |
| F6 | **Decided by Eric, 27 December 2026: no FUNAAB letters.** The 2.0 deep pocket stays, blank. | Closed. The stroke width question (D4) goes with it. |
| F7 | Bushing D1: 10.0 long, 0.30 short of the 51.70 washer height. | Closed by F1: LG-04B has no bushings. |
| F8 | Hub rule D2: the hip spacer flange (33.80) is under the 35.40 limit. Its smallest real gap is {sp:.2f} to the kit's M2 heads. | **Closed by Eric, 27 December 2026:** accepted; the exception is `SWEEP_MIN_EXCEPTIONS` in `leg_interface.py` and the hub-rule check reads it from there. |
| F9 | The pin screw tip at B shows 0.80 under the lever (D3). | **Closed by Eric, 27 December 2026:** accepted, because B never passes over the hub; noted with the pin-joint rule in `leg_interface.py`. |
| F10 | Only 1.8 of wall is left between the dia 7.0 centre pocket or the spigot edge and the dia 3.4 disc holes on PCD 14, in the crank and the spacer. The interface forces it. | Accept for now; check it in the FEA. |
| F11 | CAD display colours: `pla_red` for the structure, `pla_grey` for the links. | Closed: Eric is fine with them, 27 December 2026. |
| F12 | LG-08 foot: built, with a plainer profile than rev4. Its material is open. The rev4 hole is dia 2.2, which an M3 screw does not pass, so it is now 3.4. | Keep PLA for the CAD; choose a grippy material when the ground contact is settled. |
| F13 | Foot trace point Z: the rev4 convention (54.42 here, 53.77 in rev4) was the outer edge of the contact ring, 3.42 outboard of the foot axis. | **Closed by Eric, 27 December 2026 (P3-2):** the trace point is the centre of the flat contact face, Z 51.00; `leg_model.FOOT_Z` and `FOOT_Z_REF` updated, and `crawl_stability.FOOT_OUTBOARD` now derives from them (41.00). |
| F14 | The body sits 3.50 mm lower for the same leg pose, because of the new H. | **Closed in P3-2, 27 December 2026:** the gait is defined relative to H, so the tables need no change. At the new start pose (foot 240 below H) the roll axis is 222.0 above the ground (18.00 below H; rev4 225.5). Carried to P3-4 as a body ground-clearance input. |
| F15 | The tibia is {tb:.1f} g against {to:.1f} g in rev4, because the large rev4 bevels became 0.5 chamfers. | Leave for the weight pass. |
| F16 | `build_leg.py` needs `shapely` and `python-fcl`. | Closed: added to `scripts/requirements.txt`, 27 December 2026. |
| F17 | Every bearing seat is modelled at the nominal bearing size: dia 10.0 for the 623ZZ and dia 32.0 for the 61705. There is no allowance for printing. The 61705 boss (24.85) is the only one with clearance. | **Decided by Eric, 27 December 2026:** keep exact sizes now. Eric adds the allowances when it is time to print. |
"""


def load(stage):
    return json.load(open(os.path.join(OUT, "checks", stage + ".json")))


def notes(m):
    """the labelled paragraphs of a part docstring -> bullets."""
    doc = re.sub(r"\s*\n\s+(?!\d+ )", " ", m.__doc__)
    keys = ["STATED", "MEASURED", "CHOSEN", "CHANGED FROM REV4", "CHANGED FROM v2", "FIT", "WASHER RECESS", "ASSEMBLY", "PRINT"]
    out = []
    for k in keys:
        g = re.search(rf"{k}[^:]*:\s*(.*?)(?=(?:\n|\s)(?:STATED|MEASURED|CHOSEN|CHANGED FROM|WASHER RECESS|ASSEMBLY:|FIT:|PRINT:|Features)|$)", doc, re.S)
        if g:
            out.append(f"- **{k.capitalize() if k != 'CHANGED FROM v2' else 'Changed from v2'}:** {' '.join(g.group(1).split())}")
    return "\n".join(out).replace("Changed from rev4", "Changed from rev4").replace("see LEG_LOG print notes.", "support needed under the web or plate.")


def write():
    d = {v: load("limb_" + v) for v in ("LG-04", "LG-04B")}
    roll = {v: load("roll_" + v) for v in d}
    rall = {v: load("rollall_" + v) for v in d}
    ms = load("masses")
    gap = lambda v, a, b: next((r for r in d[v]["sweep"] if {r[0].split("_")[0], r[1].split("_")[0]} == {a, b}), None)
    hw = {v: sum(c * g for c, g in ms["variant"][v].values()) for v in d}
    pr = {v: sum(g for k, g in ms["part"].items() if not (k.startswith("LG-04") and k != v)) for v in d}
    n_hw = {v: sum(c for c, _ in ms["variant"][v].values()) for v in d}
    t = ["# Right front limb: leg log", "",
         "Written by `cad/leg/leg_log.py`; do not edit by hand. Lengths in mm, limb frame, reference pose. All clearances are [model].",
         "Tags: [measured] on the rev4 STEP, [model] from this CAD, [datasheet], [assumed], [Default] = my choice, open to change.", "",
         "## 1. Checks", "", "| Check | LG-04 (bushings) | LG-04B (623ZZ) |", "|---|---|---|"]
    row = lambda n, f: t.append(f"| {n} | {f('LG-04')} | {f('LG-04B')} |")
    row("3 Static, reference pose", lambda v: f"{d[v]['static_pairs']} close pairs, {len(d[v]['static_fails'])} interferences")
    row("4 Sweep, 40 gait + 20 stand-up poses", lambda v: f"{len(d[v]['clashes'])} interferences")
    row("5 Roll -20 to +20 deg, reference pose and gait extremes", lambda v: f"{len(roll[v]['clashes'])} interferences, nearest "
        f"{min(r[2] for r in roll[v]['rows'] if r[2] is not None):.2f}")
    row("5+ Roll +-20 deg, all 60 poses (extra)", lambda v: f"gait clear; {len(rall[v]['limits'])} stand-up pose touches RM-01 (F2)")
    row("6 Hub rules", lambda v: f"pass (LG-07 flange accepted, F8); crank pocket to {d[v]['pocket']:.2f}")
    t += ["", "Check 1 (interface self-check) and check 2 (each part: one valid solid, AP214, name, colour, analytic faces, pin holes "
          "within 0.01, Z extents) pass for every part. `build_leg.py` prints them.", "",
          "How the sweep works: collision meshes within 0.02 of the surfaces prove which pairs stay apart. Every pair they cannot "
          "clear gets an exact solid intersection, and more than 1e-3 mm3 fails. The minimum distances are exact, at the poses the meshes pick out.", "",
          "The disagreements D1 to D4 between the brief and the interface file are in `PROGRESS.md`.", "",
          "## 2. Pivots P and B: LG-04 or LG-04B", "", "| | LG-04 (bushings) | LG-04B (623ZZ) |", "|---|---|---|"]
    ph = lambda v: ("LB-01_BUSHING_5x3x10",) if v == "LG-04" else ("BR-02_BEARING_623ZZ", "LF-07_SPACER_5x3.2")
    row("Link, solid PLA", lambda v: f"{ms['part'][v]:.1f} g")
    row("Bushings, or bearings and sleeves, at P and B", lambda v: f"{sum(2 * ms['variant'][v][k][1] for k in ph(v)):.1f} g, {2 * len(ph(v))} parts")
    row("Whole leg, printed + hardware", lambda v: f"{pr[v] + hw[v]:.1f} g, {n_hw[v]} hardware parts")
    row("Eye diameter", lambda v: "10.0" if v == "LG-04" else "15.0")
    row("Smallest gap to the femur", lambda v: "{2:.2f} at {3}".format(*gap(v, v, "LG-05")))
    row("Smallest gap to the rocker", lambda v: "0.00: the eye turns on the pin boss edge" if v == "LG-04" else "{2:.2f} (eye over its seat)".format(*gap(v, v, "LG-03")))
    row("Smallest gap to the hip bearing", lambda v: "{2:.2f} at {3}".format(*gap(v, v, "BR-03")))
    row("Running surface", lambda v: "PLA on brass [assumed], reamed fit" if v == "LG-04" else "ball bearing")
    t += ["", "**Chosen: LG-04B** (Eric, 27 December 2026). The current limb is `RIGHT_FRONT_LIMB_ASSEMBLY_LL623.step`. LG-04 stays in the tables as the comparison.", "", "## 3. Flags for Eric", "",
          FLAGS.strip().format(dm=pr["LG-04B"] + hw["LG-04B"] - pr["LG-04"] - hw["LG-04"], fa=gap("LG-04", "LG-04", "LG-05")[2],
                               fb=gap("LG-04B", "LG-04B", "LG-05")[2], r0=rall["LG-04B"]["limits"][0][5], r5=rall["LG-04B"]["limits"][0][6],
                               sp=min(r[2] for r in d["LG-04B"]["sweep"] if r[0].startswith("LG-07") and "/" in r[1]),
                               tb=ms["part"]["LG-06"], to=ms["rev4"]["LG-06"]),
          "", "## 4. Masses", "", "Solid PLA at 1.24 g/cm3 [assumed, solid]. Rev4 is the same density on the rev4 STEP volumes, before any weight reduction.", "",
          "| Part | New (g) | Rev4 (g) | Rev4 bodies |", "|---|---|---|---|"]
    for n in PARTS:
        m = importlib.import_module("leg." + n)
        t.append(f"| {m.PN} {m.NAME} | {ms['part'][m.PN]:.1f} | {'%.1f' % ms['rev4'][m.PN] if m.OLD else '-'} | {', '.join(map(str, m.OLD)) or 'new part'} |")
    old = sum(g for k, g in ms["rev4"].items() if k != "LG-04B")
    t += [f"| **Printed, with LG-04** | **{pr['LG-04']:.1f}** | **{old:.1f}** | |", f"| **Printed, with LG-04B** | **{pr['LG-04B']:.1f}** | **{old:.1f}** | |", "",
          "The foot is counted as solid PLA in both columns.", "", "| Hardware | g each | LG-04 | LG-04B |", "|---|---|---|---|"]
    allhw = sorted(set(ms["variant"]["LG-04"]) | set(ms["variant"]["LG-04B"]))
    for k in allhw:
        c = [ms["variant"][v].get(k, [0, 0]) for v in d]
        t.append(f"| {k} | {max(c[0][1], c[1][1]):.2f} | {c[0][0]} | {c[1][0]} |")
    t += [f"| **Total (g)** | | **{hw['LG-04']:.1f}** | **{hw['LG-04B']:.1f}** |", "",
          "Bearings [datasheet]: SKF product pages, 623 at 0.0015 kg and W 61705 at 0.0079 kg. The first is the open 623, so the shields "
          "are not included. The second is the stainless type; no SKF page was found for the plain 61705. Other hardware is volume x density: steel 7.85, brass 8.4 g/cm3 [assumed].", "",
          "## 5. Clearances from the sweep", "", "Smallest distance over all 60 poses, for pairs that move relative to each other. Pairs over 3.0 are left out; "
          "`checks/limb_*.json` has all pairs under 5.0. \"All\" means the pair looks the same in every pose. Seats and running fits, which touch on purpose, are listed below the table.", "",
          "| Pair | LG-04 | Pose | LG-04B | Pose |", "|---|---|---|---|---|"]
    norm = lambda s: re.sub(r"^LG-04B?_LONG_LINK(_623ZZ)?", "LG-04 / LG-04B LONG LINK", s)
    tab, joints = {}, set()
    for v in d:
        for a, b, x, p, j in d[v]["sweep"]:
            if j:
                joints.add(j)
            elif x <= 3.0:
                tab.setdefault((norm(a), norm(b)), {})[v] = (x, p)
    for (a, b), e in sorted(tab.items(), key=lambda kv: min(x for x, _ in kv[1].values())):
        c = [("%.2f" % e[v][0], e[v][1]) if v in e else ("-", "") for v in d]
        t.append(f"| {a} : {b} | {c[0][0]} | {c[0][1]} | {c[1][0]} | {c[1][1]} |")
    t += ["", "Touching on purpose: " + ", ".join(sorted(joints)) + ".", "", "A/ is the hip servo with its mount kit, B/ the knee-drive servo.", "",
          "## 6. Roll clearances", "", "Nearest leg part to RM-01 or a roll servo kit. Over 6.0 is not measured. The sign is that of `leg_interface.roll_about_axis`: + swings the foot **inboard**, "
          "the opposite of the blueprint's joint sign (positive = outboard).", "",
          "| Roll | Pose | LG-04 | LG-04B | Nearest pair (LG-04B) |", "|---|---|---|---|---|"]
    for a, b in zip(roll["LG-04"]["rows"], roll["LG-04B"]["rows"]):
        f = lambda r: f"{r[2]:.2f}" if r[2] is not None else "> 6"
        if abs(a[0]) in (20, 10, 0):
            t.append(f"| {a[0]:+d} | {a[1]} | {f(a)} | {f(b)} | {b[3] + ' : ' + b[4] if b[3] else ''} |")
    t += ["", "## 7. Parts", "", "Stated values come from the brief or `leg_interface.py`."]
    for n in PARTS:
        m = importlib.import_module("leg." + n)
        t += ["", f"### {m.PN} {m.NAME}", "", notes(m)]
    t += ["", "## 8. Bought parts", "", "In `hardware/`: LF-01 M3x16, LF-02 M3x8 and LF-03 M3x20 (ISO 7380-1), LF-04 M3x25 (ISO 7046), LF-05 washer (ISO 7089), "
          "LF-06 nut (ISO 4032), LF-07 spacer 5 x 3.2 x 6.3, LF-08 insert M3x4, LB-01 bushing 5 x 3 x 10, BR-02 623ZZ, BR-03 61705. Bearings are single "
          "solid envelopes and threads are cosmetic.", ""]
    p = os.path.join(OUT, "LEG_LOG.md")
    open(p, "w").write("\n".join(t))
    return p


if __name__ == "__main__":
    print(write())
