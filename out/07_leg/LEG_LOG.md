# Right front limb: leg log

Written by `cad/leg/leg_log.py`; do not edit by hand. Lengths in mm, limb frame, reference pose. All clearances are [model].
Tags: [measured] on the rev4 STEP, [model] from this CAD, [datasheet], [assumed], [Default] = my choice, open to change.

## 1. Checks

| Check | LG-04 (bushings) | LG-04B (623ZZ) |
|---|---|---|
| 3 Static, reference pose | 150 close pairs, 0 interferences | 155 close pairs, 0 interferences |
| 4 Sweep, 40 gait + 20 stand-up poses | 0 interferences | 0 interferences |
| 5 Roll -20 to +20 deg, reference pose and gait extremes | 0 interferences, nearest 0.99 | 0 interferences, nearest 0.99 |
| 5+ Roll +-20 deg, all 60 poses (extra) | gait clear; 1 stand-up pose touches RM-01 (F2) | gait clear; 1 stand-up pose touches RM-01 (F2) |
| 6 Hub rules | pass (LG-07 flange accepted, F8); crank pocket to 36.00 | pass (LG-07 flange accepted, F8); crank pocket to 36.00 |
| Foot: lowest face above the ground, tread excepted (section 9) | 2.40 | 2.40 |

Check 1 (interface self-check) and check 2 (each part: one valid solid, AP214, name, colour, analytic faces, pin holes within 0.01, Z extents) pass for every part. `build_leg.py` prints them.

How the sweep works: collision meshes within 0.02 of the surfaces prove which pairs stay apart. Every pair they cannot clear gets an exact solid intersection, and more than 1e-3 mm3 fails. The minimum distances are exact, at the poses the meshes pick out.

The disagreements D1 to D4 between the brief and the interface file are in `PROGRESS.md`.

## 2. Pivots P and B: LG-04 or LG-04B

| | LG-04 (bushings) | LG-04B (623ZZ) |
|---|---|---|
| Link, solid PLA | 9.2 g | 10.8 g |
| Bushings, or bearings and sleeves, at P and B | 2.1 g, 2 parts | 4.1 g, 4 parts |
| Whole leg, printed + hardware | 199.7 g, 40 hardware parts | 203.3 g, 42 hardware parts |
| Eye diameter | 10.0 | 15.0 |
| Smallest gap to the femur | 1.55 at stand dx67.5 h250 | 1.09 at stand dx20 h160 |
| Smallest gap to the rocker | 0.00: the eye turns on the pin boss edge | 0.30 (eye over its seat) |
| Smallest gap to the hip bearing | 0.40 at stand dx67.5 h250 | 0.40 at stand dx67.5 h250 |
| Running surface | PLA on brass [assumed], reamed fit | ball bearing |

**Chosen: LG-04B** (Eric, 27 December 2026). The current limb is `RIGHT_FRONT_LIMB_ASSEMBLY_LL623.step`. LG-04 stays in the tables as the comparison.

## 3. Flags for Eric

