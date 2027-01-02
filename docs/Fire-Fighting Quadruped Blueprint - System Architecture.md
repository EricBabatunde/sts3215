# Fire-Fighting Quadruped Blueprint - System Architecture

**Revision:** 1.12 | 2 January 2027 | **Status:** in progress, Phase P3 (chassis and servo change)
**Binding reference** for all design, simulation, firmware and test work on the project. Part I is the baseline and changes only through diffs. Part II is the living state.
**Custom instructions last reviewed at revision:** 1.0
**Primary domain:** robotics. **Attached domains:** mechanical, simulation, embedded/firmware.
**Strictness profile:** Strict (proposed because the robot moves, carries a lithium battery and will be built once; D-18).
**Supersedes:** `quadruped_phase_plan.md` (revision 2) and `robot_dog_leg_motion_analysis_handover.md`.

A four-legged, 12-servo robot that carries a CO2 hose and nozzle to a fire. It does not carry the extinguisher. Each leg has two servos driving a planar six-bar linkage and a third servo rolling the whole leg sideways. **The most important constraint:** no parts exist and none will be ordered until modelling, simulation and analysis are finished, and the robot will be physically built once. Simulation has to find the mistakes.

**Where things stand in one paragraph.** One complete leg is modelled in SolidWorks and matches a Python kinematic model very closely. Its servo torques have been simulated under load. The chassis is drawn. The servo is now decided (STS3215, 12 V version, replacing the DS3230), as is the standing height (240 mm). The next job is rebuilding the CAD around that servo. The four-leg motor tables have not been generated and wait for the new geometry.

---

## PART I: BASELINE

### 1. Purpose, goals and non-goals

| # | Goal | How success is measured |
|---|---|---|
| 1 | Walk forward in a statically stable crawl | Full-body motion study with ground contact: no tipping or slipping, stability margin at least 15 to 20 mm `[assumed]` |
| 2 | Turn and side-step | Turn in place, arc turn and side-step run clean in the motion study |
| 3 | Servos survive continuous walking | Torque limits in §5.3 met with real masses |
| 4 | Carry and aim a CO2 hose and nozzle | Nozzle thrust and hose drag load cases pass |
| 5 | Tolerate mild slopes and small steps | 10 degree slope and 20 mm step `[assumed]`, proposed and not yet agreed (O11) |

**Non-goals:** carrying a cylinder; rough terrain; running or fast trotting; the outer case for now (screw-on covers, treated as mass only).

**First usable result:** the whole robot crawling forward in SolidWorks Motion Analysis with ground contact.

### 2. How to use this blueprint

Read Part I, then Part II, then `rev2_leg_model_and_gait_guide.md` if the work touches the leg, tables or motion studies. Pick up at **§9.2 Current position**.

| Document | Authority over |
|---|---|
| This blueprint | Decisions, phases, limits, chassis, masses, open items, risks |
| `rev2_leg_model_and_gait_guide.md` | Leg equations, CSV format, SolidWorks Motion set-up, change playbook |
| `leg_model.py` | Leg geometry values (`PINS`, roll axis, start pose) and table generation |
| `crawl_stability.py` | Four-leg stability and foot-load estimates |

If a value here disagrees with `leg_model.py` on leg geometry, the script wins and this file needs a diff.

**Re-entry:** when a value changes after a phase passed, use the change-impact matrix (L7).

| Strictness knob | Setting |
|---|---|
| Gates | Per stage, Eric confirms the pass |
| Acceptance criteria | Measurable, with the test method and the recorded result |
| Independent check | Every generated table is checked by the script's own tests and then against a SolidWorks trace |
| Diff approval | Show the diff first, apply after approval |
| Blockers | Must clear before the dependent phase starts |

### 3. Conventions

**Units:** mm, degrees, kg. Servo torque in kgf·cm, with N·m where SolidWorks reports it (1 kgf·cm = 0.0981 N·m). Foot load in kgf (1 kgf = 9.81 N).

**Tags.** `[measured]` = read by Eric in SolidWorks (Measure or Mass Properties), since nothing physical exists. `[simulated]` = SolidWorks Motion Analysis result. `[model]` = computed by `leg_model.py` or `crawl_stability.py`. `[datasheet]` = manufacturer or supplier page. `[assumed]` = not verified. `[simulated]` and `[model]` extend the usual three tags because most numbers here come from one of them.

**Leg frame** (used by `leg_model.py`; defined for the right leg that was built): origin on the roll servo mount, X forward, Y up, Z to the robot's right (outboard for a right leg). This is the SolidWorks Front plane of the limb assembly. The earlier "old frame" had its origin on the right motor hub: old + (105.15, 9.75, 30) = current.

**Chassis assembly frame** (`chassisv2`): its axes differ from the leg frame. From the screenshots: Y up, Z along the body toward the front, X across the body.

| Leg frame | Chassis assembly frame |
|---|---|
| X (forward) | Z |
| Y (up) | Y |
| Z (right) | -X |

**Motor signs, right leg** `[simulated]`, staged sign test, 4 December 2026:

| Motor | Positive table value means | In code |
|---|---|---|
| Servo 1 (femur) | Clockwise in the Front view | `S1 = -1` |
| Servo 2 (crank) | Anticlockwise in the Front view | `S2 = +1` |
| Roll | Foot swings outboard (+Z, toward the viewer) | `ROLL_SIGN = -1` |

**Motor signs, all four legs (D-15).** One set of leg tables serves all legs only if the arrows are set like this:
- Servos 1 and 2: the same directions as above **viewed from the robot's right side, for all four legs**. A mirrored left leg traces the same path in the side view, so seen from its own outer side its servo 1 turns anticlockwise. The advice given earlier in the chat ("clockwise viewed from the leg's outer side") was wrong for left legs.
- Roll: positive swings the foot **outboard** on every leg. Front and rear roll servos face opposite ways, so their arrows will differ.
- To move the body sideways, all four feet shift the same way in space, so left and right legs get **opposite** roll values.
- Run the staged sign test on every leg before any gait run.

**File names:** the prefix states the gait, for example `s115_duty80_...`. Tables made before the ST3215 rework are for the old geometry and must not be reused after it.

### 4. System architecture overview

Principles:
1. **The CAD is measured, the model is derived.** Link lengths are never typed by hand; they come from pin coordinates. This is what removed the early 5 mm errors.
2. **Every table is predicted before it is run.** The script writes the expected foot path, and the SolidWorks trace is compared with it.
3. **One leg model, four legs.** Legs differ only by phase, side and motor direction.
4. **Slow and statically stable first.** At least three feet stay down.
5. **Keep weight off the servos by geometry** (standing height, foot placement) before choosing stronger servos.

```
 gait parameters -> foot path per leg -> roll inverse -> leg inverse -> 12 joint displacements
 (stride, lift,      (phase offsets,      (sideways       (six-bar)        |
  duty, height)       body sway)           shift)                          +-> SolidWorks Data Points tables
                                                                           +-> later: controller -> servo bus -> 12 servos
                                                                                              ^
                                       position, load, current, temperature feedback --------+
 CO2 source (off board) -> hose -> valve + nozzle on the chassis
```

**Safe state:** not yet defined. A legged robot falls if torque is cut while standing, so the likely safe state is a controlled lowering, with a power cut as the last resort (O13).

### 5. Stacks

#### 5.1 Leg mechanism (one leg)

```
 servo 2 crank C->A -> short link A->Q -> rocker plate (turns freely about H) -> long link P->B -> lever K->B on the tibia
 servo 1 -> femur H->K ; tibia pivots at K ; foot F is fixed on the tibia
```

Pin centres of the STS3215 limb (B-P3-14, P3-2), leg frame `[measured]` from Eric's SolidWorks assembly (`cad/assem24 limb/Assem24_straight.STEP`), agreed with the CAD to 0.002 mm. The pose is the one the readings were taken in (servo 1 +8.22, servo 2 -21.58 degrees from the CAD reference pose); any pose defines the same linkage:

