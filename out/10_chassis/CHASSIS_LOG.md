# Chassis log: frame, electronics, battery, covers and the four-leg robot (P3-4)

1 January 2027, branch `chassis-build`, brief `docs/tasks/chassis_brief.md`. Everything is rebuilt and checked by `python cad/chassis/build_chassis.py -j 4` (about 6.5 minutes);
the results are in `checks/*.json`. Numbers come from `cad/chassis/robot_interface.py`. Robot frame: origin on the centreline at roll-axis height, midway between the roll disc faces;
X forward, Y up, Z to the robot's right.

**Result: every check of brief section 7 passes except one. The rear legs still fail the ±20° roll check at inboard roll (flag C1).** With RM-01 they take 9° inboard. Eric asked for a relief
(1 January 2027), so the robot is now built with **RM-01B, which gives 14°** (section 7). RM-01 itself, the legs, hubs, kits and servos are unchanged; `ROLL_MOUNT` in `robot_interface.py` switches back.

## 1. Check results `[model]`

| Brief | Check | Result |
|---|---|---|
| 7.1 | Parts: 5 frame, 4 mounts, 6 covers, 18 placeholders, the pack, fasteners | all pass: one valid solid, AP214, name, colour; printed parts also analytic faces only and inside 180 mm |
| 7.2 | Rear hub turned: clear of both kits, bearing on the journal, boss on the disc | 0 interferences, line-to-line, both sides |
| 7.2 | Rear limbs: static and 60-pose sweep | 0 interferences, both sides |
| 7.2 | **Rear limbs: roll ±20° against RM-01** | **FAIL at 20° inboard, both sides (C1).** Clear to 14° with RM-01B, first contact at 15.5°; 1.77 mm at 20° outboard |
| extra | Front limbs: roll ±20° against RM-01B | 0 interferences, nearest 0.989 mm, as with RM-01 (O9) |
| 7.3 | Whole robot, start pose | 902 bodies, 2067 close pairs, 0 interferences; 369 designed contacts in 130 kinds, all listed in `checks/static.json` |
| 7.4 | Sweep, 60 poses, 4 limbs, against 228 chassis bodies | 0 interferences; no leg body within 10 mm of the chassis at roll 0 |
| 7.5 | Roll ±20° in 5° steps, 4 limbs, hub side, cable zones and leg | 0 interferences; nearest 2.000 mm |
| 7.6 | Mass, centre of mass | 3629 g; +5.64 mm ahead of the hips' midpoint, 0.39 mm to the left |
| 7.7 | Crawl, 4.5 kg, ±25 mm sway, touchdown 67.5 | margin 16.4 mm; servos inside 24 / 10 kgf·cm |
| 7.8 | Ground clearance, start pose | 173.6 mm |
| extra | LiDAR plane | 19.6 mm above everything modelled, 8.8 mm above the reserves |
| extra | Front leg against rear leg, same side, every pair of the 40 gait poses, equal roll 0, 9 and 20° inboard | at least 15.4 mm apart (stage `legs`) |
| extra | Positive control: bodies that cut a hub or foot by 1 mm | caught by static, sweep and roll |

Nearest pairs in the roll check, the same on all four limbs:

| Pair | Distance |
|---|---|
| hub end face to CH-03 bulkhead, to CV-01 end wall and to the tips of the lower cover screws | 2.000 (by design, constant at every angle) |
| rear hubs to the battery pack | 2.400 |
| servo cable keep-out to the CH-02 top rail | 2.809 |

The 2.000 gaps meet the brief exactly, so they hold no allowance for print error or play.

## 2. Masses `[model]`, solid PLA

| Group | Mass | Blueprint §5.6 (rev4) |
|---|---|---|
| 4 limbs: hub, 2 kitted servos, leg (416.1 g each) | 1664 g | 1510 g |
| 2 roll servo assemblies with RM-01B (227.0 g each) | 454 g | chassis with four roll servos: 547 g |
| Frame, with mounts CH-11 to CH-14 and fasteners | 486 g | in the row above |
| Electronics | 408 g | 1000 g with the battery |
| Battery | 376 g | in the row above |
| Covers, with fasteners | 240 g | in the 1440 g left |
| **Total** | **3629 g** | 3060 g |
| **Left of 4.5 kg** for hose, nozzle, valve, wiring and what is not modelled | **871 g** | 1440 g |

The seven reserves `[assumed]` add 328 g: 3957 g, 543 g left for hose, valve and wiring.

**Centre of mass** (start pose): X −8.11, Y −13.20, Z −0.39, 217.8 mm above the ground.

| State | Ahead of the hips' midpoint (X −13.75) | To the right |
|---|---|---|
| As modelled | **+5.64** | −0.39 |
| With the nozzle allowance alone (150 g) | **+11.62** | −0.37 |
| With all reserves | +4.94 | +0.04 |

From X 0, the middle between the roll discs, it is −8.11. Gate P3-4 is 10 mm; Eric decides it. The nozzle alone would break it; the pump and strain relief behind bring it back.

## 3. Crawl `[model]`

`python scripts/crawl_stability.py --sway 25 --hip-front=107.80 --hip-rear=-107.80 --com-x=5.64 --com-y=-0.39 --mass 4.5`. Peak / rms in kgf·cm; limits 24 / 10.