| # | Flag | Recommendation |
|---|---|---|
| F1 | **Decided by Eric, 27 December 2026: LG-04B** (blueprint B-P3-12), 623ZZ at pivots P and B. | Closed. LG-04B has the same joint as A and Q, no reamed running fit and 0.30 clear on both faces. It costs 3.6 g and two more parts per leg, and leaves 1.09 instead of 1.55 to the femur. |
| F2 | **Roll near full reach.** At the highest stand-up pose (foot 250 below H, dx 67.5) the long link touches RM-01 when the leg is rolled 20 deg with the foot inboard. It is free up to 18.75 deg, and has 0.5 mm left at 18.00 deg. Every other gait and stand-up pose is clear at 20 deg both ways. A coarse grid beyond the listed poses gives the same 18.75 deg wherever the leg is close to straight (for example 240 below H, dx 85). The brief does not list these poses for the roll check, so check 5 passes. | **Decided by Eric, 27 December 2026** (blueprint B-P3-13): inboard roll at most 15 deg when the foot is more than 240 below H or more than 67.5 ahead of it. No part change. |
| F3 | **Decided by Eric, 27 December 2026: screwed retaining ring.** LG-09 BEARING_RETAINER replaces the one-piece lip: three ears, three M3x8 into captive nuts in the rocker (LG-03 v3). | Closed. The 61705 goes in after printing and can be replaced. Fit the ring before the femur, which covers its screws. |
| F4 | **Decided by Eric, 27 December 2026: knee screw M3x25** instead of the rev4 M3x30, which ended 3.22 below the fork. | Closed. Its tip is at 38.78: 0.22 through the captive nut and 1.78 inside the fork. |
| F5 | **Decided by Eric, 27 December 2026: no bearing bosses in the tibia.** 0.30 bosses would leave no clearance to slide the femur in (slot 14.0, bearings 13.4 over both). The forks stay 0.30 off each 623ZZ, so the femur can float 0.60 sideways, as in rev4. | Assembly note: tighten the knee screw only until the head seats and the knee still swings freely. Tightened hard, the forks press on both bearing rings and the knee rubs. A snug screw can work loose, so secure it at the build stage. |
| F6 | **Decided by Eric, 27 December 2026: no FUNAAB letters.** The 2.0 deep pocket stays, blank. | Closed. The stroke width question (D4) goes with it. |
| F7 | Bushing D1: 10.0 long, 0.30 short of the 51.70 washer height. | Closed by F1: LG-04B has no bushings. |
| F8 | Hub rule D2: the hip spacer flange (33.80) is under the 35.40 limit. Its smallest real gap is 0.50 to the kit's M2 heads. | **Closed by Eric, 27 December 2026:** accepted; the exception is `SWEEP_MIN_EXCEPTIONS` in `leg_interface.py` and the hub-rule check reads it from there. |
| F9 | The pin screw tip at B shows 0.80 under the lever (D3). | **Closed by Eric, 27 December 2026:** accepted, because B never passes over the hub; noted with the pin-joint rule in `leg_interface.py`. |
| F10 | Only 1.8 of wall is left between the dia 7.0 centre pocket or the spigot edge and the dia 3.4 disc holes on PCD 14, in the crank and the spacer. The interface forces it. | Accept for now; check it in the FEA. |
| F11 | CAD display colours: `pla_red` for the structure, `pla_grey` for the links. | Closed: Eric is fine with them, 27 December 2026. |
| F12 | **Foot material: TPU 85A, to be confirmed much later** (Eric, 30 December 2026; blueprint O16). At the 2.36 kgf peak the sole touches over about 10 to 18 mm2; the hard PLA dome had 0.4 mm2 [model, Hertz, grooves left out; TPU 12 to 27 MPa datasheet, PLA 3500 MPa assumed]. Grip on a real floor, above all a wet one, is not shown by this model. | Go on with TPU 85A. Confirm before printing (P10). The alternative is a PLA core of R 7.5 with a 1.5 stick-on rubber strip on the same rail; it needs its own part, not the TPU shape printed in PLA. |
| F13 | Foot trace point Z: the rev4 convention (54.42 here, 53.77 in rev4) was the outer edge of the contact ring, 3.42 outboard of the foot axis. | **Closed by Eric, 27 December 2026 (P3-2):** the trace point is the centre of the flat contact face, Z 51.00; `leg_model.FOOT_Z` and `FOOT_Z_REF` updated, and `crawl_stability.FOOT_OUTBOARD` now derives from them (41.00). Since B-P3-15 the same point is the centre of the foot's curvature. |
| F14 | The body sits 3.50 mm lower for the same leg pose, because of the new H. | **Closed in P3-2, 27 December 2026:** the gait is defined relative to H, so the tables need no change. At the new start pose (foot 240 below H) the roll axis is 222.0 above the ground (18.00 below H; rev4 225.5). Carried to P3-4 as a body ground-clearance input. |
| F15 | The tibia is 70.0 g against 61.2 g in rev4, because the large rev4 bevels became 0.5 chamfers. The foot rail added 1.9 g (68.1 with the first flat foot). | Leave for the weight pass. |
| F16 | `build_leg.py` needs `shapely` and `python-fcl`. | Closed: added to `scripts/requirements.txt`, 27 December 2026. |
| F17 | Every bearing seat is modelled at the nominal bearing size: dia 10.0 for the 623ZZ and dia 32.0 for the 61705. There is no allowance for printing. The 61705 boss (24.85) is the only one with clearance. | **Decided by Eric, 27 December 2026:** keep exact sizes now. Eric adds the allowances when it is time to print. |
| F18 | **Sensor room (D-08, Proposed): solved in this version.** The pocket sits between the hard rail and the soft sole, so the foot load passes through it and nothing has to slide. Dia 8.4 x 1.6 takes a round FSR 400 (dia 7.62 [supplier listing], 0.30 thick [datasheet]) or a 3.5 x 2.9 x 1.35 switch (Panasonic EVQ-P7 [datasheet]). A 6.0 wide channel leads the tail or wires up the inboard ankle face to 16.0 above F. | When D-08 is decided: check the tail width against the channel, print the sole with a dia 7.0 x 1.3 button on the slot floor, and add a channel along the shank. |
| F19 | **Foot fixing.** The sole slides onto a T-rail and is locked by one M3x8 through its ear, into an insert in the ankle. The insert is in hard plastic, so a soft foot no longer weakens the fixing. The reference foot relies on friction alone. | **Closed by Eric, 30 December 2026** (B-P3-16). |
| F20 | **Sideways loads.** A side force of 30% of the vertical load, held through the whole stance, takes servo 1 to 11.6 and the roll servo to 14.3 kgf cm rms, over the 10 rated; the peaks stay under 24. The foot adds only 0.14 and 0.36 of that; at F itself they would be 11.5 and 13.9. A better grip lets such forces build up instead of slipping, so this matters more now. | No change to the foot. A constant 30% is a hard case; use real side forces from the ground-contact study (P4-4, P6) before judging the servos. |
| F21 | **The foot rolls.** The tibia turns 24.4 deg over a stance, so an R 9.0 foot rolls 3.8 mm along the ground. The motor tables hold F to the 115 stride, so in the contact study expect up to 3.8 mm of scrub per step, or up to 3.8 mm (3.3%) more travel per step [model]. A larger radius would make this worse in proportion. | Accept. Allow for it when comparing the walking distance in P4-4. |
| F22 | **The crown moves the contact sideways when the leg rolls.** 0.8 mm in the crawl sway (6.4 deg), at most 2.4 at 20 deg, towards the roll axis when the foot swings outboard; F then sits up to 0.42 higher. Servos 1 and 2 and every table are unchanged; the roll torque without side force goes from 10.9 to 10.8 peak. The sphere had no shift but touched at a point. | **Accepted by Eric, 30 December 2026** (blueprint B-P3-16). |
| F23 | **Two versions of the sole** (Eric, 30 and 31 December 2026: FeatureWorks left the first sole as 'Unrecognized Body' and could not fully recognise the chamfered one). `LG-08_FOOT.step` is the FeatureWorks version used in SolidWorks and every limb check: plain sketch-and-extrude features only (one extrude for the base, one cut for two flat 30 deg bevels instead of the R 16 crown, the ear, the T-slot, the hole), no grooves, planes and cylinders only. `LG-08_FOOT_PRINT.step` keeps the crown and the grooves and is the one to print. Both are R 9.0 round F, so the trace point, the motor and force tables and the vertical-load torques are the same. The FeatureWorks sole touches the ground up to 7.05 mm sideways of F, 4.65 from the crown model at 20 deg roll; off the middle plane its tread stands up to 2.14 proud of the crown arc; its lowest other face is 2.40 above the ground (print version 2.37). | Use the FeatureWorks sole for the CAD, the motion studies and interference. Do not use it for a ground-contact study of roll torque; for that, or when printing, use the print version. |

## 4. Masses

Solid PLA at 1.24 g/cm3 [assumed, solid], except LG-08. Rev4 is the same density on the rev4 STEP volumes, before any weight reduction.

| Part | New (g) | Rev4 (g) | Rev4 bodies |
|---|---|---|---|
| LG-01 KNEE_CRANK | 6.6 | 2.7 | 8, 30 |
| LG-02 SHORT_LINK | 8.1 | 3.1 | 18 |
| LG-03 ROCKER | 19.2 | 19.4 | 12 |
| LG-04 LONG_LINK | 9.2 | 7.8 | 22 |
| LG-04B LONG_LINK_623ZZ | 10.8 | 7.8 | 22 |
| LG-05 FEMUR | 41.2 | 46.9 | 10 |
| LG-07 HIP_SPACER | 3.2 | 2.2 | 11 |
| LG-06 TIBIA | 70.0 | 61.2 | 19 |
| LG-08 FOOT | 3.5 | 1.8 | 21 |
| LG-09 BEARING_RETAINER | 1.2 | - | new part |
| **Printed, with LG-04** | **162.3** | **145.2** | |
| **Printed, with LG-04B** | **163.8** | **145.2** | |

The new foot is TPU at 1.15 g/cm3 [datasheet]; the rev4 one is counted as solid PLA.

