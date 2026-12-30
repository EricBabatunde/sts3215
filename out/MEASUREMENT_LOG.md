# ST3215 servo (12 V) - measurement log

Generated 2026-12-30 by `cad/build_all.py`.

## Sources
- Master geometry: `ST3215.step` (Feetech, AP214, multi-body). Rebuilt natively in CadQuery; no vendor face is copied.
- Connector housings / pins / screw sizes cross-checked with `STS3215_c.step` (FreeCAD remodel).
- Acceptance dimensions: Waveshare ST3215 size image (docs.waveshare.com/ST3215_Servo).

## Frame
World = vendor + (25.5, 0, 0) mm: the output (horn) axis is the world Y axis, +Y toward the drive horn, -Y toward the idler horn / cable side. Every part file is saved in this frame, so the parts drop into place when inserted at the origin.

## Parts

| File | Qty | Material | Size X x Y x Z (mm) | Volume (mm3) | Faces | STEP check |
|---|---|---|---|---|---|---|
| `out/01_STEP_parts/ST-01_MIDDLE_CASE.step` | 1 | case_plastic | 45.22 x 13.90 x 24.72 | 13066.945 | cylinder 35, plane 45 | ok |
| `out/01_STEP_parts/ST-02_TOP_COVER.step` | 1 | case_plastic | 45.00 x 9.70 x 24.50 | 8730.540 | cone 4, cylinder 35, plane 42, torus 1 | ok |
| `out/01_STEP_parts/ST-03_BOTTOM_COVER.step` | 1 | case_plastic | 45.22 x 14.10 x 24.72 | 10430.720 | cone 5, cylinder 33, plane 50 | ok |
| `out/01_STEP_parts/ST-04_DRIVE_HORN.step` | 1 | aluminium | 19.20 x 4.50 x 19.20 | 728.063 | cone 4, cylinder 9, plane 5 | ok |
| `out/01_STEP_parts/ST-05_IDLER_HORN.step` | 1 | aluminium | 19.20 x 3.35 x 19.20 | 547.042 | cone 3, cylinder 7, plane 3 | ok |
| `out/01_STEP_parts/ST-06_OUTPUT_SHAFT.step` | 1 | steel | 6.00 x 3.30 x 6.00 | 66.076 | cone 3, cylinder 2, plane 2 | ok |
| `out/01_STEP_parts/ST-07_CONNECTOR_HOUSING.step` | 2 | connector | 4.90 x 6.00 x 9.84 | 145.926 | cylinder 3, plane 47 | ok |
| `out/01_STEP_parts/ST-08_CONNECTOR_PIN.step` | 6 | brass | 0.70 x 5.20 x 0.70 | 1.980 | cone 1, cylinder 1, plane 2 | ok |
| `out/01_STEP_parts/ST-11_SCREW_M3x4_PAN.step` | 1 | steel_black | 5.60 x 6.35 x 5.60 | 75.613 | cone 2, cylinder 2, plane 16 | ok |
| `out/01_STEP_parts/ST-12_SCREW_M3x4_FLANGE.step` | 1 | steel_black | 7.50 x 6.29 x 7.50 | 91.687 | cone 2, cylinder 3, plane 17 | ok |
| `out/01_STEP_parts/ST-13_SCREW_M2x25_PAN.step` | 4 | steel_black | 3.50 x 26.30 x 3.50 | 88.803 | cone 2, cylinder 2, plane 16 | ok |

STEP check = re-imported: AP214 header, one valid solid, product name, colour, bbox and volume unchanged. All faces are analytic (plane, cylinder, cone, torus, sphere); the covers were simplified for FeatureWorks (F-11).

## Shape match against the source bodies

Monte-Carlo point classification inside the joint bounding box (Booleans against the vendor bodies fail on its near-coincident drafted faces). Reference adjusted by the logged deviations where marked.

| Part | Reference | Ref volume | Missing | Extra | Total |
|---|---|---|---|---|---|
| ST-01_MIDDLE_CASE | vendor ST3215.step body 0 ZK (adjusted) | 13066.89 | 0.00 | 0.39 | 0.003 % |
| ST-02_TOP_COVER | vendor body 1 SG (voids filled) (adjusted) | 8693.91 | 36.49 | 72.45 | 1.253 % |
| ST-03_BOTTOM_COVER | vendor body 2 XG (voids filled) (adjusted) | 9454.12 | 55.57 | 1027.12 | 11.452 % |
| ST-04_DRIVE_HORN | vendor body 6 driven horn (adjusted) | 727.92 | 0.21 | 0.17 | 0.051 % |
| ST-05_IDLER_HORN | vendor body 7 idler horn (adjusted) | 547.04 | 0.43 | 0.11 | 0.099 % |
| ST-07_CONNECTOR_HOUSING | remodel STS3215_c.step body 3, moved -1.0 Y (F-08) | 146.41 | 0.63 | 0.14 | 0.526 % |

