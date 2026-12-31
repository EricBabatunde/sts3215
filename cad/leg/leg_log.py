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
| F12 | **Foot material: TPU 85A, to be confirmed much later** (Eric, 30 December 2026; blueprint O16). At the 2.36 kgf peak the sole touches over about {pl:.0f} to {ph:.0f} mm2; the hard PLA dome had {pd:.1f} mm2 [model, Hertz, grooves left out; TPU 12 to 27 MPa datasheet, PLA 3500 MPa assumed]. Grip on a real floor, above all a wet one, is not shown by this model. | Go on with TPU 85A. Confirm before printing (P10). The alternative is a PLA core of R 7.5 with a 1.5 stick-on rubber strip on the same rail; it needs its own part, not the TPU shape printed in PLA. |
| F13 | Foot trace point Z: the rev4 convention (54.42 here, 53.77 in rev4) was the outer edge of the contact ring, 3.42 outboard of the foot axis. | **Closed by Eric, 27 December 2026 (P3-2):** the trace point is the centre of the flat contact face, Z 51.00; `leg_model.FOOT_Z` and `FOOT_Z_REF` updated, and `crawl_stability.FOOT_OUTBOARD` now derives from them (41.00). Since B-P3-15 the same point is the centre of the foot's curvature. |
| F14 | The body sits 3.50 mm lower for the same leg pose, because of the new H. | **Closed in P3-2, 27 December 2026:** the gait is defined relative to H, so the tables need no change. At the new start pose (foot 240 below H) the roll axis is 222.0 above the ground (18.00 below H; rev4 225.5). Carried to P3-4 as a body ground-clearance input. |
| F15 | The tibia is {tb:.1f} g against {to:.1f} g in rev4, because the large rev4 bevels became 0.5 chamfers. The foot rail added 1.9 g (68.1 with the first flat foot). | Leave for the weight pass. |
| F16 | `build_leg.py` needs `shapely` and `python-fcl`. | Closed: added to `scripts/requirements.txt`, 27 December 2026. |
| F17 | Every bearing seat is modelled at the nominal bearing size: dia 10.0 for the 623ZZ and dia 32.0 for the 61705. There is no allowance for printing. The 61705 boss (24.85) is the only one with clearance. | **Decided by Eric, 27 December 2026:** keep exact sizes now. Eric adds the allowances when it is time to print. |
| F18 | **Sensor room (D-08, Proposed): solved in this version.** The pocket sits between the hard rail and the soft sole, so the foot load passes through it and nothing has to slide. Dia 8.4 x 1.6 takes a round FSR 400 (dia 7.62 [supplier listing], 0.30 thick [datasheet]) or a 3.5 x 2.9 x 1.35 switch (Panasonic EVQ-P7 [datasheet]). A 6.0 wide channel leads the tail or wires up the inboard ankle face to 16.0 above F. | When D-08 is decided: check the tail width against the channel, print the sole with a dia 7.0 x 1.3 button on the slot floor, and add a channel along the shank. |
| F19 | **Foot fixing.** The sole slides onto a T-rail and is locked by one M3x8 through its ear, into an insert in the ankle. The insert is in hard plastic, so a soft foot no longer weakens the fixing. The reference foot relies on friction alone. | **Closed by Eric, 30 December 2026** (B-P3-16). |
| F20 | **Sideways loads.** A side force of 30% of the vertical load, held through the whole stance, takes servo 1 to {s1:.1f} and the roll servo to {rl:.1f} kgf cm rms, over the 10 rated; the peaks stay under 24. The foot adds only {ds:.2f} and {dr:.2f} of that; at F itself they would be {s0:.1f} and {r0l:.1f}. A better grip lets such forces build up instead of slipping, so this matters more now. | No change to the foot. A constant 30% is a hard case; use real side forces from the ground-contact study (P4-4, P6) before judging the servos. |
| F21 | **The foot rolls.** The tibia turns 24.4 deg over a stance, so an R 9.0 foot rolls 3.8 mm along the ground. The motor tables hold F to the 115 stride, so in the contact study expect up to 3.8 mm of scrub per step, or up to 3.8 mm (3.3%) more travel per step [model]. A larger radius would make this worse in proportion. | Accept. Allow for it when comparing the walking distance in P4-4. |
| F22 | **The crown moves the contact sideways when the leg rolls.** {sw:.1f} mm in the crawl sway (6.4 deg), at most {sd:.1f} at 20 deg, towards the roll axis when the foot swings outboard; F then sits up to 0.42 higher. Servos 1 and 2 and every table are unchanged; the roll torque without side force goes from {ra:.1f} to {rb:.1f} peak. The sphere had no shift but touched at a point. | **Accepted by Eric, 30 December 2026** (blueprint B-P3-16). |
| F23 | **Two versions of the sole** (Eric, 30 and 31 December 2026: FeatureWorks left the first sole as 'Unrecognized Body' and could not fully recognise the chamfered one). `LG-08_FOOT.step` is the FeatureWorks version used in SolidWorks and every limb check: plain sketch-and-extrude features only (one extrude for the base, one cut for two flat 30 deg bevels instead of the R 16 crown, the ear, the T-slot, the hole), no grooves, planes and cylinders only. `LG-08_FOOT_PRINT.step` keeps the crown and the grooves and is the one to print. Both are R 9.0 round F, so the trace point, the motor and force tables and the vertical-load torques are the same. The FeatureWorks sole touches the ground up to {fws:.2f} mm sideways of F, {fwe:.2f} from the crown model at 20 deg roll; off the middle plane its tread stands up to {fwd:.2f} proud of the crown arc; its lowest other face is {fwg:.2f} above the ground (print version {prg:.2f}). | Use the FeatureWorks sole for the CAD, the motion studies and interference. Do not use it for a ground-contact study of roll torque; for that, or when printing, use the print version. |
"""


def load(stage):
    return json.load(open(os.path.join(OUT, "checks", stage + ".json")))


TITLES = {"CHANGED FROM v2": "Changed from v2", "CHANGED FROM THE DOMED LG-08": "Changed from the domed LG-08",
          "CHANGED FROM KANGAL": "Changed from Kangal", "FEATUREWORKS": "FeatureWorks", "CHANGED FOR THE SLIDE-ON SOLE": "Changed for the slide-on sole"}


def side_table():
    """sideways loads in the decided crawl (scripts/crawl_stability.py --sway 25 --side 0.3)."""
    import crawl_stability as C
    r = C.run(240.0, 67.5, 0.8, sway=25.0)
    return {fr: {f: C.side_load(r, f, 240.0, fr) for f in (0.0, 0.3, -0.3)} for fr in (0.0, L.FOOT_R)}


def foot_section(foot, gr, side):
    d, g, p = foot["sole_print"], gr["LG-04B"]["rows_print"], foot["patch"]
    fw, gw = foot["sole"], gr["LG-04B"]["rows"]
    nxt = next(x for x in g if not x[1].startswith("LG-08"))
    own, n, of, best = gr["LG-04B"]["driver"]
    t = ["", "## 9. Foot: soft slide-on sole (blueprint B-P3-15, B-P3-16)", "",
         "Eric asked for more grip and pointed to the foot of the 'Kangal' robot dog by Baris Alp. This version takes its idea and fits it to this leg. Picture: `renders/FOOT_SECTION.png`. Sizes for the SolidWorks rebuild: `FOOT_REBUILD.md`.", "",
         "There are two versions (flag F23). This section describes the **print version**, `LG-08_FOOT_PRINT.step`. The FeatureWorks version, `LG-08_FOOT.step`, "
         "is in the assemblies: same R 9.0 round F, rail slot and ear, but no grooves, and only extrudes and cuts: its crown is two flat 30 deg bevels. "
         f"It touches the ground within {fw['fore']:.2f} fore and aft and {fw['side']:.2f} sideways of F, F stands {fw['height'][0]:.2f} to {fw['height'][1]:.2f} above the ground, "
         f"and its lowest other face is {gw[0][0]:.2f} above it; mass {foot['mass']:.2f} g.", "",
         "**Against the reference** [measured on its STL]:", "", "| | Kangal | LG-08 | Why it differs |", "|---|---|---|---|",
         "| Sole | flexible TPU, slides onto a T-rail | same | - |",
         "| Size, along x wide x high | 28.0 x 20.0 x 16.0 | 18.0 x 18.5 x 14.0, ear to 23.0 | our ankle is 17.9 x 16.0 |",
         "| Side view | ellipse, radius about 18 at the bottom | circle R 9.0 about F | the load then passes through F at every tilt, so pins, motor and force tables stay valid |",
         "| Across | flat with 2.0 chamfers | crown R 16.0 | our leg rolls 20 deg; a flat tread would stand on its edge |",
         "| Tread | half-round cross grooves dia 3.0, closed at the ends | six cross grooves 1.2 wide, 1.8 deep, run out at the ends | square edges across the slip direction; plain slots that FeatureWorks can read |",
         "| Rubber under the rail | 10.0 | 9.0 | - |", "| Held by | the fit | the fit and one M3x8 | the sole cannot walk off the rail |", "",
         "**Checks:**", "", "| Check | Result |", "|---|---|",
         f"| Tread axis and trace point against F | {d['axis_err']:.4f} and {d['trace_err']:.4f} off. In SolidWorks the trace point is the Arc Center of the sensor pocket rim on LG-06 |",
         f"| Contact angles, {d['cases']} pose and roll cases | tilt up to {d['tilt']:.2f} deg, roll up to {d['roll']:.1f}; the tread reaches {d['tilt_span']:.1f} and {d['roll_span']:g} |",
         f"| Contact against F, fore and aft | within {d['fore']:.2f}: half a groove |", f"| Contact against F, sideways | {d['side_sway']:.2f} at the crawl sway (6.4 deg), at most {d['side']:.2f} at 20 deg |",
         f"| Height of F above the ground, unloaded | {d['height'][0]:.2f} to {d['height'][1]:.2f}; the rubber sinks {p['tpu_stiff'][2]:.2f} to {p['tpu_soft'][2]:.2f} at the 2.36 kgf peak [model] |",
         f"| Lowest face above the ground, tread excepted | {g[0][0]:.2f} ({g[0][1]}) at {g[0][2]}, roll {g[0][3]:+.0f}. Limit 1.0 |",
         f"| Next part above the ground | {nxt[0]:.2f}, {nxt[1]}, at {nxt[2]}, roll {nxt[3]:+.0f} |",
         f"| Straight driver path to the screw (dia 6 x 100, from outboard) | clear of the rest of the limb in {n} of {of} poses |",
         f"| Mass | {foot['mass_print']:.2f} g in TPU at 1.15 g/cm3 [datasheet, 1.11 to 1.19]; the dome was {foot['mass_dome']:.2f} g in PLA |", "",
         "**Grip.** For a hard foot, groove or no groove, friction is set by the two materials, not by the area. What helps is a soft rubber-like sole: it follows the floor and its friction rises as the pressure falls. "
         "So the main change is the material, then the area, then the tread, which matters most on wet or dusty floors.", "",
         "| At 2.36 kgf [model, Hertz, grooves left out] | Contact patch | Mean pressure |", "|---|---|---|"]
    for k, lab in (("pla_dome", "PLA dome R 9.0 (replaced)"), ("tpu_stiff", "this sole, TPU 27 MPa"), ("tpu_soft", "this sole, TPU 12 MPa")):
        t.append(f"| {lab} | {p[k][0]:.1f} mm2 | {p[k][1]:.1f} MPa |")
    t += ["", "**Why the bottom is not flatter** (Eric's question, 30 December 2026) [model, TPU 12 MPa, crown R 16.0; grip taken to rise with pressure to the power -1/3, the usual estimate for rubber]:", "",
          "| Leg-plane radius | Patch | Grip | Contact off F in the stance | Height change of F per stance | Rolling per stance |", "|---|---|---|---|---|---|",
          "| **9.0, about F (built)** | 17.7 mm2 | - | 0 | 0 | 3.8 |", "| 14 | +16% | +5% | 0.5 to 2.5 | 0.7 | 5.9 |", "| 18 (as Kangal) | +26% | +8% | 1.0 to 4.6 | 1.2 | 7.6 |",
          "| 9.0 in rubber of 6 MPa | +59% | +17% | 0 | 0 | 3.8 |", "",
          "The foot is tilted -6 to -31 deg through the whole stance, so a flat at the very bottom would never touch the ground in walking. A flatter curve hardly changes the servo torque (under 0.4 peak), "
          "but the motor and force tables would no longer be exact and the scrub doubles. A softer rubber gains more and costs nothing in the motion."]
    t += ["", "Friction needed [model]: 0.18 to stand on the 10 deg slope of O11, 0.30 for the 30% side force below. The friction the sole reaches on a real floor is not known; do not take a figure from here into the motion study without a source.", "",
         "**Sideways loads** [model]: decided crawl, 4.5 kg, 25 sway, a horizontal ground force of 30% of the vertical load on every foot through the whole stance. Peak / rms, kgf cm; limits 24 / 10.", "",
         "| Servo | Side force | At F (foot_r 0) | At the ground (foot_r 9, crown) |", "|---|---|---|---|"]
    for lab, key, i, names in (("Servo 1", "X", 0, "forward backward"), ("Servo 2", "X", 1, "forward backward"), ("Roll", "Z", None, "outboard inboard")):
        for f, nm in zip((0.0, 0.3, -0.3), ["none"] + names.split()):
            v = [[float(q if i is None else q[i]) for q in side[fr][f][key]] for fr in (0.0, L.FOOT_R)]
            t.append(f"| {lab} | {nm} | {v[0][0]:.1f} / {v[0][1]:.1f} | {v[1][0]:.1f} / {v[1][1]:.1f} |")
    return t + [""]


def notes(m):
    """the labelled paragraphs of a part docstring -> bullets."""
    doc = re.sub(r"\s*\n\s+(?!\d+ )", " ", m.__doc__)
    keys = ["STATED", "MEASURED", "CHOSEN", "CHANGED FROM REV4", "CHANGED FROM v2", "CHANGED FROM THE DOMED LG-08", "CHANGED FROM KANGAL", "CHANGED FOR THE SLIDE-ON SOLE", "FEATUREWORKS", "FIT", "SENSOR", "WASHER RECESS", "ASSEMBLY", "PRINT"]
    out = []
    for k in keys:
        g = re.search(rf"{k}[^:]*:\s*(.*?)(?=(?:\n|\s)(?:STATED|MEASURED|CHOSEN|CHANGED FROM|CHANGED FOR|FEATUREWORKS:|SENSOR:|WASHER RECESS|ASSEMBLY:|FIT:|PRINT:|Features)|$)", doc, re.S)
        if g:
            out.append(f"- **{TITLES.get(k, k.capitalize())}:** {' '.join(g.group(1).split())}")
    return "\n".join(out).replace("Changed from rev4", "Changed from rev4").replace("see LEG_LOG print notes.", "support needed under the web or plate.")


def write():
    d = {v: load("limb_" + v) for v in ("LG-04", "LG-04B")}
    roll = {v: load("roll_" + v) for v in d}
    rall = {v: load("rollall_" + v) for v in d}
    ms = load("masses")
    foot, gr, side = load("foot"), {v: load("ground_" + v) for v in d}, side_table()
    rms = lambda fr, f, key, i: float(side[fr][f][key][1] if i is None else side[fr][f][key][1][i])
    s1, s0, rl, r0l = rms(L.FOOT_R, -0.3, "X", 0), rms(0.0, -0.3, "X", 0), rms(L.FOOT_R, 0.3, "Z", None), rms(0.0, 0.3, "Z", None)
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
    row("Foot: lowest face above the ground, tread excepted (section 9)", lambda v: f"{gr[v]['rows'][0][0]:.2f}")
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
                               tb=ms["part"]["LG-06"], to=ms["rev4"]["LG-06"],
                               s1=s1, s0=s0, ds=s1 - s0, rl=rl, r0l=r0l, dr=rl - r0l,
                               pl=foot["patch"]["tpu_stiff"][0], ph=foot["patch"]["tpu_soft"][0], pd=foot["patch"]["pla_dome"][0],
                               sw=foot["sole_print"]["side_sway"], sd=foot["sole_print"]["side"], fws=foot["sole"]["side"], fwe=foot["sole"]["shift_err"], fwd=foot["sole"]["crown_dev"],
                               fwg=gr["LG-04B"]["rows"][0][0], prg=gr["LG-04B"]["rows_print"][0][0], ra=float(side[0.0][0.0]["Z"][0]), rb=float(side[L.FOOT_R][0.0]["Z"][0])),
          "", "## 4. Masses", "", "Solid PLA at 1.24 g/cm3 [assumed, solid], except LG-08. Rev4 is the same density on the rev4 STEP volumes, before any weight reduction.", "",
          "| Part | New (g) | Rev4 (g) | Rev4 bodies |", "|---|---|---|---|"]
    for n in PARTS:
        m = importlib.import_module("leg." + n)
        t.append(f"| {m.PN} {m.NAME} | {ms['part'][m.PN]:.1f} | {'%.1f' % ms['rev4'][m.PN] if m.OLD else '-'} | {', '.join(map(str, m.OLD)) or 'new part'} |")
    old = sum(g for k, g in ms["rev4"].items() if k != "LG-04B")
    t += [f"| **Printed, with LG-04** | **{pr['LG-04']:.1f}** | **{old:.1f}** | |", f"| **Printed, with LG-04B** | **{pr['LG-04B']:.1f}** | **{old:.1f}** | |", "",
          "The new foot is TPU at 1.15 g/cm3 [datasheet]; the rev4 one is counted as solid PLA.", "", "| Hardware | g each | LG-04 | LG-04B |", "|---|---|---|---|"]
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
          "solid envelopes and threads are cosmetic."] + foot_section(foot, gr, side)
    p = os.path.join(OUT, "LEG_LOG.md")
    open(p, "w").write("\n".join(t))
    return p


if __name__ == "__main__":
    print(write())