| Hardware | g each | LG-04 | LG-04B |
|---|---|---|---|
| BR-02_BEARING_623ZZ | 1.50 | 4 | 6 |
| BR-03_BEARING_61705 | 7.90 | 1 | 1 |
| LB-01_BUSHING_5x3x10 | 1.06 | 2 | 0 |
| LF-01_SCREW_M3x16_ISO7380 | 1.11 | 4 | 4 |
| LF-02_SCREW_M3x8_ISO7380 | 0.66 | 8 | 8 |
| LF-03_SCREW_M3x20_ISO7380 | 1.33 | 4 | 4 |
| LF-04_SCREW_M3x25_ISO7046 | 1.51 | 1 | 1 |
| LF-05_WASHER_M3_ISO7089 | 0.12 | 5 | 5 |
| LF-06_NUT_M3_ISO4032 | 0.36 | 8 | 8 |
| LF-07_SPACER_5x3.2 | 0.57 | 2 | 4 |
| LF-08_INSERT_M3x4 | 0.23 | 1 | 1 |
| **Total (g)** | | **37.4** | **39.5** |

Bearings [datasheet]: SKF product pages, 623 at 0.0015 kg and W 61705 at 0.0079 kg. The first is the open 623, so the shields are not included. The second is the stainless type; no SKF page was found for the plain 61705. Other hardware is volume x density: steel 7.85, brass 8.4 g/cm3 [assumed].

## 5. Clearances from the sweep

Smallest distance over all 60 poses, for pairs that move relative to each other. Pairs over 3.0 are left out; `checks/limb_*.json` has all pairs under 5.0. "All" means the pair looks the same in every pose. Seats and running fits, which touch on purpose, are listed below the table.

