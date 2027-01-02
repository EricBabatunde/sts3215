# Brief: chassis frame, electronics and battery space, covers, four-leg robot assembly (P3-4)

Written 1 January 2027 for a cloud Claude Code session with parallel agents. Eric reviews the draft PR; Claude in
his local session reruns every check before anything is merged.

## 0. Goal, branch, output

Build the chassis of the fire-fighting quadruped so that the whole robot exists as one checked CAD assembly:

1. a **frame** (structure everything bolts to), in the leg theme;
2. **placeholder models** for the chosen electronics and the battery, in bays on the frame (space and mass only, no
   wiring design);
3. **covers** (aesthetic, non-structural) over the frame;
4. the **four-leg robot assembly**: right front, left front, right rear, left rear limbs, both roll servo assemblies,
   frame, electronics, battery, covers;
5. **checks, masses and centre of mass**, and the crawl-stability rerun with the new hip positions.

- Branch: create `chassis-build` from `p3-4-left-chassis`. Commit and push after each part or stage. Open a draft
  PR from `chassis-build` into `p3-4-left-chassis` when all checks pass.
- Code in `cad/chassis/`, outputs in `out/10_chassis/`.
- Progress: `out/10_chassis/PROGRESS.md`, one dated line per commit (Eric reads it on his phone).

## 1. Read first

1. `CLAUDE.md` (standing rules; they bind you too), then `docs/Fire-Fighting Quadruped Blueprint - System Architecture.md`
   §5.2 chassis, §5.5 crawl, §5.6 mass budget, §5.7 electronics, §5.8 safety, L3 and L4.
2. `docs/tasks/leg_rebuild_brief.md` §2 (environment and helpers), §6 (FeatureWorks and modelling rules) and §7 (theme).
   **Both rule sets apply to every part you make.**
