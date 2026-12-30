# Brief: rebuild the right front limb for the STS3215 (cloud session)

Audience: a Claude Code session working on this repository in the cloud, without the earlier conversation.
Eric reviews the result, at first from his phone. Everything you need is in the repository. Where this brief
and the repository disagree, stop and say so in `out/07_leg/PROGRESS.md` rather than guessing.

> **Status, 30 December 2026: done.** Merged into `main` through pull request 1. Kept as the reference for the environment (section 2),
> the modelling rules (6), the theme (7) and the checks (9). Where it differs from the list below, the list is current:
>
> | Point in this brief | Now |
> |---|---|
> | Long link LG-04 or LG-04B | LG-04B, 623ZZ at P and B (F1, B-P3-12) |
> | Knee screw M3x30 | M3x25 (F4) |
> | Rocker lip over the 61705 | Screwed ring LG-09 BEARING_RETAINER (F3) |
> | FUNAAB on the femur (section 8) | No letters, blank pocket (F6) |
> | Foot trace point Z 54.42 | Z 51.00 (F13, B-P3-14) |
> | LG-08 FOOT as in rev4, pad and insert in the tibia | Soft sole on a T-rail: `docs/tasks/foot_dome_brief.md` (B-P3-15, B-P3-16) |
> | Branch and pull request steps, "don't change `leg_model.py`" | Applied to that job only |

## 0. Goal, branch, output

Model the moving parts of the right front limb, which is the old rev4 CLS6336 leg re-laid for the new STS3215
motor hub, as native CadQuery parts that SolidWorks FeatureWorks can rebuild. Assemble them on the hub and
prove there are no interferences over the gait and stand-up range.

- Work on branch `leg-rebuild`, created from `main`. Never push to `main`.
- After each part passes its checks, commit and push, so Eric can follow along.
- When everything passes, open a **draft** pull request to `main`, with the summary described in section 10.
- Outputs go in `out/07_leg/`:
  - one STEP per part
  - `RIGHT_FRONT_LIMB_ASSEMBLY.step` (long link with bushings, LG-04) and
    `RIGHT_FRONT_LIMB_ASSEMBLY_LL623.step` (long link with bearings, LG-04B)
  - `renders/*.png`, committed so they can be viewed on GitHub
  - `LEG_LOG.md`
  - `PROGRESS.md`
- Code goes in `cad/leg/`. `cad/leg/build_leg.py` rebuilds all of it and runs every check.

Out of scope: the left leg (it is mirrored later), the chassis, weight reduction (it is done later for the
whole limb), FEA and the motion study (Eric runs those later), and any change to `scripts/leg_model.py` PINS
or to the blueprint.

## 1. Read first

1. `CLAUDE.md`: the standing rules. They apply to you. In particular: tag numbers [measured] / [model] /
   [datasheet] / [assumed] / [Default]; British English; never edit the blueprint without Eric's approval;
   run the scripts for numbers; no bench-test or purchase suggestions.
2. `docs/Fire-Fighting Quadruped Blueprint - System Architecture.md` (rev 1.3): §5.1 and diff rows
   B-P3-09, B-P3-10 and B-P3-11 are the background to this job.
3. `README.md`: the repo layout and how the earlier stages (servo, kit, hub, roll mount) were built and checked.
4. `cad/leg/leg_interface.py`: **the single source of every number in this job.** It holds the pins, the Z
   layer stack, the hub obstacles, the clearance rules, the bought-out sizes, and pose and placement helpers.
   Import from it and never retype its numbers. Run it first: `python cad/leg/leg_interface.py` must
   print `lengths ok` with errors below 1e-9 mm.

## 2. Environment

```
pip install "cadquery==2.8.*" matplotlib numpy scipy
python -c "import cadquery; print(cadquery.__version__)"
```

- Run all scripts from the repo root.
- `scripts/step_measure.py` needs OCP 8 and fails on OCP 7.9. Use `cad/measure/inspect_step.py` (`load_bodies`,
  `bbox`, `faces`) to read the reference STEPs instead.
- Memory: only one heavy CAD process at a time. The interference sweep is the heaviest step: bounding-box
  filter first and boolean-check only overlapping pairs (see `cad/hub/build_hub.py` `cross_pairs`).