| Point | X | Y | | Point | X | Y |
|---|---|---|---|---|---|---|
| H hip | 94.05 | 27.75 | | P rocker, long link | 69.72 | 48.52 |
| C servo 2 | 121.55 | -8.25 | | B lever pin | -15.40 | -61.38 |
| A crank pin | 162.66 | 1.75 | | K knee | 28.45 | -84.48 |
| Q rocker, short link | 134.18 | 41.91 | | F foot | 100.74 | -202.20 |

- Lengths `[model]` from the pins: femur 130.0, tibia (knee to foot) 138.1, long link 139.0, short link 49.2, crank 42.3, lever 49.6, rocker arms 42.6 (Q) and 32.0 (P).
- Foot (B-P3-15, B-P3-16): soft treaded sole, flexible TPU Shore 85A (material to be confirmed before printing, O16), that slides onto a T-rail under the tibia's ankle and is locked by one M3x8. The tread is round about F in the leg plane, R 9.0, with a crown of R 16.0 across it. F is the centre of curvature and the trace point, Z 51.00 at roll 0 (F13 first set it at the centre of the old flat face, the same point). At any tilt the ground touches the foot directly below F in the leg plane, so at roll 0 the ground is 9.0 mm below the F path. When the leg rolls, the crown moves the contact sideways: 0.8 mm at the crawl sway, 2.4 mm at 20 degrees `[model]`. Roll axis runs along X at (Y, Z) = (9.75, 10.0), 18.00 mm below the hip `[measured]`. The foot is 41.00 mm outboard of it.
- Eric's SolidWorks assembly has its origin on the roll axis: leg frame = SolidWorks frame + (0, 9.75, 10.0).
- Start pose of the tables and motion studies (Eric, 27 December 2026): foot (104.05, -212.25, 51.00), hip 240 mm above the foot, foot 10 mm ahead of the hip; ground 249 mm below the hip (B-P3-15).
- Closure: servo 1 alone never locks the linkage; servo 2 alone locks at +115 degrees from the start pose `[model]`. Interference, not closure, sets the working limits.
- Roll range: +/-20 degrees with no interference `[model]` and in SolidWorks. Minimum clearance (O9): long link to roll servo mount 0.99 mm at -20 degrees roll (foot swung inboard; roll sign as in the sign-convention table) `[model]`, with the links floating 0.30 above their seats; to be confirmed in SolidWorks in P3-3. **Limit (B-P3-13):** inboard roll at most 15 degrees when the foot is more than 240 mm below H or more than 67.5 mm ahead of it. At 250 mm below and 67.5 mm ahead, the long link touches the roll servo mount (RM-01) at 20 degrees inboard and is free up to 18.75 degrees `[model]`. **Rear legs (B-P3-20):** inboard roll at most 14 degrees with the roll servo mount RM-01B (9 degrees with the original RM-01), at every foot position. Beyond that the knee crank LG-01 meets the mount and its servo kit: at 14 degrees the gap is 1.0 mm over the gait and 0.83 mm at the stand-up pose 250 mm below and 67.5 mm ahead; first contact at 15.5 degrees `[model]`.
- rev4 (CLS6336) values for the record: H (95.15, 24.25), C (115.15, -4.75), A (147.55, 8.40), Q (129.77, 49.73), P (62.75, 52.49), B (-14.10, -53.60), K (14.18, -77.45), F (108.18, -178.68); foot Z 53.77; start foot (122.24, -188.43).


**STS3215 hub (B-P3-09, 26 December 2026):** the rebuilt motor hub (CadQuery, `cad/hub/`) places servo 2 (C) at H + (27.5, -36.0), so H to C is 45.30 instead of 35.23 `[model]`. The crank, short link and rocker Q arm (`Servo CAM offset mod`) are re-optimised for servo torque. Femur, tibia, lever, long link and the rocker P arm are held relative to H. New pins are read in P3-2. **B-P3-11:** the rocker P arm, long link and lever are freed as well, optimised jointly with the knee drive (servo 2 travel capped at 45 deg per gait cycle); H, K, femur and tibia length held.

**Pivots P and B (B-P3-12, 27 December 2026):** one 623ZZ bearing at each, as at A and Q (long link LG-04B, `cad/leg/`). Rev4 used bushings.

#### 5.2 Chassis

| Item | Value |
|---|---|
| Structure (B-P3-22) | Frame CH-01 to CH-05 `[model]`: two bottom halves and two top halves (one part each, used twice) bolted to the RM-01B body tabs, two bulkheads holding the 625 bearings of the hub journals, a battery tray and a LiDAR stand; mounts CH-11 to CH-14; covers CV-01 to CV-06 (`out/10_chassis/`). Modular, every part within a 180 mm cube, M3 bolts into captive nuts. Rev4: two shoulder plates, top and bottom shoulder rails and covers |
| Roll servo mount | RM-01B (B-P3-30): RM-01 with a relief for the rear knee cranks at both ends, 68.5 g `[model]`, solid PLA. One part serves both sides; roll axis, disc faces, servo seats, holes and body tabs as RM-01 |
| Left to right roll axis spacing | 106.0 mm `[measured]` |
| Robot frame (B-P3-21) | Origin on the centreline at roll-axis height, midway between the front and rear roll disc faces (the RM-01B centre); X forward, Y up, Z to the right. Roll axes at Z ±53.0. Front hubs X 72.15 to 146.45, rear hubs −146.45 to −72.15; 625 bearings at X ±(141.45 to 146.45) `[model]`. Rev4: hub planes 210.3 mm apart `[measured]` |
| Lowest body point | battery tray screw heads, 57.4 mm below the roll axis `[model]` (B-P3-23; rev4: chassis underside 37.75 below `[measured]`) |
| Hub orientation | Front and rear hubs on the same side face the same way; the left side mirrors the right (Eric, 24 December 2026). The rear hub is MH-01 turned 180 degrees about the axis through its top face, so the roll boss is at its front end; kits and leg are unchanged (B-P3-21) |
| Hip axes (B-P3-21) | X +94.05 (front), −121.55 (rear), Y 18.00, robot frame `[model]`: hip to hip 215.60 mm (rev4 210.3), the hips' midpoint at X −13.75 |
| Hip axes in the crawl model | ±107.80 about the hips' midpoint (`crawl_stability.py --hip-front 107.80 --hip-rear -107.80`); the defaults still give the rev4 +95.15 / −115.15 |
| Foot track at roll 0 | 188.0 mm `[model]` (106 + 2 x 41.00, B-P3-14; unchanged in B-P3-22; rev4 193.5) |
| Ground clearance (B-P3-23) | **173.6 mm** at the 240 mm stance `[model]`, under the battery tray screw heads; the hubs 195.0. Rev4 chassis: 193.25 |
| Centre of mass (B-P3-24) | Robot frame X −8.11, Y −13.20, Z −0.39 at the start pose, 217.8 mm above the ground `[model]`: **5.64 mm ahead of the hips' midpoint**, 0.39 to the left. With the 150 g nozzle allowance alone 11.62 ahead; with all reserves 4.94. Rev4 figure (0.00, −37.64, −144.15) in an unknown origin is retired (O5) |

#### 5.3 Servos