| Pair | LG-04 | Pose | LG-04B | Pose |
|---|---|---|---|---|
| LG-02_SHORT_LINK : LF-05_WASHER_M3_ISO7089@A | 0.30 | all | 0.30 | all |
| LG-02_SHORT_LINK : LF-05_WASHER_M3_ISO7089@Q | 0.30 | all | 0.30 | all |
| LG-04 / LG-04B LONG LINK : LG-06_TIBIA | - |  | 0.30 | ref |
| LG-04 / LG-04B LONG LINK : LF-05_WASHER_M3_ISO7089@P | 0.30 | all | 0.30 | all |
| LG-04 / LG-04B LONG LINK : LF-05_WASHER_M3_ISO7089@B | 0.30 | all | 0.30 | all |
| LG-06_TIBIA : BR-02_BEARING_623ZZ@K1 | 0.30 | all | 0.30 | all |
| LG-06_TIBIA : BR-02_BEARING_623ZZ@K2 | 0.30 | all | 0.30 | all |
| LG-03_ROCKER : LG-04 / LG-04B LONG LINK | - |  | 0.30 | ref |
| LG-01_KNEE_CRANK : LG-02_SHORT_LINK | 0.30 | ref | 0.30 | ref |
| LG-02_SHORT_LINK : LG-03_ROCKER | 0.30 | ref | 0.30 | ref |
| LG-04 / LG-04B LONG LINK : BR-03_BEARING_61705@H | 0.40 | stand dx67.5 h250 | 0.40 | stand dx67.5 h250 |
| LG-03_ROCKER : LG-07_HIP_SPACER | 0.50 | gait 03 | 0.50 | gait 03 |
| LG-02_SHORT_LINK : LF-07_SPACER_5x3.2@A | 0.50 | all | 0.50 | all |
| LG-04 / LG-04B LONG LINK : LF-07_SPACER_5x3.2@P | - |  | 0.50 | all |
| LG-02_SHORT_LINK : LF-07_SPACER_5x3.2@Q | 0.50 | all | 0.50 | all |
| LG-04 / LG-04B LONG LINK : LF-07_SPACER_5x3.2@B | - |  | 0.50 | all |
| LG-07_HIP_SPACER : A/MK-03_SCREW_M2x6_SELF_TAP-1 | 0.50 | ref | 0.50 | ref |
| LG-07_HIP_SPACER : A/MK-03_SCREW_M2x6_SELF_TAP-2 | 0.50 | ref | 0.50 | ref |
| LG-01_KNEE_CRANK : A/MK-04_BOLT_M3x10_PAN-4 | 0.55 | stand dx20 h170 | 0.55 | stand dx20 h170 |
| LG-01_KNEE_CRANK : B/MK-04_BOLT_M3x10_PAN-1 | 0.55 | gait 32 | 0.55 | gait 32 |
| LG-01_KNEE_CRANK : B/MK-04_BOLT_M3x10_PAN-2 | 0.55 | ref | 0.55 | ref |
| LG-03_ROCKER : A/MK-04_BOLT_M3x10_PAN-1 | 0.55 | ref | 0.55 | ref |
| LG-03_ROCKER : A/MK-04_BOLT_M3x10_PAN-2 | 0.55 | ref | 0.55 | ref |
| LG-03_ROCKER : A/MK-04_BOLT_M3x10_PAN-3 | 0.55 | gait 00 | 0.55 | gait 00 |
| LG-03_ROCKER : A/MK-04_BOLT_M3x10_PAN-4 | 0.55 | gait 30 | 0.55 | gait 30 |
| LG-03_ROCKER : B/MK-04_BOLT_M3x10_PAN-4 | 0.55 | gait 26 | 0.55 | gait 26 |
| LG-05_FEMUR : LF-02_SCREW_M3x8_ISO7380@R3 | 0.55 | gait 00 | 0.55 | gait 00 |
| LG-07_HIP_SPACER : A/MK-02_STS3215_MOUNT | 0.78 | gait 15 | 0.78 | gait 15 |
| LG-01_KNEE_CRANK : B/MK-02_STS3215_MOUNT | 0.78 | stand dx20 h180 | 0.78 | stand dx20 h180 |
| LG-04 / LG-04B LONG LINK : LF-01_SCREW_M3x16_ISO7380@P | 0.80 | ref | 0.81 | gait 33 |
| LG-04 / LG-04B LONG LINK : LF-01_SCREW_M3x16_ISO7380@B | 0.80 | ref | 0.81 | stand dx20 h170 |
| LG-02_SHORT_LINK : LF-01_SCREW_M3x16_ISO7380@A | 0.81 | stand dx67.5 h230 | 0.81 | stand dx67.5 h230 |
| LG-02_SHORT_LINK : LF-01_SCREW_M3x16_ISO7380@Q | 0.81 | stand dx20 h250 | 0.81 | stand dx20 h250 |
| LF-02_SCREW_M3x8_ISO7380@R2 : A/MK-04_BOLT_M3x10_PAN-1 | 0.95 | ref | 0.95 | ref |
| LG-04 / LG-04B LONG LINK : LG-05_FEMUR | 1.55 | stand dx67.5 h250 | 1.09 | stand dx20 h160 |
| LG-01_KNEE_CRANK : B/MK-03_SCREW_M2x6_SELF_TAP-1 | 1.13 | stand dx20 h250 | 1.13 | stand dx20 h250 |
| LG-01_KNEE_CRANK : B/MK-03_SCREW_M2x6_SELF_TAP-2 | 1.13 | gait 27 | 1.13 | gait 27 |
| LF-01_SCREW_M3x16_ISO7380@Q : A/MK-04_BOLT_M3x10_PAN-3 | 1.35 | gait 03 | 1.35 | gait 03 |
| LF-02_SCREW_M3x8_ISO7380@R3 : B/MK-04_BOLT_M3x10_PAN-4 | 1.39 | stand dx67.5 h250 | 1.39 | stand dx67.5 h250 |
| LG-05_FEMUR : LG-09_BEARING_RETAINER | 1.50 | gait 15 | 1.50 | gait 15 |
| LG-05_FEMUR : LF-04_SCREW_M3x25_ISO7046@K | 1.50 | all | 1.50 | all |
| LF-06_NUT_M3_ISO4032@R2 : A/MK-04_BOLT_M3x10_PAN-1 | 1.55 | ref | 1.55 | ref |
| LF-06_NUT_M3_ISO4032@R3 : B/MK-04_BOLT_M3x10_PAN-4 | 1.55 | gait 32 | 1.55 | gait 32 |
| LF-06_NUT_M3_ISO4032@Q : A/MK-04_BOLT_M3x10_PAN-3 | 1.55 | gait 00 | 1.55 | gait 00 |
| LF-06_NUT_M3_ISO4032@R3 : A/MK-04_BOLT_M3x10_PAN-2 | 1.66 | stand dx67.5 h250 | 1.66 | stand dx67.5 h250 |
| LG-01_KNEE_CRANK : A/MK-04_BOLT_M3x10_PAN-3 | 1.70 | stand dx67.5 h160 | 1.70 | stand dx67.5 h160 |
| LG-04 / LG-04B LONG LINK : LF-06_NUT_M3_ISO4032@B | 1.90 | ref | 2.63 | stand dx67.5 h210 |
| BR-02_BEARING_623ZZ@B : LF-06_NUT_M3_ISO4032@B | - |  | 1.90 | all |
| LF-03_SCREW_M3x20_ISO7380@H1 : A/MK-02_STS3215_MOUNT | 2.00 | gait 22 | 2.00 | gait 22 |
| LF-02_SCREW_M3x8_ISO7380@C4 : B/MK-02_STS3215_MOUNT | 2.00 | stand dx20 h250 | 2.00 | stand dx20 h250 |
| LG-05_FEMUR : LG-06_TIBIA | 2.00 | ref | 2.00 | ref |
| LF-03_SCREW_M3x20_ISO7380@H2 : A/MK-02_STS3215_MOUNT | 2.00 | gait 35 | 2.00 | gait 35 |
| LF-03_SCREW_M3x20_ISO7380@H4 : A/MK-02_STS3215_MOUNT | 2.00 | gait 10 | 2.00 | gait 10 |
| LF-02_SCREW_M3x8_ISO7380@C2 : B/MK-02_STS3215_MOUNT | 2.00 | stand dx67.5 h210 | 2.00 | stand dx67.5 h210 |
| LF-02_SCREW_M3x8_ISO7380@C3 : B/MK-02_STS3215_MOUNT | 2.00 | stand dx67.5 h170 | 2.00 | stand dx67.5 h170 |
| LF-02_SCREW_M3x8_ISO7380@C2 : B/ST-13_SCREW_M2x25_PAN-4 | 2.06 | gait 23 | 2.06 | gait 23 |
| LF-02_SCREW_M3x8_ISO7380@C4 : B/ST-13_SCREW_M2x25_PAN-3 | 2.06 | stand dx67.5 h160 | 2.06 | stand dx67.5 h160 |
| LF-02_SCREW_M3x8_ISO7380@C1 : B/ST-13_SCREW_M2x25_PAN-3 | 2.06 | stand dx67.5 h250 | 2.06 | stand dx67.5 h250 |
| LF-03_SCREW_M3x20_ISO7380@H2 : A/ST-13_SCREW_M2x25_PAN-3 | 2.06 | stand dx67.5 h250 | 2.06 | stand dx67.5 h250 |
| LG-01_KNEE_CRANK : A/MK-03_SCREW_M2x6_SELF_TAP-4 | 2.10 | stand dx67.5 h160 | 2.10 | stand dx67.5 h160 |
| LG-03_ROCKER : A/MK-03_SCREW_M2x6_SELF_TAP-3 | 2.10 | gait 00 | 2.10 | gait 00 |
| LG-03_ROCKER : A/MK-03_SCREW_M2x6_SELF_TAP-4 | 2.10 | gait 28 | 2.10 | gait 28 |
| LG-03_ROCKER : B/MK-03_SCREW_M2x6_SELF_TAP-4 | 2.10 | gait 00 | 2.10 | gait 00 |
| LF-02_SCREW_M3x8_ISO7380@C1 : MH-01_MOTOR_HUB | 2.13 | ref | 2.13 | ref |
| LF-03_SCREW_M3x20_ISO7380@H3 : MH-01_MOTOR_HUB | 2.13 | ref | 2.13 | ref |
| LG-03_ROCKER : A/MK-03_SCREW_M2x6_SELF_TAP-2 | 2.14 | gait 28 | 2.14 | gait 28 |
| LG-03_ROCKER : A/MK-03_SCREW_M2x6_SELF_TAP-1 | 2.14 | gait 36 | 2.14 | gait 36 |
| LF-02_SCREW_M3x8_ISO7380@R3 : A/MK-04_BOLT_M3x10_PAN-2 | 2.25 | stand dx67.5 h250 | 2.25 | stand dx67.5 h250 |
| LG-07_HIP_SPACER : A/MK-04_BOLT_M3x10_PAN-1 | 2.30 | gait 00 | 2.30 | gait 00 |
| LG-07_HIP_SPACER : A/MK-04_BOLT_M3x10_PAN-2 | 2.30 | gait 23 | 2.30 | gait 23 |
| LF-02_SCREW_M3x8_ISO7380@C1 : B/ST-02_TOP_COVER | 2.30 | ref | 2.30 | ref |
| LF-02_SCREW_M3x8_ISO7380@C2 : B/ST-02_TOP_COVER | 2.30 | ref | 2.30 | ref |
| LF-02_SCREW_M3x8_ISO7380@C3 : B/ST-02_TOP_COVER | 2.30 | ref | 2.30 | ref |
| LF-02_SCREW_M3x8_ISO7380@C4 : B/ST-02_TOP_COVER | 2.30 | ref | 2.30 | ref |
| LF-03_SCREW_M3x20_ISO7380@H1 : A/ST-02_TOP_COVER | 2.30 | ref | 2.30 | ref |
| LF-03_SCREW_M3x20_ISO7380@H2 : A/ST-02_TOP_COVER | 2.30 | ref | 2.30 | ref |
| LF-03_SCREW_M3x20_ISO7380@H3 : A/ST-02_TOP_COVER | 2.30 | ref | 2.30 | ref |
| LF-03_SCREW_M3x20_ISO7380@H4 : A/ST-02_TOP_COVER | 2.30 | ref | 2.30 | ref |
| LF-06_NUT_M3_ISO4032@R3 : BR-03_BEARING_61705@H | 2.38 | all | 2.38 | all |
| LF-06_NUT_M3_ISO4032@R2 : BR-03_BEARING_61705@H | 2.38 | all | 2.38 | all |
| LG-04 / LG-04B LONG LINK : LG-09_BEARING_RETAINER | 2.58 | stand dx67.5 h250 | 2.41 | stand dx67.5 h250 |
| LF-03_SCREW_M3x20_ISO7380@H3 : A/ST-13_SCREW_M2x25_PAN-4 | 2.48 | stand dx67.5 h250 | 2.48 | stand dx67.5 h250 |
| LF-02_SCREW_M3x8_ISO7380@C1 : B/ST-13_SCREW_M2x25_PAN-4 | 2.50 | stand dx67.5 h160 | 2.50 | stand dx67.5 h160 |
| LG-07_HIP_SPACER : A/ST-02_TOP_COVER | 2.51 | gait 24 | 2.51 | gait 24 |
| LG-01_KNEE_CRANK : B/ST-02_TOP_COVER | 2.51 | stand dx67.5 h200 | 2.51 | stand dx67.5 h200 |
| LG-04 / LG-04B LONG LINK : LF-06_NUT_M3_ISO4032@P | 2.60 | ref | - |  |
| BR-02_BEARING_623ZZ@A : LF-06_NUT_M3_ISO4032@A | 2.60 | all | 2.60 | all |
| BR-02_BEARING_623ZZ@Q : LF-06_NUT_M3_ISO4032@Q | 2.60 | all | 2.60 | all |
| BR-02_BEARING_623ZZ@P : LF-06_NUT_M3_ISO4032@P | - |  | 2.60 | all |
| LG-03_ROCKER : LG-05_FEMUR | 2.62 | stand dx20 h170 | 2.62 | stand dx20 h170 |
| LF-06_NUT_M3_ISO4032@R1 : BR-03_BEARING_61705@H | 2.75 | all | 2.75 | all |
| LF-06_NUT_M3_ISO4032@Q : A/MK-04_BOLT_M3x10_PAN-4 | 2.81 | stand dx67.5 h250 | 2.81 | stand dx67.5 h250 |
| LF-02_SCREW_M3x8_ISO7380@R3 : B/MK-03_SCREW_M2x6_SELF_TAP-4 | 2.86 | gait 39 | 2.86 | gait 39 |
| LG-01_KNEE_CRANK : A/MK-02_STS3215_MOUNT | 2.90 | stand dx20 h160 | 2.90 | stand dx20 h160 |
| BR-02_BEARING_623ZZ@K1 : LF-06_NUT_M3_ISO4032@K | 2.90 | all | 2.90 | all |
| LG-03_ROCKER : A/MK-02_STS3215_MOUNT | 2.90 | ref | 2.90 | ref |
| LG-03_ROCKER : B/MK-02_STS3215_MOUNT | 2.90 | ref | 2.90 | ref |
| LF-02_SCREW_M3x8_ISO7380@C3 : B/MK-03_SCREW_M2x6_SELF_TAP-2 | 2.94 | gait 32 | 2.94 | gait 32 |
| LF-02_SCREW_M3x8_ISO7380@C4 : B/MK-03_SCREW_M2x6_SELF_TAP-1 | 2.94 | gait 24 | 2.94 | gait 24 |
| LF-03_SCREW_M3x20_ISO7380@H4 : A/MK-03_SCREW_M2x6_SELF_TAP-2 | 2.94 | stand dx67.5 h250 | 2.94 | stand dx67.5 h250 |
| LF-02_SCREW_M3x8_ISO7380@C2 : B/MK-03_SCREW_M2x6_SELF_TAP-2 | 2.94 | stand dx67.5 h160 | 2.94 | stand dx67.5 h160 |