ST-06, ST-08, ST-11, ST-12, ST-13 have no one-to-one vendor body (see flags).

## Assembly `out/03_STEP_assemblies/ST3215_SERVO.step` - all checks pass

```
## Interference (pairs whose boxes touch)
  ok   ST-01_MIDDLE_CASE x ST-02_TOP_COVER: 0.00000 mm3
  ok   ST-01_MIDDLE_CASE x ST-03_BOTTOM_COVER: 0.00000 mm3
  ok   ST-01_MIDDLE_CASE x ST-13_SCREW_M2x25_PAN-1: 0.00000 mm3
  ok   ST-01_MIDDLE_CASE x ST-13_SCREW_M2x25_PAN-2: 0.00000 mm3
  ok   ST-01_MIDDLE_CASE x ST-13_SCREW_M2x25_PAN-3: 0.00000 mm3
  ok   ST-01_MIDDLE_CASE x ST-13_SCREW_M2x25_PAN-4: 0.00000 mm3
  ok   ST-02_TOP_COVER x ST-04_DRIVE_HORN: 0.00000 mm3
  ok   ST-02_TOP_COVER x ST-06_OUTPUT_SHAFT: 0.00000 mm3
  ok   ST-02_TOP_COVER x ST-11_SCREW_M3x4_PAN: 0.00000 mm3
  ok   ST-02_TOP_COVER x ST-13_SCREW_M2x25_PAN-1: 0.00000 mm3
  ok   ST-02_TOP_COVER x ST-13_SCREW_M2x25_PAN-2: 0.00000 mm3
  ok   ST-02_TOP_COVER x ST-13_SCREW_M2x25_PAN-3: 0.00000 mm3
  ok   ST-02_TOP_COVER x ST-13_SCREW_M2x25_PAN-4: 0.00000 mm3
  ok   ST-03_BOTTOM_COVER x ST-05_IDLER_HORN: 0.00000 mm3
  ok   ST-03_BOTTOM_COVER x ST-07_CONNECTOR_HOUSING-1: 0.00000 mm3
  ok   ST-03_BOTTOM_COVER x ST-07_CONNECTOR_HOUSING-2: 0.00000 mm3
  ok   ST-03_BOTTOM_COVER x ST-08_CONNECTOR_PIN-1: 0.00000 mm3
  ok   ST-03_BOTTOM_COVER x ST-08_CONNECTOR_PIN-2: 0.00000 mm3
  ok   ST-03_BOTTOM_COVER x ST-08_CONNECTOR_PIN-3: 0.00000 mm3
  ok   ST-03_BOTTOM_COVER x ST-08_CONNECTOR_PIN-4: 0.00000 mm3
  ok   ST-03_BOTTOM_COVER x ST-08_CONNECTOR_PIN-5: 0.00000 mm3
  ok   ST-03_BOTTOM_COVER x ST-08_CONNECTOR_PIN-6: 0.00000 mm3
  ok   ST-03_BOTTOM_COVER x ST-12_SCREW_M3x4_FLANGE: 0.00000 mm3
  ok   ST-03_BOTTOM_COVER x ST-13_SCREW_M2x25_PAN-1: 0.00000 mm3
  ok   ST-03_BOTTOM_COVER x ST-13_SCREW_M2x25_PAN-2: 0.00000 mm3
  ok   ST-03_BOTTOM_COVER x ST-13_SCREW_M2x25_PAN-3: 0.00000 mm3
  ok   ST-03_BOTTOM_COVER x ST-13_SCREW_M2x25_PAN-4: 0.00000 mm3
  ok   ST-04_DRIVE_HORN x ST-06_OUTPUT_SHAFT: 0.00000 mm3
  ok   ST-04_DRIVE_HORN x ST-11_SCREW_M3x4_PAN: 0.00000 mm3
  ok   ST-04_DRIVE_HORN x ST-13_SCREW_M2x25_PAN-3: 0.00000 mm3
  ok   ST-04_DRIVE_HORN x ST-13_SCREW_M2x25_PAN-4: 0.00000 mm3
  ok   ST-05_IDLER_HORN x ST-12_SCREW_M3x4_FLANGE: 0.00000 mm3
  ok   ST-06_OUTPUT_SHAFT x ST-11_SCREW_M3x4_PAN: 0.00000 mm3
  ok   ST-07_CONNECTOR_HOUSING-1 x ST-08_CONNECTOR_PIN-1: 0.00000 mm3
  ok   ST-07_CONNECTOR_HOUSING-1 x ST-08_CONNECTOR_PIN-2: 0.00000 mm3
  ok   ST-07_CONNECTOR_HOUSING-1 x ST-08_CONNECTOR_PIN-3: 0.00000 mm3
  ok   ST-07_CONNECTOR_HOUSING-2 x ST-08_CONNECTOR_PIN-4: 0.00000 mm3
  ok   ST-07_CONNECTOR_HOUSING-2 x ST-08_CONNECTOR_PIN-5: 0.00000 mm3
  ok   ST-07_CONNECTOR_HOUSING-2 x ST-08_CONNECTOR_PIN-6: 0.00000 mm3
## Waveshare dimensions
  ok   case length X: stated 45.22  model 45.224
  ok   case width Z: stated 24.72  model 24.724
  ok   height rail to rail (32): SG Y 6.40 / XG Y -25.60 faces: stated 32.00  model 32.000
  ok   height over covers (35): SG Y 7.50 / XG Y -27.50 faces: stated 35.00  model 35.000
  ok   over horns (37.25): stated 37.25  model 37.250
  ok   drive horn dia: stated 19.20  model 19.200
  ok   idler horn dia: stated 19.20  model 19.200
  ok   horn axis from left end (10.11): stated 10.11  model 10.112
  ok   front M2 holes: first from left end (18.41): stated 18.41  model 18.412
  ok   front M2 holes: X pitch (20.7): stated 20.70  model 20.700
  ok   front M2 holes: right one to right end (6.11): stated 6.11  model 6.112
  ok   front M2 holes: Z pitch (20.5): stated 20.50  model 20.500
  ok   back M2 holes: X pitch (24.45): stated 24.45  model 24.450
  ok   back M2 holes: Z pitch (20.5): stated 20.50  model 20.500
  ok   horn PCD (14): stated 14.00  model 14.000
  front holes [(-17.2, -10.25), (-17.2, 10.25), (3.5, -10.25), (3.5, 10.25)]  back holes [(-17.2, -10.25), (-17.2, 10.25), (7.25, -10.25), (7.25, 10.25)]
```

