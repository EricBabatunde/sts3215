# Chassis build: progress

Branch `chassis-build` (from `p3-4-left-chassis`), brief `docs/tasks/chassis_brief.md`. Newest entry at the bottom. Dates are UTC.

## Open flags

| # | Flag | Recommendation |
|---|---|---|
| C1 | **Rear legs: the knee crank (LG-01) hits RM-01 when the foot swings inboard.** Over the 115 mm gait the rear legs are free to 10.5° inboard, and to 9.0° with a 1.0 mm gap; at 15° and 20° they overlap (worst with the foot furthest back) `[model]`. Level and outboard roll are clear (1.77 mm at 20° outboard). The ±25 mm crawl sway needs 6.5° and keeps 2.8 mm. No leg or mount part was changed | Limit the inboard roll of the rear legs to 9° (as B-P3-13 does for the front at long reach). That allows 35 mm of sideways foot travel. If side steps later need more, cut a relief in RM-01: it gives at most 14° before the roll servo's own mount is in the way |

## Log

- **2027-01-01**: **Interface and skeleton robot.** `cad/chassis/robot_interface.py` (frames, placements, frame layout, bays) checks itself: hips at +94.05 / -121.55, BR-01 at ±(141.45..146.45). Four limbs and both roll assemblies, 674 bodies: 0 interferences at the start pose, all four hub bosses line-to-line on their roll discs `[model]`. Check harness (static, sweep, roll, keep-out map) runs against an empty frame. Open: C1.
- **2027-01-01**: **Crawl options** `--hip-front` / `--hip-rear` in `scripts/crawl_stability.py`. Default output byte-identical; `leg_model.py --check` and `--selftest` unchanged.
- **2027-01-01**: **CH-01 BOTTOM_HALF and CH-02 TOP_HALF** (two of each, 43.8 g and 48.7 g solid PLA) with their screws and nuts. Parts checks pass; whole robot static 710 bodies, 0 interferences; right front and right rear roll ±20°: nearest 2.81 mm (servo cable keep-out to the top beam). No open issue.
- **2027-01-01**: **Rear limbs** (right and left): turned hub clean against both kits, BR-01 and boss face line-to-line, static and 60-pose sweep 0 interferences `[model]`. **Roll ±20° fails at inboard roll (flag C1):** the knee crank needs at most 10.5° over the gait, 9.0° for a 1.0 mm gap. The ±25 mm crawl sway needs 6.5° and keeps 2.8 mm. Recommendation: limit inboard roll of the rear legs to 9° (35 mm of sideways foot travel); no part changed. Positive control of the harness passes.
- **2027-01-01**: **CH-03 BULKHEAD** (two, 50.2 g each): 625 seats Ø16.0 line-to-line with a 2.0 lip, 2.00 clear of the hub end faces at every roll angle. No open issue.
- **2027-01-01**: **CH-04 BATTERY_TRAY** (33.8 g): battery floor and bottom hatch in one, pack strapped to it, out through the belly with 8 M3 bolts and the electronics untouched.
- **2027-01-01**: **CH-05 LIDAR_STAND** (25.5 g): LiDAR roof at Y 67 on four legs. Whole robot with the frame: 0 interferences at the start pose; RF and RR roll ±20°: 0 interferences, nearest 2.00 mm (hub to bulkhead, by design).
- **2027-01-01**: **Whole-robot checks ready:** masses and centre of mass, crawl rerun with the new hips, ground clearance, LiDAR view, STEP assemblies (both rear limbs written and read back, 131 solids each) and renders. They run on the current frame and electronics; final numbers follow after the covers.
- **2027-01-01**: **Electronics, battery and their mounts.** 18 placeholders (EL-01 to EL-18), BT-01 pack, mounts CH-11 (nose sensors, 10° down), CH-12 (master switch, rear top), CH-13 (boards over the battery), CH-14 (power boards). Every size has a source or an [assumed] tag in `el_parts.py`. All 23 parts pass; static 0 interferences; sweep and roll of all four limbs 0 interferences, nearest 2.40 mm (rear hub to the pack) `[model]`. Electronics 408 g + battery 376 g = 784 g of the 1.0 kg allowance.
- **2027-01-01**: **Harness:** the static check runs twice as fast with the same result (842 bodies with the current frame and electronics: 1939 close pairs, 0 interferences); a full run names the flagged failures instead of printing ALL PASS.
- **2027-01-01**: **Frame complete, 401.8 g with its 44 screws and 44 nuts.** CH-02 deck pockets now go round the electronics holes (52.3 g). Least wall 2.00. Static 0 interferences (842 bodies); sweep and roll ±20° on all four limbs 0 interferences, nearest 2.00 mm. Hand load check `frame_load.py`: 62.5 N at a bearing (2 × the largest foot load) gives 7.5 MPa at most and 0.27 mm at the bearing `[model]`.
