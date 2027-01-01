# Left front limb (mirror of the right front limb)

Built by `python cad/left/build_left.py` (frame and part choices: `cad/left/mirror.py`). Checks in `checks/*.json`.

## Frame

Left limb frame = right limb frame mirrored through the vertical plane of the roll axis (z → 20 − z).
X forward, Y up, as on the right; the roll axis stays at (Y 9.75, Z 10.0); the leg plane is at Z −31.00, so
outboard is −Z.

In SolidWorks, put the origin on the left roll axis at the RM-01 centre, as you did for the right. The left frame is
then the right one with Z reversed:

| Point | Right (SW) | Left (SW) |
|---|---|---|
| Hip spacer axis H | 94.05, 18.00, 23.10 | 94.05, 18.00, **−23.10** |
| Leg mid-plane | Z 41.00 | Z **−41.00** |
| Start foot (trace point) | 104.05, −222.00, 41.00 | 104.05, −222.00, **−41.00** |

## Parts

Only four parts have no plane of symmetry, so only they need a left-hand version:

| Left part | Mirror of | rev4 name |
|---|---|---|
| `LG-01L_KNEE_CRANK_LEFT.step` | LG-01 KNEE_CRANK | knee servo horn arm (new part) |
| `LG-03L_ROCKER_LEFT.step` | LG-03 ROCKER | 'Servo CAM offset mod' (bell crank) |
| `LG-05L_FEMUR_LEFT.step` | LG-05 FEMUR | 'LEFT upper leg' |
| `LG-06L_TIBIA_LEFT.step` | LG-06 TIBIA | 'realLegLEFT Lower Leg' |

Each one matches its right part's volume, pins and face count, and its xor volume with the mirrored right part is 0.0000 mm³.

These are the right part, turned over or turned round (print one more of each):

| Part | Why it is the same part |
|---|---|
| LG-02 short link, LG-04 / LG-04B long links | symmetric about the plane through their two pins |
| LG-07 hip spacer | symmetric about planes through H |
| LG-08 foot (FeatureWorks and print versions) | symmetric about the plane x = F_x |
| LG-09 bearing retainer | symmetric about its mid-plane |
| MH-01 motor hub | symmetric about its mid-plane between the two kits: the left hub is the right one turned 180° about the roll axis |
| MK-02 mount kit | symmetric about its mid-plane |
| RM-01 roll servo mount | symmetric about its mid-plane between the discs: the left one is the right one turned 180° about the vertical axis |
| screws, nuts, washers, inserts, bearings, bushings, sleeves | symmetric about any plane through their axis |

**The servo is not symmetric:** the connectors and some case details are off-centre. So each kitted servo on the
left is the real servo, turned to sit in the mirrored kit. It is not a mirrored servo. All 126 non-servo bodies match
the exact mirror of the right limb (xor < 0.001 mm³). The 75 servo bodies differ from a mirrored servo by up to
38 mm³ each, so the left limb was checked again on its own real geometry.

**FUNAAB:** when you add it in SolidWorks, cut it on LG-05L as its own feature so it reads the right way round.

## Assemblies

| File | Contents |
|---|---|
| `LEFT_FRONT_LIMB_ASSEMBLY_LL623.step` | hub, 2 kitted servos, BR-01, leg with the LG-04B long link (623ZZ bearings) |
| `LEFT_FRONT_LIMB_ASSEMBLY.step` | the same with the bushed LG-04 long link |
| `LEFT_ROLL_SERVO_ASSEMBLY.step` | RM-01 turned 180° about the vertical axis, 2 kitted roll servos (left front, left rear), roll mount frame |

## Check results `[model]`

| Check | LG-04B long link (623ZZ) | LG-04 long link (bushed) |
|---|---|---|
| 4 left parts: one valid solid, analytic faces only, pin holes on the pins (0.0000 mm), Z extents mirrored, xor with the mirrored right part 0.0000 mm³ | pass | pass |
| 126 non-servo bodies equal the exact mirror of the right limb | pass | pass |
| Static, reference pose | 0 interferences (155 close pairs) | 0 interferences (150 close pairs) |
| Sweep, 40 gait + 20 stand-up poses | 0 interferences; smallest free gap 0.300 mm | 0 interferences; smallest free gap 0.300 mm |
| Roll ±20° at the reference pose and gait extremes | 0 interferences. Foot inboard: long link to RM-01 0.989 mm (O9). Foot outboard: rocker to RM-01 4.437 mm | the same |
| Left roll clearances against the right ones, every angle and pose | equal to 0.0000 mm | |
| Assembly STEPs read back | 131 valid solids | 129 valid solids; roll assembly 75 |

The left limb has the same clearances as the right one. So the P3-3 results carry over, except the sign test, which
is run on every leg.

## Motor directions (blueprint D-15)

- **Servo 1 and servo 2:** set the arrows as on the right, **viewed from the robot's right side**. Seen from its own
  outer side, the left limb's servo 1 then turns anticlockwise. The same leg tables then serve both sides.
- **Roll:** positive swings the foot outboard, which is −Z on the left. In SolidWorks, the left roll arrow is the
  reverse of the right one.
- Run the staged sign test on this limb before any gait run. `leg_model.py` has no left-side option yet; it gets one
  before the left sign-test tables are written.