## Flags and decisions

| # | Item | What | Recommendation |
|---|---|---|---|
| F-01 | Spigot / rim recesses (ST-01, ST-03) | Vendor ZK overlaps SG by 1006.9 mm3 and XG by 142.5 mm3: the vendor covers are solid where the case rim and the SG spigot sit. Recesses cut line-to-line: ZK top Y -2.20..-1.20 for the SG spigot, XG top Y -15.10..-14.10 for the ZK rim. | Keep: needed for zero interference; the outside of the servo is unchanged. |
| F-01b | Vendor locating pip left out (ST-01) | The vendor ZK has a dia 1.0 x 0.30 pip with an R0.10 round on the bottom pocket floor at vendor (-6.90, 6.60). Eric's FeatureWorks rebuild of ST-01 came out with the pocket floors 0.10 high and the spigot 0.10 short (13.80 thick, servo 31.90 rail to rail), the only feature there with sliver faces. Removed 30 Dec 2026; the bottom is now the drafted base plus one 1.10 spigot ring with pockets down to the rim plane. | Done. After re-import check: 13.90 top face to spigot tip, rim and pocket floors 12.80 below the top. |
| F-02 | Case screw holes made through (ST-01, ST-02) | Vendor ZK/SG show the screw seats but no through holes (solid cosmetic model). Clearance dia 2.2 through SG and ZK, tapped dia 2.0 (nominal, F-05) in XG down to Y -21.60. | Keep: lets real screws go in and matches how the servo is held together. |
| F-03 | Splines replaced by smooth cylinders (ST-04, ST-06) | At your request the vendor 25-tooth spline is not modelled: the horn has a smooth dia 6.00 bore and the output shaft stub is a smooth dia 6.00 cylinder (= the vendor spline tip dia), line-to-line and coaxial with the world Y axis. Outside of the horn unchanged. The vendor GE overlapped the horn by 1.84 mm3; the rebuild has 0. | Done. Mate: concentric (bore / shaft) + coincident (horn web underside / shaft top, Y 8.10). |
| F-05 | Tapped holes at nominal diameter | M3 holes (spline stub, idler boss) dia 3.0 and M2 holes (XG case-screw holes) dia 2.0 so the screws fit line-to-line; vendor draws the idler boss hole dia 2.6. Horn PCD holes (both discs) now dia 3.0 too, so the supplied M3x6 disc screws fit line-to-line (vendor 2.5 tap drill); cover mounting holes stay dia 1.6 as drawn (Waveshare: M2 self-tapping). | Keep. Threads are cosmetic: add Cosmetic Threads in SolidWorks if wanted. |
| F-06 | Sealed internal voids filled | The vendor SG has 3 and XG 7 small sealed internal voids (modelling leftovers). Filled. | Keep: sealed voids break FeatureWorks and mean nothing physically. |
| F-07 | Idler screw simplified (ST-12) | M3x4 flange pan head from the remodel: dia 7.5 x 0.7 washer face, plain cross recess. | Keep. |
| F-08 | Connector housings and pins (ST-07, ST-08) | Shape from the remodel (STS3215_c.step), moved 1.0 toward the cable side so the mouth is flush with the vendor bay ceiling Y -22.60; one pocket in XG for both. Pins cut flush with the housing top (the remodel runs them 8.7 mm on into the case body, which is solid). Pin holes dia 0.70 (remodel 0.67) to fit the dia 0.70 pins. No PCB is modelled. | Keep for a mount/cable-routing model. If you later model the PCB, extend the pins. |
| F-09 | Case screws M2x25 pan head, head dia 3.5 (ST-13) | No source gives these. The remodel uses M2x4/M2x6 that only reach the middle case and dia 4.0 heads that do not fit the vendor dia 3.5 seats / R1.9 pockets. Chosen: JIS M2 pan dk 3.5 k 1.3, length 25 (tips Y -20.1 / -20.2, 6 mm in the bottom cover). | Check one screw of a real servo if you have one; change L in st13 if it differs. |
| F-10 | Logo / text not modelled | Vendor and remodel carry embossed text (remodel: 135 extruded-text faces). Left out; the label recess on the top cover (0.15 deep) and the window recess on the bottom cover are modelled. | Keep: text is the usual cause of 'Imported' leftovers in FeatureWorks. |
| F-11 | Covers simplified for FeatureWorks (ST-02, ST-03) | The first rebuild copied the vendor moulding detail: 0.8 deg draft, 22.5 / 21.8 / 15 / 10 / 5 deg walls, R0.25 rounds on drafted edges (6 + 8 B-spline faces) and a hollow ST-03 interior. FeatureWorks (Eric, 28 Dec 2026) could not recognise the round chain on ST-03 ('Unknown error') and left the body Imported. Rebuilt with no draft (mating-face outline, up to 0.14 proud), vertical rail / plateau / shell walls, cylinders instead of the cones about the horn axes, ST-03 interior filled, bay and housing seat as one cut, cosmetic recesses and ticks removed. R2 corners now drawn in the sketches; one fillet feature left per cover (plateau top R0.25, shell bottom R0.2). No B-spline faces. Mating faces, levels, holes, idler boss unchanged; Waveshare checks pass; covers stay inside MK-01. Volume ST-02 +0.4 %, ST-03 +10.3 % (filled interior). Closest leg clearance to ST-02 2.65 -> 2.51 mm. | Run FeatureWorks again on both covers. If a fillet still fails, delete that face set and continue. |
| F-12 | Mounting holes deepened to 4.5 mm (ST-02, ST-03) | Vendor model draws the 8 M2 mounting holes 1.6 (front) / 3.0 (back) deep - cosmetic. Waveshare supplies 2x6 self-tapping screws for them, a community holder (1.5 mm plates) puts them 4.5 deep, Feetech's 2.0 brackets 4.0 deep. Modelled 4.5 deep, dia 1.6. | Measure one hole on a real servo (thin drill bit or wire, mark, measure) and send me the depth. |