| Case | Margin, mm | Foot load, kgf | Servo 1 | Servo 2 | Roll |
|---|---|---|---|---|---|
| Decided touchdown 67.5, 4.5 kg | 16.4 | 2.44 | 10.1 / 5.2 | 10.1 / 5.4 | 10.8 / 5.6 |
| Touchdown 67.5, 3.63 kg as modelled | 16.4 | 1.97 | 8.2 / 4.2 | 8.1 / 4.3 | 8.7 / 4.5 |
| **Touchdown 63.1, which centres the footprint**, 4.5 kg | **19.6** | 2.36 | 10.5 / 5.6 | 9.5 / 5.1 | 10.8 / 5.5 |
| Touchdown 63.1, 3.63 kg | 19.6 | 1.90 | 8.5 / 4.5 | 7.7 / 4.1 | 8.7 / 4.5 |
| With the reserves, 3.96 kg, touchdown 67.5 | 16.2 | 2.15 | 8.9 / 4.5 | 8.9 / 4.7 | 9.5 / 4.9 |
| No sway, touchdown 67.5, 4.5 kg | **−0.8 (tips)** | 2.27 | 13.8 / 6.3 | 10.1 / 5.9 | 9.3 / 6.0 |

Assumptions: level ground, ideal unlimited ±25 mm sway, minimum-norm load sharing between the feet, no leg mass, inertia, side force or hose drag.
The touchdown that centres the footprint is 57.5 mm plus the centre of mass's offset ahead of the hips' midpoint. Fix it once the nozzle and hose masses are known.

## 4. Frame (CH-01 to CH-05)

Code: `cad/chassis/ch01_...` to `ch05_...`, `frame.py` (places, joints, fasteners), `frame_common.py` (sketch helpers), `frame_load.py` (load hand check). Every number comes from `robot_interface.py`, section 3. Every layout number there is `[Default]`. All parts are `pla_red`. Overview picture: `renders/CH_FRAME.png`.

### Parts

| Part | Qty | Solid PLA mass each `[model]` | Size (mm) | Job | rev4 counterpart |
|---|---|---|---|---|---|
| CH-01 BOTTOM_HALF | 2 | 43.8 g | 158.45 × 9.75 × 100 | lower deck round the battery opening, bottom rail, end block | half of `bottomCover` + `BottomShoulder` |
| CH-02 TOP_HALF | 2 | 52.3 g | 158.45 × 18 × 100 | electronics deck, core ribs, top rail, end block | half of `topCover` + `TopShoulder` |
| CH-03 BULKHEAD | 2 | 50.2 g | 6 × 109.75 × 128 | outer shoulder plate with both 625 seats | `Outer_Shoulder-13` |
| CH-04 BATTERY_TRAY | 1 | 33.8 g | 162 × 12.45 × 75 | battery floor and bottom hatch | none |
| CH-05 LIDAR_STAND | 1 | 25.5 g | 64 × 46.25 × 98 | LiDAR roof, top cover support | none |
| Screws and nuts | 44 + 44 | 50 g in all (steel 7.85 `[assumed]`) | | | |
| **Frame total** | | **401.8 g** | | |  |

Front and rear use the same CH-01, CH-02 and CH-03, turned 180° about the vertical axis.

### Stated, measured and chosen values

| Part | Stated (brief, interface) | Measured in the CAD | Chosen `[Default]` |
|---|---|---|---|
| CH-01 | on the RM-01 bottom tabs, Y −48.25; tab holes (±50, ±38); nothing above Y −43.00 | RM-01 tube underside −41.01, flange underside −45.81; rolled hub −40.90 | plate 4.5 thick; opening 154 × 54; ribs 2.5 wide at \|Z\| 27 to 29.5; X bracing in the rail |
| CH-02 | on the top tabs, Y 16.75; M3x8 = plate 4.0 + 4.0 in the tab (4.5 at most) | RM-01 flange tops at Y 18.25, X 60 to 69, so the deck steps in to \|Z\| 32 there; rolled cable keep-out reaches \|Z\| 15.5 | deck 4.0 thick; core ribs 3 × 10 at \|Z\| 29 to 32; top rail 25 wide, 18 deep, open below for cables; cable passage through the end block |
| CH-03 | seat Ø16.0 line-to-line, axes Z ±53; 2.0 clear of the hub end face (X 140.45) | bearing X 141.45 to 146.45 | 6.0 thick, X 142.45 to 148.45; seat holds 4.0 of the 5.0 ring; lip Ø13.0 × 2.0 (SKF Da max 14.0 `[datasheet]`); eyes R11 |
| CH-04 | bay at least 141 × 49 × 41; pack 138.5 × 46.9 × 38.8 `[datasheet, retailer]` | rolled rear hub starts at X −75.15 | pack centre X −3.5 (2.40 to the rolled hub); plate 3.0; walls 2.0; two 20 mm straps; 8 bolts |
| CH-05 | RPLIDAR C1, 4 × M2.5 on 43 × 43, at most 4.0 deep (source in section 5) | | centre X −24, roof top Y 67; legs 8 × 4; counterbores Ø5.4 × 1.5 so an M2.5x6 enters 3.5 |

Battery access: **bottom hatch**. Undo 8 M3 from below and the tray comes down with the pack strapped to it. The electronics stay in place. The tray also fits turned round; the pack is then 3.5 forward of centre instead of 3.5 behind.

### Joints

| Joint | Fasteners | Why it is split there |
|---|---|---|
| CH-01 to CH-01 and CH-02 to CH-02 at X 0 | 4 M3x10 each, lap 16 long | the whole deck with its rails is 285 long, over the 180 limit. At X 0 RM-01 bridges the joint, so it carries little. One part serves both ends |
| CH-01, CH-02 to RM-01 | 4 M3x10 below, 4 M3x8 above | the RM-01 tabs, as the brief asks |
| CH-01, CH-02 to CH-03 | 4 + 4 M3x12 per end | the bulkhead must slide on over the bearings after the hubs are bolted to the roll discs |
| CH-04 to CH-01 | 8 M3x8 from below | battery hatch |
| CH-05 to CH-02 | 4 M3x8 | stand and deck do not print in one piece without large supports; opens the electronics |