| | STS3215 / ST3215, 12 V version (**decided**, D-05) | DS3230 (superseded, for reference) |
|---|---|---|
| Stall torque | 30 kgf·cm at 12 V `[datasheet]` | 34.5 at 6.8 V, 29.5 at 5 V `[datasheet]` |
| Rated (continuous) load | 10 kgf·cm `[datasheet]` | Not published; half of stall, 17.25, used `[assumed]` |
| No-load speed | 0.222 s/60° `[datasheet]` | 0.17 s/60° at 6.8 V `[datasheet]` |
| Supply | 6 to 12.6 V: 3S LiPo directly | 4.8 to 6.8 V: needs a regulator |
| Currents | no-load 0.2 A, rated 0.9 A, stall 2.7 A `[datasheet]` | Published figures contradict each other |
| Feedback | Position, speed, load, voltage, temperature, current | None |
| Control | Serial bus, IDs 0 to 253, up to 1 Mbps | One PWM signal per servo, 500 to 2500 µs |
| Backlash | 0.5° or less `[datasheet]` | Not published |
| Output | 25T, 5.9 mm | 25T |
| Protection | None stated | IP66 |
| Mass | 55 ± 1 g `[datasheet]` | About 60 g `[assumed]` |
| Case size | 45.2 x 24.7 x 35 mm `[datasheet]` | See leg guide §7.2 |
| Operating temperature | -20 to 60 °C `[datasheet]` | See leg guide §7.2 |
| Order code | STS3215-C018 `[datasheet]` | Not applicable |

Source for the ST3215: https://docs.waveshare.com/ST3215_Servo (read December 2026). Mass, case size, temperature and order code: https://evelta.com/sts3215-c018-12v-30kg-cm-dual-shaft-ttl-serial-servo-metal-gears-magnetic-encoder/ (supplier listing, read 24 December 2026). The 7.4 V version (19.5 stall, 5 rated) is too weak. STS3215 (Feetech) and ST3215 (Waveshare) are treated as the same servo. **When ordering, check the listing says 12 V and 30 kg·cm**, because the 7.4 V version is sold under the same name.

**Limits used for every torque result:**

| | Continuous (rms over a cycle) | Peak |
|---|---|---|
| ST3215 12 V | 10 kgf·cm (rated load) | 24 kgf·cm (80% of stall) |
| DS3230 at 6.8 V | 17.25 kgf·cm (50% of stall) | 27.6 kgf·cm (80% of stall) |

#### 5.4 Gait

| | Existing tables | **Decided** for the STS3215 (D-06, D-07) |
|---|---|---|
| Stride, lift | 115 mm, 25 mm | Same |
| Duty (share of the cycle on the ground) | 0.75 | 0.80 |
| Cycle | 4 s, body speed 0.038 m/s | 4 s, body speed 0.036 m/s |
| Hip height above foot | 212.7 mm | 240 mm |
| Foot ahead of hip at touchdown | 27 mm | 67.5 mm. B-P3-25: the footprint is centred under the centre of mass at 57.5 mm plus the centre of mass's offset ahead of the hips' midpoint (63.1 as modelled); 67.5 stays until the nozzle and hose masses are known |
| Lift order | not applicable, one leg | FL, RR, FR, RL, a quarter cycle apart |
| Start foot in the leg frame | (122.24, -188.43) | Start pose (B-P3-14): (104.05, -212.25), standing at mid-stance; touchdown at (161.55, -212.25) |

#### 5.5 Crawl stability and foot loads `[model]`

From `crawl_stability.py`: level ground, rows above the last one on the rev4 leg (foot 43.77 outboard), last row on the STS3215 limb (foot 41.00 outboard), centre of mass at the chassis centre, 4.5 kg robot. "Sway" is an ideal sideways body shift of up to 25 mm, about 6 degrees of roll, repositioned instantly. Treat those rows as an upper bound.

| Case | Worst margin | Servo 1 peak / rms (kgf·cm) | Servo 2 peak / rms | Mass limit for 10 kgf·cm rms |
|---|---|---|---|---|
| Existing stance, duty 0.75 | **-29.9 mm (tips)** | not meaningful | not meaningful | not applicable |
| 212.7 mm, centred, duty 0.8 | 2.7 mm | 23.9 / 13.8 | 23.5 / 13.1 | 3.3 kg |
| 235 mm, centred, duty 0.8 | 2.7 mm | 19.7 / 11.2 | 19.7 / 10.7 | 4.0 kg |
| 240 mm, centred, duty 0.8 | 2.7 mm | 18.5 / 10.5 | 18.8 / 10.1 | 4.3 kg |
| 240 mm, centred, duty 0.8, sway | 19.4 mm | 17.2 / 9.5 | 16.3 / 9.0 | 4.8 kg |
| 245 mm, centred, duty 0.8, sway | 19.4 mm | 16.0 / 8.8 | 15.3 / 8.4 | 5.1 kg |
| 240 mm, sway, centre of mass 15 mm forward | 8.5 mm | 19.2 / 10.3 | 14.7 / 8.9 | 4.4 kg |
| **STS3215 limb (B-P3-11, B-P3-14): 240 mm, centred, duty 0.8, sway** | **19.6 mm** | **10.1 / 5.3** | **9.7 / 5.2** | **8.5 kg** |
| **Chassis built (B-P3-25): new hips, centre of mass 5.64 ahead, touchdown 67.5, sway** | **16.4 mm** | **10.1 / 5.2** | **10.1 / 5.4** | roll 10.8 / 5.6 |
| Same, touchdown 63.1 (footprint centred) | 19.6 mm | 10.5 / 5.6 | 9.5 / 5.1 | roll 10.8 / 5.5 |
| Same as the first chassis row, no sway | −0.8 mm (tips) | 13.8 / 6.3 | 10.1 / 5.9 | roll 9.3 / 6.0 |

What this means:
1. **The crawl needs body sway.** Without it the margin is about zero, whatever the height.
2. **Feet do not share the load equally.** One foot carries up to about half the robot (2.25 to 2.35 kgf at 4.5 kg), not a third. Earlier chat figures that assumed a third were optimistic: 235 mm does not carry 4.5 kg with the ST3215 unless the sway is close to ideal.
3. **Centre of mass position matters.** 15 mm forward costs about 11 mm of margin, so battery position is a design variable.
4. At 240 mm the smallest joint angle is 52 degrees and the knee reaches 137 degrees (limits 30 and 150). At 245 mm they are 47 and 143. 240 mm is the balance point.

These figures leave out leg mass, inertia, friction, hose drag and nozzle thrust. The full-body study (P4, P6) has the final word.

#### 5.6 Mass budget

| Item (B-P3-26, `[model]`, solid PLA 1.24 g/cm3, servos 55 g) | Mass |
|---|---|
| 4 limbs: hub, 2 kitted servos, leg, 416.1 g each | 1664 g (rev4: 1510 g) |
| 2 roll servo assemblies with RM-01B, 227.0 g each | 454 g |
| Frame with mounts CH-11 to CH-14 and fasteners | 486 g (rev4 chassis with 4 roll servos: 547 g) |
| Electronics (placeholders, §5.7) | 408 g |
| Battery (reference pack) | 376 g (electronics and battery together: 784 g against the 1.0 kg allowance) |
| Covers with fasteners | 240 g |
| **Total modelled** | **3629 g** (rev4 identified: 3060 g) |
| Left for hose, nozzle, valve, wiring and anything not modelled | **871 g** to the 4.5 kg design mass; the seven reserves `[assumed]` take 328 g of it, leaving 543 g |

Rev4, per leg: roll servo assembly 97.92 g; motor assembly 168.19 g; leg linkage 200.05 g; SolidWorks limb total 468.29 g. These include 60 g per servo.

**STS3215 mounts (B-P3-10, 26 December 2026)** `[model]`, CadQuery volume x 1.24 g/cm3, solid PLA, per robot: 4 motor hubs 186 g (old 180 g), 8 leg-servo mount kits 142 g (new), 2 roll servo mounts 140 g (old 73 g), 4 roll-servo mount kits 71 g (new): 539 g against 254 g, **+285 g**, about +0.6 kgf·cm on servo 1 rms. Weight reduction is planned for the whole limb assembly after the linkage rebuild. **RM-01B (B-P3-30, 1 January 2027):** the 2 roll servo mounts become 137 g, so the total is 536 g, **+282 g** `[model]`.