Touching on purpose: A bearing, B bearing, B bushing, H bearing seat, K bearing, P bearing, P bushing, Q bearing, bushed link on the pin boss edge, retainer on the H bearing.

A/ is the hip servo with its mount kit, B/ the knee-drive servo.

## 6. Roll clearances

Nearest leg part to RM-01 or a roll servo kit. Over 6.0 is not measured. The sign is that of `leg_interface.roll_about_axis`: + swings the foot **inboard**, the opposite of the blueprint's joint sign (positive = outboard).

| Roll | Pose | LG-04 | LG-04B | Nearest pair (LG-04B) |
|---|---|---|---|---|
| -20 | ref | 4.44 | 4.44 | LG-03_ROCKER : RM-01_ROLL_SERVO_MOUNT |
| -20 | gait 32 | 5.74 | 5.74 | LG-03_ROCKER : R/MK-02_STS3215_MOUNT |
| -20 | gait 00 | 5.83 | 5.83 | LG-03_ROCKER : R/MK-02_STS3215_MOUNT |
| -20 | gait 36 | 5.51 | 5.51 | LG-03_ROCKER : R/MK-02_STS3215_MOUNT |
| -10 | ref | 4.19 | 4.19 | LG-03_ROCKER : RM-01_ROLL_SERVO_MOUNT |
| -10 | gait 32 | > 6 | > 6 |  |
| -10 | gait 00 | > 6 | > 6 |  |
| -10 | gait 36 | 5.47 | 5.47 | LG-03_ROCKER : RM-01_ROLL_SERVO_MOUNT |
| +0 | ref | > 6 | > 6 |  |
| +0 | gait 32 | > 6 | > 6 |  |
| +0 | gait 00 | > 6 | > 6 |  |
| +0 | gait 36 | > 6 | > 6 |  |
| +10 | ref | > 6 | > 6 |  |
| +10 | gait 32 | > 6 | > 6 |  |
| +10 | gait 00 | > 6 | > 6 |  |
| +10 | gait 36 | > 6 | > 6 |  |
| +20 | ref | 0.99 | 0.99 | LG-04B_LONG_LINK_623ZZ : RM-01_ROLL_SERVO_MOUNT |
| +20 | gait 32 | 0.99 | 0.99 | LG-04B_LONG_LINK_623ZZ : RM-01_ROLL_SERVO_MOUNT |
| +20 | gait 00 | 0.99 | 0.99 | LG-04B_LONG_LINK_623ZZ : RM-01_ROLL_SERVO_MOUNT |
| +20 | gait 36 | 0.99 | 0.99 | LG-04B_LONG_LINK_623ZZ : RM-01_ROLL_SERVO_MOUNT |

## 7. Parts

