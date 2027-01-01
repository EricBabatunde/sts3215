# Handover: fire-fighting quadruped

**Date:** 1 January 2027 | **Blueprint revision:** 1.11 | **Stage:** P3-4, chassis and the whole robot's mass and centre of mass. P3-3 is complete. The left front limb is built and checked; the chassis build runs in a cloud session from `docs/tasks/chassis_brief.md`

This file moves the project into Claude Code in VS Code. It explains the aim, what has been done and where to continue. It does not replace the blueprint, which is binding.

## 1. Start here

1. Read the blueprint in `docs/`, Part I and Part II. Its "Current position" (§9.2) was written before the hub and leg were rebuilt, so section 2 below is newer on progress only.
2. Read this file, then the guide in `docs/`.
3. Check the scripts:
   ```
   pip install -r scripts/requirements.txt
   python scripts/leg_model.py --check
   python scripts/leg_model.py --selftest
   python scripts/crawl_stability.py --sway 25
   ```
   Expected: `--check` differences within 0.01 mm; `--selftest` errors about 1e-13; margin 19.6 mm, servo 1 10.1 / 5.3 and servo 2 9.7 / 5.2 kgf·cm (peak / rms). All three were run on 30 December 2026 and gave these values.
4. Tell Eric in a few lines what you understand the current stage to be, then continue with section 5.

| Path | What it is |
|---|---|
| `CLAUDE.md` | Standing rules, loaded automatically by Claude Code |
| `docs/` | The binding blueprint (rev 1.7), the leg and gait guide, and `tasks/`: the briefs for the leg and the foot |
| `scripts/leg_model.py` | Leg geometry, kinematics, motor tables |
| `cad/leg/`, `out/07_leg/` | The leg in CadQuery, and its STEP files, log, progress and pictures |
| `scripts/crawl_stability.py` | Four-leg stability, foot loads, servo torque |
| `scripts/step_measure.py` | New helper: lists part volumes, solid masses, positions and hole centres from a STEP file |
| `cad/reference_24dec/` | Old CLS6336HV assemblies, plus the STS3215 servo model |
| `cad/current/` | Put new STEP exports here |
| `docs/images/` | Chassis measurements of 13 December 2026: wheelbase, track, roll axis height |

You cannot open native SolidWorks files. Ask Eric for a STEP export (AP214) or for readings. Old motor CSVs and trace exports are not included; the CSVs are retired and must not be reused after the rework.

## 2. Where the work stands

| Item | State | Source |
|---|---|---|
| Planar leg, roll axis, single-leg torque runs (P1, P2) | Passed on the old servo CAD and the old stance; must be repeated | Blueprint L6 |
| Servo, battery voltage, stance, hub orientation | Decided | Blueprint D-05 to D-07, D-19, A-02 |
| Hub, mounts and roll servo assembly | **Rebuilt for the STS3215** | Eric, 26 December 2026 |
| Interference check of the rebuilt hub and roll mount | **Done** in CadQuery and in SolidWorks (limb at roll -20 / 0 / +20 deg): no interference | Eric, 27 December 2026 |
| Leg, links, `Servo CAM offset mod` and other leg parts | **Done:** LG-01 to LG-09 (`cad/leg/`), all recognised by FeatureWorks | Eric, 27 December 2026 |
| New pin readings and `leg_model.py` update (P3-2) | **Pins done** (`--check` 0.01 mm, `--selftest` 1e-13); start pose 240 below H, 10 ahead; script work done: all generators start at the start pose and take gait, start foot, start phase and loads as arguments | 27 December 2026 |
| Foot (LG-08) | **Soft treaded sole** (TPU 85A) that slides onto a T-rail on the tibia: round about F, R 9.0, crown R 16.0 (B-P3-15, B-P3-16). Sensor pocket between rail and sole. Limb checks rerun and passed; motor and force tables byte-identical. Two versions since 30 December (F23): `LG-08_FOOT.step` for SolidWorks and the motion studies (plain sketch-and-extrude features only: base extrude, one cut for two flat 30 deg bevels instead of the crown, ear, T-slot, hole; no grooves; planes and cylinders only, because FeatureWorks did not fully recognise the revolve and chamfer versions) and `LG-08_FOOT_PRINT.step` with the full crown and grooves, for printing and for any ground-contact study. Next: FeatureWorks on `LG-08_FOOT.step`. Material to be confirmed before printing (O16). Open flags F12, F18, F20 to F23 in `LEG_LOG.md` | 30 December 2026, branch `foot-featureworks` |
| Four-leg motor tables | Waiting for P3-3 | |