## Per-part notes (from the part scripts)

### ST-01_MIDDLE_CASE

```
ST-01 MIDDLE_CASE - black middle housing (vendor body ZK_122, ST3215.step #0).

Origin: world frame (lib/geom.py: vendor X + 25.5; output axis = world Y).
Coordinates below are VENDOR coordinates (converted with V()), so they copy from the STEP.

Build (FeatureWorks order):
  1. base extrude, drafted: sharp polygon at Y -14.00 (bottom), up 12.80 to Y -1.20, 0.5013 deg draft
  2. fillet the 6 vertical edges R2.0 (vendor: draft-then-fillet, tilted R2 cylinders)
  3. boss extrude: bottom spigot rim Y -14.00 -> -15.10 (outline = base outline offset 0.75 in)
  4. cut extrudes: rim pockets P1 (main + motor arc), P2, P3 (corner webs), 1.10 deep
  5. screw holes dia 2.2 through (clearance for the M2 case screws ST-13), 4x
  6. cut: top recess for the SG spigot (line-to-line), Y -1.20 -> -2.20   (flag F-01)
  (vendor locating pip dia 1.0 x 0.30 on the pocket floor not modelled: F-01b)

STATED (Waveshare): 45.22 x 24.72 body outline (bottom edge of the drafted body).
MEASURED (vendor ZK, sections at Y -1.21 / -13.99 / -14.5):
  body Y -14.00..-1.20; bottom outline X -35.612..9.612, Z +-12.362; top X -35.500..9.500, Z +-12.250
  (0.112 per side over 12.80 -> draft 0.5013 deg); right corners R2.0; left corners: 45 deg chamfer
  between two R2.0 arcs (arc centres (-32.118, +-10.362), (-33.612, +-8.868) at the bottom)
  rim Y -15.10..-14.00: outer X -34.862..8.862, Z +-11.612, corner arcs R1.25 (same centres), not drafted
  rim inner: X -34.00 wall; Z +-10.75 walls; bosses R1.90 at (-32.6, +-9.35) and (7.25, +-10.0);
  ribs X -3.25..-2.25; motor arcs R8.525 and R9.65 about (0.0, -1.25); straight X 8.00 segments
  holes dia 2.20 at (-32.6, +-9.35), (7.25, +-10.0) (vendor: 1.1 deep in the rim only)
  pip dia 1.00, Y -14.00..-14.30, R0.10 round, at (-6.90, 6.60)
CHECK: top face Y -1.20, rim and pocket floors Y -14.00 (12.80 down), spigot tip Y -15.10 (13.90 down).
DEVIATIONS: F-01b vendor pip (dia 1.0 x 0.30, R0.10 round, at (-6.90, 6.60)) left out: no function, and
            its sliver faces sat on the pocket floor that FeatureWorks re-derived 0.10 high (30 Dec 2026);
            F-01 top recess for the SG spigot (vendor parts overlap 1006.9 mm3);
            F-02 screw holes made through (vendor: blind 1.1 in the rim, top face solid).
```