3. `out/09_left/README.md` and `cad/left/mirror.py` (the left limb and how it is placed).
4. `cad/roll/rm01_roll_servo_mount.py` docstring (the roll servo mount is part of the chassis; its body tabs are the
   frame's attachment points) and `cad/hub/mh01_motor_hub.py` docstring.
5. `cad/reference_chassis/chassisv3.STEP`: Eric's rev4 chassis (the design to follow), see §4.

## 2. Decisions already made (do not reopen)

| Item | Decision | Source |
|---|---|---|
| Layout | SpotMicro / Yertle style: a frame everything attaches to, then covers for the looks | Eric, 1 Jan 2027 |
| Theme | the leg theme (leg brief §7): line-and-arc outlines, stadium / rounded-triangle lightening pockets R2 with a 2.0 rim, 0.5 × 45° chamfers, vertical corners R ≥ 2. Frame `pla_red`, covers `pla_grey` or `cover_plastic` (flag the choice) | Eric |
| Roll servo mounts | RM-01 is the chassis side on both sides (left = RM-01 turned 180° about the vertical axis) | blueprint §5.2, `out/09_left` |
| Rear legs | same side view as the front legs (blueprint A-02, D-15). **The rear hub is MH-01 itself, turned 180° about the axis through its top face** (see §3.3): no new hub part | Eric approved "MH-01R" 1 Jan 2027; Claude showed it is the same part |
| Left legs | `out/09_left` (LG-01L, LG-03L, LG-05L, LG-06L plus reused parts) | checked, 1 Jan 2027 |
| Battery | 3S LiPo 5500 mAh; pack not yet bought | B-P3-19 |
| Electronics | blueprint §5.7 list (from Eric's Bill of Engineering Materials) | B-P3-19 |
| Long link | model the LG-04B (623ZZ) limbs in the robot assembly | B-P3-12 |
| Print | PLA, FDM; modular parts within 180 mm cubes, bolted after printing | blueprint; Eric, 1 Jan 2027 |
| Emergency stop | the master switch, for now | Eric, 1 Jan 2027 |

## 3. Frames and placements

### 3.1 Robot frame

- Origin: on the robot centreline, at the height of the roll axes, midway between the front and rear roll disc faces
  (= the RM-01 centre).
- X forward, Y up, Z to the robot's right.
- Right roll axis: Y 0, Z +53.0. Left roll axis: Y 0, Z −53.0 (spacing 106.0, blueprint §5.2).
- Eric's SolidWorks frames: right limb "SW" = robot − (0, 0, 53); left limb "SW" = robot − (0, 0, −53). Y is the same
  in all of them.

### 3.2 Placing the existing sub-assemblies (translations only)

| Sub-assembly | Its own frame | To robot |
|---|---|---|
| Right front limb (`out/07_leg/...LL623.step`, `cad/leg/limb.py`) | right limb frame | + (0, −9.75, +43.0) |
| Left front limb (`out/09_left/...LL623.step`, `cad/left/build_left.py`) | left limb frame | + (0, −9.75, −63.0) |
| Right roll servo assembly (RM-01 + 2 kitted servos) | RM-01 mount frame | + (0, 0, +53.0) |
| Left roll servo assembly (`out/09_left/LEFT_ROLL_SERVO_ASSEMBLY.step`) | RM-01 mount frame | + (0, 0, −53.0) |
| Right rear limb | right limb frame, hub turned (§3.3) | + (−215.60, −9.75, +43.0) |
| Left rear limb | left limb frame, hub turned (§3.3) | + (−215.60, −9.75, −63.0) |

The rear roll servo is the RM-01 kit at `LOC_L` (disc face at mount X −72.15, disc facing −X).
In the roll servo assemblies, the kit at `LOC_R` drives the front hub and the kit at `LOC_L` drives the rear hub.
Remove the turning output parts of both roll kits from the static set, as `limb.roll_bodies()` does for `R`.

### 3.3 The rear hub (MH-01 turned)

MH-01 turned 180° about the axis through its top face (hub frame: the axis parallel to hub Z through hub (X 0, Y 45.25))
differs from MH-01 only at the two ends. Claude checked this: the roll boss with its 4 holes, the 625 journal and the
floor cable channel swap ends together. So the rear hub has the roll boss at its **front** end, and the cable channel
still runs to the roll end.

- Rear limb = front limb with **only** MH-01, BR-01 and the 4 MH-02 screws turned about that axis. The kits and the
  whole leg stay where they are in the limb frame: servo 1 sits in the pocket that servo 2 used, and the reverse.
  Both pockets are identical. In the right limb frame the axis is parallel to Z through (107.80, 9.75).
- Then the whole rear limb moves −215.60 in X. Reason: the turned boss face sits at limb X 143.45, and it has to land on
  the rear disc face at robot X −72.15.
- **Check it:** zero interference between the turned hub and both kits; BR-01 on the journal; boss face line-to-line on
  the rear roll disc.
- Resulting hips [model]: front H at robot X +94.05, rear H at −121.55. Hip-to-hip 215.60 (rev4 210.3); hips'
  midpoint −13.75.

### 3.4 Interface numbers (measured by Claude from the current CAD, robot frame, right side; mirror Z for the left)

| Item | Value |
|---|---|
| RM-01 envelope | X −69.05..69.05, Y −48.25..18.25, Z 33.00..71.50 (body tabs on the inboard side, Z 33) |
| RM-01 body tabs | M3 holes at X ±50, Z = 53 − 15 = 38.0. Top tab bearing face Y +16.75, bottom tab bearing face Y −48.25. Captive nuts in the tabs, slots open inboard. Bolt length limits in the RM-01 docstring (top: plate + 4.5 max) |
| Clear width between the two RM-01s | Z −33.0..33.0 (66.0) |
| Front hub (MH-01) | X 72.15..146.45 (journal end 140.45..146.45), Y −36..36, Z 33..73 |
| BR-01 625-2Z on the front journal | X 141.45..146.45, Y −8..8, Z 45..61 (Ø16 × 5, centred on the roll axis). Rear: X −146.45..−141.45 |
| Hub side (hub + kits) at roll −20..+20 | comes no closer to the centreline than Z 22.24 (at ±20°; 33.00 at 0°), within Y −40.90..40.90, for X > 69.15 |
| Servo plugs and cables | not modelled. Reserve a 15 mm deep keep-out below each kit back opening (`kit/interface.py` `CABLE_DEPTH`, `CABLE_WINDOW`): it rolls with the hub |
| Roll range | ±20° (blueprint §5.1) |
| Ground at the start pose | Y −231.0 (F at Y −222.00 on all four legs, plus the 9.0 foot radius) |

## 4. The reference chassis (rev4 `chassisv3.STEP`) and Yertle

**rev4 chassis (chassisv3, its own frame: X left-right, Y up, Z fore-aft):**
- two side roll servo mounts (110 long) form the sides;
- a top cover and a bottom cover span between them (86 wide, 138 long) and tie the sides together;
- a top shoulder rail (39 wide) and a bottom shoulder rail (19.5 wide) run on the centreline from each end of the
  covers out to an outer shoulder plate;
- the outer shoulder plates (130 × 70 × 5) each carry two SKF 625 bearings, one per hub journal.

Read the bodies with `cad/measure/inspect_step.py cad/reference_chassis/chassisv3.STEP`.

**Yertle** (Jerome Graves, open source; the STEP is not in the repo) uses the same SpotMicro body:
- a core box: two chassis side plates and two inner shoulder plates;
- top and bottom shoulder rails out to outer shoulder plates that hold the shoulder bearings;
- the battery lies on the floor of the core box;
- an electronics plate on 10 mm spacers sits above it;
- top, bottom, front and rear covers and a shell close it.

## 5. What to build

Part numbers: CH-xx frame, EL-xx electronics placeholders, BT-01 battery, CV-xx covers. Names in capitals as in the
rest of the project. The split below is a starting point. Merge or split parts where printing needs it, and say why.

### 5.1 Frame (CH)

- **Core:** top deck and bottom deck bolted to the RM-01 tabs (4 bolts each side per deck), tying the two roll servo
  mounts together (rev4 top and bottom covers).
  - The bottom deck is the battery floor.
  - The top deck carries the electronics or an electronics plate on standoffs.
- **Shoulders:** top and bottom rails on the centreline, front and rear, out to a front and a rear **outer shoulder
  plate** that holds the two BR-01 625 bearings (outer ring seat Ø16.0 line-to-line, like the other bearing seats; the
  print fit is tuned later).
  - Rails and plates must clear the hub side over ±20° roll (§3.4), plus the cable keep-out, with at least 2.0 mm.
  - Nothing may touch the hub except BR-01.
- **Front-rear symmetry:** the bearings sit at X ±(141.45..146.45), so the frame can be symmetric front to back. Use one
  part twice where you can (front and rear rails, front and rear plates), as the rev4 chassis does.
- **Stiffness:** the outer shoulder plates carry the legs' loads through the bearings. Give the load path from plate to
  rails to core; FEA comes later.
- **Fasteners:** M3 bolts into captive hex nuts (AF 5.7 pockets as in the kit and the hub), clearance holes Ø3.4.
  No self-tapping screws into PLA structure.

### 5.2 Battery bay (BT-01)

- BT-01 is a placeholder pack of 5500 mAh 3S. **Reference pack (Eric accepted a pack about 138 mm long, 1 Jan 2027): Gens Ace 5500 mAh 3S 60C hard case,
  138.5 × 46.9 × 38.8 mm, 376 g** (retailer listing; confirm the datasheet and cite it).
- The bay: **in the core, between the two RM-01s, on the bottom deck, centred on the robot's centreline and
  fore-aft on the hips' midpoint as far as the core allows**. Interior at least 141 × 49 × 41 mm, with a strap or
  clamp bar.
- The hub side leaves only about ±22 mm at the ends (§3.4), so the pack cannot extend past the RM-01s. If no
  arrangement fits, stop and flag it with the numbers. Do not move the battery outside the core.
- The pack must come out for charging without taking the electronics off: bottom hatch or side access. Flag your
  choice.
- Fuse and holder next to the battery (BEME); XT60 reachable.

### 5.3 Electronics placeholders (EL)

- One placeholder per item in blueprint §5.7. Simple boxes and cylinders at the real outline size: board outline,
  tallest component or stack height, connector keep-outs where cables plug in.
- **Look up every size and mass in the maker's datasheet and cite the URL in the part docstring.** Known:
  RPLIDAR C1 55.6 × 55.6 × 41.3 mm, 110 g (Slamtec spec page).
- Where no datasheet gives a value, use an envelope 20% larger and tag it `[assumed]`.
- Include: Pi 5 with the AI HAT and the Active Cooler as one stack, ESP32-S3 dev board, Waveshare Bus Servo
  Adapter (A), 2 buck converters, BNO085, MLX90640, Pi Camera Module 3, US-100, MAX31856 breakout, ZE07-CO, INA226,
  voltage sensor, bulk capacitor, fuse holder, master switch, 2 × 40 mm fans, XT60 pairs.
- **Placement rules:**
  - Pi stack, ESP32, servo adapter, bucks: on the top deck or an electronics plate under the top cover, with a cooling
    path (fan in, fan out) across the Pi.
  - BNO085: as near the robot centre of mass as you can, axes parallel to the robot frame.
  - RPLIDAR C1: on top, centred or rear-centre. Its scan plane must see 360° over every other part of the robot in
    every gait pose, including the legs at their highest. Report the lowest scan height that gives that.
  - Pi Camera 3, MLX90640, US-100: in a front nose, facing forward. Camera and thermal camera side by side with
    matching fields of view. Give the downward tilt you chose `[assumed]`.
  - ZE07-CO: front, with an air inlet in the nose cover.
  - Thermocouple: a probe port at the front; MAX31856 inside, away from the nose.
  - Master switch: reachable from outside with the covers on, at the rear top. It must cut servo power (see §8).
- **Reserve** (no part yet, a named empty envelope and a mass allowance only):
  - a nozzle mount zone on the front top;
  - a hose entry at the rear with room for a strain relief;
  - the pump, temperature sensor, flame sensor and AI HAT details the BEME lists as open.
  Give each reserve's size.

### 5.4 Covers (CV)

- Top cover, bottom cover or belly pan (with the battery hatch if you chose a bottom hatch), nose cover with sensor
  windows, rear cover with the switch and hose entry.
- Fan vents as stadium slots.
- Non-structural: 2.0 mm walls, bolted or snapped to the frame.
- Covers must clear the legs and hubs over the roll range and every gait pose (§7), with at least 2.0 mm.
- FeatureWorks rule: build covers from extrudes and cuts. Do not use shell features; cut the inside out as a pocket.

## 6. Modelling and print rules

- Leg brief §6 and §7 apply to every CH and CV part:
  - analytic faces only
  - build order: base extrude or revolve, then bosses, cuts, holes, and chamfers last
  - one valid solid per part
  - docstring with STATED / MEASURED values and sources
  - theme
- Placeholders (EL, BT) only need to be valid single solids, named and coloured. Use an electronics colour
  (add `pcb_green` 0.10, 0.35, 0.20 and `battery_blue` 0.12, 0.25, 0.60 to `COLOURS`).
- Export every part with `lib.common.export_part` (AP214, named `<PN>_<NAME>`, coloured) and assemblies with
  `write_assy`.
- **Modular parts (Eric, 1 Jan 2027):** the printer's bed size is not known, so build the frame and covers from
  modules that are bolted together after printing. Keep every part inside **180 × 180 × 180 mm** [Default, fits
  common 220 mm beds with margin]. Split longer parts with bolted lap joints (M3 + captive nuts), and list every
  joint and why it is there.
- Walls ≥ 2.0 mm around holes and nut pockets; parts print flat; record any part that needs supports.

## 7. Checks (`cad/chassis/build_chassis.py`, stages like `cad/leg/build_leg.py`; all must pass)

1. **Each part:** re-import; one valid solid, AP214, name, colour; analytic faces only (CH and CV); fits the print
   bed.
2. **Rear limbs:** the turned hub checks in §3.3. Then the limb static, sweep and roll checks on the right rear and
   left rear limbs, as `build_leg.py` / `build_left.py` run them. **The roll check is new for the rear limbs:**
   - the leg's front end (crank, short link, rocker) now faces the RM-01's rear flange;
   - report the nearest pair at ±20°;
   - don't change any leg or hub part if it fails: flag it.
3. **Static, whole robot at the start pose** (roll 0; each leg at `L._pose(L.leg(), leg_model.START_FOOT)`,
   foot at limb (104.05, −212.25), with the groups moved by `L.placement`):
   - zero common volume (> 1e-3 mm³ fails) between every pair of bodies;
   - the only allowed contacts are the designed ones: bearing seats, bolts in clearance holes, line-to-line faces;
     list them.
4. **Sweep** (all 60 gait and stand-up poses, each limb): every moving leg body against every frame, cover,
   electronics and battery body. Zero interference. Report the minimum distance per pair and the pose.
5. **Roll** (±20° in 5° steps, reference pose and gait extremes, each limb): hub side and leg against the frame, covers
   and electronics. Zero interference, at least 2.0 mm (§5.1, §5.4). Report the minima.
6. **Masses and centre of mass:**
   - masses: solid PLA 1.24 g/cm³ `[assumed]`; steel 7.85 `[assumed]`; each servo 55 g `[datasheet]`, placed at its
     solid's centroid; placeholders at their datasheet masses.
   - table by group (4 limbs, 2 roll assemblies, frame, electronics, battery, covers) against blueprint §5.6;
   - total mass and what is left of the 4.5 kg for hose, nozzle, valve, wiring and fasteners not modelled;
   - centre of mass in the robot frame, and its offsets from the hips' midpoint (X −13.75, Z 0). **P3-4 gate: within
     10 mm of the chassis centre, or the foot placement adjusted to suit.** Report both numbers; don't declare the
     gate, Eric does.
7. **Crawl rerun:**
   - add options `--hip-front` / `--hip-rear` (hip X relative to the chassis centre) to `scripts/crawl_stability.py`,
     with the defaults unchanged. Today `hip_x()` uses `HUB_SPACING` 210.3 and `HIP_BEHIND_HUB` 10.0 (rev4);
     the new options override it;
   - run `--sway 25` with the new hips (+107.80 / −107.80 about their midpoint) and `--com-x` / `--com-y` from
     check 6, at 4.5 kg and at the computed mass;
   - report margin, foot loads, servo torques and the start offset that centres the footprint;
   - `leg_model.py --check` and `--selftest` must still pass.
8. **Ground clearance** at the start pose: lowest robot point other than the feet, above Y −231.0.

## 8. Safety (blueprint §5.8, O13): design space for these, raise the rest

- **The master switch is the emergency stop for now (Eric, 1 Jan 2027).** It must be reachable from outside with the
  covers on, at the rear top, and cut servo power. Mark it clearly (red cover area or label recess).
- Fuse next to the battery, before the switch.
- The battery comes out to charge. Charge it outside the robot, in the LiPo bag (BEME).
- **PLA near fire:** keep the thermocouple probe and the nose away from the battery. Record the distances.
- Record, don't design: loss-of-link behaviour, safe power-up and the stand or tether for first tests.

## 9. Working with parallel agents

**Lead agent (you):**
1. Write `cad/chassis/robot_interface.py`: the frames and placements in §3, the interface numbers in §3.4, the bays
   and keep-outs. It must check itself: run it, assert the hips at +94.05 / −121.55 and BR-01 at the numbers in §3.4.
2. Build the skeleton robot (4 limbs + 2 roll assemblies) and the check harness (§7, checks 2–5, against an empty
   frame).
3. Commit.

**Then in parallel:**

| Agent | Task | Needs |
|---|---|---|
| A, frame | CH parts (§5.1), one script each, its checks | `robot_interface.py` |
| B, electronics | EL / BT placeholders with datasheet lookups (§5.2, §5.3), layout in the bays | `robot_interface.py`, A's deck outlines (agree a deck interface in `robot_interface.py` first) |
| C, limbs | the rear limbs (§3.3, check 2), then the whole-robot sweep and roll harness | `robot_interface.py` |

**After A and B:** agent D builds the covers (§5.4). Then the lead integrates, runs checks 3–8, renders (4 views of the
whole robot, plus close-ups of the core, the nose and the battery bay) and writes the report.

**Memory:** one heavy CAD process per agent, at most two sweeps at the same time. Bounding-box filter before any
boolean, as `cad/leg/limb.py` does.

## 10. Reporting

- `out/10_chassis/PROGRESS.md`: a dated line per commit.
- `out/10_chassis/CHASSIS_LOG.md`:
  - every part: stated, measured and chosen values (tagged), sources;
  - the clearance tables;
  - the mass table;
  - centre of mass;
  - the crawl results;
  - flags.
- **Proposed blueprint diffs** (do not edit the blueprint): give each as a row with ID, section, old, new, reason,
  affects custom instructions?, state = Proposed. Expected:
  - §5.2: hub planes, hip positions, foot track, ground clearance, chassis centre of mass;
  - §5.6: mass budget;
  - §5.7: battery bay and pack;
  - L4: O5–O7.
- **Flags: record, don't decide.** One list with a recommendation each. Known ones to start with:
  - cover colour;
  - battery access (hatch or side);
  - LiDAR height;
  - camera tilt;
  - anything that needed a change to a leg, hub, kit or RM-01 part.
- Draft PR description:
  - what was built;
  - check results with numbers;
  - masses and centre of mass;
  - crawl results;
  - flags;
  - the renders to look at first;
  - end with your environment's PR attribution line.

## 11. Don'ts

- Don't edit the blueprint, `CLAUDE.md`, `scripts/leg_model.py`, anything in `cad/reference_*`, or any leg, hub, kit,
  servo or RM-01 part. The only script change allowed is the two crawl options in §7.7, with defaults unchanged.
- Don't move pins or roll axes. If something only fits with such a change, flag it with the number.
- Don't design wiring or electronics circuits; placeholders only.
- Don't commit large temporary files. Render PNGs at about 150 dpi.