Eric's validated assembly is `rev4 limb assembly`, not rev3. Its seven joint pins match `leg_model.py` within 0.04 mm.

## 3. The project in brief

The robot walks a CO2 hose and nozzle to a fire. The cylinder stays off board. It has four legs with three servos each. Servo 1 turns the femur. Servo 2 drives the tibia through a crank, short link, rocker and long link. The roll servo swings the whole leg sideways. The leg is a rocker six-bar, not a five-bar.

The first usable result is the whole robot crawling forward in SolidWorks Motion Analysis with ground contact. Nothing is bought or built before simulation is finished, and there is one build only.

**How it got here:**
- An early five-bar model was wrong and was retired. The six-bar model is derived from measured pin centres.
- The design mass came down from 23 kg to 15 kg to 4.5 kg, because the first two were far beyond the servos.
- The DS3230 servo was replaced by the 12 V STS3215, which reports load and temperature. Its continuous limit is lower, so the leg had to stand taller.
- The original stance would tip in a crawl (margin -29.9 mm). The feet are now centred under the chassis, duty is 0.8, and the body sways towards the supporting feet.

## 4. Weight and efficiency

### 4.1 What 4.5 kg means

**4.5 kg is the ceiling for the complete robot, hose and nozzle included. It is not a target to fill.** It comes from the servo's continuous limit: 10 kgf·cm rms, its rated load [datasheet]. Rms torque is the steady torque that would heat the motor as much as the varying one, so it decides whether the servo survives continuous walking. The peak limit is 24 kgf·cm, 80% of stall.

In the 240 mm crawl with the STS3215 limb [model, 30 December 2026, level ground, ideal ±25 mm sway, centre of mass at the chassis centre, no leg mass, inertia, friction or hose drag]:

| Robot mass | Largest foot load | Servo 1 peak / rms | Servo 2 peak / rms | Servo 1 rms margin |
|---|---|---|---|---|
| 4.5 kg | 2.36 kgf | 10.1 / 5.3 | 9.7 / 5.2 | 47% |
| 4.0 kg | 2.10 kgf | 9.0 / 4.7 | 8.7 / 4.6 | 53% |
| 3.5 kg | 1.83 kgf | 7.8 / 4.1 | 7.6 / 4.1 | 59% |

The rev4 linkage gave 17.2 / 9.5 and 16.3 / 9.0 at 4.5 kg, a margin of 5%. The gain comes from the re-optimised linkage (B-P3-11).

- Torque scales directly with mass: **each 100 g removed cuts servo 1 rms by about 0.12 kgf·cm.**
- One foot carries up to about half the robot, not a third.
- Without sway, servo 1 rms is 6.3 and the mass limit 7.1 kg, but the stability margin falls to 2.6 mm. The sway is needed for balance, no longer for torque.
- A sideways force of 30% of the load, held through the whole stance, would take servo 1 to 11.6 and roll to 14.3 rms, over the limit (F20). Real side forces come from P4-4 and P6.
- Dynamic effects are not in these figures. Weight saved now is the reserve for them.

### 4.2 Mass budget

The table is still the rev4 CAD. The new right front leg, linkage and foot with all bearings and screws, is 202.8 g [model, solid PLA, sole in TPU]; the new hub, mounts and kits add 285 g per robot (B-P3-10). The full budget is redone in P3-4.

| Item | Mass |
|---|---|
| Four hub-and-leg groups, about 378 g each | 1.51 kg [measured, old CAD, solid PLA] |
| Chassis with four roll servos | 0.547 kg [measured, old CAD] |
| Electronics including battery | 1.0 kg [assumed], a fixed allowance (D-16) |
| Identified total | 3.06 kg |
| Left for covers, hose, nozzle, valve, wiring | 1.44 kg |

These use 60 g per servo. The STS3215 is 55 g, which saves about 60 g over 12 servos. The rebuilt hub may be larger, so re-measure everything before quoting a new total.

Where the printed mass sits in one old leg [model: STEP volume x 1.24 g/cm³, solid PLA]:

