# Right front limb rebuild: progress

Branch `leg-rebuild`, then `foot-dome` from 30 December 2026 (domed foot, B-P3-15). Newest entry at the bottom. Pictures are in `renders/`. Dates are UTC.

## Open flags, to sort out later

Eric, 27 December 2026: these stay open for now. The full wording is in section 3 of `LEG_LOG.md`. F1 to F9, F11, F13, F14 and F16 are closed.

| # | Flag | Recommendation | When |
|---|---|---|---|
| F10 | Only 1.8 of wall beside the disc screw holes in the crank and the hip spacer | Check it in the FEA | FEA (P7) |
| F12 | The foot (LG-08) has no material chosen | Choose a grippy material | When ground contact is settled |
| F15 | The tibia is 68.1 g against 61.2 g in rev4 | Reduce it | Weight pass |
| F17 | Bearing seats are at exact bearing size | Decided: exact sizes now, Eric adds print allowances | Before printing (P10) |

Also to carry forward: the inboard roll limit (blueprint B-P3-13) is not yet in the gait tables or the firmware, and blueprint item O9 (long link to roll mount, 0.99 at 20 deg inboard in this model) closes at P3-3.

## Where the brief and the interface file disagree

Recorded here as the brief asks. Each one has a working choice so the job can go on; each needs a yes or no from Eric.
Status, 27 December 2026: D1 and D4 are closed (F1, F6), and so is the knee screw part of D2 (F4). The rest of D2 (F8) and D3 (F9) were closed on 27 December 2026.

| # | Disagreement | Working choice |
|---|---|---|
| D1 | LG-04 bushings: `BUSHING` length is 10.0, so on the 41.40 pin boss they end at 51.40. The washer is specified at 51.70, so 0.30 is left open and the joint could not be clamped. | Keep the bought 10.0 bushing. At P and B of LG-04 only, the washer sits on the bushing at 51.40 and the link has a 0.30 recess under it. The link still floats 0.30 each side. |
| D2 | Check 6 says nothing outside r 10.50 of its axis may be below 35.40. `NEW_STACK` puts the hip spacer flange (dia 29) at 33.80 and the knee screw tip at 33.78. | Build to `NEW_STACK`. Check these two against the real screw heads instead and report the clearances. |
| D3 | Pin bolt tips "no lower than the underside" of the seat part. At B the tibia lever starts at 37.00, and the standard M3x16 ends at 36.20 (35.90 with LG-04, whose washer sits 0.30 lower). | Accept 0.80 (LG-04: 1.10) of bolt showing under the lever. It is above 35.40 and B never passes over the hub. |
| D4 | The brief calls the rev4 FUNAAB letters raised. In the rev4 STEP they are engraved, 2.0 deep. | Raised letters from a 2.0 deep pocket, as section 8 asks. Height, strokes and direction are the measured ones. The strokes are 1.14 wide, under the 1.6 wall rule, and raised strokes are more fragile than engraved ones. |
| D5 | Foot brief, 3.1: the planar tilt runs to +11.7 deg (stand-up, 160 below H). `stand_poses()` gives +15.0 (dx 20) and **+27.6** (dx 67.5) at 160 below H; 11.7 is the value at dx 10, the start position, which is not one of the 20 poses. The gait end, -30.7, agrees. | Use the poses in the repository. The largest contact angle is set by the gait end (-30.7 with 20 deg of roll), so the result does not change. |

## Log