### ST-02_TOP_COVER

```
ST-02 TOP_COVER - output-side cover (vendor body SG-ZIJI_15, ST3215.step #1).

Origin: world frame (lib/geom.py). Numbers below are VENDOR coordinates (lib.case converts).
The output (drive) horn ST-04 sits above the left zone; the M2 case screws enter from this face.

SIMPLIFIED FOR FEATUREWORKS (F-11, 28 Dec 2026). The first rebuild copied the vendor's moulding
detail (0.8 deg draft, 22.5 / 21.8 / 15 / 5 deg walls, R0.25 rounds on drafted edges) and
FeatureWorks left the body "Imported". Every face is now a plane on the axes, a cylinder on the
Y axis, or one short fillet chain. Kept exactly: mating face and spigot, levels 4.90 / 6.40 / 7.50,
mounting holes, case-screw holes and seats, corner screw steps, horn axis.

Build (FeatureWorks order):
  1  base extrude Y -1.10 -> 4.90: case outline (X -35.5..9.5, Z +-12.25, 45 deg left chamfers),
     R2.0 corners drawn in the sketch (no draft)
  2  boss: spigot Y -2.20..-1.10 (lib.case.sg_spigot_outline)
  3  boss: rails Y 4.90 -> 6.40, X -19.75..8.79, Z +-11.55, R1.4 right corners in the sketch
  4  boss: plateau Y 6.40 -> 7.50, X -19.75..8.79, Z +-7.00
  5  cut: dia 22.4 about the horn axis, Y 4.90 up (rail / plateau left ends)
  6  cut: right corner steps down to Y 4.90 (walls X 5.35 / Z +-8.10, inner arc R1.9 about the screw)
  7  boss: dia 3.5 bulges around the 4 mounting holes, Y 4.90..6.40
  8  holes: 4 x dia 1.6 mounting holes, 4.5 deep from Y 6.40 (F-12), 0.2x45 lead-in chamfer
  9  cuts 0.10 deep in the left zone: horn recess dia 10.5, case-screw seats dia 3.5
  10 holes: dia 2.2 case-screw clearance through (F-02); dia 2.2 x 0.1 recess at the right seats
  11 fillet R0.25 around the plateau top (the only fillet feature)
STATED (Waveshare): mounting holes M2 at X -17.2 / 3.5 (18.41 / 20.7 / 6.11 from the ends), Z +-10.25
  (20.5) -> matches vendor exactly; horn dia 19.2 above the horn recess.
SIMPLIFIED (vendor value -> now): draft 0.8 deg -> none (outline is the mating-face outline, so the
  sides stand up to 0.08 proud of the vendor's at Y 4.90); rail outer slopes 22.5 deg -> vertical at
  their top edge (Z 11.55, X 8.79); plateau walls 5 deg -> vertical at Z 7.00; rail left ends 21.8 deg
  -> X -19.75; conical wall about the horn (R 10.80..11.21) -> cylinder R 11.20; R0.25 / R0.2 rounds
  on the outer, rail and plateau-side edges, label recess, tick marks and screw-seat sliver -> removed.
  Within the MK-01 cutter envelope (case + 0.2, plateau groove +0.3).
DEVIATIONS: F-02 screw clearance holes through; F-06 sealed internal voids of the vendor body filled;
  F-11 simplification above; F-12 mounting holes 4.5 deep.
```

### ST-03_BOTTOM_COVER