- Existing helpers to reuse:
  - `cad/lib/common.py`: `export_part` (single-part XCAF AP214, named and coloured), `write_assy`, `cyl`, `box`, `pcd`, `color`, `COLOURS`
  - `cad/verify.py`: `verify_part` (re-import; one solid, AP214, name, colour)
  - `cad/check_assy.py`: `common_volume`
  - `cad/render.py`: 4-view PNG renders
  - `cad/kit/kitted.py`: `build_kitted`, `place_shapes`
  - `cad/hub/build_hub.py` `main()`: how the hub, both kitted servos, the roll kit, the disc screws and BR-01 are placed in the hub frame. Map them to the limb frame with `leg_interface.hub_to_limb()`.

## 3. Frames, pins and the Z stack

- **Frame:** all modelling is in the **limb frame** (`leg_interface` docstring): X forward along the roll axis,
  Y up, Z outboard. Each part is modelled at the **reference pose** in that frame, so its pin holes sit
  exactly on `PINS`.
- **Moving a part:** `leg_interface.placement(part, pose)` moves it to any pose returned by `gait_poses()` or
  `stand_poses()`.
- **Pins:** the joint45 linkage, approved by Eric (servo 2 travel capped at 45° per step).

| Pin | X | Y | What it is |
|---|---|---|---|
| H | 94.05 | 27.75 | servo 1 (hip) axis. The femur and hip spacer bolt to this disc; the rocker turns freely on a 61705 around the femur boss |
| C | 121.55 | −8.25 | servo 2 (knee drive) axis. The knee crank bolts to this disc |
| A | 156.095 | 16.17 | crank → short link |
| Q | 126.375 | 55.422 | short link → rocker |
| P | 63.869 | 38.356 | rocker → long link |
| B | −34.455 | −59.91 | long link → lever on the tibia |
| K | 13.08 | −73.95 | knee (femur → tibia) |
| F | 107.08 | −175.18 | foot trace point, at Z `FOOT_Z_REF` 54.42 |

- **Rigid parts:**
  - The rocker is one rigid body H–P–Q.
  - The tibia is one rigid body K–B–F, with the lever K→B at a fixed 149.3° to K→F.
  - The femur H→K (130.0) and tibia K→F (138.1) lengths are unchanged from rev4.
- **Z stack:** `NEW_STACK` = rev4 stack + 0.65 mm, so the rocker underside (35.40) clears the kit ear bolt heads
  (34.85) by 0.55. The hip spacer and the knee crank are new, because they sit on the new discs.
- **Static obstacles on the hub (limb Z):**
  - disc faces 33.10 (Ø19.2, 4 × M3 on PCD 14)
  - kit M2 heads 33.30, at r 11.44–14.94 around H and C
  - 8 ear bolt heads 34.85 (Ø5.6, `EAR_BOLTS`)
  - horn screw heads 35.45 (Ø5.6) on H and C
  - hub top 30.00
- **Rules:**
  - Anything bolted to a disc stays within r 10.50 below Z 33.80 and has a Ø7.0 centre pocket reaching Z ≥ 36.00.
  - Anything sweeping over the hub outside r 10.50 of its own axis keeps its underside ≥ 35.40.
  - Parts that move relative to each other keep ≥ 0.30 axial and ≥ 0.40 radial clearance.

## 4. The old parts to resemble (`cad/reference_24dec/rev4 limb assembly.STEP`)

Body index, as returned by `load_bodies`, with old names. The STEP is at the **START_FOOT pose**, not the PINS
pose: its pins are H (95.15, 24.25), A (147.29, 9.11), Q (129.30, 50.35), P (62.24, 51.90), B (−0.04, −63.35),
K (28.24, −87.21), and the foot contact is at (122.24, −188.43), Z 50.35. To compare an old part with a new one,
move the old part rigidly using its own pin pair.

| Idx | rev4 body (old name) | Becomes |
|---|---|---|
| 8 | Hobbypark 25T Servohorn mod | **LG-01 KNEE_CRANK** (with body 30, servo2 rod washer) |
| 18 | 1^45mm link rod_leg_1_servo2 | **LG-02 SHORT_LINK** |
| 12 | Servo CAM offset mod | **LG-03 ROCKER** |
| 22 | link rod_1-8^link rod_1_leg_1 | **LG-04 LONG_LINK** (bushings) and **LG-04B LONG_LINK_623ZZ** (bearings) |
| 10 | RIGHT upper leg | **LG-05 FEMUR** (keeps the FUNAAB inscription) |
| 19 | realLegRIGHT Lower Leg simple | **LG-06 TIBIA** |
| 11 | Upper leg bearing washer | **LG-07 HIP_SPACER** |
| 21 | Foot low profile | **LG-08 FOOT** (last, optional; see section 9) |
| 13–15 | w_61705 | BR-03 BEARING_61705 (simple annulus, as BR-01) |
| 25, 26 | SKF 623 | BR-02 BEARING_623ZZ (knee ×2, short link ×2, plus long link ×2 in the LG-04B variant) |
| 16, 17, 23, 24 | bushings | LB-01 BUSHING_5x3x10 (P and B, LG-04 variant only) |
| 27–32, 20 | screws, insert | LF-xx fasteners at standard lengths |

