# Fire-fighting quadruped: STS3215 rebuild

A 12-servo robot dog that walks a CO2 hose and nozzle to a fire (the cylinder stays off board).
Each leg has two servos driving a planar six-bar linkage and a third servo rolling the whole leg
sideways. The design mass ceiling is **4.5 kg** for the complete robot. Everything is verified in
simulation first and built once.

- **Binding design reference:** [docs/Fire-Fighting Quadruped Blueprint - System Architecture.md](docs/Fire-Fighting%20Quadruped%20Blueprint%20-%20System%20Architecture.md)
- **Progress and work in hand:** [HANDOVER.md](HANDOVER.md)
- **Leg equations, CSV format, SolidWorks Motion set-up:** [docs/rev2_leg_model_and_gait_guide.md](docs/rev2_leg_model_and_gait_guide.md)
- **Standing rules for Claude Code:** [CLAUDE.md](CLAUDE.md)

This repository holds the current stage, P3 (rework around the STS3215 servo): a life-size,
dimensionally exact model of the Feetech / Waveshare **ST3215 (STS3215) 12 V** servo, the printed
mounts that carry it (mount kit, motor hub, roll servo mount), and next the leg linkage. The old leg
(rev4) used CLS6336 RC servos with ears.

CAD parts are built in Python with [CadQuery](https://cadquery.readthedocs.io/) and exported as
**STEP AP214**. Every part is native geometry (extrudes, revolves, cuts, holes, fillets), so
SolidWorks FeatureWorks can recognise features instead of leaving a dead "Imported1" body.

## Status

| Stage | State |
|---|---|
| Servo model (ST-xx) | Done. Matches the vendor model and all Waveshare dims; splines replaced by smooth cylinders for easy mating |
| Mount kit (MK-xx) | Done. Sleeve + ears, supplied M2x6 self-tappers, M3 bolts into captive nuts |
| Motor hub (MH-xx) | First draft, waiting for review |
| Roll servo mount (RM-xx) | First draft, waiting for review |
| Knee linkage re-optimisation | Done (blueprint rev 1.3, B-P3-09/11): joint45 pins, servo 2 travel 45° per step |
| Leg layer heights (Z stack) | Done: `cad/leg/leg_interface.py` (rev4 stack + 0.65, new hip spacer and knee crank) |
| Right front limb (LG-xx) | Done in CadQuery, LG-01 to LG-09; no interference over the gait and stand-up range (`out/07_leg/LEG_LOG.md`). Waiting for the SolidWorks checks of P3-3 |
| Foot (LG-08) and ankle (LG-06) | New: soft treaded TPU sole on a T-rail, with a sensor pocket (blueprint B-P3-16). Rebuild in SolidWorks from `out/07_leg/FOOT_REBUILD.md`; sole material to be confirmed before printing |
| Cable paths | Not started |
| Stress analysis (all parts and assemblies) | Planned, run by you in SolidWorks |

All parts are designed for **FDM printing in PLA**, except the foot sole, which is flexible TPU for now. The approach is to build everything now and
make small corrections when the real servos arrive (hole depth, screw lengths).

## Repository layout

```
CLAUDE.md, HANDOVER.md   standing rules; progress and work in hand
docs/                    blueprint (binding), leg and gait guide, tasks/ (briefs), images/ (chassis measurements)
scripts/                 leg_model.py (six-bar kinematics, tables), crawl_stability.py (four-leg
                         stability, foot loads, torque), step_measure.py, requirements.txt
cad/                     CadQuery build scripts
  build_all.py           servo: parts -> verify -> assembly -> checks -> log
  parts/                 one script per servo part (st01_... st13_...)
  assy/                  servo assembly
  kit/                   mount kit (build_kit.py); interface.py = shared interface numbers
  hub/                   motor hub (build_hub.py)
  roll/                  roll servo mount (build_roll.py)
  leg/                   right front limb (build_leg.py); leg_interface.py = every number of the leg
  lib/, measure/         export library, geometry helpers, STEP inspection tools
  verify.py, check_assy.py, compare.py, render.py, make_log.py, flags.py, registry.py
  reference_sts3215/     servo source files (see below)
  reference_24dec/       old CLS6336HV assemblies (rev4) + an STS3215 servo model; comparison only
  current/               SolidWorks STEP exports from Eric go here
out/                     generated STEP files (committed so they open without Python)
  01_STEP_parts/         servo parts, one solid per file
  03_STEP_assemblies/    ST3215_SERVO.step
  04_mount_kit/          MK-01..05 + STS3215_MOUNT_KIT_DEMO.step
  05_motor_hub/          MH-01, MH-02, BR-01 + MOTOR_HUB_ASSEMBLY.step
  06_roll_mount/         RM-01 + ROLL_SERVO_ASSEMBLY.step
  07_leg/                LG-01..09, hardware/, two RIGHT_FRONT_LIMB_ASSEMBLY files, renders/, checks/,
                         LEG_LOG.md, PROGRESS.md, FOOT_REBUILD.md (sketch sizes for SolidWorks)
  MEASUREMENT_LOG.md     stated vs measured values, flags, decisions
```

`vids/`, `skills/` and the handover zip are local only (see `.gitignore`).

## Source files

`cad/reference_sts3215/`:

| File | Use |
|---|---|
| `ST3215.step` | **Master geometry**: Feetech's original multi-body model. Every servo part is measured from it |
| `ST3215 Servo.stp` | Same Feetech model, other export |
| `STS3215_c.step` | FreeCAD remodel; source for the screws and connector housings |
| `ST3215_Servo-Size-....webp` | Waveshare dimension drawing; the acceptance checks |
| `ST3215-HS_*.STEP` | HS variant, single body; not used |
| `STS3215_{Main,Side,End}_bracket.step` | Feetech brackets; reference for the mount design |
| `servo_holder_v2_bar.stl`, `20231120_163655.webp` | Community holder and a photo of it on a servo; evidence for the 4.5 mm hole depth |

`cad/reference_24dec/`: `motor assembly.STEP`, `roll servo assembly.STEP`, `rev4 limb assembly.STEP`
(the old CLS6336 leg design, validated in motion studies) and `sts3215 servo.STEP`.

## Building

Requires the CadQuery env at `~/.venvs/cad` (CadQuery 2.8, OCP, matplotlib), built with
`uv pip install cadquery matplotlib`. The leg scripts need `pip install -r scripts/requirements.txt`
(numpy, scipy, and `shapely` and `python-fcl` for the leg build).

```bash
cd cad
~/.venvs/cad/bin/python build_all.py        # servo parts, assembly, checks, MEASUREMENT_LOG.md (~20 s)
~/.venvs/cad/bin/python kit/build_kit.py    # mount kit + demo assembly
~/.venvs/cad/bin/python hub/build_hub.py    # motor hub + checks (~90 s)
~/.venvs/cad/bin/python roll/build_roll.py  # roll servo mount + checks (~100 s)
~/.venvs/cad/bin/python leg/build_leg.py -j 4   # right front limb + checks, 4 stages at a time (a few minutes)
```

Each script ends with `ALL OK` or lists its failures. `make_log.py` reruns the vendor shape
comparison (slow) and caches it in `cad/compare_results.json`.

### What the checks cover
- Each part file is re-imported: AP214, exactly one valid solid, product name `<PN>_<NAME>`, colour, size.
- **Vendor shape match** (servo parts): Monte-Carlo volume difference against the Feetech bodies.
  Worst case 0.53 % (connector housing), most parts under 0.1 %.
- **Waveshare dims**: all 15 checked dimensions within 0.005 mm (45.22 x 24.72 body, 32 / 35 heights,
  37.25 over the horns, Ø19.2 horns on PCD 14, both M2 mounting-hole patterns).
- **Interference**: pairwise boolean common volume in every assembly must be 0. The check is sensitive:
  moving one screw 0.3 mm shows 2.9 mm³.
- Mount kit: the servo slides fully in with both discs fitted.
- Hub: screwdriver access to the disc screws, roll motion ±60° clear of the roll servo's kit.
- Roll mount: a stand-in hub rolls ±90° without contact.
- Right front limb: every pair of parts over 40 gait and 20 stand-up poses, and ±20° of roll.
- Foot (LG-08, soft sole on a T-rail, tread R 9.0 about the trace point F): the real tread meets the ground below F in
  every pose and roll, and nothing else comes within 1.0 mm of the ground.

## Coordinate frame (servo)

World = vendor frame + 25.5 mm in X (`lib.geom.V`).
- **Y** = output axis, +Y = drive disc side. Drive disc face at Y 9.60; mounting faces at Y 6.40 / −25.60.
- **X** = length, horn end toward −X, horn axis at X 0.
- **Z** = width.

## Parts

### Servo (`out/01_STEP_parts/`)

| PN | Part | Qty |
|---|---|---|
| ST-01 | Middle case | 1 |
| ST-02 | Top cover (drive side) | 1 |
| ST-03 | Bottom cover (idler side, connector bay) | 1 |
| ST-04 | Drive horn (disc), smooth Ø6.00 bore | 1 |
| ST-05 | Idler horn (disc) | 1 |
| ST-06 | Output shaft, smooth Ø6.00 cylinder | 1 |
| ST-07 | Connector housing, 3-pin | 2 |
| ST-08 | Connector pin | 6 |
| ST-11 | Screw M3x4 pan (horn) | 1 |
| ST-12 | Screw M3x4 flange (idler) | 1 |
| ST-13 | Screw M2x25 pan (case) | 4 |

Internals (motor, PCB, gears) are not modelled. Mating for motion studies: horn bore concentric to
the shaft, horn web coincident to the shaft top (Y 8.10).

### Mount kit (`out/04_mount_kit/`)

The servo slides into a 2.5 mm PLA sleeve from the horn end and is held by the **8 supplied
M2x6 self-tapping screws** in its own mounting holes. Heads seat in counterbores 2.0 mm from the
servo face, so each screw reaches 4.0 mm in (Waveshare warns that over-long screws drag on the
gears). The kit then drops into a hub pocket and bolts down through 4 ears with M3x10 bolts into
captive hex nuts.

| PN | Part | Qty |
|---|---|---|
| MK-01 | Mount cutter: subtract it to make a pocket in any part | – |
| MK-02 | STS3215 mount (sleeve + ears) | 1 per servo |
| MK-03 | Screw M2x6 self-tapping (supplied with servo) | 8 |
| MK-04 | Bolt M3x10 pan | 4 |
| MK-05 | Nut M3 | 4 |

All interface numbers (clearances, ear hole positions, nut depth, keep-outs) live in
`cad/kit/interface.py`; the hub and roll mount are built from them.

### Motor hub (`out/05_motor_hub/`)

| PN | Part | Qty |
|---|---|---|
| MH-01 | Motor hub, 72 x 65.3 x 40 + 3 mm boss | 1 |
| MH-02 | Screw M3x6 pan (supplied with servo), hub to roll disc | 4 |
| BR-01 | Bearing SKF 625 (5 x 16 x 5), bought out, on the hub's far-end journal | 1 |

Two kitted servos side by side, one turned end-for-end, both discs on top (hip and knee). The axes
are 27.5 mm apart along the hub and 36 mm across. A Ø22 x 3 mm raised boss at the roll end bolts
to the roll servo's drive disc; the screws go in from inside the hub. The hub also has side
windows, and a T-shaped cable opening in the floor: a 13.9 x 60 mm window under both servos'
connectors and a 16 mm wide channel running out under the boss at the roll end.

The far end of the hub carries a **bearing journal** on the roll axis for an SKF 625 bearing,
whose outer ring sits in an outer shoulder of the chassis. This supports the hub at both ends
(servo disc at one end, bearing at the other) for smooth roll rotation:
- shoulder Ø7.5 x 1.0 mm: touches only the bearing's inner ring (SKF shaft abutment da min 7.0),
  so the shields and outer ring run 1 mm clear of the hub face
- journal Ø5.00 x 5.0 mm (the bearing width), 0.5 mm lead-in chamfer
- drawn at nominal 5.00; a printed pin usually needs tuning (+0.05..0.1 mm, or sand to a push fit)
- the screwdriver holes through the far end plate are Ø5.0, leaving solid plastic around the
  journal root. Bolt the hub to the roll disc **before** the bearing and chassis shoulder go on:
  the fitted bearing covers those holes.

### Roll servo mount (`out/06_roll_mount/`)

| PN | Part | Qty |
|---|---|---|
| RM-01 | Roll servo mount, 138.1 x 66.5 x 38.5 | 1 |

Two kitted servos end to end, discs facing out at ±72.15 mm (same as the old design). Kits slide
in from the ends and bolt to the end flanges. Body bolt holes keep the old top positions.

The roll mount is **part of the chassis**: it sets the body/casing geometry, and the body is
designed around it, not the other way round.

## Design decisions

- Master geometry is the Feetech `ST3215.step`; Waveshare dims are the pass/fail checks.
- Splines on the horn and output shaft are replaced by smooth Ø6.00 cylinders, for easy mating.
- Threaded holes are drawn at nominal diameter (M3 = Ø3.0, M2 = Ø2.0), threads cosmetic.
- The servo is held with the **supplied self-tapping screws** in its own holes. Printed locating pins
  and steel dowels were considered and rejected (fragile / hard to source and retain).
- Kits have ears and bolt into hubs with M3 bolts and captive nuts, like the old CLS6336 mounts.
- Old geometry may move; axis spacing follows what the kits need.
- Discs only: the old 25T horn arm is dropped and the knee linkage will be redesigned.
- Cable connectors face into the body; cable paths are designed later.
- Changing motors means the leg dimensions change; the new hub/leg width is accepted as is.
- The roll mount is part of the chassis and defines the body, not the reverse.

## Open items

Servo flags (full text in `out/MEASUREMENT_LOG.md`):
- **F-09** Case screws assumed M2x25 pan head; check one on a real servo.
- **F-11** 14 tiny B-spline fillet patches remain on the covers (the vendor model has them too).
- **F-12** Mounting holes assumed 4.5 mm deep; measure on a real servo (wire or drill bit, one
  hole on each face). This sets the screw reach of the kit.

Mount notes:
- The cable plugs (the cable ends that click into the servo connectors, not modelled) need about
  15 mm below each servo's back face. In the hub the backs face down, so the plugs and the start of
  the cables pass through the floor opening and reach about 9.7 mm below the hub's underside. Leave
  room under the hub for that.
- Roll mount: the captive nut pockets for the roll servos' kit ears leave a 0.45 mm wall to the
  tube cavity. The kit sleeve sits right behind that wall, so it is not loaded; check it on the
  first print.
- Hub inner nuts are fitted with tweezers; check on the first print.
- Top body bolts on the roll mount must be short (plate + about 4.5 mm).
- Whether the leg parts also bolt to the idler (back) disc is still open.

## Stress analysis (planned)

All parts and assemblies will get a stress / FEA pass in SolidWorks before printing. Points to
look at first:
- the hub boss and its 4 M3 screws, and the Ø5 bearing journal at the far end (the hip/knee
  module is carried between these two)
- the kit ears and their M3 bolts into captive nuts, in the hub and in the roll mount flanges
- the M2 self-tapping screws in the servo case (pull-out from the servo's plastic)
- thin areas: the roll mount nut-pocket walls (0.45 mm), the hub floor around the cable opening,
  the side windows
- material: PLA, FDM; use orthotropic or reduced properties across layers (prints are weakest
  between layers)

No ribs or reinforcement have been added yet; results from this pass decide where they go.

## Next steps

1. Review the hub, the roll mount and the right front limb (open flags: `out/07_leg/PROGRESS.md`).
2. Stress analysis of all parts and assemblies (you, SolidWorks).
3. Rebuild the new foot and ankle in SolidWorks, then the P3-3 checks on one limb; merge pull request 2 after the review; mirror the left leg.
4. Cable paths into the body.
5. When the servos arrive: measure hole depth and case screws, test-print the kit, adjust.
