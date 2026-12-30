# Brief: domed foot for the right front limb (cloud session)

Audience: a Claude Code session working on this repository in the cloud, without the earlier conversation.
Eric reviews the result, partly from his phone. Everything you need is in the repository. Where this brief and
the repository disagree, stop and say so in `out/07_leg/PROGRESS.md` rather than guessing.

## 0. Goal, branch, output

Replace the flat LG-08 foot with a **domed foot**: a spherical contact surface, **R 9.0, centred on F**. Change the
tibia's ankle only as far as the new fixing needs. Then update the leg model for sideways loads on a round foot,
rerun every limb check, and report.

Why: the old foot (`Foot low profile` in rev4) is rigid on the tibia and is square to the ground only when the
foot is 200 mm below H. At the 240 mm stance it tilts from -6.3 deg at touchdown to -30.7 deg at lift-off
`[model]`, so it never lands flat. It rides on its R4 rim, 5.3 to 6.3 mm from the trace point. A sphere centred on
F always touches the ground directly below F, at any tilt or roll. So the pins, the motor tables, the P2 force
tables and the torque from vertical loads all stay exactly as they are. Eric approved this as blueprint diff
**B-P3-15**, already applied in blueprint **rev 1.6**.

- Work on branch **`foot-dome`**, created from **`servo-covers-featureworks`**, not from `main`. That branch holds
  blueprint rev 1.6 and the latest ST-01 servo fix, and it is not merged yet. Never push to `main` or to
  `servo-covers-featureworks`.
- After each step passes its checks, commit and push, so Eric can follow along.
- When everything passes, open a **draft** pull request from `foot-dome` into `servo-covers-featureworks`, with the
  summary in section 8.
- Outputs:
  - `out/07_leg/LG-08_FOOT.step`, plus the tibia STEP if it changes
  - both limb assemblies, rebuilt
  - renders
  - `LEG_LOG.md` and `PROGRESS.md`
- Code: `cad/leg/lg08_foot.py`, `cad/leg/lg06_tibia.py` (only the ankle), `cad/leg/limb.py` (hardware at F),
  `cad/leg/build_leg.py` (new checks), `scripts/leg_model.py` and `scripts/crawl_stability.py` (section 5).

## 1. Read first

1. `CLAUDE.md`: the standing rules, which apply to you. In particular:
   - tag numbers [measured] / [model] / [datasheet] / [assumed] / [Default]
   - British English
   - run the scripts to get numbers
   - `leg_model.py --check` and `--selftest` must pass
   - no bench-test or purchase suggestions
2. The blueprint, `docs/Fire-Fighting Quadruped Blueprint - System Architecture.md` (rev 1.6): §5.1 (the foot
   bullet and the start pose), §5.2 ground clearance, and diff rows B-P3-13, B-P3-14 and B-P3-15.
3. `docs/tasks/leg_rebuild_brief.md`, the brief that built the limb. Its section 2 (environment), section 6
   (FeatureWorks and modelling rules), section 7 (theme) and section 9 (checks) **apply here unchanged**, except
   where this brief says otherwise.
4. `cad/leg/leg_interface.py`: pins, Z stack, pose helpers (`gait_poses`, `stand_poses`, `roll_about_axis`,
   `mount_to_limb`). Import from it and never retype its numbers. Run it first: it must print `lengths ok`.
5. `cad/leg/lg08_foot.py` and `cad/leg/lg06_tibia.py` (ankle, pad, insert): the current foot and how it fixes on.
   `cad/leg/limb.py` places the foot screw LF-02 and insert LF-08 at F.

## 2. What is fixed

- The sphere centre is F, exactly the current `PIN["F"]` at Z `Z_LEG_MID` (51.00), in the tibia's frame.
  `leg_model.PINS`, `FOOT_Z` and `START_FOOT` do not change, and no other pin moves.
- The trace point is the sphere centre, so the sign-test and pose expected traces don't change.
- R = 9.0 (Ø18.0) [Default, B-P3-15]. The dome's lowest point is 9.0 below F. With the F path unchanged, the
  ground is 249 mm below H at the start pose.