| Part | Solid mass | | Part | Solid mass |
|---|---|---|---|---|
| Tibia (`realLegRIGHT Lower Leg simple`) | 61.2 g | | Long link | 7.8 g |
| Femur (`RIGHT upper leg`) | 46.9 g | | Short link | 3.1 g |
| Rocker (`Servo CAM offset mod`) | 19.4 g | | Bearing washer | 2.2 g |
| Hub (old) | 45.1 g | | Foot pad | 1.8 g |

The linkage parts, without the hub, total about 142 g per leg, or 570 g for the robot. A 20% cut there saves about 114 g, or about 0.24 kgf·cm of servo 1 rms. **The tibia and femur are 76% of that mass, so start with them.** The links are already light and carry the drive forces, so leave them until last.

**Check this:** the blueprint gives 200.05 g for the leg linkage. The printed parts plus bearings, screws and bushes come to about 170 g even if all the metal is steel. At least 30 g per leg (120 g per robot) is unexplained. In SolidWorks, compare Mass Properties part by part and look for a wrong material, a mass override or a duplicate part. `rev4` does contain two `Servo Disc` parts at the hip; keep one, although it explains only a gram or two.

### 4.3 How to save weight without losing the leg

1. **Fix the interfaces first:** pin centres, bearing seats, disc bolt pattern, link planes. Lightening must not move them.
2. **Remove material where it does little.** Keep section depth, because bending stiffness rises with depth cubed. Open up the middle of the femur and tibia with pockets or a truss, and keep full material around pins, bearing seats and bolt holes.
3. **Prefer mass savings low on the leg** when two options save the same grams. The tibia and foot move fastest in the swing, so they cost the most inertia. Weight in the leg alone already gave servo 1 about 1.0 kgf·cm rms at the old stance [simulated], about 10% of the new limit.
4. **Cut part count** where one print can replace a part, washer and screw, unless it makes assembly or a one-servo test fit harder.
5. **Use real print settings late.** Solid PLA is a cautious mass figure (A-05). Keep it for simulation until walls, infill and material are chosen. PLA also softens near 60 °C [assumed] and the servo limit is 60 °C [datasheet], so the final material is open (O12).
6. **Confirm by FEA in P7** before calling a thin section safe: dynamic factor 2, safety factor 3 for prints and 2 for metal [assumed], the whole robot on one foot as a stumble case, and buckling of the long link. Until then, treat a lightened part as provisional.
7. After each lightened version, record part mass, robot total and centre of mass. No per-part mass target has been agreed. Propose one if it helps.

### 4.4 Efficiency: reduce torque by geometry first

The figures in this table are from the rev4 linkage. The trends hold; for current values run `crawl_stability.py`.

| Lever | Effect on rms torque [model, 4.5 kg] | State |
|---|---|---|
| Stand taller, 212.7 to 240 mm | Servo 1 13.8 to 10.5, servo 2 13.1 to 10.1 | Decided |
| Sway ±25 mm | Servo 1 10.5 to 9.5; margin 2.7 to 19.4 mm | Decided; the real sway pattern is P4-1 |
| Centre the feet under the chassis, duty 0.8 | The crawl stops tipping | Decided |
| Keep the centre of mass central | 15 mm forward costs about 11 mm of margin and raises servo 1 rms to 10.3 | Battery position open (O6) |
| Shorter crank, 25 instead of 35 mm | Servo 2 down about 24%, but 47° of travel instead of 36° | Option only. Leave until the 35 mm version is validated |
| Go above 240 mm | 245 mm gives 8.8 rms, but the knee reaches 143° and the smallest joint angle 47° | Not chosen; 240 mm is the balance point |

Less torque also means less current, less heat and a smaller battery, which saves weight again.

**Roll servo:** `crawl_stability.py --side 0.3` prints it: 10.8 peak / 5.5 rms kgf·cm at 4.5 kg with ideal ±25 mm sway and no side force [model, STS3215 limb and foot]. That is inside the limits, but a real, slower sway will differ. Check it in P3-3 and P4.

## 5. The leg rebuild

**Sections 5.1 to 5.4 are history:** they describe the start of the rebuild, on rev4 geometry. The current pins are in the blueprint, §5.1. The current state is in 5.5, and the next steps in 5.6.

### 5.1 What `Servo CAM offset mod` is

