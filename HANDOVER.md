# Handover: fire-fighting quadruped

**Date:** 26 December 2026 | **Blueprint revision:** 1.2 | **Stage:** P3-1, rebuilding the CAD around the STS3215 servo

This file moves the project into Claude Code in VS Code. It explains the aim, what has been done and where to continue. It does not replace the blueprint, which is binding.

## 1. Start here

1. Read the blueprint in `docs/`, Part I and Part II. Its "Current position" (§9.2) was written before the hub was rebuilt, so section 2 below is newer on progress only.
2. Read this file, then the guide in `docs/`.
3. Check the scripts:
   ```
   pip install -r scripts/requirements.txt
   python scripts/leg_model.py --check
   python scripts/leg_model.py --selftest
   python scripts/crawl_stability.py --sway 25
   ```
   Expected: `--check` differences below 0.4 mm; `--selftest` errors about 1e-13; margin 19.4 mm, servo 1 17.2 / 9.5 and servo 2 16.3 / 9.0 kgf·cm (peak / rms). All three were run on 26 December 2026 and gave these values.
4. Tell Eric in a few lines what you understand the current stage to be, then continue with section 5.

| Path | What it is |
|---|---|
| `CLAUDE.md` | Standing rules, loaded automatically by Claude Code |
| `docs/` | The binding blueprint (rev 1.2) and the leg and gait guide |
| `scripts/leg_model.py` | Leg geometry, kinematics, motor tables |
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
| Foot (LG-08) | **Soft treaded sole** (TPU 85A) that slides onto a T-rail on the tibia: round about F, R 9.0, crown R 16.0 (B-P3-15, B-P3-16). Sensor pocket between rail and sole. Limb checks rerun and passed; motor and force tables byte-identical. Next: rebuild LG-08 and LG-06 in SolidWorks from `out/07_leg/FOOT_REBUILD.md`. Material to be confirmed before printing (O16). Open flags F12, F18, F20 to F22 in `LEG_LOG.md` | 30 December 2026, branch `foot-dome` |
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

In the 240 mm crawl [model, level ground, ideal ±25 mm sway, centre of mass at the chassis centre, no leg mass, inertia, friction or hose drag]:

| Robot mass | Largest foot load | Servo 1 peak / rms | Servo 2 peak / rms | Servo 1 rms margin |
|---|---|---|---|---|
| 4.5 kg | 2.35 kgf | 17.2 / 9.5 | 16.3 / 9.0 | 5% |
| 4.0 kg | 2.09 kgf | 15.3 / 8.4 | 14.5 / 8.0 | 16% |
| 3.5 kg | 1.83 kgf | 13.4 / 7.4 | 12.7 / 7.0 | 26% |

- Torque scales directly with mass: **each 100 g removed cuts servo 1 rms by about 0.21 kgf·cm.**
- One foot carries up to about half the robot, not a third.
- Without sway, 4.5 kg is already over the limit: servo 1 rms is 10.5 and the mass limit is 4.3 kg. The 5% margin therefore depends on good sway.
- Dynamic effects are not in these figures. Weight saved now is the reserve for them.

### 4.2 Mass budget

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

| Lever | Effect on rms torque [model, 4.5 kg] | State |
|---|---|---|
| Stand taller, 212.7 to 240 mm | Servo 1 13.8 to 10.5, servo 2 13.1 to 10.1 | Decided |
| Sway ±25 mm | Servo 1 10.5 to 9.5; margin 2.7 to 19.4 mm | Decided; the real sway pattern is P4-1 |
| Centre the feet under the chassis, duty 0.8 | The crawl stops tipping | Decided |
| Keep the centre of mass central | 15 mm forward costs about 11 mm of margin and raises servo 1 rms to 10.3 | Battery position open (O6) |
| Shorter crank, 25 instead of 35 mm | Servo 2 down about 24%, but 47° of travel instead of 36° | Option only. Leave until the 35 mm version is validated |
| Go above 240 mm | 245 mm gives 8.8 rms, but the knee reaches 143° and the smallest joint angle 47° | Not chosen; 240 mm is the balance point |

Less torque also means less current, less heat and a smaller battery, which saves weight again.