All nuts are captive ISO 4032 M3. Nothing is tapped into PLA. Each half-and-half lap has 4 screws, one row per side.

### Load path and hand check `[model]`

Foot → hub → 625 bearing → bulkhead eye → struts to the top and bottom joints → top rail (carries most of the shear) and bottom rail (carries most of the twist) → core ribs → RM-01 tabs.

| Step | Value |
|---|---|
| Load | 2.36 kgf on one foot × 2 (dynamic `[assumed]`) = 46.3 N |
| Bearing share, foot at its far end | 1.25 front (touchdown), 1.35 rear (end of stance); 62.5 N used |
| Bulkhead, upper strut alone | 6.1 MPa |
| Top rail / bottom rail | 7.5 MPa / 4.6 MPa |
| Bearing moves | 0.27 mm (0.10 bulkhead, 0.13 rails, 0.03 twist) |

Assumptions: vertical load only; one leg loaded at that end; hub simply supported on disc and bearing; rails fixed at the core; PLA E 3.5 GPa and strength 50 MPa `[assumed]`, solid, no layer or hole effects. Side force, hose pull and the deck between the rail and the RM-01 tabs are **not** covered. FEA (P7) decides.

### Checks

- Parts: one valid solid each, AP214, named, coloured, only planes, cylinders and cones, inside 180 mm.
- Least wall between opposing faces, sampled over every part: 2.00 mm.
- Static, whole robot with frame and electronics, before the covers: 842 bodies, 0 interferences (902 with the covers, section 1).

| Nearest to the frame, roll ±20° (same on all four limbs) | Distance |
|---|---|
| hub end face to CH-03 | 2.000 (by design, the same at every angle) |
| servo cable keep-out to CH-02 top rail | 2.809 |
| hub to CH-02 | 3.150 |
| ear nut to CH-03 | 6.056 |

In the 60-pose sweep at roll 0 no leg body comes within 10 mm of CH-01 to CH-05.

### Print notes

| Part | On the bed | Supports |
|---|---|---|
| CH-01 | underside | under the lap tongue (15.9 long, 4.5 above the bed) |
| CH-02 | top face (upside down) | under the lap tongue (15.9 long, 4.0 above the bed) |
| CH-03 | outer face | none |
| CH-04 | underside | none |
| CH-05 | roof top (upside down) | under the four feet, 42 above the bed |

## 5. Electronics, battery and their mounts

Code: `cad/chassis/el_parts.py`, `bt01_battery.py`, `electronics.py` (layout), `ch11` to `ch14`. All positions are robot frame, mm, [Default].

### Placeholders

Most makers' sites were blocked in the cloud session, so sizes marked S were read from **search results, pages not opened**. P = page read. Confirm each against the real part before printing (P10).