It is the **rocker**: the plate that turns freely about the hip H on the 61705 bearing. It carries pin Q (short link) and pin P (long link). It is not the servo 2 crank. The guide names it as the rocker, and the STEP file agrees: its holes sit at H, P and Q. Ask Eric what the current modification changes before advising on it.

### 5.2 Hold these

Keep all pin positions. If any pin moves, the earlier motion and torque results no longer apply, and the foot path must be designed again. Changing part shapes is fine.

Limb assembly frame, CAD start pose, foot at (122.24, -188.43, 53.77):

| Point | X | Y | Part features at this point |
|---|---|---|---|
| H hip, servo 1 | 95.15 | 24.25 | Femur bolted to disc; rocker on 61705 bearing |
| C servo 2 | 115.15 | -4.75 | Crank disc |
| A crank pin | 147.26 | 9.10 | Crank to short link |
| Q | 129.30 | 50.36 | Short link to rocker |
| P | 62.24 | 51.89 | Rocker to long link |
| B | -0.05 | -63.35 | Long link to tibia lever |
| K knee | 28.23 | -87.20 | Femur to tibia, two 623 bearings |

This is not the pose in `PINS`: the CAD start pose has the foot 9.75 mm lower. Do not mix the two sets.

| Pair | Length | | Pair | Length |
|---|---|---|---|---|
| H to K, femur | 130.0 | | A to Q, short link | 45.0 |
| K to F, tibia | 138.1 | | C to A, crank | 35.0 |
| P to B, long link | 131.0 | | K to B, lever | 37.0 |
| H to P and H to Q, rocker | 43.0 each | | Rocker angle Q to P | 102.6° |

These lengths are for checking CAD only. The model derives them from pins.

### 5.3 STS3215 interface facts

| Feature | Value |
|---|---|
| Case | 45.22 x 24.72 mm; shaft 10.11 mm from the near end [STEP, matches the Waveshare drawing] |
| Across both discs | 38.0 mm in STEP, 37.25 mm drawn. **Unresolved:** allow up to 0.75 mm of shim |
| Case screws | M2, through the wall. Maximum entry 3.0 mm rear, 1.6 mm front |
| Hub pocket, advice | 45.6 x 25.1 mm (0.2 mm clearance per side [assumed]); 3.9 mm wall between pockets; about 62 mm hub height |
| Femur bolt pattern | The four old holes fit the new disc within 0.1 mm, so the femur mounting can stay |
| Hip disc outer face | Z = 34.35 in the limb frame |
| Crank arm outer face | Z = 36.55 in the limb frame, to keep the links in their present planes |

- **Crank:** there is no horn arm any more. Make a separate arm that bolts to the disc and carries pin A 35 mm from C. Do not use a disc hole as the crank pin: at 7 mm radius the linkage cannot complete the gait.
- **Crank boss:** a 19.2 mm boss on the disc clears the old rocker by 6.1 mm. Recheck this if the rocker changes.
- **Frames:** motor assembly frame + (105.15, 9.75, 30) = limb frame.

Smallest leg-to-roll-mount gap at 20° inboard roll, old leg parts with a simplified new mount [model]:

| Mount shape | 240 mm gait | Old 212.7 mm gait |
|---|---|---|
| Existing mount | 8.4 mm | 3.6 mm |
| 3 mm outboard wall stopping at Y = -15 in the mount frame (advised) | 8.2 mm | 3.3 mm |
| Full 3 mm outboard wall | 5.1 mm | 0.2 mm |

Low poses matter for standing up and lowering. These gaps leave out print tolerance and flex, and must be repeated with the real new parts. Whether Eric's rebuilt parts follow the pocket, hub height and wall advice is not known.

### 5.4 Do next, in order

1. **Ask Eric for STEP exports** of the rebuilt motor assembly and roll servo assembly in `cad/current/`. Check servo fit, disc faces, H and C positions, wall thickness and the roll axis. This is the outstanding P3-1 check.
2. **Support the leg rebuild** part by part: crank arm, rocker, short and long links, femur, tibia, foot. Check each export with `step_measure.py --holes` against 5.2, and record its mass against 4.2.
3. **Meanwhile, prepare the scripts for P3-2.** This needs no CAD. In `leg_model.py`, `--poses`, `--p2force` and `--softstart` have the old gait built in: 115 mm stride, duty 0.75, the old start foot, and 1.5 and 2.25 kgf loads. Expose duty, start foot and load as arguments. Existing defaults must still give identical output. Also add a force table that follows the changing foot load from `crawl_stability.py`. A constant 2.25 kgf through the stance gives servo 1 about 14.9 kgf·cm rms over the stance [model], which would fail the 10 kgf·cm limit even though the real crawl load gives 9.5.
4. **Assemble the new limb** and check interference at roll -20°, 0° and +20°. Record the minimum clearance (O9, F-05).
5. **Close P3-1** when everything fits with no interference and Eric confirms. Then go to P3-2.