**Resemble** means: the same layout and silhouette, with the same kind of plates, forks, pockets and bosses,
re-proportioned to the new pins. Render each old body beside its new part and look at both.

## 5. Parts: what each one must do

Do them in this order. Commit and push after each one.

1. **LG-01 KNEE_CRANK.** Replaces the Hobbypark horn and the rod washer.
   - Hub on the C disc: spigot Ø ≤ 21.0 from 33.10 to 33.80, then widening. Ø7.0 centre pocket to Z ≥ 36.00.
   - Fixing: 4 × M3 on PCD 14 into the disc's tapped holes, heads counterbored. Choose a standard length that
     gives 2.0–2.5 mm engagement, with the tip no lower than Z 30.60.
   - Arm from C to A, 42.30 long, Z 35.40–41.10 (`crank_arm`), with a Ø5.0 pin boss at A up to 41.40.
   - Captive M3 nut pocketed in the underside at A; the bolt tip must not go below 35.40.
   - Plan view: a tapered tangent-arc arm, like the old horn arm.
2. **LG-02 SHORT_LINK.** A→Q, 49.23, Z 41.40–51.40 (rev4 link: 45.0, 10 thick).
   - One 623ZZ per eye (Eric's choice; bushings are the fallback if the bearings can't be bought). Each
     bearing is pressed in from the underside, flush with it.
   - Above the bearing: a Ø6.0 bore, with a Ø5.0 / Ø3.2 spacer sleeve from the bearing top up to 51.70.
   - Clamp stack: washer + bolt head on the sleeve, sleeve, inner ring, pin boss, then the seat part's
     captive nut. The link body touches only the outer ring.
   - Make the sleeve a separate small part, LF-xx SPACER_5x3.2.
3. **LG-03 ROCKER**, the 'Servo CAM offset mod'. Built in two passes, but only one current file is kept.
   - **v1:** the rev4 shape re-laid on the new arms: H→Q 42.55, H→P 31.99, at the angle between them in PINS.
     - 61705 seat at 38.00, retaining lip at 42.00.
     - Link seats at P and Q at 41.10, with pin bosses to 41.40.
     - Underside at 35.40, top at 44.40.
     - A pocket between P and Q above H, floor at 39.40.
   - Run the sweep with v1.
   - **v2:** change the dimensions the sweep or the stack require: outline, pockets, eye sizes. Commit v1
     first, then v2 replaces it. Record what changed and why in `LEG_LOG.md`.
4. **LG-04 LONG_LINK, in two variants.** Eric will review both and pick one, so build and check both.
   - Common to both: P→B 139.01, end pads at 41.40–51.40, mid web at 42.40–50.40, same outline and theme.
   - It runs alongside the femur in the same Z band. The tightest planar clearance is 14.6 mm between
     centrelines [model], so check the real outlines in the sweep.
   - **LG-04 LONG_LINK:** rev4 bushings (LB-01) at P and B.
   - **LG-04B LONG_LINK_623ZZ:** one 623ZZ per eye at P and B. Use exactly the same eye stack as the short
     link: bearing pressed in from the underside, flush; Ø6.0 bore above; LF-xx SPACER_5x3.2 sleeve up to
     51.70; washer + bolt head.
     - The eye bosses grow to about Ø15 (2.5 mm wall around the Ø10 seat). Re-check the femur clearance and
       the rocker P pocket (Ø29 in rev4) with the larger eye.
   - The seats at P (rocker) and B (tibia lever) are the same for both variants (41.10 + Ø5.0 pin boss to
     41.40), so the rocker and tibia need no variant.