Stated values come from the brief or `leg_interface.py`.

### LG-01 KNEE_CRANK

- **Stated:** arm Z 35.40..41.10, pin boss dia 5.0 to 41.40, spigot dia 21.0 from 33.10, centre pocket dia 7.0 to Z 36.00, 4 x M3 on PCD 14, CA 42.304 [model].
- **Measured:** horn hub dia 15.75, arm 3.0 thick with concave sides down to a dia 7.0 tip, arm length 35.12; body 30: 5.5 square x 4.2 washer that lifted the link to its plane.
- **Chosen:** hub dia 25.0 (2.2 wall outside the dia 6.6 counterbores), eye dia 12.0 at A (2.7 round the nut pocket corners), arm waist 12.0 wide, M3x8 ISO 7380-1 disc screws.
- **Changed from rev4:** one part instead of horn + square washer; bolted to the disc instead of splined; longer arm (new pins); 5.7 thick instead of 3.0 so the nut is captive inside it; the row of 5 link holes is gone (one pin position only).
- **Print:** neither face is flat (spigot below, 0.3 pin boss above): support needed under the web or plate.

### LG-02 SHORT_LINK

- **Stated:** Z 41.40..51.40, AQ 49.234 [model], 623ZZ 3 x 10 x 4 [datasheet], sleeve to 51.70.
- **Measured:** 45.0 between pins, 10.0 thick, eyes dia 7.0 with dia 5.0 bores, plain bar 6.0 wide between square-shouldered ends, R0.5 edges.
- **Chosen:** eyes dia 15.0 (2.5 wall round the dia 10.0 seat), waist 9.0 wide, flanks R40.
- **Changed from rev4:** 623ZZ bearings instead of bushings, so the eyes grow from 7 to 15; longer (new pins); tapered waist instead of the stepped bar.
- **Print:** top face (51.40) on the bed, bearing seats up.

### LG-03 ROCKER

- **Stated:** Z 35.40..44.40, bearing seat 38.00, top face round the bearing 41.90, link seats 41.10, pin bosses to 41.40; HQ 42.552, HP 31.990 [model].
- **Measured:** bearing ring dia 39.0; eyes dia 18.0 at P and Q; concave flanks R40.5; crown arc R64.2 over P and Q; bore dia 30.0 below the seat, dia 32.0 seat, one-piece lip dia 29.0 over the bearing.
- **Chosen:** retainer screws on r 21.5 from H at 30, 130 and 290 deg; lug R5.3 for the 290 deg screw, which falls outside the bearing ring; crown rib 6.0 outside the line P-Q; link pockets dia 26.0 at P and dia 35.0 at Q (rev4 29.0); nut pockets and pin bosses (common pin rule).
- **Changed from rev4:** arms 42.55 / 31.99 at 120 deg (rev4 43.0 / 43.2 at 102.6 deg); captive nuts; the lip is now a separate screwed ring, so the bearing goes in after printing and can be replaced.
- **Changed from v2:** lip, lip notch and the pocket between P and Q removed; top face lowered to 41.90; screw holes and lug added. (v2 opened v1 up where the sweep found the links cutting the lip and the Q pocket rim.)
- **Assembly:** press the 61705 in from the top, put LG-09 on it, three M3x8 (LF-02) into M3 nuts from below. Do this before the femur goes on: the femur covers the screws.
- **Print:** underside (35.40) on the bed.

### LG-04 LONG_LINK

- **Stated:** end pads Z 41.40..51.40, web 42.40..50.40, PB 139.010 [model], bushing 5 x 3 x 10.
- **Measured:** 131.0 between pins, end pads 7.0 wide with dia 5.0 bores, web 5.0 wide x 8.0.
- **Chosen:** eyes dia 10.0 (2.5 wall round the dia 5.0 bore), web 6.0 wide, R20 fillets from eye to web.
- **Changed from rev4:** longer (new pins); round eyes concentric with the pins instead of square pads; web 1 mm wider for the longer free length.
- **Washer recess:** the bushing is 10.0 long, so on the 41.40 pin boss it ends at 51.40, not at the 51.70 washer height. The washer therefore sits at 51.40 on this variant, and the recess keeps 0.30 between it and the link.
- **Print:** on one eye face; the web is 1.0 above the bed and needs support (as rev4).

### LG-04B LONG_LINK_623ZZ

- **Stated:** as LG-04; 623ZZ 3 x 10 x 4 [datasheet], sleeve LF-07 to the washer at 51.70.
- **Chosen:** eyes dia 15.0 (2.5 wall round the dia 10.0 seat).
- **Changed from rev4:** bearings instead of bushings; otherwise as LG-04.
- **Print:** top eye faces on the bed, seats up; the web is 1.0 above the bed and needs support.

### LG-05 FEMUR

- **Stated:** plate Z 46.00..56.00, hub boss dia 24.85 from 38.00, shoulder 42.05, knee bore floors 48.30 / 53.70, pocket floor 54.00, HK 129.996 [model].
- **Measured:** plate 10.0 thick, straight taper from R15.0 at H to R10.5 at K, 4.0 x 45 top bevel; bolt counterbores dia 6.6 with floor 51.35 (= 52.00 here), centre bore dia 5.7; web hole at K dia 4.5. FUNAAB engraved 2.0 deep, strokes 1.14.
- **Chosen:** hub R13.8, knee eye R10.5 (rev4), waist on the long-link side, M3x20 ISO 7380-1 hip screws, knee web hole dia 6.0 (clear of the 623 inner ring, as in the links).
- **Changed from rev4:** hub R15 -> R13.8 and the waist, because the shorter rocker P arm brings the long link close (eye 14.6 from the femur line at the lowest stand-up pose, link 18.4 from H at the highest); 0.5 chamfers instead of the 4.0 bevel (theme); no centre bore, which left 0.9 of wall to the counterbores; no FUNAAB letters, the pocket is left blank (Eric, 27 December 2026).
- **Print:** neither face is flat all over (hub boss below, open pocket above): support needed under the web or plate.

### LG-07 HIP_SPACER

- **Stated:** spigot dia 21.0, Z 33.10..33.80; flange dia 29.0, Z 33.80..38.00; bore dia 7.0 (horn screw head dia 5.6 to Z 35.45); 4 holes on PCD 14.
- **Measured:** plain washer dia 29.0 x 3.0, bore dia 7.0, 4 x dia 3.0 on PCD 14.14.
- **Chosen:** holes dia 3.4 (M3 clearance).
- **Changed from rev4:** spigot added, thicker (4.9 instead of 3.0) because the new disc face is lower; holes opened from 3.0 to 3.4.
- **Print:** top face (38.00) on the bed, spigot up.

### LG-06 TIBIA