### 5.5 Right front limb, 30 December 2026

The leg parts were rebuilt in CadQuery (LG-01 to LG-09, `cad/leg/`, `out/07_leg/`) and merged through pull request 1. The current assembly is `out/07_leg/RIGHT_FRONT_LIMB_ASSEMBLY_LL623.step`.

- **New since then:** the foot is a soft treaded sole on a T-rail (B-P3-15, B-P3-16); pull requests 2 and 3 merged it, the servo covers and the ST-01 fix into `main` on 30 December 2026. The sole then got a FeatureWorks version (F23), on branch `foot-featureworks`.
- Eric's decisions are in blueprint revisions 1.4 to 1.7 and in `out/07_leg/LEG_LOG.md`, section 3.
- **Flags still open:** F10, F12, F15, F17, F18, F20, F21. They are listed at the top of `out/07_leg/PROGRESS.md` with when each one is due.

### 5.6 Do next, in order

1. **Eric:** rebuild LG-08 and the ankle of LG-06 in SolidWorks from `out/07_leg/FOOT_REBUILD.md`, and check the volumes and the trace point given there.
2. **Eric:** fit both in the limb and run Interference Detection. Expect contact only.
3. **Then P3-3** (section 6.3): sign test, 12-pose interference, 10 N foot load, gait trace, soft-start torque runs. Tables and results live in `out/08_motion/`, one folder per stage with a README of run settings.
   - **P3-3 a passed, 1 January 2027:** whole trace 0.005 mm rms, 0.009 mm max [simulated]; all three motor signs as the model. Run 1 failed because the roll motor ran as Velocity although the dialog showed Displacement: re-select the value type and reload the table after editing a motor.
   - **P3-3 b passed, 1 January 2027:** `out/08_motion/p3-3b_poses/`, 18.5 s. Trace 0.004 mm rms; 0 interferences; long link to roll mount 0.99 mm at −20° roll (foot inboard) in all four gait poses, which confirms O9 (sign corrected in blueprint rev 1.8, B-P3-17).
   - **P3-3 c passed, 1 January 2027:** `out/08_motion/p3-3c_footload/`. 10 N up at F, motors held: 301 / 378 / 410 N·mm against 301.4 / 377.7 / 410.0 predicted. Run 1 read 133 / 549 / 396 because the force followed the picked rim edge's normal (15° off vertical): give a Motion force an explicit direction (Top Plane).
   - **P3-3 d planar passed, 1 January 2027:** `out/08_motion/p3-3d_gait/`, 8.0 s, stride 115, duty 0.8, roll held. Trace within 0.001 mm of the model at every table row; stance flat to 0.039 mm; lift 25.001 mm.
   - **P3-3 d sway passed, 1 January 2027:** `out/08_motion/p3-3d_gait_sway/`, same gait with ±25 mm sideways sway, all three motors moving: 3-D trace 0.0004 mm rms, 0.0009 mm max.
   - **P3-3 e passed, 1 January 2027:** `out/08_motion/p3-3e_softstart/`, soft-start crawl with ±25 mm sway and the right-front foot's crawl load (peak 2.35 kgf), `--crawl-load FR`. Gravity off: rms within 0.2 % of the model on all three motors. Gravity on, real masses (leg 182.72 g, motor hub assembly 214.91 g, servo 55.07 g material-derived): peak / rms servo 1 10.24 / 5.30, servo 2 8.39 / 4.65, roll 14.31 / 7.28 kgf·cm; limits 24 / 10.
4. Merge pull request 2, then `servo-covers-featureworks` into `main`, when Eric has reviewed them.

### 5.7 P3-4: left limb and chassis, 1 January 2027