- No change to the hub, kits, servo, roll mount, femur, rocker, links or crank.

## 3. LG-08 FOOT: what it must do

1. **Spherical contact zone.** Work out the set of ground-contact directions in the foot's own frame:
   - over all 40 `gait_poses()` and 20 `stand_poses()`
   - at roll -20, -15, 0, +15 and +20 deg, applying the B-P3-13 inboard limit: at most 15 deg inboard where the
     foot is more than 240 below H or more than 67.5 ahead of it

   The contact direction is world straight-down, expressed in the tibia frame after the planar tibia rotation and
   the roll. For reference, the planar tilt runs from -30.7 deg (gait, lift-off) to +11.7 deg (stand-up, 160
   below H) relative to the CAD reference pose `[model]`.

   Report the largest polar angle from the foot axis. The surface must be one unbroken sphere (no hole, slot,
   recess, edge or seam) over that cone plus **10 deg** of margin.
2. **Shape.** Build it as a revolve of lines and one arc (FeatureWorks then reads a revolve). Use an R 9.0
   hemisphere whose equator lies in the plane through F, normal to the foot axis, tangent to a Ø18.0 cylinder
   that runs up to the tibia pad.
   - The equator edge's circle centre must be F. Eric makes the trace point in SolidWorks with
     Reference Point > Arc Center on that edge.
   - Keep the foot axis on the tibia as it is now (-Y at the CAD reference pose), unless re-aiming it is needed
     to keep the contact cone inside the hemisphere. If so, record the new axis.
3. **Fixing.** The current M3×8 (LF-02) goes in from the contact face into an insert in the tibia pad. That can no
   longer work, because the contact zone covers the bottom of the dome. Choose a fixing with nothing in the
   contact zone that you can tighten with the limb assembled. Candidates:
   - (a) the foot as a cup over the ankle block, with one M3 cross bolt along Z through the foot cheeks and the
     ankle, plus a captive nut; the ankle is 16.0 thick in Z (43.00 to 59.00) and 17.9 wide at the pad
   - (b) a screw from the tibia side down into an insert in the foot, if there is a straight tool path
   - (c) anything better

   Keep PLA walls at 2.0 mm or more around holes, and keep the foot printable without support where you can.
   Record the choice and its trade-offs in `LEG_LOG.md`. If two options are close, build the one you recommend
   and flag the other for Eric.
4. **Sensor provision (D-08, Proposed).** Keep room for a future switch or force sensor: a pocket inside the foot,
   outside the contact zone, plus a wire path into the tibia. If it doesn't fit, flag it with the numbers.
   Don't drop it silently.
5. **Docstring** in the leg-brief style: PN, old rev4 name, STATED / MEASURED / CHOSEN values (tagged), features
   in build order, and what changed from the old LG-08 and why.

Faces: section 6 of the leg brief allows PLANE, CYLINDER, CONE and TORUS (fillets only). For LG-08 only, allow
**SPHERE** too, and update the face-type check so it allows SPHERE for LG-08 and nothing else.

## 4. LG-06 TIBIA: only what the fixing needs

Change the ankle only: the pad, the insert hole, and any cross hole or nut seat. Keep the shank, forks, lever, K
and B exactly as they are. List every change in the docstring. If the old pad or insert has no job left, remove
it. Update `limb.py` so the fasteners at F match the new fixing, and add any new hardware to
`cad/leg/lf_hardware.py` at catalogue size.

## 5. Script work (`scripts/`)

Vertical loads don't change. Only horizontal (friction or side) reactions gain the R lever arm, because they act
at the contact point, R below F.

