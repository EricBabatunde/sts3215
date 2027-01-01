# Chassis build: progress

Branch `chassis-build` (from `p3-4-left-chassis`), brief `docs/tasks/chassis_brief.md`. Newest entry at the bottom. Dates are UTC.

## Open flags

| # | Flag | Recommendation |
|---|---|---|
| C1 | **Rear legs: the knee crank (LG-01) hits RM-01 when the foot swings inboard.** At the gait extreme `gait 32` the gap is 0.41 mm at 10° of inboard roll and they overlap at 15° and 20° `[model]`. Level and outboard roll are clear. No leg or mount part was changed | Details and options follow from the rear limb checks |

## Log

- **2027-01-01**: **Interface and skeleton robot.** `cad/chassis/robot_interface.py` (frames, placements, frame layout, bays) checks itself: hips at +94.05 / -121.55, BR-01 at ±(141.45..146.45). Four limbs and both roll assemblies, 674 bodies: 0 interferences at the start pose, all four hub bosses line-to-line on their roll discs `[model]`. Check harness (static, sweep, roll, keep-out map) runs against an empty frame. Open: C1.
- **2027-01-01**: **Crawl options** `--hip-front` / `--hip-rear` in `scripts/crawl_stability.py`. Default output byte-identical; `leg_model.py --check` and `--selftest` unchanged.