```
ST-03 BOTTOM_COVER - connector-side cover (vendor body XG-ZIJI_16, ST3215.step #2).

Origin: world frame (lib/geom.py). Numbers are VENDOR coordinates (lib.case converts).
Outer face toward -Y: idler boss (ST-05 turns on it), connector bay, window shell, 4 x M2 mounting holes.

SIMPLIFIED FOR FEATUREWORKS (F-11, 28 Dec 2026). The first rebuild copied the vendor's moulding
detail (0.8 deg draft, 22.5 / 21.8 / 15 / 10 / 5 deg walls, R0.25 rounds on drafted edges, hollow
interior) and FeatureWorks left the body "Imported". Every face is now a plane on the axes, one
sloped plane (shell left face), a cylinder or cone on the Y axis, or one short fillet chain.
Kept exactly: mating face and rim recess, levels -24.10 / -25.60 / -27.50, mounting holes,
case-screw holes, idler boss and its M3 hole, connector housing seat, cable bay, shell left face.

Build (FeatureWorks order):
  1  base extrude Y -14.10 -> -24.10: case outline (X -35.612..9.612, Z +-12.362, 45 deg left
     chamfers), R2.0 corners drawn in the sketch (no draft)
  2  boss: rails Y -24.10 -> -25.60, X -19.75..8.85, Z +-11.60, R1.4 right corners in the sketch
  3  cut: dia 22.6 about the idler axis, Y -24.10 down (rail left ends)
  4  cut: notch X < -13.95, |Z| < 6.5 in the rails
  5  boss: window shell Y -25.60 -> -27.50: X up to 4.19, Z +-9.23, left face sloped 38.7 deg
     (-0.625x - 0.781y = 25.097)
  6  boss: dia 3.5 bulges around the mounting holes, Y -24.10 -> -25.60
  7  revolve: idler boss dia 10 x 0.2 + dia 6.0 to Y -28.20, 0.25x45 end chamfer
  8  cut: connector bay and housing seat in one, X -13.95..-9.05, Z -9.84..9.90, Y -25.70 -> -16.60
  9  cut: wire notch at the left end, X < -31.0, |Z| <= 1, Y -24.10 -> -23.30
  10 holes: 4 x M2 mounting dia 1.6, 4.5 deep from Y -25.60 (F-12), 0.2x45 lead-in; idler M3 hole at
     nominal dia 3.0 (F-05) Y -28.20 -> -22.80; case-screw holes M2 at nominal dia 2.0 (F-02)
  11 cut: recess for the ZK spigot rim, Y -14.10 -> -15.10 (F-01)
  12 fillet R0.2 around the shell bottom (the only fillet feature)
STATED (Waveshare back view): M2 holes at 18.41 from the left end and 24.45 apart (X -17.2 / 7.25),
  Z +-10.25 (20.5); 24.72 / 45.22 outline; 37.25 over the horns (with the idler boss end at -28.2).
SIMPLIFIED (vendor value -> now): draft 0.8 deg -> none (outline is the mating-face outline, up to
  0.14 proud of the vendor's at Y -24.10); rail slopes 22.5 deg -> vertical at their outer-face edge
  (Z 11.60, X 8.85); rail left ends 21.8 deg -> X -19.75; conical wall about the idler (R 10.89..11.29)
  -> cylinder R 11.30; shell sides / right end 10 deg -> vertical at their top edge (Z 9.23, X 4.19);
  hollow interior (channel, window cavity, screw bosses, bay corner blocks) filled; bay entrance
  flares removed; bay widened to the housing seat (X -13.85..-9.25 / Z +-9.5 -> X -13.95..-9.05 /
  Z -9.84..9.90) so bay and seat are one cut; stepped wire notch -> its outer step only; window
  recess, tick marks, R0.25 / R0.2 rounds on the outer and rail edges -> removed.
  Within the MK-01 cutter envelope (case + 0.2, shell groove +0.3).
DEVIATIONS: F-01 rim recess; F-02 screw holes; F-05 M3 hole at nominal; F-06 voids filled;
            F-08 connector housing seat; F-11 simplification above; F-12 mounting holes 4.5 deep.
```

### ST-04_DRIVE_HORN