1. **`leg_model.py`:**
   - add `FOOT_R = 9.0` (with a comment pointing to B-P3-15)
   - give `static_torque_kgfcm` a `foot_r` argument (default `FOOT_R`). Apply the reaction at the tibia-fixed
     point that currently sits at the contact, F + (0, -foot_r) in the leg frame: J^T R with the Jacobian of that
     tibia point, by the same numerical method as `foot_jacobian`
   - add a `--selftest` case: with only a vertical load, the torques for `foot_r` 0 and 9 agree to 1e-9
   - add `ground_y(F) = F[1] - FOOT_R` and mention it in the usage text
   - don't change PINS, FOOT_Z, START_FOOT, GAIT or any table generator's output. The motor and force CSVs must
     be byte-identical before and after; prove it by regenerating them to a temporary folder and diffing
2. **`crawl_stability.py`:** pass `foot_r` into the sideways-load cases. For lateral (Z) forces, add R to the
   roll-torque lever arm. Print the body height above the ground (depth + R). Default output for vertical loads
   must be unchanged:
   - margin 19.6 mm
   - servo 1 peak 10.1 / rms 5.3, servo 2 peak 9.7 / rms 5.2 kgf·cm
   - mass limit 8.5 kg

   Report the sideways-load table (±30% of the vertical load) for `foot_r` 0 and 9.0, side by side.
3. `python scripts/leg_model.py --check` and `--selftest` must pass.
4. **`docs/rev2_leg_model_and_gait_guide.md`:** add a short dated note. It should say:
   - the trace point is the dome's sphere centre (in SolidWorks, Arc Center of the equator edge)
   - vertical P2 forces applied at that point stay exact
   - a horizontal force applied there understates the torque by R × force; give the correction

## 6. Checks (in `build_leg.py`, all must pass)

1. The leg brief's section 9 checks 1 to 8, rerun for both long-link variants: static, sweep, roll and hub rules
   all pass, and the O9 gap stays 0.989 mm at +20 deg.
2. **LG-08:**
   - re-imports as one valid solid
   - sphere face radius 9.000, centre within 0.01 mm of F
   - the equator edge's circle centre within 0.01 mm of F
   - mass at solid PLA, next to the old LG-08
3. **Contact zone** (section 3, item 1): report the largest polar angle and its pose and roll. No non-spherical
   face of LG-08 may lie within that cone plus 10 deg.
4. **Only the dome touches the ground.** For every gait and stand-up pose, at each roll angle from item 1, take
   the ground plane tangent to the sphere at its lowest point (world -Y after roll). Every other face of LG-08,
   every other leg part and every fastener must be at least **1.0 mm** above it. Report the minimum and where it
   occurs.
5. **Renders**, committed in `out/07_leg/renders/`:
   - LG-08 in 4 views beside the old LG-08
   - a section through the foot and ankle on the plane through F parallel to YZ, showing the fixing
   - the limb views from the leg brief, redone

   Look at every render before committing it.

## 7. Documentation

- **`out/07_leg/LEG_LOG.md`:** update F12 (foot material is still open). Add the fixing choice, the contact-cone
  result, the ground check minimum, masses, and any new flag.
- **`out/07_leg/PROGRESS.md`:** a dated line after every commit.
- **`HANDOVER.md`:** in the status table, the foot is now domed (B-P3-15), with the checks passed.
- **`README.md`:** update the LG-08 row if it describes the foot.
- Don't edit the blueprint; rev 1.6 already holds B-P3-15. If you find it wrong, flag it with the number.

## 8. Draft PR description

- what was built (foot, any tibia change, script change)
- the checks with their numbers: contact cone, ground minimum, sweep and roll minima, O9 0.989
- proof that the motor and force CSVs are unchanged
- the sideways-load table with and without R
- masses, old against new
- flags, each with a recommendation
- the renders to look at first
- end with the attribution line your environment gives for pull requests

## 9. Don'ts

- Don't move pins, or change PINS, FOOT_Z, START_FOOT or GAIT.
- Don't change the hub, kit, roll mount, servo, femur, rocker, links or crank. If the fixing needs one of them,
  stop and flag it.
- Don't edit `CLAUDE.md`, the blueprint, or anything in `cad/reference_*`.
- Only one heavy CAD process at a time. Bounding-box filter first, booleans only on the pairs that overlap.
- Don't commit large temporary files. Render PNGs at about 150 dpi.
