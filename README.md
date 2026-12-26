# STS3215 servo model and leg mounts

A life-size, dimensionally exact CAD model of the Feetech / Waveshare **ST3215 (STS3215) 12 V
serial bus servo**, plus the printed mounts that carry it in the robot leg: a reusable mount kit,
the motor hub (hip + knee servos) and the roll servo mount.

Everything is built in Python with [CadQuery](https://cadquery.readthedocs.io/) and exported as
**STEP AP214**. Every part is native geometry (extrudes, revolves, cuts, holes, fillets), so
SolidWorks FeatureWorks can recognise features instead of leaving a dead "Imported1" body.

This repo is the first stage of a larger quadruped leg redesign. The old leg (rev4) used CLS6336
RC servos with ears; the new leg uses the STS3215.

## Status

| Stage | State |
|---|---|
| Servo model (ST-xx) | Done. Matches the vendor model and all Waveshare dims; splines replaced by smooth cylinders for easy mating |
| Mount kit (MK-xx) | Done. Sleeve + ears, supplied M2x6 self-tappers, M3 bolts into captive nuts |
| Motor hub (MH-xx) | First draft, waiting for review |
| Roll servo mount (RM-xx) | First draft, waiting for review |
| Leg / disc couplers, new linkage, cable paths | Not started |

All parts are designed for **FDM printing in PLA**. The approach is to build everything now and
make small corrections when the real servos arrive (hole depth, screw lengths).

## Repository layout

```
cad/                    build scripts (CadQuery)
  build_all.py          servo: parts -> verify -> assembly -> checks -> log
  parts/                one script per servo part (st01_... st13_...)
  assy/                 servo assembly
  kit/                  mount kit (build_kit.py); interface.py = shared interface numbers
  hub/                  motor hub (build_hub.py)
  roll/                 roll servo mount (build_roll.py)
  lib/                  export library, geometry helpers
  measure/              STEP inspection tools used to measure the vendor model
  verify.py, check_assy.py, compare.py, render.py, make_log.py, flags.py, registry.py
out/                    generated STEP files (committed so they open without Python)
  01_STEP_parts/        servo parts, one solid per file
  03_STEP_assemblies/   ST3215_SERVO.step
  04_mount_kit/         MK-01..05 + STS3215_MOUNT_KIT_DEMO.step
  05_motor_hub/         MH-01, MH-02 + MOTOR_HUB_ASSEMBLY.step
  06_roll_mount/        RM-01 + ROLL_SERVO_ASSEMBLY.step
  MEASUREMENT_LOG.md    stated vs measured values, flags, decisions
*.step / *.STEP / *.stp / *.webp / *.stl   source files (see below)
```

`vids/` and `skills/` are local only (see `.gitignore`).

## Source files (root)

| File | Use |
|---|---|
| `ST3215.step` | **Master geometry**: Feetech's original multi-body model. Every servo part is measured from it |
| `ST3215 Servo.stp` | Same Feetech model, other export |
| `STS3215_c.step` | FreeCAD remodel; source for the screws and connector housings |
| `ST3215_Servo-Size-....webp` | Waveshare dimension drawing; the acceptance checks |
| `ST3215-HS_*.STEP` | HS variant, single body; not used |
| `STS3215_{Main,Side,End}_bracket.step` | Feetech brackets; reference for the mount design |
| `servo_holder_v2_bar.stl`, `20231120_163655.webp` | Community holder and a photo of it on a servo; evidence for the 4.5 mm hole depth |
| `motor assembly.STEP`, `roll servo assembly.STEP`, `rev4 limb assembly.STEP` | The old CLS6336 leg design |

## Building

Requires the CadQuery env at `~/.venvs/cad` (CadQuery 2.8, OCP, matplotlib), built with
`uv pip install cadquery matplotlib`.

```bash
cd cad
~/.venvs/cad/bin/python build_all.py        # servo parts, assembly, checks, MEASUREMENT_LOG.md (~20 s)
~/.venvs/cad/bin/python kit/build_kit.py    # mount kit + demo assembly
~/.venvs/cad/bin/python hub/build_hub.py    # motor hub + checks (~90 s)
~/.venvs/cad/bin/python roll/build_roll.py  # roll servo mount + checks (~100 s)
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

Two kitted servos side by side, one turned end-for-end, both discs on top (hip and knee). The axes
are 27.5 mm apart along the hub and 36 mm across. A Ø22 x 3 mm raised boss at the roll end bolts
to the roll servo's drive disc; the screws go in from inside the hub. The hub also has side
windows, a floor cable window and a cable channel toward the roll end.

### Roll servo mount (`out/06_roll_mount/`)

| PN | Part | Qty |
|---|---|---|
| RM-01 | Roll servo mount, 138.1 x 66.5 x 38.5 | 1 |

Two kitted servos end to end, discs facing out at ±72.15 mm (same as the old design). Kits slide
in from the ends and bolt to the end flanges. Body bolt holes keep the old top positions.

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

## Open items

Servo flags (full text in `out/MEASUREMENT_LOG.md`):
- **F-09** Case screws assumed M2x25 pan head; check one on a real servo.
- **F-11** 14 tiny B-spline fillet patches remain on the covers (the vendor model has them too).
- **F-12** Mounting holes assumed 4.5 mm deep; measure on a real servo (wire or drill bit, one
  hole on each face). This sets the screw reach of the kit.

Mount questions:
- Cable plugs stick out 9.7 mm below the hub floor: leave room under the hub, make it ~50 mm tall,
  or use right-angle plugs?
- The roll mount's bottom body face moved 12 mm down; body assumed to clamp it between top and
  bottom plates.
- Hub end faces now at ±75.15 mm; moving the roll discs to ±69.15 would keep the old leg width.
- Test-print: 0.45 mm webs between the roll mount's ear-nut pockets and its cavity; hub inner nuts
  are fitted with tweezers; no ribs or strength analysis yet.
- Top body bolts on the roll mount must be short (plate + about 4.5 mm).
- Whether the leg parts also bolt to the idler (back) disc is still open.

## Next steps

1. Review the hub and roll mount and answer the open questions.
2. Leg / disc couplers and the new knee linkage.
3. Cable paths into the body.
4. When the servos arrive: measure hole depth and case screws, test-print the kit, adjust.