- **Stated:** Z 37.00..65.00, forks 37.00..44.00 and 58.00..65.00, lever 37.00..41.10 + pin boss to 41.40, ankle 43.00..59.00, knee screw M3x25 ISO 7046 with its head top at 63.78, KF 138.143, KB 49.565 at 149.3 deg [model].
- **Measured:** knee R12.0, ankle arc R7.0 centred (+1.94, +13.50) from F, ankle 17.9 wide, foot axis = -Y with K -> F at -47.1 deg (the same angle as the reference pose, so it is -Y here too), outside faces converging from 28.0 thick at the knee to 16.0 at the ankle, fork slot closed 29 from K.
- **Chosen:** lever eye dia 15.0, lever step 20.0 from B, slot closed 22.0 from K, straight Z taper from 20 to 85 along K -> F, screw recess dia 6.6, knee nut seat 41.40. Foot rail: T, head 13.0 x 2.5 with its underside in the plane through F, stem 9.0 wide, ankle shoulder 5.0 above F. Sensor pocket dia 8.4 x 1.6 in the rail, centred on F.
- **Changed from rev4:** lever 49.6 long at 149.3 deg (rev4 37.3 at 173); planar tapers instead of the curved faces and spline bevels; real countersink and captive nut for the knee screw (rev4: plain dia 5.0 and 5.8 holes).
- **Changed for the slide-on sole:** ankle only. Pad and vertical insert hole gone; T-rail, side insert hole, sensor pocket and cable channel new. Shank, forks, lever, K and B are as before.
- **Print:** inboard face (37.00) on the bed; the slot, the tapered face and the ankle need support (as rev4).

### LG-08 FOOT