5. **LG-05 FEMUR.** H→K 130.0.
   - Plate 46.00–56.00. Hub boss Ø24.85 from 38.00, fitting the 61705 bore. Shoulder at 42.05 over the inner ring.
   - Knee: two Ø10 bores for the 623s, floors at 48.30 and 53.70.
   - Pockets 2.0 deep with floors at 54.00, plus FUNAAB (section 8).
   - Fixing to the hip disc: 4 × M3 on PCD 14 through the femur hub and the hip spacer. Set the counterbore
     floor so a standard length gives 2.0–2.5 mm engagement. The rev4 floor was at 51.35.
6. **LG-07 HIP_SPACER.** Replaces the upper leg bearing washer.
   - Ø21.0 spigot from 33.10 to 33.80, then a Ø29.0 flange from 33.80 to 38.00.
   - Bore Ø ≥ 7.0. 4 × Ø3.4 holes on PCD 14.
   - The 61705 inner ring sits on its top face.
7. **LG-06 TIBIA.** K→F 138.1, with the lever K→B 49.56 at 149.3°.
   - Forks 37.00–44.00 and 58.00–65.00. Lever 37.00–41.10 plus a pin boss. Ankle 43.00–59.00.
   - Knee: 623 bearings at 44.30–48.30 and 53.70–57.70, on an M3×30 ISO 7046 screw (33.78–63.78), as in rev4.
   - Foot interface as in rev4: pad face on the tibia bottom, M3 insert. Shift it +0.65 in Z with the rest.

**Pin joints A, Q, P, B all follow one rule** (`leg_interface` "pin joints"):
- The link floats with 0.30 mm gaps below (to the seat at 41.10) and above (to the washer at 51.70).
- Only the clamped stack (623ZZ inner ring + spacer sleeve, or bushing) touches the Ø5.0 pin boss and the washer.
- The nut is captive in the underside of the seat part.

**No threads in PLA.** Use captive hex nuts, as in rev4 (Default). Heat-set inserts are the alternative.

## 6. FeatureWorks and modelling rules

- Analytic faces only: planes, cylinders, cones. Constant-radius fillets are fine. No splines, lofts,
  sweeps, text glyphs or B-spline faces. Check each part's face types and fail if any is not
  PLANE / CYLINDER / CONE / TORUS (torus only from fillets).
- Build order in each `build()`:
  1. base extrude of a line-and-arc sketch in the XY plane (or a revolve for round parts)
  2. bosses
  3. pockets and cuts
  4. holes, one cut per hole
  5. chamfers and fillets last
- One valid solid per part. Hole sizes:
  - M3 clearance Ø3.4
  - bearing seats line-to-line: Ø10.0 for the 623, Ø32.0 for the 61705. The print fit is tuned later, as
    for the hub journal.
- Every part script lists, in its docstring: the PN, the old rev4 name, STATED and MEASURED values (with
  their source), the features in build order, and what was changed from rev4 and why.
  Copy the style of `cad/hub/mh01_motor_hub.py`.
- PLA FDM: walls ≥ 1.6 mm, ≥ 2.0 mm around holes and nut pockets. Parts print flat, on a face parallel to XY.
  Record any part that cannot.

## 7. Theme (the look shared by all parts)

[Default]: Eric may change these.
- **Outlines:** tangent lines and arcs only. Links are stadiums with tapered waists. Every eye is a boss
  concentric with its pin, with a 2.5 mm wall.
- **Lightening pockets:** stadium or rounded-triangle pockets with R2.0 corners and a 2.0 mm rim to the
  outline, either 2.0 deep or through. Where possible they follow the line between two pins, as in the rev4 femur.
- **Edges:** 0.5 × 45° chamfer on every outer top and bottom edge. Vertical corners are arcs in the sketch, R ≥ 2.
- **Colours** (add these to `COLOURS` in `cad/lib/common.py`):
  - structure (femur, tibia, rocker, crank, spacer): `pla_red` (0.72, 0.13, 0.10)
  - links: `pla_grey` (0.30, 0.31, 0.33)
  - The hub stays `cover_plastic`.

## 8. FUNAAB on the femur

- **Where it was:** the rev4 femur (body 10) carries raised letters in its top pocket region. Its 16 B-spline
  faces lie in X 51.5–84.6, Y −52.4–1.1 (STEP pose), from Z 53.35 (pocket floor) to 55.35 (top face).
  Measure the letter height, stroke width, baseline and direction relative to the femur's H→K line, and keep
  them unless the new pocket can't take them.