**Roll servo:** `crawl_stability.py` leaves roll out of its main result; `--side 0.3` prints it for the current limb (10.9 peak / 5.5 rms with no side force [model]). A separate calculation with the same foot loads on the rev4 leg gave about 11.5 peak / 5.9 rms kgf·cm at 4.5 kg with ideal ±25 mm sway [model, new, not in the blueprint]. That is inside the limits, but a real, slower sway will differ. Check it in P3-3 and P4.

## 5. Current work: the leg rebuild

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

### 5.5 Right front limb, 27 December 2026

The leg parts were rebuilt in CadQuery (LG-01 to LG-09, `cad/leg/`, `out/07_leg/`) on branch `leg-rebuild`, draft pull request 1. This covers steps 2 and 4 of 5.4 in the model; the P3-3 check in SolidWorks is still to do. The current assembly is `out/07_leg/RIGHT_FRONT_LIMB_ASSEMBLY_LL623.step`.

- Decisions made by Eric are in blueprint revision 1.4 (B-P3-12, B-P3-13) and in `out/07_leg/LEG_LOG.md`, section 3.
- **Flags still open** (F10, F12 to F15, F17) are listed at the top of `out/07_leg/PROGRESS.md` with when each one is due. F13 and F14 belong to P3-2.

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
| P3-3 a | Staged sign test, 11 s | Foot reaches the three predicted positions |
| P3-3 b | 12 held poses, roll -20°, 0°, +20° | No interference; minimum clearance recorded |
| P3-3 c | 10 N foot load, motors held | Torques match the model |
| P3-3 d | Gait trace at the 240 mm stance | Within 0.5 mm of the prediction |
| P3-3 e | Soft-start torque runs with real masses, with the foot load following the crawl load history (peak 2.35 kgf) | Rms at most 10, peak at most 24 kgf·cm |
| P3-4 | Full mass and centre of mass; rerun `crawl_stability.py` | Centre of mass within 10 mm of the chassis centre, or feet moved to suit |
| P4 | Four legs: sway design, 12 tables, sign test per leg, body fixed, then ground contact | No tip or slip; margin at least 15 mm [assumed] |
| P5 | Turn and side-step | Clean run; roll torque checked |
| P6 | Stand, crawl, turn, side-step, slope, step, nozzle thrust, hose drag, at 4.5 kg and a 6 kg stress case | Inside torque limits; peak and rms torque, speed and power recorded; battery sized |
| P7 | FEA with loads from P6 | Safety factors in 4.3 |

- With contact on, check that the vertical foot forces add up to the robot's weight.
- Hinge mates made redundant with bushings give valid motor torque but unreliable pin forces. Do not pass those forces to FEA unchecked.

### 6.4 Commands

New stance, on the **current** geometry. Regenerate after P3-2 and work out the start foot again:
```
python scripts/leg_model.py --stride 115 --lift 25 --duty 0.8 --period 4 --cycles 2 --samples 100 --start-foot 162.65 -215.75 --prefix s115_duty80 --load-kgf 2.25
```
Expected: servo 1 travel 34.9°, servo 2 35.7°, joint angles 52° to 133°, knee 107° to 137°. Study duration 8.0 s. The CAD must start with the foot at (162.65, -215.75, 53.77).

The start foot is hip X + 67.5 and hip Y - 240. The printed torque holds one constant load through the whole stance, so it is not the crawl figure (servo 1 reads 18.7 / 14.9). Use `crawl_stability.py` for that.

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
| B-P3-07 | §9.2 | Next is P3-1: get the CAD and rebuild pockets, hub and roll mount | Hub, mounts and roll servo assembly rebuilt; leg parts in progress; interference check outstanding | Eric's update, 26 December 2026 | No | Proposed |
| B-P3-08 | §5.5 | No roll torque | Roll servo about 11.5 peak / 5.9 rms kgf·cm at 4.5 kg with ideal sway [model] | Missing from the torque table | No | Proposed |

**Safety blockers, not needed for the current CAD work:**
- O13, before P8 and P10: emergency stop, battery fuse and cut-off, loss-of-link behaviour, safe power-up and safe state are not designed.
- O14, before P9: CO2 source, valve, discharge rate and operating rules are not defined.

**Other open items that affect the leg:** material near heat (O12), minimum clearance (O9), centre of mass and component positions (O5 to O7), and the disc-width mismatch in 5.3. The full list is in blueprint L4.