- **Left front limb built and checked** (`out/09_left/`, `cad/left/`, branch `p3-4-left-chassis`).
  - New parts: LG-01L, LG-03L, LG-05L and LG-06L, exact mirrors of the right parts.
  - Reused unchanged: every other part, including MH-01, MK-02 and RM-01. The servo is the real servo, placed in the
    mirrored kit.
  - Checks: static and 60-pose sweep pass with 0 interferences; roll ±20° gives 0.989 mm, equal to the right limb's to
    0.0000 mm.
- **Rear hubs: MH-01 turned 180° about the axis through its top face.** Eric chose "MH-01R"; it proved to be the same
  part. Only the roll boss, journal and cable channel change ends. The rear limbs keep the front legs' side view
  (A-02, D-15).
  - Hip-to-hip distance 215.60 mm [model] (rev4 210.3). It goes into the blueprint after the chassis results.
- **Battery 3S 5500 mAh and electronics from the Bill of Engineering Materials:** blueprint rev 1.10 (B-P3-19).
- **Load capacity (Eric asked):**
  - From the P3-3 e runs, the roll servo reaches 10 kgf·cm rms at a robot mass of about 6.3 kg [simulated, placeholder
    sway]. Servo 1 reaches it at 8.8 kg and servo 2 at 9.8 kg.
  - The blueprint's 8.5 kg (crawl model) covered servos 1 and 2 only.
  - The design mass stays 4.5 kg; P4 and P6 confirm.
- **Chassis:** a cloud session builds the frame, electronics and battery placeholders, covers and the four-leg robot
  from `docs/tasks/chassis_brief.md` on branch `chassis-build`, with a draft PR into `p3-4-left-chassis`. Review it and
  rerun its checks locally before merging.
- **Still to do for the left side:** a `--side L` option in `leg_model.py`, then the left limb's sign test.

## 6. Simulation and motion studies

### 6.1 The loop

1. Python turns a gait into a foot path, then into servo displacements, and writes CSVs plus the expected foot path.
2. Eric loads the CSVs into SolidWorks Motion Analysis and runs the study.
3. Eric exports the foot trace and motor torques. Compare them with the prediction before going further.

The model says what should happen, and SolidWorks checks it with real parts and masses. A mismatch is a finding. Explain it before making new tables.

### 6.2 Settings for every study

| Setting | Value |
|---|---|
| Study type | Motion Analysis (not Animation or Basic Motion) |
| Motors | Data Points, value type **Displacement**, degrees |
| Duration | Exactly the last row of the table |
| Held motor | All-zero table, never suppressed |
| Start pose | Foot at the table's start point, roll 0. Measure it before running |
| Path check | Gravity off, contact off |
| Torque run | Gravity on, real masses, soft-start tables. Ignore the first 0.5 to 1 s |
| Outputs | Trace Path of the foot point; motor torque for all motors |

Positive directions on the right leg: servo 1 clockwise and servo 2 anticlockwise in the Front view; roll swings the foot outboard. For all four legs, view servos 1 and 2 **from the robot's right side** (D-15, Proposed).

### 6.3 Sequence

| Stage | Study | Pass |
|---|---|---|
| P3-2 | Read all eight pins, foot X, Y, Z and roll axis in one sitting; update `leg_model.py` | `--check` within about 0.4 mm; `--selftest` about 1e-13 |
| P3-3 a | Staged sign test, 11 s | Foot reaches the three predicted positions. **Passed 1 January 2027: 0.005 mm rms, 0.009 mm max** |
| P3-3 b | 12 held poses, roll -20°, 0°, +20° | No interference; minimum clearance recorded. **Passed 1 January 2027: 0 interferences, 0.99 mm at −20° roll** |
| P3-3 c | 10 N foot load, motors held | Torques match the model. **Passed 1 January 2027: 301 / 378 / 410 N·mm, within 0.1 %** |
| P3-3 d | Gait trace at the 240 mm stance | Within 0.5 mm of the prediction. **Passed 1 January 2027: planar 0.001 mm max, with ±25 mm sway 0.0009 mm max** |
| P3-3 e | Soft-start torque runs with real masses, with the foot load following the crawl load history (peak 2.36 kgf) | Rms at most 10, peak at most 24 kgf·cm. **Passed 1 January 2027: worst roll 14.31 / 7.28** |
| P3-4 | Full mass and centre of mass; rerun `crawl_stability.py` | Centre of mass within 10 mm of the chassis centre, or feet moved to suit |
| P4 | Four legs: sway design, 12 tables, sign test per leg, body fixed, then ground contact | No tip or slip; margin at least 15 mm [assumed] |
| P5 | Turn and side-step | Clean run; roll torque checked |
| P6 | Stand, crawl, turn, side-step, slope, step, nozzle thrust, hose drag, at 4.5 kg and a 6 kg stress case | Inside torque limits; peak and rms torque, speed and power recorded; battery sized |
| P7 | FEA with loads from P6 | Safety factors in 4.3 |