```
ST-04 DRIVE_HORN - aluminium output horn (vendor body 金属舵盘(驱动), ST3215.step #6).

Origin: world frame (lib/geom.py) - horn axis = world Y axis; seats on the output shaft ST-06.
Build: base revolve (hub + disc + smooth dia 6.0 bore + bores, chamfers in the profile)
-> 4 x cut holes on PCD 14.
SIMPLIFIED (user request, F-03): the vendor 25-tooth internal spline is replaced by a smooth
dia 6.00 bore, line-to-line with the dia 6.00 shaft ST-06, for easy concentric mates and motion
studies. Mate in SolidWorks: concentric (bore / shaft) + coincident (web underside Y 8.10 / shaft top).

STATED (Waveshare ST3215 size drawing): disc dia 19.2; hole PCD 14 (4 holes).
MEASURED (vendor STEP, faces/sections):
  disc dia 19.20, Y 7.10..9.60 (2.50 thick), 0.2x45 chamfer both edges
  hub dia 10.60, Y 5.10..7.10, 0.2x45 chamfer at the bottom edge
  (vendor, not modelled) internal spline 25 teeth Y 5.60..7.30: tip arcs R2.600 (+-2.0356 deg), straight flanks,
  root chords R3.025 at +-6.2316..8.1684 deg, tooth 0 centred on +Z; entry chamfer
  R3.10@Y5.10 -> R2.60@Y5.60 (45 deg)
  relief bore dia 6.20, Y 7.30..8.10; screw hole dia 3.20, Y 8.10..9.60 (M3 clearance)
  4 x M3 tapped holes through the disc on PCD 14.00 at 0/90/180/270 deg (+-X, +-Z): vendor draws
    the 2.5 tap drill; drawn at nominal 3.0 so the supplied M3x6 screws fit line-to-line (flag F-05)
```

### ST-05_IDLER_HORN

```
ST-05 IDLER_HORN - aluminium idler disc on the connector side (vendor body 金属舵盘(从动), #7).

Origin: world frame - axis = world Y axis; turns on the XG idler boss, retained by ST-12.
Build: base revolve (disc + hub + bore with chamfers) -> 4 x cut holes on PCD 14.

STATED (Waveshare): disc dia 19.2, PCD 14, 37.25 over both horn faces (with ST-04).
MEASURED (vendor STEP):
  disc dia 19.20, Y -27.65..-25.45 (2.20 thick), 0.2x45 chamfer both edges
  hub dia 8.92, Y -25.45..-24.30 (toward the case)
  bore dia 6.05 through (Y -27.35..-24.30), 0.3x45 chamfer at the outer face (R3.325 @ -27.65)
  4 x M3 tapped holes on PCD 14 at 0/90/180/270 deg, drawn at nominal 3.0 (vendor 2.5 tap drill, F-05)
  Check: drive horn top 9.60 - idler outer face -27.65 = 37.25 = STATED.
```

### ST-06_OUTPUT_SHAFT

```
ST-06 OUTPUT_SHAFT - visible top of the output shaft (vendor body GE_27, #5, above the cover).

Origin: world frame - axis = world Y axis.
Scope: only the part of the output gear shaft above the top cover's horn recess (Y >= 4.80)
is modelled (gear train out of scope). It sits on the SG recess floor at Y 4.80.
Build: base revolve (smooth dia 6.00 cylinder with bottom and top chamfers in the profile)
-> tapped hole M3 (drawn at nominal 3.0, thread cosmetic) -> 0.5x45 countersink.
SIMPLIFIED (user request, F-03): the vendor 25-tooth male spline is replaced by a smooth dia 6.00
cylinder (= vendor spline tip dia), line-to-line in the dia 6.00 bore of ST-04: one concentric
mate, horn free to rotate - suited to motion studies.

MEASURED (vendor GE_27):
  spline Y 4.70..8.10 (top face 8.10 touches the horn web underside), 25 teeth,
  tip dia 6.00; bottom chamfer cone R2.70@4.70 -> R3.00@5.00; top chamfer cone R3.00@7.60 -> R2.50@8.10
  tapped hole: minor dia 2.50 (cosmetic helix in the vendor model), countersink dia 4.0 @ 8.10, 45 deg
  Tapped hole drawn at nominal 3.0 so the M3 screw ST-11 fits line-to-line (flag F-05).
```

### ST-07_CONNECTOR_HOUSING

