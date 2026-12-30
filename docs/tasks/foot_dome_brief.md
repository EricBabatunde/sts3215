# Brief: foot of the right front limb (soft slide-on sole)

**Status, 30 December 2026: built and checked in the model.** Draft pull request 2, branch `foot-dome` into `servo-covers-featureworks`.
Still to do: Eric's rebuild in SolidWorks, then P3-3.

Audience: anyone, person or Claude Code session, who changes the foot. This file says what the foot must do. How it is built is in
`cad/leg/lg08_foot.py` and `out/07_leg/FOOT_REBUILD.md`; the results are in `out/07_leg/LEG_LOG.md`, section 9.
The file keeps its old name because the scripts and logs point to it.

## 0. How the foot got here

| Version | What | Why it was replaced |
|---|---|---|
| Flat LG-08, 27 December | Rigid round pad, as rev4 | Tilts -6.3 to -30.7 deg over each stance `[model]`, so it ran on its rim, 5.3 to 6.3 from the trace point |
| Dome, 30 December (B-P3-15) | Smooth hard sphere R 9.0 on F | Hard and smooth: about 0.4 mm² of contact at the 2.36 kgf peak `[model]`. Eric asked for more grip |
| **Soft sole, 30 December (B-P3-16)** | Treaded TPU sole that slides onto a T-rail on the tibia | Current. The idea comes from the foot of the "Kangal" robot dog by Baris Alp (Eric's reference) |

## 1. Read first

1. `CLAUDE.md`, the standing rules.
2. The blueprint (rev 1.7): §5.1 (foot, start pose, roll limit), §5.2 ground clearance, §5.7 foot contact, rows B-P3-13 to B-P3-16, open item O16.
3. `docs/tasks/leg_rebuild_brief.md`: section 2 (environment), 6 (FeatureWorks and modelling rules), 7 (theme) and 9 (checks) apply here.
4. `cad/leg/leg_interface.py`: every number of the leg. Import from it, never retype.

## 2. What is fixed

- **F** is the centre of the foot's curvature and the trace point: `PIN["F"]` at Z 51.00. `PINS`, `FOOT_Z`, `START_FOOT` and `GAIT` do not change.
- **Round about F in the leg plane,** radius `FOOT_R` 9.0. The ground is then directly below F at any tilt, 249 below H at the start pose, and
  every motor and force table and the vertical-load torque of servos 1 and 2 stay valid.
- **Crown** across the foot, `FOOT_CROWN_R` 16.0, because the leg rolls 20 deg. It moves the contact sideways by 7.0 x sin(roll).
- No change to the hub, kits, servo, roll mount, femur, rocker, links or crank. On the tibia, only the ankle may change.

## 3. LG-08 FOOT: what it must do

1. **Contact range.** Over the 40 `gait_poses()` and 20 `stand_poses()`, at roll -20, -15, 0, +15 and +20 deg with the B-P3-13 inboard limit, the
   tread must cover the contact angles plus 10 deg. Tilt runs from -30.7 deg (gait, lift-off) to +27.6 deg (stand-up, 160 below H and 67.5
   ahead) `[model]`. The first version of this brief said +11.7, which is the value 10 ahead of H (D5).
2. **Grip.** Soft sole with square edges across the walking direction. Material: flexible TPU, Shore 85A, **to be confirmed before printing** (F12, O16).
   The alternative is a PLA core of R 7.5 with a 1.5 stick-on rubber strip, on the same rail. The TPU shape printed in PLA is not an alternative.
3. **Fixing.** Slides onto the T-rail from outboard; one M3x8 through the ear holds it. Reachable with the limb assembled.
4. **Sensor (D-08, Proposed).** The pocket, dia 8.4 x 1.6, is in the rail between hard rail and soft sole, so the load passes through it. It takes a
   round FSR 400 or a 3.5 x 2.9 x 1.35 switch. A sole for a sensor needs a dia 7.0 x 1.3 button on the slot floor.
5. **FeatureWorks.** Planes, cylinders and cones only, no fillets, no small faces. Grooves are plain slots: one cut and one circular pattern.

A flatter bottom was looked at and not taken: +8% grip for twice the scrub, and the tables would no longer be exact (`LEG_LOG.md`, section 9).

## 4. LG-06 TIBIA: the ankle

T-rail 13.0 x 2.5 with a 9.0 stem and its underside in the plane through F; square ankle shoulder 5.0 above F; insert hole for LF-08 in the outboard
face; sensor pocket; cable channel up the inboard face to 16.0 above F. A channel along the shank waits for D-08.

The trace point in SolidWorks is Reference Point > Arc Center on the rim of the sensor pocket.

## 5. Scripts

- `leg_model.py`: `FOOT_R`, `FOOT_CROWN_R`, `ground_y(F)`, `contact_shift(phi)`, and `foot_r` in `static_torque_kgfcm`. Vertical loads must not
  depend on `foot_r` (`--selftest`).
- `crawl_stability.py --side 0.3`: the sideways-load table. Vertical results stay at 19.6 mm margin, servo 1 10.1 / 5.3 and servo 2 9.7 / 5.2 kgf·cm.
- Any change to the foot must leave every generated CSV byte-identical.

## 6. Checks (in `build_leg.py`, all must pass)

| Check | Stage | Result, 30 December 2026 `[model]` |
|---|---|---|
| Leg brief checks 1 to 8, both long links | all | pass; O9 0.989 at 20 deg inboard |
| Tread round F, crown true, trace point on F, tread covers the angles + 10 deg | `foot` | pass; tilt 30.7 (tread to 63.8), roll 20 (tread to 30) |
| Real contact against F, 298 cases | `foot` | within 0.53 fore and aft, 2.40 sideways |
| Everything but the tread at least 1.0 above the ground; driver path to the screw | `ground:LG-04`, `ground:LG-04B` | 2.37; clear in all 61 poses |
| No small faces; the rebuild sheet's sizes give the same parts | `rebuild` | smallest face on the sole 5.4 mm²; within 0.1 mm³ |

Look at every render before committing it. Run one heavy CAD process at a time (`-j 1`).

## 7. Open

| # | Item | When |
|---|---|---|
| F12, O16 | Confirm the sole material | Before printing (P10) |
| F18, D-08 | Choose a sensor or none; button on the sole, channel along the shank | When D-08 is decided |
| F20 | A 30% side force puts servo 1 and roll over the 10 kgf·cm rated load | Real side forces from P4-4 and P6 |
| F21 | The foot rolls 3.8 per stance: some scrub, or up to 3.3% more travel | P4-4 |
| - | FeatureWorks has not been run on the new parts | Eric's rebuild |

## 8. Don'ts

- Don't move pins, or change `PINS`, `FOOT_Z`, `START_FOOT` or `GAIT`.
- Don't edit the blueprint without a row approved by Eric.
- Don't commit the reference dog's files; only the sizes measured on it are used.