#### 5.7 Power, control and sensing (components chosen, not yet designed)

- **Battery:** 3S LiPo 5500 mAh (D-19, B-P3-19), replacing the 2S 5200 mAh first planned. It must stay inside the 1.0 kg electronics allowance. Pack not yet chosen: listed 3S 5200 packs are 134 to 160 mm long and 335 to 410 g `[datasheet]`, so the chassis reserves an envelope until one is picked. A full 3S pack (12.6 V) equals the servo's maximum supply `[datasheet]` (P8). Capacity confirmed against the P6 energy use. **Bay (B-P3-27):** reference pack Gens Ace 3S 5500 mAh 60C hard case, 138.5 x 46.9 x 38.8 mm, 376 g `[datasheet, retailer listing]`; bay 141 x 49 x 41 mm in the core between the roll servo mounts; the pack drops out downwards on its tray (bottom hatch, 8 screws); XT60, then the fuse, then the master switch.
- **Current estimate, ST3215** `[model]`: about 10 A average at 12 V for 12 servos at the old stance with 1.5 kgf per foot, about 13.5 A at 2.25 kgf. Redo after the stance changes. All 12 stalled is 32 A.
- **Foot contact:** infer from servo load and current. A pocket in the tibia's foot rail, between rail and sole, takes a switch or force sensor later, with a cable channel up the ankle (B-P3-16, D-08); the channel along the shank is still to be added.
- **Electronics (B-P3-19, from Eric's Bill of Engineering Materials, 1 January 2027):** Raspberry Pi 5 8 GB with the AI HAT and Active Cooler (SLAM, vision, inference; Ubuntu and ROS 2); ESP32-S3 (gait, servo bus, foot contact; native USB to the Pi 5); Waveshare Bus Servo Adapter (A) (UART from the ESP32, powers the servo bus); IMU BNO085 (I2C to the ESP32); RPLIDAR C1 (USB to the Pi 5); Pi Camera Module 3 (CSI); thermal camera MLX90640 (I2C on the Pi 5); ultrasonic US-100 (ESP32, obstacle stop); K-type thermocouple with a MAX31856 amplifier kept on the body; smoke sensor ZE07-CO; two buck converters (one 5 V 5 A for the Pi 5, input rated above 12.6 V); fuse and holder next to the battery; master power switch after the fuse; XT60 connectors; bulk capacitor on the servo rail; INA226 power monitor; battery temperature sensor; voltage sensor; two 40 mm fans. Optional: four foot microswitches, a particulate sensor. Pump motor, temperature sensor, flame sensor and AI HAT details are still open in the bill.
- **Operator link:** not chosen (O10).

#### 5.8 Safety and failsafe

**BLOCKER for P8 and P10 (O13).** None of these has been designed yet:
- emergency stop that does not depend on the main software;
- battery fuse, over-discharge cut-off, charging arrangement;
- behaviour on lost operator link, controller reset or servo fault;
- servos inactive at power-up until commanded, then a slow move to the start pose;
- a stand or tether for first tests.

**BLOCKER for P9 (O14).** CO2 discharge is very cold, displaces breathable air in enclosed spaces and can build up static. Cylinder, valve rating, discharge rate and who operates it are unspecified. A purpose-made extinguisher and rated fittings should be used, not printed pressure parts.

**Heat:** the CAD material is PLA, which softens at roughly 60 °C `[assumed]`. That conflicts with working near a fire (O12).

### 6. Platform and environment

- **CAD and motion:** SOLIDWORKS Premium 2022 SP1.0 on Windows, with Motion Analysis. Eric is CSWA certified and comfortable with it; motion studies were new to him in this project.
- **Scripts:** Python 3 with NumPy; `crawl_stability.py` also needs SciPy.
- **Physical parts and test equipment:** none available for this project. Do not propose bench tests as the next step before P10.

### 7. Interfaces

| ID | Between | What crosses | State |
|---|---|---|---|
| I-01 | SolidWorks CAD and `leg_model.py` | Eight pin centres (X, Y), foot Z, roll axis (Y, Z), leg frame, mm | Defined; repeat after rework |
| I-02 | `leg_model.py` and Motion Analysis | Data Points CSVs: time s, displacement degrees, no header | Defined, validated |
| I-03 | Motion Analysis and `leg_model.py` | Trace Path and torque CSV exports | Defined, validated |
| I-04 | Hub and roll servo disc | Roll axis, screws, second bearing in the shoulder plate | Drawn; repeat for the ST3215 |
| I-05 | Roll servo assemblies and chassis | Screw positions, load path | Drawn; positions needed for FEA |
| I-06 | Controller and servos | Serial bus, 12 IDs, position command, load feedback | Servo side known; controller open, O10 |
| I-07 | Battery and servos | 3S direct with fuse | Voltage decided; fuse and cut-off open, O13 |
| I-08 | Hose, valve and nozzle with chassis | Mount, thrust, drag, relay signal | Undefined, O14 |

### 8. Inventory

Nothing purchased. CAD assemblies on Eric's computer: `rev1.5 leg assembly`, `motor assembly`, `roll servo assembly`, `rev4 limb assembly`, `chassisv2`. Servo CAD is a CLS6336HV stand-in.

| Item | Decision | Reason |
|---|---|---|
| Leg linkage, rocker, tibia, femur | Keep, adjust to new shaft positions | Validated mechanism |
| Motor hub, roll servo mount, servo pockets | Redesign for the ST3215 | New housing |
| Chassis plates and covers | Keep, refit | Mount spacing may shift |
| All existing CSV tables | Retire after rework | Old geometry and stance |
| Earlier five-bar `leg_model.py` | Retire | Wrong mechanism; same file name as the current one |

### 9. Phased plan

#### 9.1 Overview

| Phase | Goal | Gate | State |
|---|---|---|---|
| P0 | Requirements and actuator sizing | A mass, stance and servo that meet §5.3 | Passed for the STS3215 at 4.5 kg on `[model]` figures with sway, about 5% continuous margin; confirm in P3-3 |
| P1 | Roll servo and three-axis leg | No interference over the roll range, model matches CAD | Passed 6 December 2026 |
| P2 | Single leg, virtual | Torque inside limits with real masses | Passed for the DS3230, 7 December 2026; **repeat** after rework |
| **P3** | **Chassis and ST3215 rework** | New geometry validated, mass and centre of mass known | **In progress** |
| P4 | Four-leg assembly and phasing | Walks in simulation with ground contact, margin met | Not started |
| P5 | Turning and side-stepping | Each manoeuvre clean | Not started |
| P6 | Full motion analysis | All load cases inside limits | Not started |
| P7 | FEA | Safety factors met | Not started |
| P8 | Electronics, power, control | Design reviewed, O13 closed | Not started |
| P9 | Spray system | O14 closed, thrust load case passed | Not started |
| P10 | Order, build, staged bring-up | Walks, turns, sprays within limits | Not started |
| P11 | Documentation upkeep | Files match the design | Continuous |

#### 9.2 Current position (start here)

Servo, battery voltage, stance and hub orientation are settled. P3-1 (servo model, mount kits, motor hub, roll servo mount, leg rebuilt in CadQuery), P3-2 (pins read, `leg_model.py` updated) and **P3-3 (one-limb regression in SolidWorks) passed on 1 January 2027** (L6). **P3-4 CAD is built and checked** `[model]` (`out/10_chassis/`, B-P3-21 to B-P3-29): frame, placeholders, covers and the four-leg robot, 0 interferences; centre of mass 5.64 mm ahead of the hips' midpoint against the 10 mm gate, which Eric decides. Still to do for P3-4: Eric's SolidWorks import and FeatureWorks runs, a rear limb at 14 degrees inboard in SolidWorks, and the gate decision. **Then P4.** Weight reduction for the whole limb (B-P3-10) and FEA come later.

#### Phase P3: chassis and ST3215 rework

**Entry:** D-05 and D-06 closed (met 24 December 2026). **Exit:** all stages passed.

| Stage | Work | Acceptance |
|---|---|---|
| P3-1 | Get the ST3215 CAD and drawing (Waveshare resources). Rebuild servo pockets, hub, roll mount, horns, chassis fit. Keep the link pin geometry where possible | Fits with no interference; adjustable or slotted servo mounting where practical |
| P3-2 | Set the new start pose. Read all eight pins, foot X, Y, Z and the roll axis in one sitting. Update `leg_model.py` | `--check` within about 0.4 mm; `--selftest` errors about 1e-13 |
| P3-3 | Regression on one limb: staged sign test, 12-pose interference at +/-20 degrees, 10 N foot-load test, soft-start torque runs with real masses | Trace within 0.5 mm; no interference, **minimum clearance recorded**; torques inside §5.3 at the per-foot loads from §5.5 |
| P3-4 | Chassis frame, hip positions, masses and positions of battery, electronics, covers, hose. Total centre of mass | O5 to O7 closed; centre of mass within 10 mm of the chassis centre, or the foot placement adjusted to suit |

**Script work needed in P3-2:** `leg_model.py --poses`, `--p2force` and `--softstart` have the old gait built in (115 mm, duty 0.75, 1.5 and 2.25 kgf defaults). They need duty, start foot and load exposed as arguments before they are reused.

#### Phase P4: four-leg assembly and phasing

**Entry:** P3 passed. **Exit:** forward crawl with ground contact, no tip or slip, margin at least 15 mm `[assumed]`, no leg-to-leg or leg-to-chassis contact.

| Stage | Work | Acceptance |
|---|---|---|
| P4-1 | Design a smooth sway pattern (the §5.5 sway is ideal and unlimited in speed) | Margin met through the whole cycle; roll speed achievable |
| P4-2 | Generate 12 motor tables with phase offsets and a soft start. The robot must begin from a pose with all feet down, so each leg's first sample differs | Self-check of foot positions in the body frame |
| P4-3 | Sign test on all four legs in the full assembly | Every foot moves as predicted |
| P4-4 | Walk with the body fixed, then with ground contact, gravity and friction | Traces match; exit criteria met |

**Note:** with the body fixed, tables can be checked by foot traces. With contact on, bushed joints and contact stiffness affect forces, so check that vertical foot forces add up to the robot's weight.

#### Later phases

- **P5:** rotate foot targets about the body centre for turning; use roll for the sideways part. More loaded roll is needed than in walking, so check roll torque.
- **P6:** stand, crawl, turn, side-step, slope, step, nozzle thrust, hose drag, each at the design mass and a 6 kg stress case. Record peak and rms torque, speed and power per servo. Size the battery from this.
- **P7:** femur, tibia, rocker, lever, both links (buckling of the long link), horns, hub, roll mount and bearings, chassis mounts, foot. Dynamic factor 2, safety factor 2 for metal and 3 for prints `[assumed]`. Include the whole weight on one foot as a stumble case. Bushed joints give stiffness-dependent reactions, so do not take FEA loads from them unchecked.
- **P8:** controller, bus driver, 3S battery, fuse, emergency stop, torque limiting from servo feedback, firmware (table playback first, live inverse kinematics later). Convert displacements to bus counts: 4096 per 360 degrees `[datasheet]`.
- **P9:** nozzle position and aiming, valve and relay, hose routing, thrust calculation.
- **P10:** order one servo, horn and bearing set first and test-fit the prints before ordering the rest. Then bench power, legs suspended, standing, crawl on a tether, turning, spray outdoors.

#### Documentation to collect

| Document | Why | Needed by |
|---|---|---|
| ST3215 dimension drawing and CAD | Pockets and shaft position | P3-1 |
| ST3215 memory table and protocol (Waveshare) | Control and load feedback | P8 |
| Waveshare open-source 12-servo robot dog files | Mounting reference only | P3-1 |
| Bearing data for 61705 and 623 | Fits | P3-1, P7 |
| CO2 extinguisher and valve data | Thrust, safety | P9 |
| Filament data sheet | FEA strength, heat limit | P7 |

### 10. Forward dependencies

| ID | Input | Needed in | How to get it cheaply | State |
|---|---|---|---|---|
| F-01 | ST3215 drawing | P3-1 | Download from Waveshare | Open |
| F-02 | Chassis origin and hub plane positions in the chassis frame | P3-4 | Two Measure readings | Open |
| F-03 | Battery and electronics positions | P3-4 | Place dummy blocks with mass in CAD | Open |
| F-04 | Extinguisher size and discharge rate | P6, P9 | Read from the label | Open |
| F-05 | Minimum link-to-mount clearance | P3-3 | Measure, end of stance, roll +20 | Open |

### 11. Assumptions register

| ID | Assumption | If wrong | Verified in |
|---|---|---|---|
| A-01 | Closed: servo confirmed as the 12 V STS3215 | | Confirmed 24 Dec 2026 |
| A-02 | Closed: hubs on one side face the same way, the left side mirrors the right | | Confirmed 24 Dec 2026 |
| A-03 | Centre of mass is at the chassis centre | Margin drops by roughly 0.7 mm per mm of offset | P3-4 |
| A-04 | Ground friction is enough to stop slipping | Feet scuff | P4-4 |
| A-05 | Solid PLA masses are conservative | Real parts are lighter | P10 |
| A-06 | Rated load is the right continuous limit for the ST3215 | Servos overheat or the design is over-cautious | P10 |

### 12. Glossary

- **Duty:** share of the step cycle a foot is on the ground.
- **Stability margin:** distance from the centre of mass, seen from above, to the nearest edge of the shape formed by the feet on the ground. Negative means tipping.
- **Sway:** sideways body shift made by the roll servos.
- **Transmission (joint) angle:** angle between two links at a pin. Near 0 or 180 degrees the linkage locks.
- **rms torque:** the steady torque that would heat a motor as much as the varying one.
- **Data Points:** the SolidWorks motor option that follows a table.

---

## PART II: LIVING STATE

### L1. Revision log

| Rev | Date | Summary | Diffs applied | Gates rerun |
|---|---|---|---|---|
| 1.12 | 2 January 2027 | Chassis built: robot frame, hips, frame parts, ground clearance, centre of mass, crawl, mass budget, battery bay; O5, O6, O8 closed, O7 partly | B-P3-21 to B-P3-29 | Whole-robot static, sweep, roll, mass and crawl checks `[model]`, rerun locally 2 January 2027 with identical results |
| 1.11 | 1 January 2027 | Roll servo mount RM-01B with a relief for the rear knee cranks; rear legs at most 14 degrees inboard. B-P3-21 to B-P3-29 are proposed in `out/10_chassis/CHASSIS_LOG.md` and not applied | B-P3-20, B-P3-30 | Whole-robot static, sweep and roll checks with RM-01B `[model]`; SolidWorks check of a rear limb at 14 degrees still to do |
| 1.10 | 1 January 2027 | Electronics and battery capacity recorded from the Bill of Engineering Materials; misplaced B-P3-18 row moved from L1 to L2 | B-P3-19 | None |
| 1.9 | 1 January 2027 | P3-3 recorded as passed; O9 closed; §9.2 brought up to date | B-P3-18 | P3-3 a to e in SolidWorks `[simulated]`, L6 |
| B-P3-19 | §5.7, D-19, O10 | Controller, IMU, camera or thermal sensing, operator link: not chosen. Battery 3S, capacity sized in P6 | Electronics as listed in §5.7 from the Bill of Engineering Materials (1 Jan 2027); battery 3S LiPo 5500 mAh; O10 open for the operator link only | Eric's bill of materials and decision, 1 January 2027 | No | Applied |
| 1.8 | 1 January 2027 | O9 sign corrected: the 0.99 mm minimum clearance is at -20 degrees roll (foot inboard), not +20 | B-P3-17 | P3-3 b in SolidWorks: 0.99 mm at all four -20 degree poses `[simulated]` |
| 1.7 | 30 December 2026 | Soft slide-on sole with tread instead of the smooth dome; F, tables and vertical-load torques of servos 1 and 2 unchanged; foot material to be confirmed later (O16) | B-P3-16 | `--check`, `--selftest`, all limb checks `[model]` |
| 1.6 | 30 December 2026 | Domed foot: sphere R 9.0 centred on F; pins, tables and vertical-load torques unchanged | B-P3-15 | `--check`, `--selftest` after the script work |
| 1.5 | 27 December 2026 | STS3215 limb pins read (P3-2); foot Z at the contact-face centre; new start pose 240 below H, 10 ahead | B-P3-14 | P3-2 gates (`--check`, `--selftest`) |
| 1.4 | 27 December 2026 | 623ZZ bearings at pivots P and B; inboard roll limit near full reach | B-P3-12, B-P3-13 | None |
| 1.3 | 26 December 2026 | STS3215 hub moves C (H to C 45.30); linkage (knee drive, rocker P arm, long link, lever) to be re-optimised for torque; mount masses remeasured | B-P3-09, B-P3-10, B-P3-11 | P3-2, P3-3 and every table will be rerun (L7) |
| 1.2 | 24 December 2026 | STS3215 mass, case size, temperature limit and order code added; validated limb assembly named as rev4 | B-P3-05, B-P3-06 | None |
| 1.1 | 24 December 2026 | Servo, battery voltage, stance and hub orientation confirmed by Eric; P3 entry met | B-P3-01 to B-P3-04 | None |
| 1.0 | 24 December 2026 | First blueprint, consolidated from the project chat and phase plan. Adds the unequal foot-load analysis, the 10 mm hip offset the corrected left-leg motor directions and the corrected body speed (stride / (duty x cycle), not stride / cycle) | None | None |

### L2. Blueprint diff register

| ID | Section | Old | New | Reason | Affects custom instructions? | State |
|---|---|---|---|---|---|---|
| B-P3-01 | §5.3, D-05 | ST3215 proposed | STS3215 12 V decided for all 12 | Eric confirmed | No | Applied |
| B-P3-02 | §5.7, D-19 | 2S battery planned | 3S battery | 12 V servo; Eric agreed | No | Applied |
| B-P3-03 | §5.4, D-06, D-07 | Stance proposed | 240 mm, centred, duty 0.8, sway decided | Eric agreed | No | Applied |
| B-P3-04 | §5.2, A-02 | Hub orientation assumed | Same way on each side, left mirrors right | Eric confirmed | No | Applied |
| B-P3-05 | §5.3 | Mass about 55 g `[assumed]`; no size, temperature or order code | 55 ± 1 g, 45.2 x 24.7 x 35 mm, -20 to 60 °C, order code STS3215-C018 `[datasheet]` | Supplier listing found; Eric approved | No | Applied |
| B-P3-09 | §5.1, handover §5.2 | Hold all pin positions; H to C 35.23 | C moves with the new hub (H to C 45.30). Crank, short link and rocker Q arm (`Servo CAM offset mod`) re-optimised for servo torque; femur, tibia, lever, long link and rocker P arm held relative to H | STS3215 hub layout; Eric asked for a torque-optimised linkage | No | Applied |
| B-P3-11 | §5.1 | Rocker P arm, long link and lever held relative to H (B-P3-09) | Also free, optimised jointly with the knee drive for servo 1 and servo 2 rms (servo 2 travel capped at 45 deg per gait cycle); H, K, femur and tibia length held | Servo 1 limits the robot mass; first run -11% servo 1 rms [model] | No | Applied |
| B-P3-10 | §5.6 | Hub 45.1 g; roll servo mount 36.6 g | Remeasured: +285 g per robot for the new mounts and kits `[model]` | New STS3215 mounts | No | Applied |
| B-P3-06 | §8 | `rev3 limb assembly` | `rev4 limb assembly` | Simulations were run on rev4, and its pins match the model within 0.04 mm; Eric approved | No | Applied |
| B-P3-12 | §5.1 | Pivot type at P and B not stated (rev4 used bushings) | One 623ZZ at each of P and B, as at A and Q (long link LG-04B) | No reamed fit, 0.30 mm clear on both faces; +3.6 g per leg `[model]`; Eric approved | No | Applied |
| B-P3-13 | §5.1 | Roll range +/-20 degrees, no interference | +/-20 degrees, but inboard roll at most 15 degrees when the foot is more than 240 mm below H or more than 67.5 mm ahead of it | At 250 mm below and 67.5 mm ahead, the long link touches RM-01 at 20 degrees inboard and is free up to 18.75 degrees `[model]`; Eric approved | No | Applied |
| B-P3-14 | §5.1 | rev4 pins (H 95.15, 24.25 ... F 108.18, -178.68); foot Z 53.77; roll axis 14.5 below hip; foot 43.77 outboard; start foot (122.24, -188.43, 53.77); closure limits; O9 clearance never recorded | STS3215 pins `[measured]` H (94.05, 27.75), C (121.55, -8.25), A (162.66, 1.75), Q (134.18, 41.91), P (69.72, 48.52), B (-15.40, -61.38), K (28.45, -84.48), F (100.74, -202.20); lengths femur 130.0, tibia 138.1, long link 139.0, short link 49.2, crank 42.3, lever 49.6, rocker arms 42.6 / 32.0; foot Z 51.00 (contact-face centre); roll axis 18.00 below hip; foot 41.00 outboard; start foot (104.05, -212.25, 51.00); closure line replaced; O9 0.99 mm `[model]`. Consequences: §5.2 foot track 188.0 and ground clearance 184.25, §5.4 start foot, §5.5 STS3215 row, D-03 offset | P3-2 readings (`--check` 0.01 mm, `--selftest` 1e-13), F13, start-pose decision; Eric approved | No | Applied |
| B-P3-15 | §5.1 foot, §5.2, F13 | Flat contact face rigid on the tibia; trace point = centre of the flat face, Z 51.00 | Domed foot: spherical contact R 9.0 centred on F (Z 51.00); trace point = sphere centre; F path unchanged (240 below H), ground 249 below H at the start pose; ground clearance +9.0 | The flat face tilts -6 to -31 deg over each stance `[model]` and runs on its rim, 5.3 to 6.3 mm from the trace point; the sphere keeps the contact directly below F at any tilt or roll. Pins, motor tables, P2 force tables and vertical-load torques unchanged; sideways and friction loads gain a 9.0 mm lever arm. Eric approved, 30 December 2026 | No | Applied |
| B-P3-16 | §5.1 foot, §5.2, §5.7, D-08, O16 | Domed foot: spherical contact R 9.0 centred on F; material open; sensor pocket in the foot | Soft treaded sole (flexible TPU, Shore 85A) on a T-rail of the tibia, one M3x8: round about F in the leg plane, R 9.0, crown R 16.0 across; sensor pocket in the rail, between rail and sole. F, start pose, ground 249 below H and ground clearance 193.25 unchanged at roll 0. Material to be confirmed before printing (O16) | More grip: a hard smooth dome touches over 0.4 mm² at the 2.36 kgf peak, the sole over 10 to 18 mm² `[model]`. Vertical-load torque of servos 1 and 2 and all tables unchanged; the contact shifts sideways by 0.8 mm at the crawl sway and 2.4 mm at 20 degrees of roll. Eric asked for the redesign and approved, 30 December 2026 | No | Applied |
| B-P3-17 | §5.1 roll range; L4 O9 | "long link to roll servo mount 0.99 mm at +20 degrees" | "long link to roll servo mount 0.99 mm at -20 degrees roll (foot swung inboard; blueprint roll sign)" | The CAD check used a right-hand roll about +X, the opposite of the §5.1 roll sign (+ = foot outboard). Eric approved, 1 January 2027 | No | Applied |
| B-P3-18 | L4 O9; L6 gate and results log; §9.2 status | O9 "to be confirmed in SolidWorks", Open; no P3-3 results | O9 closed: 0.99 mm at -20 degrees roll confirmed in SolidWorks. L6 gains the P3-3 results; P3-3 marked passed | P3-3 complete; Eric confirmed each stage and approved, 1 January 2027 | No | Applied |
| B-P3-20 | §5.1 roll range | +/-20 degrees, inboard at most 15 degrees at long reach (B-P3-13) | Added: rear legs at most 14 degrees inboard with roll servo mount RM-01B (9 degrees with the original RM-01) | The rear knee crank LG-01 meets the roll servo mount beyond that `[model]`, `out/10_chassis/CHASSIS_LOG.md` section 7. Eric kept the 14 degree relief and approved, 1 January 2027 | No | Applied |
| B-P3-30 | §5.2 roll servo mount, §5.6 | RM-01, 2 mounts 140 g | RM-01B: RM-01 with a relief for the rear knee cranks at both ends, 68.5 g each; every interface as RM-01. 1.2 mm of wall beside the lower outboard ear bolt accepted, to be checked with bolt preload in P7 | Eric asked for the relief and approved, 1 January 2027 | No | Applied |
| B-P3-21 | §5.2 hub planes, hip axes, hub orientation | 210.3 mm; hips +95.15 / −115.15; midpoint 10 mm behind the centre | Robot frame defined; hip to hip 215.60; hips +94.05 / −121.55 from the middle between the roll discs; midpoint −13.75; rear hub = MH-01 turned 180 degrees about the axis through its top face | New hubs and RM-01; turned rear hub `[model]`; Eric approved 2 January 2027 | No | Applied |
| B-P3-22 | §5.2 structure, foot track | Two shoulder plates, rails and covers; track 188.0 | Frame CH-01 to CH-05 (two bottom and two top halves, two bulkheads with the 625 bearings, battery tray, LiDAR stand), mounts CH-11 to CH-14, covers CV-01 to CV-06; track unchanged, 188.0 | Chassis rebuilt; Eric approved 2 January 2027 | No | Applied |
| B-P3-23 | §5.2 ground clearance | 193.25 mm | 173.6 mm at the 240 mm stance (battery tray screw heads, 57.4 below the roll axis); hubs 195.0 | New RM-01, deck and tray `[model]`; Eric approved 2 January 2027 | No | Applied |
| B-P3-24 | §5.2 centre of mass; O5 | (0.00, −37.64, −144.15) in an unknown origin | Robot frame X −8.11, Y −13.20, Z −0.39; 5.64 ahead of the hips' midpoint; 11.62 with the nozzle allowance alone, 4.94 with all reserves | Whole robot modelled `[model]`; Eric approved 2 January 2027 | No | Applied |
| B-P3-25 | §5.5 crawl; §5.4 foot ahead of hip | 19.6 mm margin, centre of mass at the chassis centre; touchdown 67.5 | New hips and real centre of mass: 16.4 mm at 67.5, 19.6 mm at 63.1. Rule: touchdown = 57.5 + offset of the centre of mass ahead of the hips' midpoint; 67.5 kept until the nozzle and hose masses are known | Crawl rerun `[model]`; Eric approved 2 January 2027 | No | Applied |
| B-P3-26 | §5.6 mass budget | 3.06 kg identified, 1.44 kg left | Limbs 1664 g, roll assemblies 454 g, frame 486 g, electronics 408 g, battery 376 g, covers 240 g: 3629 g, 871 g left | New parts `[model]`; Eric approved 2 January 2027 | No | Applied |
| B-P3-27 | §5.7 battery | Pack not chosen, envelope reserved | Reference pack Gens Ace 3S 5500 mAh 60C, 138.5 x 46.9 x 38.8 mm, 376 g; bay 141 x 49 x 41 mm in the core; out downwards on its tray; XT60, fuse, then master switch | Chassis brief 5.2, Eric accepted a 138 mm pack; Eric approved 2 January 2027 | No | Applied |
| B-P3-28 | L4 O5, O6, O7 | Open | O5 closed (B-P3-24); O6 closed, positions as modelled; O7: covers 240 g, hose, nozzle, valve and wiring open inside 871 g | This build; Eric approved 2 January 2027 | No | Applied |
| B-P3-29 | L4 O8 | None | RM-01 / RM-01B body screws at X ±50, Z ±38; top faces Y +16.75, bottom Y −48.25 `[model]` (proposed as [measured]; they are CAD values) | Used by the frame; Eric approved 2 January 2027 | No | Applied |

### L3. Decision register

| ID | Decision | Reason | State |
|---|---|---|---|
| D-01 | Planar six-bar leg, two servos | Validated in motion study | Decided |
| D-02 | Third servo is a roll axis along the body | Sideways foot placement, needed for the crawl | Decided |
| D-03 | Keep the roll offset (43.77 mm rev4; 41.00 mm STS3215 limb, B-P3-14) | Works; the 12.5 degree tilt that would remove it is not needed for walking. Revisit if loaded outward roll in P5 or P6 nears the limits | Decided |
| D-04 | Design mass 4.5 kg including hose and nozzle | 23 kg then 15 kg were far beyond the servos | Decided |
| D-05 | Servo: STS3215 (ST3215) 12 V for all 12, replacing the DS3230 | Load and temperature feedback, simple wiring; Eric accepts the CAD rework and loss of IP rating | Decided, 24 Dec 2026 |
| D-06 | Hip height 240 mm | Lowest that carries 4.5 kg with the ST3215 with a little spare, given good sway | Decided, 24 Dec 2026 |
| D-07 | Centred stance, duty 0.8, with sway | The existing stance tips | Decided, 24 Dec 2026 |
| D-08 | Foot contact from servo load, with provision for a sensor (pocket between foot rail and sole, B-P3-16) | Avoids foot wiring at first | Proposed |
| D-09 | Baseline step: 115 mm stride, 25 mm lift, 4 s cycle | Eric's choice | Decided |
| D-10 | CO2, supplied by hose from off board | Eric's choice | Decided |
| D-11 | Stand-in CAD now, refine to real parts before printing | Parts not available | Decided |
| D-12 | All verification virtual until the design is finished; one physical build | Budget | Decided |
| D-13 | Case deferred, mass only | Not structural | Decided |
| D-14 | Correct motor direction in the tables, not by flipping CAD arrows, on the validated leg | Keeps the CAD untouched | Decided |
| D-15 | Motor direction convention for four legs, §3 | One table set for all legs | Proposed |
| D-16 | Electronics allowance 1.0 kg including battery | Eric's figure | Decided |
| D-17 | Safe state and emergency stop | Not discussed yet | Open, closes in P8 |
| D-18 | Strictness: Strict | One-shot build, battery, moving machine | Default, applies unless Eric changes it |
| D-19 | Battery: 3S LiPo, 5500 mAh (capacity B-P3-19) | Direct supply to the 12 V servos | Decided, 24 Dec 2026 |

### L4. Open items

| ID | Item | Default | Owner phase | State |
|---|---|---|---|---|
| O1 | Confirm servo model | STS3215 12 V | P3 | Closed, B-P3-01 |
| O2 | Confirm hip height, stance, duty, sway | 240 mm, centred, 0.8, yes | P3 | Closed, B-P3-03 |
| O3 | Battery: 2S planned, 3S needed | 3S | P8 | Closed, B-P3-02 |
| O4 | Confirm hub orientation and hip positions on all four legs | A-02 | P3-4 | Closed, B-P3-04; re-measure after rework |
| O5 | Where is the chassis origin? Restate the centre of mass from the underside and the chassis centre | Robot frame and centre of mass as §5.2 (B-P3-24) | P3-4 | Closed, B-P3-28 |
| O6 | Battery and electronics positions | As modelled in `out/10_chassis/` (placeholders; sizes to confirm when bought, flags C9 to C11) | P3-4 | Closed, B-P3-28 |
| O7 | Covers, hose, nozzle, valve and wiring masses | Covers 240 g modelled; hose, nozzle, valve and wiring inside the 871 g left (§5.6) | P3-4 | Covers closed (B-P3-28); hose, nozzle, valve and wiring open |
| O8 | Roll mount screw positions | RM-01 / RM-01B body screws at X ±50, Z ±38 (robot frame), top faces Y +16.75, bottom Y −48.25 `[model]` | P7 | Closed, B-P3-29 |
| O9 | Minimum clearance, long link to roll mount | 0.99 mm at -20 degrees roll, foot inboard `[model]` (B-P3-14, sign corrected by B-P3-17); confirmed 0.99 mm in SolidWorks, P3-3 b `[simulated]` | P3-3 | Closed 1 January 2027 (B-P3-18) |
| O10 | Controller, sensors, operator link | Controller and sensors chosen (B-P3-19); operator link open | P8 | Open (operator link only) |
| O11 | Agree slope and step load cases | 10 degrees, 20 mm | P6 | Open |
| O12 | How close to a fire, and which material | Not PLA near heat | P7, P9 | Open |
| O13 | **BLOCKER:** emergency stop, fuse, failsafe, safe state | None | P8 | Open |
| O14 | **BLOCKER:** CO2 source, valve, discharge rate, operating rules, thrust | None | P9 | Open |
| O15 | Nozzle fixed or aimed | Fixed, aimed by the body | P9 | Open |
| O16 | Confirm the foot sole material. Alternative: PLA core R 7.5 with a 1.5 mm stick-on rubber strip on the same rail | Flexible TPU, Shore 85A (B-P3-16) | P10, before printing | Open |

### L5. Risk register

| ID | Risk | First check | Mitigation | State |
|---|---|---|---|---|
| R1 | One build, no test fit | Real part dimensions | Slotted mounts, one-servo test fit first, spares | Open |
| R2 | ST3215 continuous torque margin is about 5% at 4.5 kg | P3-3 torque runs | Keep mass down, 240 mm stance, good sway | Open |
| R3 | Crawl tips because the sway or centre of mass is off | `crawl_stability.py` with the real centre of mass | Move the battery, adjust foot placement, raise duty | Open |
| R4 | Printed parts soften or crack near fire or CO2 | O12 | Shielding, tougher material, distance | Open |
| R5 | Hose drag and thrust push sideways on the roll servos | P6 load cases | Low, central nozzle mount; strain relief | Open |
| R6 | Backlash in 12 servos and 623 bearings adds foot wobble | P7, P10 | Preload, tight pins | Open |
| R7 | Wrong motor direction on a mirrored leg | Sign test per leg | D-15 | Open |
| R8 | Old tables or the old five-bar script used by mistake | File header | Keep only current files in the project | Open |

### L6. Gate and results log

| Stage | Date | Result | Evidence |
|---|---|---|---|
| P1 planar model | 30 Nov 2026 | Trace within 0.08 mm of the planned path (140 mm stride), 0.06 mm (duty 0.75) | Trace exports |
| P1 frame check | 4 Dec 2026 | All pins, axes and foot within 0.01 to 0.1 mm | Eric's readings |
| P1 sign test | 4 Dec 2026 | Servos 1 and 2 within 0.01 mm; roll reversed, corrected; whole trace 0.27 mm rms | Trace export |
| P1 foot load, 10 N at the start pose | 5 Dec 2026 | Servo 1 0.822, servo 2 0.916, roll 0.418 N·m, against 0.822, 0.915, 0.438 predicted | Eric's readings |
| P1 interference, 12 poses | 6 Dec 2026 | None at +/-20 degrees roll. A first inspection had reported contact; Eric found that set-up was flawed | Eric's inspection |
| P2 torque runs, gravity on | 7 Dec 2026 | Table below | Torque exports |
| P3 chassis readings | 13 Dec 2026 | §5.2 | Screenshots |
| P3-3 a sign test, STS3215 limb | 1 Jan 2027 | Whole trace 0.005 mm rms, 0.009 mm max; all three motor signs as the model | `out/08_motion/p3-3a_signtest/` |
| P3-3 b interference, 12 poses at roll -20, 0, +20 degrees | 1 Jan 2027 | 0 interferences; trace 0.004 mm rms; minimum clearance 0.99 mm, long link to roll mount at -20 degrees (O9) | `out/08_motion/p3-3b_poses/` |
| P3-3 c foot load, 10 N at the start pose | 1 Jan 2027 | Servo 1 301, servo 2 378, roll 410 N·mm, against 301.4, 377.7, 410.0 predicted | `out/08_motion/p3-3c_footload/` |
| P3-3 d gait trace, stride 115, duty 0.8 | 1 Jan 2027 | Planar 0.001 mm max at the table rows; with ±25 mm sway 0.0009 mm max (3-D) | `out/08_motion/p3-3d_gait/`, `p3-3d_gait_sway/` |
| P3-3 e soft-start torque, crawl load of the right-front foot (peak 2.35 kgf), ±25 mm sway | 1 Jan 2027 | Gravity off: rms within 0.2 % of the model on all three motors. Gravity on, masses from Eric's CAD (moving mass 397.6 g, servo 55.07 g `[assumed]`): table below | `out/08_motion/p3-3e_softstart/` |

P2 torque, old stance, peak / rms in kgf·cm `[simulated]`:

| Foot load | Servo 1 | Servo 2 | Roll |
|---|---|---|---|
| None | 1.3 / 1.0 | 0.2 / 0.2 | 0.3 / 0.3 |
| 1.5 kgf, no roll | 15.3 / 11.9 | 13.0 / 7.4 | 5.6 / 4.7 |
| 1.5 kgf, 30 mm sway | 15.5 / 11.6 | 12.8 / 7.0 | 10.1 / 6.2 |
| 2.25 kgf, no roll | 23.5 / 18.2 | 19.6 / 11.1 | 8.6 / 7.1 |
| 2.25 kgf, 30 mm sway | 23.9 / 17.7 | 19.3 / 10.6 | 15.4 / 9.4 |

The simulation read 1 to 7% below the model on servos 1 and 2 and 7 to 14% below on the roll, so the model is slightly cautious.

P3-3 e torque, STS3215 limb, 4.5 kg crawl, gravity on, peak / rms over the last cycle in kgf·cm `[simulated]` (limits 24 / 10):

| Servo 1 | Servo 2 | Roll |
|---|---|---|
| 10.24 / 5.30 | 8.39 / 4.65 | 14.31 / 7.28 |

Sway at the table generator's default phase `[Default]`, no side force; the roll figure is to be repeated with the P4-1 sway pattern.

### L7. Change-impact matrix

| If you change | Rerun |
|---|---|
| Servo body, hub, any pin or link | P3-2 measurement, model checks, P3-3, then every table |
| Hip height, foot placement, duty, stride | `crawl_stability.py`, tables, torque runs. No new pin readings |
| Robot mass or centre of mass | `crawl_stability.py`, foot-load values, torque runs |
| Assembly origin | Shift `PINS`, `FOOT_Z`, `START_FOOT`, roll axis. Joint tables do not change |
| Motor or hinge mate | Sign test for that motor |
| Roll axis or mount | Roll constants, clearance check, sign test |