```
ST-07 CONNECTOR_HOUSING - 3-pin wire-to-board header (x2 in the assembly), white PA.

Origin: world frame; numbers are VENDOR coordinates (lib.geom.V). Mouth faces -Y (cable side), flush
with the bottom-cover bay ceiling Y -22.60. This part is housing #1 (Z -9.84..0); housing #2 is the
same part moved +9.90 in Z (remodel STS3215_c.step places them so).

Build (FeatureWorks order):
  1  base extrude: 4.90 x 9.84 rectangle with a 1.5 x 45 polarising chamfer, Y -22.60 -> -16.60
  2  cut: mouth cavity 3.56 x 8.50, 4.0 deep, inner polarising chamfers 1.108 x 45 and 1.0 x 45, 2 key ribs
     (0.43 high, 0.70 base) on the -X wall at Z -3.6 / -6.0
  3  cut: 0.3 x 45 lead-ins on the two X walls at the mouth
  4  cut: lock windows through both Z walls (X 1.50 wide, from 1.0 above the mouth to the top;
     X 1.10 wide open to the mouth)
  5  cut: top step 0.67 x 1.0 on the +X side
  6  holes: 3 x dia 0.70 pin holes through the floor (pitch 2.40), line-to-line with ST-08
STATED: none (Waveshare shows two 3-pin ports at the cable end).
MEASURED (remodel STS3215_c.step body 3 'Spox Molex 3pin v1', remodel frame = vendor + (25.5, 9.6, 0)):
  envelope X 11.55..16.45, Y -12..-6, Z -9.84..0; walls 0.67; cavity X 12.22..15.78, Z -0.67..-9.17,
  depth 4.0; pin holes dia 0.67 at X 13.40, Z -2.4/-4.8/-7.2.
DEVIATIONS: F-08 housing moved 1.0 toward -Y vs the remodel so the mouth is flush with the vendor bay
  ceiling (remodel mouth sat 1.0 inside solid cover material); pin holes dia 0.70 (remodel 0.67) so the
  dia 0.70 pins fit line-to-line.
```

### ST-08_CONNECTOR_PIN

```
ST-08 CONNECTOR_PIN - header contact pin, dia 0.70 (x6 in the assembly), brass/tin.

Origin: world frame, vendor coordinates; this part is pin #1 of housing #1 (X -12.10, Z -2.40).
Build: revolve (dia 0.70 shank, 0.15 x 45 chamfer at the mating tip).
Span Y -21.80 (tip, 0.80 above the mouth, as in the remodel: tip at remodel Y -11.2) to Y -16.60
(flush with the housing top).
MEASURED (remodel 'Spox Molex 3pin v002'): dia 0.70, Y -11.20..-2.50 (remodel), rounded ends.
DEVIATIONS: F-08 pin cut flush with the housing top: the remodel runs it 8.7 mm on into the case body,
  which is solid in the vendor model (no PCB modelled).
```

### ST-11_SCREW_M3x4_PAN

```
ST-11 SCREW_M3x4_PAN - drive-horn retaining screw, cross-recessed pan head (ISO 7045 type).

Origin: world frame; axis = world Y; head bearing face on the horn top face Y 9.60.
Simplified fastener: thread cosmetic (shank at nominal 3.0), cross recess as two slots.
SOURCE: STS3215_c.step body "M3x4-Vis" (remodel): d 3.0, L 4.0, head dia 5.60, k 2.35.
Placement: bearing Y 9.60 (horn top), shank Y 5.60..9.60 through the horn's dia 3.2 hole into the
M3 hole of ST-06 (Y 4.80..8.10).
```

### ST-12_SCREW_M3x4_FLANGE

```
ST-12 SCREW_M3x4_FLANGE - idler retaining screw, cross-recessed pan head with washer face.

Origin: world frame; axis = world Y, head toward -Y; bearing face on the XG idler boss end Y -28.20.
SOURCE: STS3215_c.step body "M3x4-Vis001" (remodel): d 3.0, L 4.0, washer face dia 7.50 x 0.70,
head height 2.29 overall. The dome under the washer face is simplified to a dia 5.6 pan (flag F-07).
Placement: bearing Y -28.20, shank Y -28.20..-24.20 into the XG boss; washer face (dia 7.5) retains
the idler horn (bore 6.05) with 0.55 axial play (horn outer face -27.65) - as in the vendor/remodel.
```

### ST-13_SCREW_M2x25_PAN

```
ST-13 SCREW_M2x25_PAN - case screw, cross-recessed pan head JIS B1111 (x4 in the assembly).

Origin: world frame; axis = world Y, head toward +Y. This part is instance #1 at vendor (7.25, -10.0),
bearing on the top-cover corner pocket floor Y 4.90. Threads cosmetic: shank at nominal dia 2.0.
Instances (vendor x, z, bearing Y): (7.25, -10.0, 4.90), (7.25, 10.0, 4.90),
  (-32.6, -9.35, 4.80), (-32.6, 9.35, 4.80)   (left heads sit in the dia 3.5 x 0.1 seats).
Path: dia 2.2 clearance through ST-02 and ST-01, tapped dia 2.0 hole in ST-03 (top Y -14.10,
  bottom Y -21.60); tips at Y -20.10 (right) / -20.20 (left) -> 6.0 mm thread engagement in ST-03.
STATED: none (Waveshare shows the 4 heads on the horn side).
MEASURED: vendor seats dia 3.5 (left) / R1.9 corner pockets (right) -> head dia 3.5 (JIS M2 pan:
  dk 3.5, k 1.3). Remodel STS3215_c uses M2x4 / M2x6 with dia 4.0 heads that only reach the middle case.
DEVIATIONS: F-09 length 25 and head dia 3.5 chosen (not in any source) - see the log.
```