| PN | Item | Size, mm | Mass, g | Tag | Source |
|---|---|---|---|---|---|
| EL-01 | Raspberry Pi 5 + Active Cooler + AI HAT+ | Pi 85 × 56 × 17; cooler 63.5 × 42.5 × 13.7; HAT 65 × 56.5 × 5.5 on 16 mm spacers; stack 87.5 × 56.5 × 23.1 | 53 + 30 + 34 = 117 | [datasheet] shops, S | community.element14.com (Pi 5 drawings), conrad.com 3369842 (mass); sharvielectronics.com; newegg.com 3D0-002E-000Z3, waveshare.com/raspberry-pi-ai-hat-plus.htm. Raspberry Pi publishes no masses |
| EL-02 | ESP32-S3-DevKitC-1 | 62.74 × 25.4 × 17 | 12 | plan [datasheet] S; height, mass [assumed] | dl.espressif.com PCB_ESP32-S3-DevKitC-1_V1_20210312CB.pdf |
| EL-03 | Waveshare Bus Servo Adapter (A) | 42 × 33 × 15.5 | 16 | plan, holes dia 2.5 [datasheet] P; mass S; height [assumed] | docs.waveshare.com/Bus_Servo_Adapter_A |
| EL-04 ×2 | Buck 5 V 5 A, 6 to 38 V in | 20.3 × 17.8 × 8.9 | 3.0 each | [datasheet] S; the model itself is an example, the bill names none | pololu.com/product/2851/specs (D24V50F5) |
| EL-05 | BNO085 breakout | 25.6 × 22.7 × 4.6 | 2.5 | [datasheet] S | adafruit.com/products/4754 |
| EL-06 | MLX90640 breakout, 55° lens | 25.7 × 17.7 × 16.0 | 3.5 | [datasheet] S; field of view P | adafruit.com/product/4407; Adafruit guide (core-electronics.com.au copy) |
| EL-07 | Pi Camera Module 3 | 25 × 24 × 11.5 | 4 | [datasheet] S | elektor.com; product brief (66° × 41°) |
| EL-08 | US-100 | 45 × 20 × 15 | 9 | [datasheet] S | core-electronics.com.au ADA4019; forum.digikey.com 44562 (depth) |
| EL-09 | MAX31856 breakout | 25 × 22 × 3, + terminal 10 [assumed] | 3.5 | [datasheet] S | adafruit.com/products/3263 |
| EL-10 | ZE07-CO | 25.4 × 22.4 × 18.3 | 10 [assumed] | [datasheet] S | winsen-sensor.com/product/ze07-co.html |
| EL-11 | INA226 module | 31 × 24 × 12 | 4 | [assumed], 20 % over Adafruit's INA228 board | core-electronics.com.au ADA5832 |
| EL-12 | Voltage sensor | 30 × 21 × 12 | 12.4 (gross) | [datasheet] S | core-electronics.com.au DFR0051; tme.eu |
| EL-13 | Bulk capacitor, 2200 µF 25 V | dia 16 × 20 | 8 [assumed] | [datasheet] S; the value is an example | uk.rs-online.com 1084768 |
| EL-14 | Fuse holder | 26.5 × 21.5 × 17 | 15 | [assumed], 20 % over Littelfuse 0FHM0002ZXJ callouts (30 A) | dtsheet.com/doc/1453932 |
| EL-15 | Master switch, rocker 25 A at 12 V DC | bezel 45.97 × 24.51, cut-out 36.83 × 21.08; 36 deep [assumed] | 30 [assumed] | [datasheet] S | littelfuse.com 58312 series |
| EL-16 ×2 | Fan 40 mm | 40 × 40 × 11, holes 32 × 32 | 15 each | [datasheet] S | noctua.at NF-A4x10 5V |
| EL-17 ×2 | XT60 pair, mated | 41 [assumed] × 15.7 × 8.1 | 7.5 each | [datasheet] shop, S | ifuturetech.org XT60H; hobbyking.com |
| EL-18 | RPLIDAR C1 | 55.6 × 55.6 × 41.3; scan plane 29.8 above its base; 4 × M2.5 at 43 × 43, at most 4 deep | 110 | size, mass, depth [datasheet] S; scan plane and hole pattern from two community projects, [assumed] | slamtec.com/en/C1/Spec; Slamtec datasheet v1.1 |
| BT-01 | Gens Ace 5500 3S 60C hard case | 138.5 × 46.9 × 38.8 | 376 (one page of the maker's shop says 379) | [datasheet] S | wheelspinmodels.co.uk; gensace.de; mdron.pl/10360 |

Electronics 407.9 g, battery 376.0 g: **783.9 g** of the 1.0 kg allowance (D-16) [model], before wiring.

### Layout

| Place | What | Where (X; Y; Z) |
|---|---|---|
| Deck bay, on CH-02 | Pi stack, microSD end rear, USB end front | −43..44.5; 26.75..49.85; −41.3..15.3 |
| Deck bay, on CH-14 | voltage sensor, INA226, 2 bucks | −56..57; 28.75..40.75; 16.5..40.5 |
| Deck bay | exhaust fan behind the Pi; intake fan under the cover roof | −71.15..−60.15; 21.25..61.25 and 12..52; 56..67; both Z −32..8 |
| Core bay, on CH-13, over the battery | servo adapter, BNO085, capacitor, MAX31856, ESP32, fuse holder | −65..65; −7..11.5; −28..28 |
| BNO085 | IMU centre (−15.8, −1.7, 0), axes parallel to the robot's | |
| Battery bay | pack centre X −3.5, as far back as the rear hubs allow (2.40 left at 20° roll) | −72.75..65.75; −52.75..−13.95; ±23.45 |
| XT60 (battery) | upright in front of the pack, inside the tray opening | 67.4..75.5; −42..−1; ±7.85 |
| Nose, on CH-11 | camera (Z −14.6) and thermal camera (Z +14.6) side by side, US-100, ZE07-CO | 164..183.2; −28.7..42.6; ±27.4 |
| Tail, on CH-12 | master switch, panel top Y 57; second XT60 pair below it | −180.3..−155.7; up to 64; ±23 |
| On CH-05 | RPLIDAR C1, **scan plane Y 96.8** (327.8 above the ground) | −51.8..3.8; 67..108.3; ±27.8 |

- **Power path:** pack → XT60 → fuse (3 mm above the front of the pack) → master switch at the rear top → bucks and servo adapter. The switch is after the fuse and cuts servo power.
- **Battery out:** tray bolts out from below, the tray drops with the pack, the XT60 follows through the opening. No electronics come off.
- **Cooling:** intake through the cover roof in front of the LiDAR, down to the USB end of the Pi, along the gap between Pi and HAT (16 mm), out through the rear end wall. Air comes from above and behind, not from the fire side.
- **Cameras:** both lean **10° down** [assumed]. The camera (66° × 41°) then sees the floor from about 0.44 m ahead of its lens and 10.5° above level; the thermal camera (55° × 35°) from about 0.50 m, 7.5° above level [model]. The 55° lens was chosen because it matches the camera; the 110° one does not. No part of the front legs is ahead of the lenses (foot and crank reach X 171, lenses at 178 and 182), and the camera's upper ray passes the nozzle zone below.
- **Heat distances** [model]: thermocouple port (182, −38, 0) to the pack 116 mm; nose sensors' foremost face to the pack 117 mm; the MAX31856 sits in the core at X 8, 142 mm behind the sensor panel.

### Plug and cable keep-outs

Named boxes in `electronics.KEEPOUTS` [assumed], 0 bodies inside [model]: Pi USB and Ethernet plugs (26 mm long), ESP32 USB plug, servo bus leads, adapter leads, fuse leads, XT60 pull-out, switch terminals, camera flat cable.

### Reserves (empty, mass allowance only, in `robot_interface.RESERVES`)

| Reserve | Box, mm (X × Y × Z) | Mass, g [assumed] |
|---|---|---|
| Nozzle mount zone, front top | 115 × 19 × 50 | 150 |
| Hose corridor, outside the covers, right | 280 × 18 × 18 | 0 |
| Hose entry and strain relief, rear | 45 × 30 × 24 | 40 |
| Pump, tail under the switch | 40 × 48 × 76 | 120 |
| Battery temperature sensor, on the pack | 12 × 4.5 × 10 | 3 |
| Flame sensor, nose above the cameras | 31.5 × 10 × 36 | 5 |
| AI HAT details, above the HAT | 65 × 6 × 56 | 10 |

All seven are empty [model]. Together 328 g.

### Mount parts

| Part | Mass, g (solid PLA) | Print | Joint |
|---|---|---|---|
| CH-11 SENSOR_BRACKET | 20.2 | on a side face, no support | 4 × M3x8 into nuts in the front bulkhead |
| CH-12 SWITCH_BRACKET | 12.2 | flange down, no support | 2 × M3x8 into nuts in the rear bulkhead |
| CH-13 CORE_PLATE | 26.4 | plate down, no support | 5 × M3x10 from the deck top into nuts in its posts |
| CH-14 POWER_PLATE | 4.6 | top down, no support | 2 × M3x12 from under the deck |

Checks [model]: 23 placeholder and mount parts and their fasteners pass; static 0 interferences; sweep (60 poses + start) 0 and roll ±20° 0 on all four limbs. Nearest to a moving part: rear hub to the pack 2.40; rear hub to the exhaust fan 4.00; hubs to CH-11 and CH-12 8.00.

## 6. Covers CV-01 to CV-06

### Set [model]

| Part | No. | Mass each, solid PLA 1.24 [assumed] | Centre X | Moves the robot's centre of mass (fore-aft) | Print |
|---|---|---|---|---|---|
| CV-01 TOP_COVER | 1 | 64.8 g | -0.6 | +0.1 mm | roof on the bed, no support |
| CV-02 BELLY_PAN | 2 (front = rear turned) | 13.2 g | +-83.6 | 0 | plate on the bed, no support |
| CV-03 NOSE_COVER | 1 | 37.9 g | +173.7 | +1.9 mm | front face on the bed; the four screw ears (last 2.0) need support |
| CV-04 REAR_COVER | 1 | 42.4 g | -179.8 | -2.0 mm | rear face on the bed; the four inner lugs (last 2.0) need support |
| CV-05 ESTOP_SURROUND (red) | 1 | 4.8 g | -168.0 | -0.2 mm | on its rear skirt, no support |
| CV-06 SHOULDER_HOOD | 2 (front = rear turned) | 17.6 g | +-114.5 | 0 | roof on the bed, no support |
| Covers | 8 pieces | **211.6 g** | | -0.1 mm | largest 146.3 x 104.6 x 50.0 |
| Screws and nuts | 26 + 26 | 28.7 g | | | |

Whole robot with covers: section 2.

### Values

- STATED: walls 2.0 (brief 5.4); roof on CH-05 at Y 67.0 (STAND_COVER_BOLTS); nose and tail on BULK_COVER; belly on BELLY_BOLTS; at least 2.0 to all that moves.
- MEASURED (placed bodies): deck edge |Z| 50.0; bracket CH-11 |Z| 30.0, top Y 46.1; sensors end at X 183.2; switch bezel X -180.3..-155.7, |Z| 23.0, rocker top Y 64.0;
  bulkhead head R8 at (49, +-35), heads of the lower bulkhead screws to Y -45.0 and X 150.1; rolled hubs begin at |X| 75.15.
- CHOSEN [Default]:
  - CV-01: 146.3 x 104.6, Y 19..69, plan corners R10; side walls hang 1.75 over the deck edge and locate the lid; LiDAR opening 57.6 square; fan grilles of 3.0 stadiums;
    screws countersunk flush, so the hose corridor (from Y 69) and the 2.0 to the rear hubs stay free.
  - CV-06: roof Y 59..61, |Z| 45.5, sides end at Y 44 (rolled hub 40.90); stands on the bulkhead's top, two tabs outside it share the upper cover screws.
  - CV-03: 67 wide, 103 high, 45 deg shoulders, so all four screws stay outside and can be reached from the front; 3.0 bevel. Camera window 24.0 x 17.4, thermal window 17.4 x 17.4
    **open** (PLA, glass and acrylic block the 8 to 14 um band), two dia 19.0 ultrasonic holes, 4 gas inlet slots, probe port dia 4.0 at (Y -38, Z 0).
  - CV-04: 91 wide, rear wall X -194.5, hose entry dia 18 at (Y 30, Z +33.5) [assumed hose], shelf Y 55..57 on the right as the seat of the strain relief, driver holes dia 7 in the rear wall.
  - CV-05: plate 1.8 round the bezel, guard ring to Y 62.0, rocker 2.0 proud; no screws: lip under the rear edge of CH-12, tongue on the bulkhead under CV-06, which locks it.
  - CV-02: plate Y -56.75..-54.75 on a 2.0 rim, 0.8 round the tray; screw heads flush. The tray's screw heads (Y -57.40) stay the lowest point.
- Why six parts: the shoulder hoods are separate, because in one piece with nose or tail they would print over a wide unsupported step, and one part serves both ends. The belly
  is two because of the 180 limit (284.9 long).

### Fixing and order

1. CV-05: hook the lip under the rear edge of CH-12, swing the tongue down onto the bulkhead.
2. CV-06 rear and front, from above.
3. CV-03 and CV-04 along X: upper 2 x M3x10 each (through the CV-06 tabs), lower 2 x M3x8; 2.0 hex key from the front, through the rear wall at the tail.
4. CV-02 x2 from below, 4 x M3x8 each.
5. CV-01 from above, 4 x M3x8 countersunk. It carries both fans (intake 2, exhaust 4 x M3x16 countersunk). LiDAR unplugged and off or its lead passed through.
Nuts sit in the pockets of CH-01, CH-03 and CH-05. CV-01 alone opens the electronics; the tray comes out with every cover fitted.
Checked [model]: each cover except CV-05, in this order reversed, and the tray with pack and XT60 move 70 mm along a straight path with no interference. CV-05 is hooked on by tilting it; that path was not checked.

### Checks [model]

Besides section 1: the camera (66 × 41°), thermal (55 × 35°) and ultrasonic views (15° cone `[assumed]`, 300 mm) hold no part of a cover; plug keep-outs and reserves hold no cover or cover screw.

## 7. Rear limbs and flag C1

### Rear limbs (brief 3.3, 7.2)  stages rear:RR, rear:LR, rearroll:RR, rearroll:LR [model]

| Check | Right rear | Left rear |
|---|---|---|
| Turned MH-01, BR-01, 4 MH-02 against both kits and each other | 85 close pairs, 0 interferences | the same |
| BR-01 on the turned journal | line-to-line, robot X -146.45..-141.45 | the same |
| Boss face on the rear roll disc | line-to-line at robot X -72.15 | the same |
| Static, reference pose | 155 close pairs, 0 interferences | the same |
| Sweep, 60 poses | 0 interferences, smallest free gap 0.30 | the same |
| Roll +-20 deg, reference pose and gait extremes | **FAIL: 13 interferences, all at inboard roll (C1)** | the same |

Smallest gap to RM-01 and the roll kit per roll angle (blueprint sign, + = foot outboard), both sides equal:

| -20 | -15 | -10 | -5 | 0 | +5 | +10 | +15 | +20 |
|---|---|---|---|---|---|---|---|---|
| overlap | overlap | 0.41 | 3.74 | > 6 | 5.77 | 4.45 | 2.95 | 1.77 |

Every interference is the knee crank LG-01 (or the screw, nut and bearing on its pin A) against RM-01's rear flange and outboard wall,
and at 20 deg also the roll kit (MK-02 ear, its bolt and nut). Worst: gait 32 (foot furthest back, 47.5 behind the hip), 702 mm3 at 20 deg.

### Flag C1: inboard roll of the rear legs  stages c1:RR, c1:LR, c1opt:RR [model]

Cause: on a front leg the crank is at the free end of the hub; on a rear leg, which faces the same way, it is at the RM-01 end.

| | free | 0.5 mm gap | 1.0 mm gap |
|---|---|---|---|
| Whole gait (115 mm, duty 0.8, 240 mm, foot 10 ahead) | 10.53 deg | 9.78 | 9.06 |
| Stand-up poses (worst: 250 below, 67.5 ahead) | 10.41 | 9.69 | 8.94 |

19 of 62 poses take the full 20 deg. The crawl sway of 25 mm inboard needs 6.49 deg and keeps 2.76 mm.
9 deg = 34.6 mm of inboard foot travel at the 240 mm stance.

| Option | Result | Cost |
|---|---|---|
| **A. Limit the rear legs to 9 deg inboard (recommended)** | 1.0 mm gap over the gait (0.94 or so at the one 250 mm stand-up pose: 8.94 deg) | Inboard side steps of the rear feet up to 35 mm; sway keeps 2.5 deg in hand. No part changes |
| B. Relief in RM-01's outboard wall and rear flange, 1.0 mm gap | 12 deg: 270 mm3, 1.6 deep, leaves 1.6 of the 3.24 wall (rule: 2.0). 15 deg: 710 mm3, breaks through the wall. With any relief the kit itself stops the leg at 14.1 deg (1.0 gap), 16.2 deg free | Changes RM-01 (front and rear ends, if it stays symmetric) |
| C. Longer rear boss, hub further back | 22.9 mm for 12 deg, 27.2 mm for 20 deg, 1.0 gap | Hip to hip 238.5 / 242.8; a new hub part; longer chassis |
| D. Rear feet further forward | +10 mm: 9.97 deg; +20 mm: 10.91 deg (1.0 gap) | Moves the footprint, so it costs stability margin |
| E. Hub not turned, or an opposite-hand leg at the rear | Hub not turned: the boss faces away from RM-01, so it needs another roll mount. Opposite-hand leg: front-leg clearances (0.99 mm) but the knee faces the other way | Reopens A-02 / D-15 |

The limit belongs in the gait tables, the
firmware limits and P5 (side-step, turn).

### RM-01B, the relief `[model]`

`cad/roll/rm01b_roll_servo_mount_relief.py`, `out/06_roll_mount/RM-01B_ROLL_SERVO_MOUNT_RELIEF.step` and `ROLL_SERVO_ASSEMBLY_RELIEF.step`; picture `renders/RM-01B_RELIEF.png`.
The table and options above describe the original RM-01.

| Inboard roll of a rear leg | RM-01 | RM-01B |
|---|---|---|
| First contact, gait / stand-up | 10.5° / 10.4° | **15.5° / 15.5°** |
| 1.0 mm gap, gait | 9.06° | **14.0°** |
| Gap at 14°, worst stand-up pose (250 below, 67.5 ahead) | overlap | 0.83 mm, to the mount kit's ear, not to RM-01B |
| Gap at the 6.5° crawl sway | 2.76 mm | 4.00 mm |
| Sideways foot travel at the limit | 34.6 mm | **54.1 mm** |

- **Shape:** three cuts at each end, planes and cylinders only. (1) A flat-bottomed pocket on a plane tilted 14° about X, with the outline of the crank at its lowest angle plus 1.0 mm. (2) The strip of outboard wall
  this leaves thinner than 2.0 is opened, so the lightening window runs down to the cavity floor. (3) A small notch over the lower ear nut's slot, so no thin fin stays there.
- **Unchanged:** roll axis, disc faces, ear seats, nut pockets, all holes, body tabs, inboard wall. It only removes material: 1341 mm³, 70.2 g to 68.5 g. Frame, covers and servos fit as before.
- **One part for both sides:** the relief is at both ends, so the left mount is again the right one turned round. The front ends do not need it.
- **Why not more:** beyond 14° the roll servo's own mount kit (MK-02 ear, MK-05 nut) is in the way, and that would mean changing the kit.

Strength, linear-elastic comparison (`cad/roll/relief_fea.py`, quadratic tetrahedra of 3 mm; 4 mm agrees within 9 % on stress and 2 % on movement):

| Load at one end | Disc turns, RM-01 → RM-01B | Disc centre moves | Peak stress |
|---|---|---|---|
| Roll torque 2.94 N·m (servo stall) | 0.0369° → 0.0382° | 0.0090 → 0.0097 mm | 1.57 → 1.65 MPa |
| 63 N vertical | 0.0117° → 0.0124° | 0.0212 → 0.0219 mm | 1.77 → 1.80 MPa |
| 14 N sideways | 0.0064° → 0.0070° | 0.0045 → 0.0047 mm | 0.31 → 0.32 MPa |

Assumptions: PLA 3.5 GPa, solid and equal in all directions `[assumed]` (a print is weaker across its layers); held at the body tabs; the kit counts only as a rigid plate on the ear seats; stress is not read within about 4 mm
of the bolt holes and tabs, so **bolt preload on the 1.2 mm wall is not covered**. A screening, not the P7 FEA.

- **Exception to the 2.0 wall rule:** 1.20 mm stays between the pocket and the lower outboard ear bolt hole, over the 3.0 mm under the ear seat. A 12.5° relief would leave 2.13 mm there; 13° leaves 1.81 mm.
- **To rerun in SolidWorks:** interference of a rear limb with RM-01B at 14° inboard. Pins, roll axis and motor tables do not change, so the P3-3 torque and trace results stand.
- **To go back:** set `ROLL_MOUNT = "RM-01"` and limit the rear legs to 9°.

## 8. Method

- Meshes within 0.02 of the surfaces; a pair nearer than 0.05 (or one box inside the other) gets an exact boolean, limit 1e-3 mm3. Reported minimum distances are
  exact (B-rep) at the closest case. Equal solids in the same relative place are computed once (12 equal servos).
- Sweep: 60 poses, the reference and the start pose, roll 0. Roll: 9 angles x 4 poses, leg, hub side, roll output and the 15 mm cable keep-outs. Limit 2.0 mm.
- BR-01 is left out of sweep and roll (it is meant to sit in the frame); the static check covers it.
- Not checked: legs of opposite sides against each other at large inboard roll; front against rear leg at unequal roll or in stand-up poses (blueprint P4).
- Masses: PLA 1.24, steel 7.85, brass 8.4 g/cm³, solid `[assumed]`; TPU 1.15 `[datasheet]`; bearings 623 1.5 g and 61705 7.9 g `[datasheet]`; 625 5.0 g `[assumed, not looked up]`;
  servo 55 g `[datasheet]` at the centroid of its solids; placeholders at their own mass.
- LiDAR: highest limb point over 62 poses and 9 roll angles is Y 77.24 (short link, foot 160 below the hip, 20° outboard). The lowest scan plane that sees 360° is Y 77.24 over what is modelled,
  Y 88.00 over the nozzle reserve. It is at Y 96.80 `[assumed: 29.8 above the base]`.

## 9. Safety (brief section 8, blueprint §5.8, O13)

| Item | State |
|---|---|
| Emergency stop = master switch | Rear top, reachable with every cover on, red surround. It sits after the fuse and cuts servo power. **The robot drops when it is used**: torque goes and it falls from 240 mm |
| Fuse | In the core, 3 mm above the front of the pack, before the switch |
| Battery | Out downwards on its tray; charge it outside the robot, in the LiPo bag |
| Heat | Thermocouple port to the pack 116 mm; foremost nose sensor to the pack 117 mm. PLA softens near 60 °C `[assumed]`, so nose and covers are the first parts to choose another material for (O12) |
| Recorded, not designed | Loss-of-link behaviour; safe power-up (servos idle until commanded, then a slow move to the start pose); stand or tether for the first powered tests |

## 10. Flags: for Eric to decide

| # | Flag | Recommendation |
|---|---|---|
| **C1** | **Rear knee crank hits the roll mount at inboard roll**: above 15.5° with the relieved RM-01B, above 10.5° with RM-01 | **RM-01B kept (Eric, 1 January 2027).** Limit the rear legs to 14° inboard (54 mm of foot travel): blueprint rev 1.11, B-P3-20. Fallback: RM-01 and 9° (35 mm). The full 20° is not possible without changing the mount kit |
| C1b | RM-01B leaves 1.2 mm of wall beside the lower outboard ear bolt hole (rule 2.0) | **Accepted (Eric, 1 January 2027): keep the 14° relief.** Check the wall with bolt preload in P7 |
| C2 | The nozzle allowance alone moves the centre of mass to +11.6 mm, past the 10 mm gate | Keep pump and strain relief at the rear, and set the touchdown from the final centre of mass (57.5 + offset) |
| C3 | Ground clearance is 173.6 mm, 19.7 less than blueprint §5.2: RM-01 sits 12 mm lower than the rev4 mount, and the deck, tray and screw heads are below it | Accept; still far above the 20 mm step case |
| C4 | The hub end faces are exactly 2.000 mm from bulkheads and top cover | Accept for now; recheck with the print allowances |
| C5 | Battery access is a bottom hatch: 8 screws, robot lifted or on its side | Accept; RM-01 blocks side access |
| C6 | Master switch: the envelope is a 25 A (12 V DC) rocker; the blueprint has 10 to 13.5 A average and 32 A all stalled. A rocker inside a guard ring is slower to hit than a mushroom button | Accept for the space; choose the rating with the fuse, and a real emergency stop, in P8 |
| C7 | The Bus Servo Adapter (A) would carry the whole servo current; no rating found | Feed the servos from their own power rail, use the adapter for data (P8) |
| C8 | INA226 modules usually measure through a small shunt on the board | Check it against the servo current, or place it on the 5 V side (P8) |
| C9 | LiDAR hole pattern (43 × 43) and scan height (29.8) come from other people's projects | Read Slamtec's drawing before CH-05 is printed |
| C10 | Most placeholder sizes were read from search results, the pages themselves were blocked; some are `[assumed]` | Confirm each part when it is bought, before printing |
| C11 | Cameras, US-100, ZE07, BNO085, MAX31856, INA226 and bucks have no screw holes modelled | Add them when the boards are at hand |
| C12 | Camera and thermal camera lean 10° down `[assumed]` | Accept; one number in `ch11` changes it |
| C13 | The thermal window is open (PLA, glass and acrylic block it), so smoke and water get in | Choose an infrared window with O12 |
| C14 | LiDAR scan plane is 327.8 mm above the ground | Accept; 8.8 mm spare above the nozzle reserve |
| C15 | Cover colour `pla_grey`, as the leg links; the alternative is `cover_plastic` | Keep `pla_grey` |
| C16 | The intake fan hangs on 2 of its 4 screws, because the AI HAT reserve is under the other two | Add them when the HAT is fixed |
| C17 | Bearing seats are exactly Ø16.0 and hold 4.0 of the 5.0 mm ring | Add the print allowance, as for F17 |
| C18 | CH-05's legs are slim (8 × 4) and carry 110 g of LiDAR | Check vibration in the FEA (P7) |
| C19 | The frame hand check covers vertical load only | FEA in P7, with side force and hose pull |
| C20 | Supports: CH-01 and CH-02 under the lap tongue, CH-05 under its feet, CV-03 and CV-04 under their screw ears | Accept |
| C21 | CH-02 is one part used twice, so each copy carries the electronics holes of both ends | Accept |
| C22 | Hose diameter 18 mm, strain relief and all reserve masses are `[assumed]` | Settle with O14 |

## 11. Blueprint diffs (B-P3-20 and B-P3-30 applied in rev 1.11, the others proposed)

| ID | Section | Old | New | Reason | Affects custom instructions? | State |
|---|---|---|---|---|---|---|
| B-P3-20 | §5.1 roll range | ±20°, inboard at most 15° at long reach (B-P3-13) | Add: **rear legs at most 14° inboard with roll mount RM-01B** (9° with the original RM-01) | Knee crank to roll mount and kit: 1.0 mm gap at 14° over the gait, 0.83 mm at the one stand-up pose 250 below, 67.5 ahead `[model]` | No | **Applied**, blueprint rev 1.11 |
| B-P3-30 | §5.2 roll servo assemblies; §5.6 | RM-01 | RM-01B: RM-01 with a relief for the rear knee cranks at both ends, 68.5 g; every interface as RM-01 | Eric asked for a relief, 1 January 2027 | No | **Applied**, blueprint rev 1.11 |
| B-P3-21 | §5.2 front to rear hub planes; hip axes; hub orientation | 210.3 mm; hips +95.15 / −115.15; midpoint 10 mm behind the centre | Hip to hip **215.60**; hips **+94.05 / −121.55** from the middle between the roll discs; midpoint **−13.75**; rear hub = MH-01 turned 180° about the axis through its top face | New hubs and RM-01; turned rear hub `[model]` | No | Proposed |
| B-P3-22 | §5.2 structure; foot track | Two shoulder plates, rails and covers; track 188.0 | Frame CH-01 to CH-05: two bottom and two top halves, two bulkheads with the 625 bearings, battery tray, LiDAR stand. Track unchanged, 188.0 | Chassis rebuilt | No | Proposed |
| B-P3-23 | §5.2 ground clearance | 193.25 mm | **173.6 mm** at the 240 mm stance (battery tray screw heads, 57.4 below the roll axis); hubs 195.0 | New RM-01, deck and tray `[model]` | No | Proposed |
| B-P3-24 | §5.2 centre of mass; O5 | (0.00, −37.64, −144.15) in an unknown origin | Robot frame: X −8.11, Y −13.20, Z −0.39; 5.64 ahead of the hips' midpoint; 11.6 with the nozzle allowance alone, 4.9 with all reserves | Whole robot modelled `[model]` | No | Proposed |
| B-P3-25 | §5.5 crawl; §5.4 foot ahead of hip | 19.6 mm margin, centre of mass at the chassis centre; touchdown 67.5 | New hips and real centre of mass: **16.4 mm** at 67.5, **19.6 mm** at 63.1. Rule: touchdown = 57.5 + offset of the centre of mass from the hips' midpoint; value fixed with the nozzle and hose masses | Crawl rerun `[model]` | No | Proposed |
| B-P3-26 | §5.6 mass budget | 3.06 kg identified, 1.44 kg left | Limbs 1664 g, roll assemblies 454 g, frame 486 g, electronics 408 g, battery 376 g, covers 240 g: **3629 g, 871 g left** | New parts `[model]` | No | Proposed |
| B-P3-27 | §5.7 battery | Pack not chosen, envelope reserved | Reference pack Gens Ace 3S 5500 mAh 60C, 138.5 × 46.9 × 38.8 mm, 376 g `[datasheet, retailer]`; bay 141 × 49 × 41 mm in the core; out downwards on its tray; XT60, fuse, then master switch | Brief 5.2 | No | Proposed |
| B-P3-28 | L4 O5, O6, O7 | Open | O5: origin and centre of mass as B-P3-24. O6: positions as modelled. O7: covers 240 g; hose, nozzle, valve and wiring stay open inside 871 g | This build | No | Proposed |
| B-P3-29 | L4 O8 | None | RM-01 body screws at X ±50, Z ±38; top faces Y +16.75, bottom Y −48.25 | Used by the frame `[measured]` | No | Proposed |