- **New version:** block letters F U N A A B drawn from straight lines and arcs only.
  - U is one arc and two lines. A is two slanted strokes with a crossbar, and its counter is an inner loop.
    B is lines and arcs, with two inner loops.
  - One closed profile per letter.
  - Build it as the pocket cut first, then one boss-extrude of all the letters from the floor (54.00) to the
    top face (56.00).
  - Make it the **last** feature before the chamfers, in its own function, so it can be suppressed and
    re-cut the right way round on the mirrored left femur.

## 9. Checks (all in `build_leg.py`, all must pass)

1. **Interface:** `leg_interface.py` self-check passes.
2. **Each part:**
   - re-import: one valid solid, AP214, named `<PN>_<NAME>` and coloured
   - analytic faces only (rule 6)
   - every pin hole centre within 0.01 mm of its pin
   - Z extents equal to `NEW_STACK`
3. **Static assembly at the reference pose:** zero common volume (> 1e-3 mm³ fails) between every pair, and
   between every leg part and every hub, kit, servo and screw part.
4. **Sweep** (run it once for each long-link variant):
   - all 40 `gait_poses()` and 20 `stand_poses()`
   - pairs: every moving part against the static hub side, and every pair of leg parts that move relative to each other
   - pass condition: zero common volume
   - for each pair, record the minimum distance (`BRepExtrema_DistShapeShape`) and the pose where it occurs
5. **Roll:** the whole limb (hub + kits + leg) rolled by ±20° (`roll_about_axis`) at the reference pose and at
   the gait extremes. Check it against RM-01 and the roll kitted servo (roll mount frame → `mount_to_limb()`).
6. **Hub rules:**
   - minimum Z of every moving part outside r 10.50 of its axis is ≥ 35.40
   - centre pockets reach ≥ 36.00
   - spigots are within r 10.50 below 33.80
7. **Mass:** each printed part at solid PLA 1.24 g/cm³ [assumed, solid], plus the rev4 equivalent from the
   reference STEP, so the later weight pass has a baseline. Give both long-link variants with their
   bearings or bushings, sleeves and fasteners (bearing masses from the SKF catalogue).
8. **Renders**, committed in `out/07_leg/renders/`:
   - each part in 4 views, beside its rev4 body (LG-04 and LG-04B side by side as well)
   - the limb assembly from +Z at the reference pose, at both gait extremes and at the two stand-up extremes
   - a section through each pin stack, A, Q, P, B, H, K, cut on the plane through the pin parallel to YZ
   Look at every render before committing it.

**LG-08 FOOT:** only if everything above is done. A FeatureWorks-friendly version of the rev4 foot
(round pad Ø17.87 with a 2.2 slot, M3 insert). Otherwise leave the rev4 foot out and list it as open.

## 10. Reporting

- **`out/07_leg/PROGRESS.md`:** after every commit, a dated line with the part, its checks and any open issue.
  Eric reads it on his phone.
- **`out/07_leg/LEG_LOG.md`:**
  - for every part: stated, measured and chosen values (tagged), and what changed from rev4
  - the clearance table from the sweep
  - masses
  - flags
- **Flags: record them, don't decide them.** Anything that needs Eric's decision goes in one list in
  `LEG_LOG.md` and the PR description, each with a recommendation. Known ones to start the list:
  - pivots P and B: LG-04 (bushings) or LG-04B (623ZZ). Give a side-by-side table: mass, min clearance to
    the femur and rocker, eye size, part count. Recommend one; Eric decides
  - theme colours
  - LG-08 foot
  - FOOT_Z_REF 54.42 against `leg_model.FOOT_Z` 53.77: it is updated in P3-2, not now
  - the body is 3.50 mm lower for the same leg pose, because of the new H
- **Draft PR description:**
  - what was built
  - the checks with their numbers
  - the clearance minima
  - masses: new vs rev4
  - the flags
  - the renders to look at first
  - end with the attribution line your environment gives for pull requests

## 11. Don'ts

- Don't change `scripts/leg_model.py`, `scripts/crawl_stability.py`, `scripts/linkage_opt.py`, the blueprint,
  `CLAUDE.md`, or anything in `cad/reference_*`.
- Don't change the hub, kit, roll mount or servo parts. If a leg part can't meet a rule without a hub change,
  stop that part and flag it.
- Don't move pins. If a clearance fails and only a pin move would fix it, flag it with the number.
- Don't commit large temporary files. Render PNGs at about 150 dpi.