- **2026-12-26, LG-01 KNEE_CRANK**: built. One valid solid, AP214, plane / cylinder / cone faces only, pin holes on C and A, Z 33.10 to 41.40, 6.6 g solid PLA. Four M3x8 into the disc, 2.40 engagement, tip at 30.70. No open issue.
- **2026-12-26, LG-02 SHORT_LINK**: built, all part checks pass, 8.1 g. One 623ZZ per eye from the underside, dia 6.0 bore above. Hardware (screws, washer, nut, sleeve, insert, bushing, bearings) built in `hardware/`. No open issue.
- **2026-12-26, LG-03 ROCKER v1**: built, all part checks pass, 19.6 g. This is the rev4 shape re-laid on the new arms. It will change after the sweep. Open issue: the 61705 is trapped between seat and lip, as in rev4, so it must go in during the print (pause at Z 42.00).
- **2026-12-26, LG-04 LONG_LINK and LG-04B LONG_LINK_623ZZ**: both built, all part checks pass, 9.2 g and 10.8 g. Same web; eyes dia 10 (bushings) and dia 15 (bearings). LG-04 carries the washer recess from D1. The web is 1.0 above the bed when an eye face is down, as in rev4, so it needs support.
- **2026-12-26, LG-05 FEMUR**: built, all part checks pass. It has a waist on the long-link side, because the shorter rocker arm brings the long link close at the lowest and highest stand-up poses. FUNAAB is its own function. Four M3x20 into the disc, 2.40 engagement.
- **2026-12-26, LG-07 HIP_SPACER**: built, all part checks pass, 3.2 g. The flange is at 33.80 as in the Z stack (see D2).
- **2026-12-26, LG-06 TIBIA**: built, all part checks pass. Lever at 149.3 deg, foot pad and insert hole as in rev4. It is heavier than rev4 because the big rev4 bevels became 0.5 chamfers (theme); the weight pass comes later. Next: assembly and the sweep.
- **2026-12-26, LG-03 ROCKER v2**: replaces v1, all part checks pass, 19.2 g. The sweep of v1 found the long link cutting 174 mm³ out of the bearing lip (stand dx67.5 h250) and the short link cutting the Q pocket rim (stand h160 and h170). v2 has a straight notch in the lip and a larger pocket at Q. With v2, static and sweep give zero common volume for both long links. Next: roll check, hub rules, masses, assemblies, pictures.
- **2026-12-26, limb assembly and checks**: both assemblies exported (119 and 121 solids). Static, sweep (60 poses), roll (reference pose and gait extremes, -20 to +20 deg) and hub rules pass for LG-04 and LG-04B. Whole leg: 190.0 g and 193.5 g. **Open issue for Eric:** at the highest stand-up pose the long link touches RM-01 at 20 deg of roll with the foot inboard (free up to 18.75 deg). The brief does not list that pose for the roll check, so it is a flag, not a failure. Flags are in `LEG_LOG.md`.
- **2026-12-26, LG-08 FOOT**: built as the optional last part, 2.0 g as solid PLA, held by an M3x8 in the insert. It is in both assemblies (121 and 123 solids), and every check was run again with it. Next: draft pull request.
- **2026-12-26, draft pull request**: open at https://github.com/EricBabatunde/sts3215/pull/1. All checks in the brief pass. Waiting for the decisions on the flags in `LEG_LOG.md`, first F1 (long link) and F2 (roll near full reach).
- **2026-12-27, F1 decided**: Eric chose LG-04B, 623ZZ bearings at P and B. The current limb is `RIGHT_FRONT_LIMB_ASSEMBLY_LL623.step`. This also closes D1 and F7. No geometry changed, and LG-04B had already passed every check. Next decision: F2, the roll limit near full reach.
- **2026-12-27, F2 decided, blueprint revision 1.4**: Eric approved B-P3-12 (623ZZ at P and B) and B-P3-13 (inboard roll at most 15 deg when the foot is more than 240 below H or more than 67.5 ahead of it). No geometry changed. The limit still has to go into the gait tables and the firmware.
- **2026-12-27, F4 and F5 decided**: Eric chose an M3x25 knee screw (LF-04) instead of the M3x30, and no bearing bosses in the tibia. The tip now ends at 38.78, inside the fork, so the knee screw part of D2 is closed. The tibia is unchanged. Both assemblies rebuilt and every check run again.
- **2026-12-27, F6 decided**: Eric removed the FUNAAB letters from LG-05 FEMUR. The 2.0 deep pocket stays, blank. This closes D4. Both assemblies rebuilt and every check run again. New flag F17: the bearing seats have no print allowance yet.
- **2026-12-27, LG-09 BEARING_RETAINER and LG-03 ROCKER v3 (F3)**: Eric asked for a screwed retaining ring. LG-09 has three ears and three M3x8 screws into captive nuts in the rocker. The rocker lost its one-piece lip and gained three screw holes and a small lug. Nearest gaps: ring screws to femur 0.55, long link to ring 2.41. Every check run again and passed. Also closed: F11 (colours) and F16 (requirements). The open flags are listed at the top of this file.
- **2026-12-27, F8 and F9 closed**: Eric accepted both. The LG-07 flange exception is `SWEEP_MIN_EXCEPTIONS` in `leg_interface.py`, which the hub-rule check now reads; the B screw tip is noted with the pin-joint rule. No geometry changed. Still open: F10, F12 to F15, F17.
- **2026-12-27, P3-2 pins read, F13 and F14 closed**: pins read from Eric's SolidWorks assembly (`cad/assem24 limb/Assem24_straight.STEP`) agree with the model to 0.002 mm; `leg_model.py` updated (pins, foot Z 51.00 at the contact-face centre, start pose 240 below H and 10 ahead). `--check` within 0.01 mm, `--selftest` about 1e-13. Eric's 0.69 mm at +20 deg roll is the links resting 0.30 low on their seats in that assembly (bearings left out); as designed the gap is 0.99. Still open: F10, F12, F15, F17.
- **2026-12-30, domed foot, step 1, scripts** (branch `foot-dome`, brief `docs/tasks/foot_dome_brief.md`): `leg_model.py` has `FOOT_R` 9.0, `ground_y()` and a `foot_r` argument for sideways loads. `--check` within 0.01 mm, `--selftest` about 1e-13, vertical-load torque identical for `foot_r` 0 and 9. All 44 CSVs of every table generator are byte-identical to before. `crawl_stability.py --side 0.3` prints the sideways-load table. **Worth knowing:** a 30% side force held through the whole stance puts servo 1 at 11.6 and roll at 14.3 kgf·cm rms, over the 10 rated. That is nearly all from the side force itself (11.5 and 13.9 without the dome). Next: the foot and the ankle.
- **2026-12-30, domed foot, step 2, LG-08 FOOT and the LG-06 ankle**: both built, all part checks pass. Sphere R 9.000, sphere centre and equator centre on F, 3.8 g (flat foot 2.0 g). An M3x16 (LF-01, already in the parts list) goes in from the top of the ankle into the insert, which now sits in the foot. Largest contact angle 36.09 deg from the foot axis (gait 32, lift-off, 20 deg of roll either way), 46.09 with the 10 deg margin: nothing but the sphere is in that zone. With LG-04B, the lowest other face stays 3.70 above the ground. The tibia changed only at the ankle, 67.7 g (was 68.1). Picture: `renders/FOOT_SECTION.png`. Next: the full limb checks for both long links.