- **Stated:** contact R 9.0 about F in the leg plane (blueprint B-P3-15: F keeps its height and the load passes through F at any tilt), contact over 41 deg of tilt and 30 deg of roll (largest pose + 10 deg margin), grip, room for a later sensor (D-08).
- **Measured:** 20.0 wide x 28.0 long x 16.0 high, elliptical sole (radius about 18 at the bottom), 10.0 of rubber under a T-rail 20.0 x 3.0, lips 3.0 thick hooking 3.5, half-round cross grooves dia 3.0, 14.0 long, held by the friction of the fit only. rev4 body 21: dia 18.0 x 8.0 high, hard, screwed through its contact face.
- **Chosen:** barrel tread, R 9.0 round the Z axis through F, with a crown of R 16.0 across it, built from flats at 0, 10, 20 and 30 deg (within 0.07 of the arc); six grooves across the walking direction, 1.2 wide, 24 deg apart, with flat floors 7.2 from F: 1.8 deep in the middle, running out 7.4 either side of it; lips 2.5 thick that hook 2.0 over the rail; outboard wall 2.5 thick with an ear for one M3x8 (LF-02), washer (LF-05) and insert (LF-08). Material flexible TPU, Shore 85A (B-P3-16; to be confirmed before printing, F12).
- **Changed from the domed LG-08:** a separate soft sole instead of a hard smooth dome. The dome touched at a point on hard plastic; the sole is soft, touches over a patch and has edges across the slip direction. Wider sideways: crown R 16.0, not 9.0.
- **Changed from Kangal:** round about F instead of elliptical, so the load keeps passing through F and the motor and force tables stay valid; crowned, because our leg rolls 20 deg and a flat-sided sole would stand on its edge; smaller (18.0 long) to fit the 17.9 ankle; grooves are plain slots with square edges; one screw, so the sole cannot walk off the rail.
- **FeatureWorks:** 1 base extrude, z -8 to 10.5: arc R 9.0 about F from (-9, 0) through (0, -9) to (9, 0), ledges to x ±9.5 at y 0, block up to y 5.0 (19.0 wide); the sole and block run on under the ear 2 cut extrude, crown: two quadrilaterals sketched on the plane x 0, cut through all in x; their top lines are the 30 deg bevels through (z ±1.4, y -9): flat centre ±1.4, tread down to y -5.19 at z -8 and y -3.75 at z 10.5 3 boss extrude, ear, z 8 to 10.5, standing on the block top y 5: tangent lines to an R 4.5 arc round the screw (0, 9.5) 4 cut extrude, T-slot, z -8 to 8, open inboard 5 hole dia 3.4 through the ear Lost against the print version (flag F23): no grooves; flat bevels instead of the crown arc, so off the middle plane the tread keeps R 9.0 further round than the crown (up to 2.1 proud of it at the tread edges, at large fore-aft tilt) and the contact sideways of F under roll differs; block 19.0 wide instead of 18.0 and full length under the ear. PRINT VERSION (the rest of this docstring): Old name: 'Foot low profile' (rev4 body 21). Idea: the foot of the 'Kangal' robot dog by Baris Alp (Eric's reference). LIMB FRAME, reference pose.
- **Sensor:** the pocket is in the rail (LG-06), between hard rail and soft sole, so the foot load passes through it without a sliding joint. To fit a sensor, print a sole with a dia 7.0 x 1.3 button on the slot floor; nothing else changes.
- **Assembly:** slide the sole on from outboard until the wall meets the rail, then one screw from outboard. Worn soles swap without touching the leg.
- **Print:** 1 base extrude, z -8 to 10.5: arc R 9.0 about F from (-9, 0) through (0, -9) to (9, 0), ledges to x ±9.5 at y 0, block up to y 5.0 (19.0 wide); the sole and block run on under the ear 2 cut extrude, crown: two quadrilaterals sketched on the plane x 0, cut through all in x; their top lines are the 30 deg bevels through (z ±1.4, y -9): flat centre ±1.4, tread down to y -5.19 at z -8 and y -3.75 at z 10.5 3 boss extrude, ear, z 8 to 10.5, standing on the block top y 5: tangent lines to an R 4.5 arc round the screw (0, 9.5) 4 cut extrude, T-slot, z -8 to 8, open inboard 5 hole dia 3.4 through the ear Lost against the print version (flag F23): no grooves; flat bevels instead of the crown arc, so off the middle plane the tread keeps R 9.0 further round than the crown (up to 2.1 proud of it at the tread edges, at large fore-aft tilt) and the contact sideways of F under roll differs; block 19.0 wide instead of 18.0 and full length under the ear. PRINT VERSION (the rest of this docstring): Old name: 'Foot low profile' (rev4 body 21). Idea: the foot of the 'Kangal' robot dog by Baris Alp (Eric's reference). LIMB FRAME, reference pose.

### LG-09 BEARING_RETAINER

- **Stated:** Z 42.00..43.80, inside dia 29.0 (= the 61705 outer ring inside dia, so it never touches the inner ring).
- **Chosen:** 1.80 thick, outside dia 37.0, ears R4.0 (2.3 of wall round the hole) on the rocker's screw points, opening 12.50 from H towards 216 deg, three M3x8 ISO 7380-1 (LF-02) into captive M3 nuts (LF-06).
- **Fit:** the ring bears on the bearing (42.00) and stays 0.10 off the rocker (41.90), so the screws clamp the outer ring.
- **Print:** flat, either face on the bed, no support.

## 8. Bought parts

In `hardware/`: LF-01 M3x16, LF-02 M3x8 and LF-03 M3x20 (ISO 7380-1), LF-04 M3x25 (ISO 7046), LF-05 washer (ISO 7089), LF-06 nut (ISO 4032), LF-07 spacer 5 x 3.2 x 6.3, LF-08 insert M3x4, LB-01 bushing 5 x 3 x 10, BR-02 623ZZ, BR-03 61705. Bearings are single solid envelopes and threads are cosmetic.

## 9. Foot: soft slide-on sole (blueprint B-P3-15, B-P3-16)

Eric asked for more grip and pointed to the foot of the 'Kangal' robot dog by Baris Alp. This version takes its idea and fits it to this leg. Picture: `renders/FOOT_SECTION.png`. Sizes for the SolidWorks rebuild: `FOOT_REBUILD.md`.

There are two versions (flag F23). This section describes the **print version**, `LG-08_FOOT_PRINT.step`. The FeatureWorks version, `LG-08_FOOT.step`, is in the assemblies: same R 9.0 round F, rail slot and ear, but no grooves, and only extrudes and cuts: its crown is two flat 30 deg bevels. It touches the ground within 5.10 fore and aft and 7.05 sideways of F, F stands 8.94 to 10.54 above the ground, and its lowest other face is 2.40 above it; mass 3.55 g.

**Against the reference** [measured on its STL]:

| | Kangal | LG-08 | Why it differs |
|---|---|---|---|
| Sole | flexible TPU, slides onto a T-rail | same | - |
| Size, along x wide x high | 28.0 x 20.0 x 16.0 | 18.0 x 18.5 x 14.0, ear to 23.0 | our ankle is 17.9 x 16.0 |
| Side view | ellipse, radius about 18 at the bottom | circle R 9.0 about F | the load then passes through F at every tilt, so pins, motor and force tables stay valid |
| Across | flat with 2.0 chamfers | crown R 16.0 | our leg rolls 20 deg; a flat tread would stand on its edge |
| Tread | half-round cross grooves dia 3.0, closed at the ends | six cross grooves 1.2 wide, 1.8 deep, run out at the ends | square edges across the slip direction; plain slots that FeatureWorks can read |
| Rubber under the rail | 10.0 | 9.0 | - |
| Held by | the fit | the fit and one M3x8 | the sole cannot walk off the rail |

**Checks:**

| Check | Result |
|---|---|
| Tread axis and trace point against F | 0.0000 and 0.0000 off. In SolidWorks the trace point is the Arc Center of the sensor pocket rim on LG-06 |
| Contact angles, 298 pose and roll cases | tilt up to 30.69 deg, roll up to 20.0; the tread reaches 63.8 and 30 |
| Contact against F, fore and aft | within 0.53: half a groove |
| Contact against F, sideways | 0.78 at the crawl sway (6.4 deg), at most 2.40 at 20 deg |
| Height of F above the ground, unloaded | 8.98 to 9.42; the rubber sinks 0.27 to 0.47 at the 2.36 kgf peak [model] |
| Lowest face above the ground, tread excepted | 2.37 (LG-08_FOOT) at gait 32, roll +20. Limit 1.0 |
| Next part above the ground | 3.57, LG-06_TIBIA, at gait 32, roll +20 |
| Straight driver path to the screw (dia 6 x 100, from outboard) | clear of the rest of the limb in 61 of 61 poses |
| Mass | 3.08 g in TPU at 1.15 g/cm3 [datasheet, 1.11 to 1.19]; the dome was 3.77 g in PLA |

**Grip.** For a hard foot, groove or no groove, friction is set by the two materials, not by the area. What helps is a soft rubber-like sole: it follows the floor and its friction rises as the pressure falls. So the main change is the material, then the area, then the tread, which matters most on wet or dusty floors.

| At 2.36 kgf [model, Hertz, grooves left out] | Contact patch | Mean pressure |
|---|---|---|
| PLA dome R 9.0 (replaced) | 0.4 mm2 | 64.2 MPa |
| this sole, TPU 27 MPa | 10.3 mm2 | 2.2 MPa |
| this sole, TPU 12 MPa | 17.7 mm2 | 1.3 MPa |

**Why the bottom is not flatter** (Eric's question, 30 December 2026) [model, TPU 12 MPa, crown R 16.0; grip taken to rise with pressure to the power -1/3, the usual estimate for rubber]:

| Leg-plane radius | Patch | Grip | Contact off F in the stance | Height change of F per stance | Rolling per stance |
|---|---|---|---|---|---|
| **9.0, about F (built)** | 17.7 mm2 | - | 0 | 0 | 3.8 |
| 14 | +16% | +5% | 0.5 to 2.5 | 0.7 | 5.9 |
| 18 (as Kangal) | +26% | +8% | 1.0 to 4.6 | 1.2 | 7.6 |
| 9.0 in rubber of 6 MPa | +59% | +17% | 0 | 0 | 3.8 |

The foot is tilted -6 to -31 deg through the whole stance, so a flat at the very bottom would never touch the ground in walking. A flatter curve hardly changes the servo torque (under 0.4 peak), but the motor and force tables would no longer be exact and the scrub doubles. A softer rubber gains more and costs nothing in the motion.

Friction needed [model]: 0.18 to stand on the 10 deg slope of O11, 0.30 for the 30% side force below. The friction the sole reaches on a real floor is not known; do not take a figure from here into the motion study without a source.

**Sideways loads** [model]: decided crawl, 4.5 kg, 25 sway, a horizontal ground force of 30% of the vertical load on every foot through the whole stance. Peak / rms, kgf cm; limits 24 / 10.

| Servo | Side force | At F (foot_r 0) | At the ground (foot_r 9, crown) |
|---|---|---|---|
| Servo 1 | none | 10.1 / 5.3 | 10.1 / 5.3 |
| Servo 1 | forward | 11.0 / 4.7 | 11.2 / 4.8 |
| Servo 1 | backward | 20.8 / 11.5 | 21.0 / 11.6 |
| Servo 2 | none | 9.7 / 5.2 | 9.7 / 5.2 |
| Servo 2 | forward | 14.6 / 8.0 | 15.0 / 8.2 |
| Servo 2 | backward | 4.8 / 2.6 | 4.5 / 2.4 |
| Roll | none | 10.9 / 5.5 | 10.8 / 5.5 |
| Roll | outboard | 21.9 / 13.9 | 22.2 / 14.3 |
| Roll | inboard | 11.9 / 5.3 | 12.4 / 5.5 |