- With contact on, check that the vertical foot forces add up to the robot's weight.
- Hinge mates made redundant with bushings give valid motor torque but unreliable pin forces. Do not pass those forces to FEA unchecked.

### 6.4 Commands

The decided crawl on the STS3215 limb. Every table starts at mid-stance, the start pose of the blueprint (§5.1):
```
python scripts/leg_model.py --stride 115 --cycles 2 --samples 100 --prefix s115_duty80 --load-kgf 2.36
```
Expected: servo 1 travel 34.9°, servo 2 44.8°, joint angles 42° to 130°, knee 107° to 137°. Study duration 8.0 s. The CAD must start with the foot at (104.05, -212.25, 51.00), roll 0.

The other P3-3 tables, also from that pose: `--signtest` (11.0 s), `--poses`, `--p2force 2.36`, `--softstart`. Each prints its study duration. The sign test should hold the foot at (104.05, -201.76, 88.93) for roll, (76.48, -204.84, 51.00) for servo 1 and (116.52, -204.77, 51.00) for servo 2.

The printed torque holds one constant load through the whole stance, so it is not the crawl figure (servo 1 reads 15.0 / 8.6). Use `crawl_stability.py` for that.

**Do not use** the old start foot (162.65, -215.75) or (122.24, -188.43): both belong to rev4.

**Guide trap:** the acceptance values in the guide's Appendix C, item 8 (+28.0°, -47.4°, 54°) are for a path that starts at the `PINS` foot. They need `--start-foot 108.18 -178.68`. Without it, the baseline gives 0 to +29.4° and -43.7 to +1.1°, which is also correct.

## 7. Previous results to compare with

Old geometry and old stance (212.7 mm, duty 0.75). Use them as a guide to accuracy, not as results for the new leg.

| Test | Result |
|---|---|
| Foot trace against the model | Within 0.08 mm at 140 mm stride |
| Sign test, whole trace | 0.27 mm rms, after correcting the roll sign |
| 10 N foot load, servo 1 / servo 2 / roll | 0.822 / 0.916 / 0.418 N·m, against 0.822 / 0.915 / 0.438 predicted |
| Interference at ±20° roll | None in 12 poses |
| Torque at 2.25 kgf, no roll, peak / rms | Servo 1 23.5 / 18.2, servo 2 19.6 / 11.1, roll 8.6 / 7.1 kgf·cm |
| Simulation against model | 1 to 7% lower on servos 1 and 2, 7 to 14% lower on roll |

## 8. Open points

**Proposed blueprint rows. Neither is approved or applied:**

| ID | Section | Old | New | Reason | Affects custom instructions? | State |
|---|---|---|---|---|---|---|
| B-P3-07 | §9.2, §8, opening paragraph | Next is P3-1: get the CAD and rebuild pockets, hub and roll mount; leg parts "keep, adjust" | Hub, mounts, roll servo assembly and leg rebuilt; pins read (P3-2); the new foot and ankle are being rebuilt in SolidWorks; next is P3-3 | §9.2 is behind the work | No | Proposed, reworded 30 December 2026 |
| B-P3-08 | §5.5 | No roll torque | Roll servo 10.8 peak / 5.5 rms kgf·cm at 4.5 kg with ideal sway [model, STS3215 limb and foot; rev4 gave 11.5 / 5.9] | Missing from the torque table | No | Proposed, numbers updated 30 December 2026 |

**Safety blockers, not needed for the current CAD work:**
- O13, before P8 and P10: emergency stop, battery fuse and cut-off, loss-of-link behaviour, safe power-up and safe state are not designed.
- O14, before P9: CO2 source, valve, discharge rate and operating rules are not defined.

**Other open items that affect the leg:** material near heat (O12), foot sole material (O16), minimum clearance (O9), centre of mass and component positions (O5 to O7), and the disc-width mismatch in 5.3. The full list is in blueprint L4.
