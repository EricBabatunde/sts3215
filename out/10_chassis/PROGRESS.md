# Chassis build: progress

Branch `chassis-build` (from `p3-4-left-chassis`), brief `docs/tasks/chassis_brief.md`. Newest entry at the bottom. Dates are UTC.

## Open flags

| # | Flag | Recommendation |
|---|---|---|
| C1 | **Rear legs: the knee crank (LG-01) hits RM-01 when the foot swings inboard.** At the gait extreme `gait 32` the gap is 0.41 mm at 10° of inboard roll and they overlap at 15° and 20° `[model]`. Level and outboard roll are clear. No leg or mount part was changed | Details and options follow from the rear limb checks |

## Log

- **2027-01-01**: **Interface and skeleton robot.** `cad/chassis/robot_interface.py` (frames, placements, frame layout, bays) checks itself: hips at +94.05 / -121.55, BR-01 at ±(141.45..146.45). Four limbs and both roll assemblies, 674 bodies: 0 interferences at the start pose, all four hub bosses line-to-line on their roll discs `[model]`. Check harness (static, sweep, roll, keep-out map) runs against an empty frame. Open: C1.
- **2027-01-01**: **Crawl options** `--hip-front` / `--hip-rear` in `scripts/crawl_stability.py`. Default output byte-identical; `leg_model.py --check` and `--selftest` unchanged.
- **2027-01-01**: **CH-01 BOTTOM_HALF and CH-02 TOP_HALF** (two of each, 43.8 g and 48.7 g solid PLA) with their screws and nuts. Parts checks pass; whole robot static 710 bodies, 0 interferences; right front and right rear roll ±20°: nearest 2.81 mm (servo cable keep-out to the top beam). No open issue.
- **2027-01-01**: **Rear limbs** (right and left): turned hub clean against both kits, BR-01 and boss face line-to-line, static and 60-pose sweep 0 interferences `[model]`. **Roll ±20° fails at inboard roll (flag C1):** the knee crank needs at most 10.5° over the gait, 9.0° for a 1.0 mm gap. The ±25 mm crawl sway needs 6.5° and keeps 2.8 mm. Recommendation: limit inboard roll of the rear legs to 9° (40 mm of sideways foot travel); no part changed. Positive control of the harness passes.
