# Rev2 quadruped leg: kinematic model, gait tables and servo conversion

Status: **validated** against SolidWorks Motion Analysis (30 November 2026). Moved to the new frame (origin on the roll servo mount) and motor signs confirmed with a staged test (4 December 2026).
**Update (P3-2, 27 December 2026):** `leg_model.py` now holds the STS3215 limb (blueprint 5.1, B-P3-14): foot Z 51.00 (contact-face centre), start pose 240 below H and 10 ahead = **mid-stance** of the decided crawl (stride 115, lift 25, duty 0.8, 4 s; `GAIT`). All generators (`--stride`, `--poses`, `--p2force`, `--softstart`, `--signtest`) start their tables at that pose, take the gait, start foot, start phase (`mid` or the old `touchdown`) and loads as arguments, and ramp foot forces in from 0 at t = 0. Numbers quoted below for the rev4 geometry are examples of the method, not current values.
**Update (round foot, 30 December 2026, blueprint B-P3-15; crown B-P3-16 proposed):** the foot is a soft sole whose tread is round about F in the leg plane, R 9.0 mm (`FOOT_R` in `leg_model.py`), with a flatter crown of R 16.0 across it (`FOOT_CROWN_R`).
- **Trace point:** F is the centre of the foot's curvature. In SolidWorks: Reference Point > Arc Center on the rim of the sensor pocket (Ø8.4) in the underside of the tibia's foot rail (LG-06). Pins, `FOOT_Z`, `START_FOOT` and every motor and force table are unchanged; at roll 0 the ground is 9.0 mm below the F path (`ground_y(F)`).
- **Vertical P2 forces** applied at that point stay exact for servos 1 and 2 at any tilt and roll, because the ground contact is directly below F in the leg plane. For the roll servo they are exact at roll 0. When the leg rolls, the crown moves the contact sideways by 7.0 x sin(roll) (`contact_shift(phi)`): 0.8 mm at the 6.4 deg crawl sway, 2.4 mm at 20 deg, towards the roll axis when the foot swings outboard. That is about 2% and 6% of the 41 mm arm.
- **A horizontal force applied at that point understates the torque,** because it really acts 9.0 mm lower, at the ground. The missing moment is `FOOT_R` x force: 9.0 N·mm per newton (0.9 kgf·cm per kgf). Correction: for a lateral force, add `FOOT_R` x Fz to the roll torque in full. For a fore-aft force, add `FOOT_R` x Fx x d(psi)/d(theta) to each servo, where d(psi)/d(theta) is how far the tibia turns per unit turn of that servo; `static_torque_kgfcm(leg, th, load, side_kgf)` includes it. In SolidWorks, either apply the horizontal force at a point 9.0 mm below F in the world frame, or apply it at F together with a moment of 9.0 mm x force on the tibia. `crawl_stability.py --side 0.3` prints the effect on the crawl torques.

**Scope note (24 December 2026):** the project blueprint is binding for decisions, limits, chassis and phases, and wins on any conflict. Geometry and tables here are for the CLS6336HV stand-in CAD and the old stance; both change with the planned ST3215 rework. Torque percentages quoted here are against the DS3230.
Purpose: let a person, or a model reading only this file, rebuild or modify `leg_model.py`, regenerate the Data Points CSVs for SolidWorks, and convert the same numbers into servo signals for the real leg.

---

## 0. Quick start (read this first)

1. Everything geometric lives in one place: the `PINS` dictionary at the top of `leg_model.py` (section 3). Lengths and angles are *derived* from it. Never type a link length by hand.
2. Standard workflow after any change:
   ```
   python leg_model.py --check       # pin-derived lengths against lengths you read in SolidWorks
   python leg_model.py --selftest    # forward/inverse kinematics round trip; must print ~1e-13 deg
   python leg_model.py --stride 115 --lift 25 --duty 0.75 --period 4 --cycles 2 --samples 100 --prefix base_s115_duty75
   python leg_model.py --stride 115 --lift 25 --duty 0.75 --period 4 --cycles 2 --samples 100 --sway 30 --prefix base3_s115_duty75_sway30   # adds the roll table
   python leg_model.py --stride 115 --lift 25 --duty 0.75 --period 4 --cycles 2 --samples 100 --prefix base_s115_duty75 --load-kgf 1.5   # also prints static servo torques for a 1.5 kgf foot load
   python leg_model.py --signtest --prefix signtest   # staged +10 degree test of the three motor directions
   python leg_model.py --poses --prefix poses   # 12 held poses (4 gait poses x roll -20, 0, +20 deg) for interference inspection
   python leg_model.py --p2force 1.5 --prefix p2_1p5kgf   # P2 foot-force table (N) and the expected static torques, 1.5 kgf per foot in stance
   python leg_model.py --softstart --prefix soft   # soft-start gait, roll and force tables (1 s ease-in, 8.5 s run)
   ```
3. The `--stride` commands write three files: `<prefix>_motor1_deg.csv`, `<prefix>_motor2_deg.csv` (Data Points tables for SolidWorks, no header) and `<prefix>_foot_path.csv` (expected foot trace, for comparison). With `--sway <mm>` a third table, `<prefix>_roll_deg.csv`, is written for the roll motor (section 4.8).
4. **Current baseline gait:** duty 0.75, stride 115 mm, lift 25 mm, 4 s per cycle, 2 cycles (8 s study), started from the CAD reference pose with the foot at (122.24, -188.43, 53.77) in the new frame. Files: `base_s115_duty75_*` (servos 1 and 2 only) and `base3_s115_duty75_sway30_*` (adds the roll table for a 30 mm lateral foot sway, a test pattern).
5. The five rules that cost us time (details in sections 6 and 9):
   - SolidWorks **Measure** gives 3D distances. The model needs **XY** positions only. Read each pin from the **Center X / Center Y** of its circular edge.
   - All motors must be **Data Points with the Displacement value type**. A velocity-type motor integrates the table and gives the wrong motion.
   - Set the study duration to the **last row of the table** (8.0 s). Past it, SolidWorks extrapolates the table and the linkage locks up.
   - Do not suppress a motor to "hold" it. A suppressed motor leaves its joint free. Hold it with an all-zero Data Points table.
   - The assembly shows "Under Defined". That is expected: it has three degrees of freedom (servo 1, servo 2, roll).
   - **Frames:** every coordinate in this file is in the new frame (origin on the roll servo mount). The old frame (origin on the right motor hub) is the new one minus (105.15, 9.75, 30) mm. Displacement tables do not depend on the origin, only on the start pose.

---

## 1. Mechanism

Planar leg in the SolidWorks **Front plane** (X right, Y up). Two servos at the hip give two degrees of freedom. The tibia is driven through a rocker plate, so the chain is a **six-bar**, not a five-bar.

```
 servo 2 crank  C->A  (CR)
        |
 short link     A->Q  (LQ)
        |
 rocker plate   pivots freely on a bearing about H; rigid arms H->Q (rq) and H->P (rp)
        |
 long link      P->B  (LP)
        |
 lever on tibia K->B  (LV), rigid with the tibia
 
 servo 1 drives the femur H->K (Lf). The tibia pivots at K. Foot F is a fixed point on the tibia.
```

| Symbol | Meaning |
|---|---|
| H | hip axis: servo 1 shaft, femur pivot **and** rocker pivot (concentric, bearing between femur and rocker) |
| C | servo 2 axis, fixed to the housing |
| A | crank pin (end of the servo 2 horn) |
| Q | rocker pin where the short link attaches |
| P | rocker pin where the long link attaches |
| K | knee axis, on the femur end |
| B | lever pin on the tibia, where the long link attaches |
| F | foot trace point, chosen on the foot pad (the point that Trace Path follows) |

Inputs: θ1 (femur angle about H, servo 1) and θ2 (crank angle about C, servo 2).

Mate setup in SolidWorks: concentric mates at every hole (no pins or bearings modelled on the links), plus one coincident mate per link to hold it in its Z plane. Links sit in parallel planes, so only XY matters for the kinematics.

Part names in the feature tree (may differ slightly in your file): `femur assembly`, `servo1 offset assembly` / `Servo CAM offset mod` (the rocker), `link rod_1_servo1` (long link), `realLegRIGHT Lower leg simple` (tibia), `Foot low profile`, `CLS6336 35kg servo` (x2 in the current CAD; the build is moving to the DS3230, section 7.2), `Servo Disc`, `Hobbypark 25T Servohorn mod` (crank horn).

---

## 2. Frame, units and sign conventions

- Units: millimetres and degrees at the interface, radians inside the code.
- Frame: the limb assembly origin, on the **roll servo mount**, Front plane. X right, Y up, Z toward the viewer. Angles are measured anticlockwise from +X (mathematical convention). Old frame (origin on the right motor hub) + (105.15, 9.75, 30) mm = new frame.
- Foot Z (out of plane) = 53.77 mm at roll 0 (23.77 in the old frame). It enters only the roll transform.
- **Motor sign convention (confirmed by Motion Analysis):**
  - Servo 1: positive displacement = **clockwise** in the Front view (`S1 = -1`).
  - Servo 2: positive displacement = **anticlockwise** in the Front view (`S2 = +1`).
  - World angle change = `S × displacement`.
  - **Roll:** a positive roll displacement (the SolidWorks motor arrow as currently set) swings the foot toward **+Z**, away from the roll axis side. In the code, `ROLL_SIGN = -1`: displacement = `ROLL_SIGN` x (right-hand rotation about +X). Confirmed by the staged sign test (4 December 2026).
- **Displacements are relative to the start pose** (the pose the leg is in at t = 0; see `START_FOOT`). At t = 0 all motors read 0.
- Stance direction: the foot moves **right to left** (toward −X) in the Front view while the body moves toward +X.

---

## 3. Measured geometry (single source of truth)

All coordinates are pin centres at the model reference pose, Front plane XY, millimetres, in the **new frame** (origin on the roll servo mount). They were checked against SolidWorks on 4 December 2026 (agreement 0.01 to 0.1 mm for every pin, axis and the foot):

| Point | X | Y |
|---|---|---|
| H | 95.15 | 24.25 |
| C | 115.15 | -4.75 |
| A | 147.55 | 8.40 |
| Q | 129.77 | 49.73 |
| P | 62.75 | 52.49 |
| B | -14.10 | -53.60 |
| K | 14.18 | -77.45 |
| F | 108.18 | -178.68 |

These are the `PINS` in `leg_model.py` (they are the original old-frame values plus (105.15, 9.75)). The gait tables start from a different pose, `START_FOOT = (122.24, -188.43)`, the CAD reference pose (foot flat on the floor, 9.75 mm lower than the `PINS` pose). The model recovers the servo angles from the foot position, so the pins need not be re-measured at the start pose. Predicted pins at the start pose, all confirmed in SolidWorks: K (28.23, -87.20), B (-0.05, -63.35), A (147.26, 9.10), Q (129.30, 50.36), P (62.24, 51.89).

### Derived constants (computed by `Leg.__init__`, shown to 3 decimals)

| Symbol | Meaning | Value |
|---|---|---|
| `Lf` | femur, H to K | 129.996 mm |
| `CR` | crank, C to A | 34.967 mm |
| `LQ` | short link, A to Q | 44.992 mm |
| `rq` | rocker arm, H to Q | 42.986 mm |
| `rp` | rocker arm, H to P | 42.980 mm |
| `LP` | long link, P to B | 131.000 mm |
| `LV` | lever, K to B | 36.994 mm |
| `LKF` | tibia, K to F | 138.143 mm |
| `dQP` | angle of Q arm minus angle of P arm | -102.572 deg |
| `fv` | foot vector in the lever's frame (K to F, rotated by minus the lever angle) | (-137.120, 16.783) mm, i.e. 138.143 mm at 173.022 deg |
| `th0` | reference angles: femur θ1, crank θ2 (world) | -128.526 deg, 22.090 deg |

Reference-pose joint angles (transmission angles, section 4.5): B 94.2 deg, A 88.8 deg, Q 76.9 deg, P 84.8 deg. Knee angle 98.6 deg.

Branch flags taken from the reference pose: `sQ = -1, sB = +1, sK = -1, sPk = +1, sA = +1`.

### Lengths read in SolidWorks, for cross-checking (`--check`)

| Pair | From pins | Read directly |
|---|---|---|
| H to K | 130.00 | 130.31 |
| K to F | 138.14 | 138.17 |
| P to B | 131.00 | 131.00 |
| A to Q | 44.99 | 45.00 |
| H to P | 42.98 | 43.23 |
| H to C | 35.23 | 35.23 |
| C to A | 34.97 | 35.12 |
| K to B | 36.99 | 37.35 |

The remaining 0.1 to 0.4 mm differences are pin-reading accuracy. Do not "fix" them by hand.

### How to measure (SolidWorks)

1. Leave the assembly in the reference pose and do not drag anything between readings.
2. Evaluate > Measure. Click the **circular edge** of each pin hole on the real part (not a mate or a concentric circle on another part).
3. Read **Center X** and **Center Y**. Ignore Z.
4. **Why not centre-to-centre distances?** The Measure distance is 3D. Parts in different Z planes read longer than their XY separation (for example H to K read 132.12 mm in 3D against 130.31 mm in XY, and H to P 46.36 against 43.23 mm). Always use XY coordinates, or distances between points in the same plane.

---

## 4. Kinematics (equations)

Notation: `u(a) = (cos a, sin a)`, `ang(v) = atan2(v_y, v_x)`, `rot(v, a)` = rotate v anticlockwise by a.

### 4.1 Circle intersection and branch rule

```
circ(P0, r0, P1, r1, sign):
    d = |P1 - P0|;  a = (r0^2 - r1^2 + d^2) / (2 d);  h = sqrt(r0^2 - a^2)
    e = (P1 - P0) / d
    return P0 + a e + sign * h * (-e_y, e_x)        # sign = +1 is left of P0 -> P1
    (no solution if d > r0 + r1, d < |r0 - r1| or h^2 < 0)

side(P0, P1, X) = +1 if cross(P1 - P0, X - P0) >= 0 else -1
```

Every intersection has two solutions. The branch is fixed from the reference pose: the flags `sQ, sB, sK, sPk, sA` are computed once with `side(...)` in `Leg.__init__`. A branch change would mean passing through a singularity.

### 4.2 Constants derived from the pins

```
Lf = |K-H|   CR = |A-C|   LQ = |Q-A|   rq = |Q-H|   rp = |P-H|   LP = |B-P|   LV = |B-K|
dQP = ang(Q-H) - ang(P-H)
psi0 = ang(B-K)
fv  = rot(F-K, -psi0)           LKF = |fv|
th0 = ( ang(K-H), ang(A-C) )
sQ = side(A,H,Q)  sB = side(K,P,B)  sK = side(H,F,K)  sPk = side(B,H,P)  sA = side(Q,C,A)
```

### 4.3 Forward kinematics (theta1, theta2 to foot)

```
K = H + Lf u(th1)
A = C + CR u(th2)
Q = circ(A, LQ, H, rq, sQ)
P = H + rp u( ang(Q-H) - dQP )
B = circ(K, LV, P, LP, sB)
F = K + rot(fv, ang(B-K))
```
If any intersection has no solution the linkage cannot close: return "no pose".

### 4.4 Inverse kinematics (foot to theta1, theta2), closed form

```
K  = circ(H, Lf, F, LKF, sK)
psi = ang(F-K) - ang(fv)
B  = K + LV u(psi)
P  = circ(B, LP, H, rp, sPk)
Q  = H + rq u( ang(P-H) + dQP )
A  = circ(Q, LQ, C, CR, sA)
th1 = ang(K-H)          th2 = ang(A-C)
```
Round trip FK(IK(F)) = F to about 1e-13 mm (`--selftest`).

### 4.5 Quality metrics and limits

```
transmission angles:  mu_B = angle at B between P and K
                      mu_A = angle at A between C and Q
                      mu_Q = angle at Q between A and H
                      mu_P = angle at P between H and B
knee = angle at K between H and F
```
Design limits used by the search: every transmission angle in [30, 150] degrees, knee in [30, 150] degrees. Close to 0 or 180 degrees a joint reaches dead centre and servo torque requirements grow without bound.

Model-predicted single-servo limits from the reference pose (other servo held):

| Servo | Direction | Joint angle reaches 30 deg at | Linkage cannot close at |
|---|---|---|---|
| 1 | positive (clockwise) | +53 deg | +65 deg |
| 1 | negative | -52.5 deg | -55 deg |
| 2 | positive (anticlockwise) | +59 deg | +71 deg |
| 2 | negative | -75 deg | -81 deg |

These ignore collisions and servo travel. They agreed with Motion Analysis: a velocity-type servo 1 ramp locked up at about +64.5 deg.

### 4.5a Static servo torque for a foot load (virtual work)

```
J(th) = dF/dth                         # 2x2, mm per rad, by finite differences on fk
R     = (side, vertical) * 9.80665     # ground reaction on the foot, newtons (upward vertical)
tau   = J^T R                          # N*mm at servo 1 and servo 2
tau_kgfcm = tau / 98.0665
```
Implemented as `static_torque_kgfcm(leg, th, foot_load_kgf, side_kgf, foot_r)`; since B-P3-15 a horizontal load acts `foot_r` below F (see the update of 30 December 2026 at the top). **Confirmed** by a SolidWorks Motion Analysis foot-load check (reference pose, motors held, force at F; 1 December 2026). It ignores leg mass, inertia, friction and sideways loads, so real torques are higher. Results for the baseline gait (stance, per 1 kgf of vertical foot load): servo 1 peak 11.6 kgf*cm (rms 11.1), servo 2 peak 9.1 (rms 5.8). Servo 1 stays at roughly 10 to 12 kgf*cm per kgf across the whole stance, so centring the stance does not reduce it; a more upright leg (larger stance depth) does.

### 4.6 Motor displacement from joint angles

```
d1 = S1 * degrees( unwrap(th1) - th1[0] )          S1 = -1
d2 = S2 * degrees( unwrap(th2) - th2[0] )          S2 = +1
```
Always `np.unwrap` before differencing. The reference is the **first sample of the path**, which for the current tables is the reference pose.

---

### 4.8 Roll (third servo) transform

The roll servo turns the whole leg plane about a line along X (the body's long axis) through `(Y, Z) = (ROLL_Y, ROLL_Z) = (9.75, 10.0) mm` in the new frame. The hip axis H sits 14.5 mm above it.

```
foot in the leg plane:  (x, y) at Z = FOOT_Z = 53.77
dy = y - ROLL_Y          dz = FOOT_Z - ROLL_Z                   (43.77 mm)
roll by phi (right-hand rotation about +X):
    X = x
    Y = ROLL_Y + dy cos(phi) - dz sin(phi)
    Z = ROLL_Z + dy sin(phi) + dz cos(phi)

inverse, for a world foot target (X, Y, Z):
    dyt = Y - ROLL_Y      dzt = Z - ROLL_Z
    dy  = -sqrt(dyt^2 + dzt^2 - dz^2)                          (foot below the axis)
    phi = atan2(dzt, dyt) - atan2(dz, dy)
    leg-plane target = (X, ROLL_Y + dy)     -> then the planar IK of section 4.4
```
Implemented as `roll_foot(x, y, phi)` and `roll_ik(target)`; `--selftest` checks the round trip (about 1e-14).

**Sign convention.** The motor table value is `ROLL_SIGN x phi` with `ROLL_SIGN = -1`: a positive roll displacement (the motor arrow as currently set in SolidWorks) swings the foot toward +Z, away from the axis side. Confirmed by the staged sign test: at +10 deg the foot reached (122.24, -177.82, 87.52) against the prediction for ROLL_SIGN = -1; the whole 11 s trace agrees with the model to 0.27 mm RMS (the first sample is a solver start-up artefact).

**Geometry at the start pose** (foot at Y = -188.43): the foot is 198.18 mm below the axis and 43.77 mm to the side (radius 202.96 mm). A rotation that puts the foot directly under the axis is 12.45 deg. Foot travel from the start pose for 10, 15, 20 and 25 degrees of right-hand rotation (lateral Z change / height change, in each direction; a negative height change means the foot goes down):

| Rotation | Lateral travel (+ / -) | Height change (+ / -) |
|---|---|---|
| 10 deg | -35.1 / +33.7 mm | -4.6 / +10.6 mm |
| 15 deg | -52.8 / +49.8 mm | -4.6 / +18.1 mm |
| 20 deg | -70.4 / +65.1 mm | -3.0 / +26.9 mm |
| 25 deg | -87.9 / +79.7 mm | +0.1 / +37.1 mm |

(With `ROLL_SIGN = -1` the roll motor displacement has the opposite sign to these rotations.)

**Combined roll and step tables.** `evaluate(leg, path, sway)` and `--sway <mm>` add a lateral foot sway, world Z = FOOT_Z + sway sin(2 pi k/N), while the foot's X and Y still follow the D path. For each sample `roll_ik` gives the roll angle and the leg-plane target, the planar IK gives the two servo angles, and the three displacement columns are written. The stance stays flat in world Y even while the foot sways. A roll applied without this compensation bends the stance line and distorts the path, because rolling about an axis about 198 mm above the foot raises or lowers it. A 30 mm sway needs about plus or minus 8.7 degrees of roll.

The planar leg model, gait tables and torque estimates are unchanged inside the rolled plane. Roll torque = foot load x lateral distance from the foot to the axis. At 43.77 mm: 4.9 kgf*cm standing (four feet, 4.5 kg), 6.6 kgf*cm in a crawl, 9.8 in a trot, 19.7 with all 4.5 kg on one foot (14%, 19%, 29% and 57% of the DS3230's 34.5 kgf*cm). To reduce it, move the roll axis toward the foot plane, or tilt the leg plane by about 12.5 deg on the roll horn so the foot sits under the axis.

**Roll torque against roll angle** (kgf*cm per kgf of foot load; positive roll displacement swings the foot toward +Z): -20 deg -2.7, -12.5 deg 0, -10 deg 0.9, 0 deg 4.4, +10 deg 7.8, +20 deg 10.9. At 1.5 kgf the +20 deg value is 16.3 kgf*cm (47% of the DS3230's 34.5), at 2.0 kgf 21.8 (63%). The foot sits under the roll axis at about -12.5 deg, so a leg plane tilted by that angle centres the loaded stance on the axis.

Note: the foot height below the axis depends on the leg pose. Always take it at the start pose (198.18 mm), not from a dragged assembly.

---

## 5. Gait path (D-shaped foot path)

Parameters: stride `S` (stance stroke), lift `Lift`, duty `beta` (fraction of the cycle on the ground), period `T`, samples `N` per cycle, stance centre `xc`, stance depth below the hip `depth`.

```
for k = 0..N-1:  t = k/N
  stance (t < beta):  s = t/beta
        x = xc + S/2 - S s            y = 0                        (straight line, constant speed)
  swing  (t >= beta): s = (t - beta)/(1 - beta)
        x = xc - S/2 + S ( s - sin(2 pi s)/(2 pi) )               (cycloidal in x)
        y = Lift (1 - cos(2 pi s)) / 2                            (raised cosine in y)
  foot = ( Hx + x ,  Hy - depth + y )
```

**Start at the CAD start pose (use this):** with `--stride`, the code starts the path at `START_FOOT` (override with `--start-foot X Y`):

```
depth = Hy - Fy_start = 24.25 + 188.43 = 212.68 mm
xc    = (Fx_start - Hx) - S/2 = 27.09 - S/2
```
so the first sample is exactly the CAD start foot (122.24, -188.43) and t = 0 needs no re-posing in SolidWorks. Stance then runs along Y = -188.43 from X = 122.24 to 122.24 - S. The leg's angles at the start pose come from the foot position, so the tables are valid for any start pose the mechanism can reach, as long as the CAD pose at t = 0 matches.

Body speed = S / (beta T), because the body covers the stride only while the foot is on the ground. Duty 0.5 is a trot-type timing; duty 0.75 is a crawl/walk (three feet down at all times in a four-leg gait).

**Free search (no `--stride`):** `search()` scans depth, stance centre and stride for the longest stride that satisfies the joint-angle, knee and servo-travel limits. Treat its large results with suspicion: they use far more servo travel than has been tested and have no collision data.

### Current baseline numbers (stride 115, lift 25, duty 0.75, T = 4 s, N = 100, start foot (122.24, -188.43))

| Quantity | Value |
|---|---|
| Stance | X from 122.24 to 7.24 mm at Y = -188.43 mm |
| Servo 1 travel | 0 to +29.4 deg (with the 30 mm sway: 0 to +31.3) |
| Servo 2 travel | -43.7 to +1.1 deg (with the sway: -42.7 to +1.6) |
| Roll travel (30 mm sway) | -8.8 to +8.5 deg of motor displacement, peak 15 deg/s |
| Smallest joint angle | 57 deg (largest 114) |
| Knee | 90 to 118 deg |
| Peak servo speed | 76 deg/s (servo 1), 99 deg/s (servo 2), in the swing |
| Body speed | 0.038 m/s |
| Static servo torque, 4.5 kg robot crawling (1.5 kgf per foot, stance) | servo 1 peak 16.4 / rms 15.2 kgf*cm; servo 2 peak 13.7 / rms 9.2 kgf*cm (48% / 44% of the DS3230's 34.5 kgf*cm at 6.8 V) |

Earlier sets (old frame, start at the model reference foot, validated in SolidWorks): stride 100 duty 0.5 (`d_stride100_*`), stride 140 duty 0.5 (`d_s140_duty50_*`), stride 100 duty 0.75 (`d_s100_duty75_*`), stride 115 duty 0.75 (`d_s115_duty75_*`). The displacement tables are still correct for that older start pose; only the frame of the foot-path CSVs differs.

---

## 6. Writing the Data Points CSVs and running them in SolidWorks

### 6.1 File format (what `write_tables` produces)

- Two files, one per motor: `<prefix>_motor1_deg.csv`, `<prefix>_motor2_deg.csv`.
- Two columns, `time_s, displacement_deg`, **no header row**, comma separated, CRLF line endings.
- Time starts at 0.0000 and increases strictly. Rows: `cycles x N + 1` (201 rows for 2 cycles of 100 samples). The last row (t = cycles x T) repeats the first sample's displacement (0) so the loop closes.
- Values rounded to 4 decimals with negative zero removed (`round(x, 4) + 0.0`).
- Displacement is relative to the t = 0 pose, positive per section 2.
- `<prefix>_foot_path.csv` has a header: `sample, X_mm, Y_mm, motor1_deg, motor2_deg, min_mu_deg, knee_deg, Z_mm, roll_deg` for one cycle. Use it to compare against the Trace Path export.
- `<prefix>_roll_deg.csv` (only with `--sway`) has the same two-column format; positive roll displacement swings the foot toward +Z (SolidWorks arrow as currently set, `ROLL_SIGN = -1`). If you reverse the arrow, flip `ROLL_SIGN`.

### 6.2 SolidWorks Motion Analysis setup (validated)

1. Study type Motion Analysis. **Gravity off, contacts off** for kinematic validation.
2. **RotaryMotor1** on the femur / servo 1 rotation about H. **RotaryMotor2** on the crank / servo 2 rotation about C. A third rotary motor on the roll hinge. Do not motor the rocker plate: it turns freely on its bearing. In the limb assembly the joints are hinge mates (redundant mates as bushings, which keeps motor torque valid but makes reaction forces at bushed joints stiffness-dependent).
3. Set the arrows so that positive is **clockwise for motor 1 and anticlockwise for motor 2** (Front view); for the roll motor, positive swings the foot toward **+Z**. Verify all three with the staged sign test (`--signtest`, 11 s): at the three hold times the foot must reach the predicted positions.
4. Motion type: **Data Points**. In the function, load the CSV and set the value type to **Displacement** (not Velocity). A velocity-type motor integrates the table (a 5 deg/s ramp gave 2.5 t^2 deg).
5. Both motors active, none suppressed. To hold one motor, give it an all-zero table (`sweep_hold_zero.csv`).
6. Set the study duration to the **last table row** (8.0 s for the baseline). Past the last row the Data Points function is extrapolated and the linkage locks up (we saw motor 2 run off to about +62 deg and "CylJnt ... locked up").
7. Start with the leg in the start pose (foot at `START_FOOT`, roll 0) and measure the foot (X, Y, Z) before running: a different start pose bends the whole path.
8. Add a Trace Path on the foot point F; plot or export it for comparison.
9. Motion Manager's interference flag checks bounding boxes only. Confirm real interference with Interference Detection or visual checks.

### 6.3 Importing

If SolidWorks reports invalid data: check that there is no header, the file ends cleanly, time is strictly increasing, and the value type matches. Tables can also be pasted into the Data Points grid.

---

## 7. From table to real servos

### 7.1 Chain of conversion

```
foot target F(t)  --IK-->  th1, th2  --(S, reference)-->  d1, d2 (deg)  --(horn calibration)-->  servo angle  -->  pulse width
```
The tables already contain `d1(t), d2(t)`, so for the baseline gait you only need the last two steps. For any other path, run `ik(F)` per point and apply section 4.6.

### 7.2 Servo angle and pulse width

```
alpha_k = ALPHA_REF[k] + SIGMA[k] * d_k            # servo angle in degrees
alpha_k = clamp(alpha_k, ALPHA_MIN, ALPHA_MAX)     # keep inside the safe range
pulse_us = PULSE_MIN + alpha_k / RANGE_DEG * (PULSE_MAX - PULSE_MIN)
```
- `ALPHA_REF[k]`: the servo's own angle when the leg is in the **reference pose**. Mount the horns so that this is mid-travel (90 deg of a 180 deg servo, 1500 us). Calibrate on the real leg.
- `SIGMA[k]`: +1 if a positive model displacement increases the servo's angle, -1 if not. This depends on how the servo is mounted and on whether it is a left or right leg. Check once with a small move.
- **DS3230 (180 deg version; likely to be replaced by the ST3215, see the blueprint)**, from the supplier datasheet and servodatabase.com (December 2026): pulse 500 to 2500 us for 180 deg, neutral 1500 us, dead band 3 us, refresh up to 333 Hz, 25T spline, 40 x 20 x 40 mm, about 60 g, 4.8 to 6.8 V, IP66, operating temperature -25 to 70 C. Rotation direction is listed as counterclockwise for increasing pulse: confirm on the bench when setting `SIGMA`.
- **Torque:** 34.5 kgf*cm at 6.8 V and 29.5 kgf*cm at 5.0 V (the PDF's "39.5 kg/cm at 5 V" is inconsistent with its own title and with the 6.8 V figure; torque rises with voltage). Speed about 0.17 s/60 deg at 6.8 V and 0.20 s/60 deg at 5 V.
- **Current:** the published figures are inconsistent (running 4 to 5 A, stall listed as 2.1 to 2.9 A). Measure stall and loaded current on the bench before sizing the supply.
- Needed servo range for the baseline: servo 1 about 28 deg, servo 2 about 48 deg, both inside 180 deg with the reference at mid-travel.

### 7.3 Running a table on hardware

```python
# one cycle = first N rows of the motor files (drop the closing row)
phase = ((now - t_start) / T) % 1.0
i = phase * N
d1 = interp(table1, i)       # linear is fine at N = 100; cubic if the swing looks rough
d2 = interp(table2, i)
write_pulses(servo_pulse_us(0, d1), servo_pulse_us(1, d2))   # refresh at 50 Hz or faster
```
- Update at least every 20 ms. The swing is the demanding part: the baseline asks for about 105 deg/s on servo 2.
- Alternative: port `fk`/`ik` and `d_path` to the controller and compute online. The maths is a handful of square roots and `atan2` calls.
- **Four-leg motor directions in SolidWorks:** servos 1 and 2 keep the same direction viewed from the robot's right side on all four legs; positive roll swings the foot outboard on every leg (blueprint section 3).
- For a four-leg robot, mirrored (left/right) legs use the same in-plane kinematics. Only `SIGMA` flips if the servo is mounted from the opposite face. Phase offsets are applied to `phase` per leg (to be defined in the four-leg stage).

### 7.4 Safety

- Clamp every command to the validated ranges (section 10), not just the servo's 180 deg.
- Ramp into the reference pose slowly at power-up and before any gait.
- The rated torque is a stall figure at a stated voltage. Do not assume continuous capability: keep continuous torque at or below about half of stall (about 17 kgf*cm at 6.8 V). Design mass is 4.5 kg including hose and nozzle: in a crawl the baseline leg then sits at about 50% of stall on servo 1 (section 4.5a), so keep the supply at 6.8 V (regulated) and the mass at or below that figure.

---

## 8. Validation record

| Test | Result |
|---|---|
| Servo 2 negative ramp, servo 1 held (80 deg of travel) | model matches trace to **0.09 mm RMS** over 401 points |
| Servo 1 ramp (velocity-type), servo 2 held | **0.046 mm RMS**; model keeps servo 2 at 0.00 to -0.05 deg; solver locked up at about +64.5 deg against the model's +65 deg closure limit |
| D-path, 100 mm stride, duty 0.5 | trace within **0.38 mm** of the ideal D (mean 0.03 mm); stance flat to 0.015 mm |
| D-path, 140 mm stride, duty 0.5 | within **0.08 mm** (mean 0.02 mm), no interference |
| D-path, 100 mm stride, duty 0.75 | within **0.06 mm** (mean 0.02 mm), no interference |
| Staged sign test in the limb assembly (new frame, 11 s) | servo 1 and servo 2 stages within **0.01 mm** of the prediction; roll reversed in sign (fixed with `ROLL_SIGN = -1`), then the whole trace agrees to **0.27 mm RMS**; the first trace sample is a solver start-up artefact |
| New-frame pin and axis check (4 December 2026) | every pin, axis and the foot within 0.01 to 0.1 mm of the model's predictions |

The 115 mm / duty 0.75 baseline was then run in the limb assembly in the new frame (5 December 2026): foot X within 0.12 mm and Y within 0.3 mm (planar) or about 1.0 mm (with roll), stance flat. An initial Z offset of about 6.8 mm came from the roll motor not being held; with the roll motor active at zero movement (not suppressed) both the planar and the sway sets follow their expected paths with no offset. A 10 N foot-load regression test in the limb assembly gave servo 1 0.822, servo 2 0.916 and roll 0.418 N*m against predictions of 0.822, 0.915 and 0.438.

P2 torque runs (7 December 2026, soft-start tables, gravity on, limb masses from CAD): steady-state peak and rms torques agree with the model's foot-force prediction to within 1 to 7% on servos 1 and 2 and 7 to 14% on the roll (all lower, i.e. conservative). At 1.5 kgf per foot servo 1 peaks at 1.50 N*m (44% of the DS3230's stall) with 34% rms; at 2.25 kgf 2.30 N*m (68%) and 53% rms. Leg weight alone is negligible (servo 1 rms 0.10 N*m).

Start-up transients: the gait tables begin at full speed, and the solver settles the initial pose in its first step, so the first torque values of a run are meaningless (hundreds of N*m against 1 to 2.5 N*m in steady state). Read peaks and rms over whole cycles after the first 0.5 to 1 s, or use the soft-start tables (`--softstart`: a 1 s ease-in from rest, 8.5 s run).

Lessons recorded: a wrongly set study duration (5 s for an 8 s table) and a start pose that differs from the table's start produced a distorted path in a roll test; an origin change moves every absolute coordinate but not the tables.

---

## 9. Change playbook

| If this changes | Do this |
|---|---|
| A part, pin position or link length | Re-measure that pin's **Center X / Y** in the reference pose, edit `PINS`, run `--check` and `--selftest`, regenerate tables, re-run the trace. If the reference pose itself moves, re-measure **all eight** points in one sitting. |
| The CAD reference pose changes (the foot can be flat on the floor at several heights) | Zero displacement in every table is the pose the leg is in at t = 0, so the CAD pose and the table start must agree. Either set the CAD back to the pose in `PINS`, or measure the foot point (X, Y) at the new reference pose and run with `--start-foot X Y`; the model recovers the servo angles from the foot position. |
| Foot pad or foot point | Measure the new trace point as F, then re-run everything. |
| Stride, lift, duty, period, cycles | Change the command-line arguments only. Read the printed travel and joint angle. Keep the joint angles above 30 deg and keep the study duration equal to `cycles x period`. |
| Motor mounting direction | Flip `S1` and/or `S2` in `leg_model.py` and in the SolidWorks motor arrows. Re-run a small test. |
| Servo model | Update `RANGE_DEG`, pulse limits and `ALPHA_REF` in section 7.2. |
| Study fails or goes haywire | Check in this order: value type (Displacement), study duration against last table row, suppressed motors, pose at t = 0, then joint angles and travel against section 4.5. |
| Trace does not match the model | Compare against the foot-path CSV, then use `ik()` on the trace points to recover the servo angles actually applied. That is how the velocity-type motor was found. |
| Roll axis moves or the roll servo changes | Re-measure the axis Center Y / Z in the frame of `PINS`, edit `ROLL_Y`, `ROLL_Z` (and `ROLL_SIGN` if the motor arrow flips), run `--selftest`, then `--signtest`. The planar model is unaffected. |
| The assembly origin moves (as on 4 December 2026) | Get the vector between the old and new origins, add it to every `PINS` entry, `ROLL_Y`, `ROLL_Z`, `FOOT_Z` and `START_FOOT`, run `--check` and `--selftest`, and confirm a few pins in SolidWorks. The displacement tables themselves do not change. |

---

## 10. Limits, untested ground and assumptions

- Model is planar (Front plane). Out-of-plane offsets and the Z positions of links are not modelled; the roll transform (4.8) is the only 3D element, with a measured axis position.
- No collision, compliance, backlash, friction or servo-speed model. Interference was checked visually and by Interference Detection only for the runs listed in section 8.
- Servo travel verified in Motion Analysis: servo 2 down to -80 deg (no solver failure) and servo 1 up to about +64 deg (locks up at about +65 deg). **Collision-free range is only demonstrated for the paths actually run**, roughly servo 1 0 to +30 deg and servo 2 -61 to +1 deg.
- Servo 1 negative and servo 2 positive beyond a few degrees have not been exercised.
- Practical stride ceiling from this reference pose is about 150 to 160 mm (joint angle 41 to 38 deg, servo 2 -68 to -75 deg).
- Gravity, ground contact and loads are off in all validation runs.
- Design mass is 4.5 kg including hose and nozzle. The torque estimates ignore leg mass, inertia, friction, slopes and steps, so the margin at 4.5 kg is thin (see blueprint).

---

## 11. Next stages (summary only)

Third servo (hip roll), single-leg tests, chassis and case, four-leg phasing, turning tables, motion-analysis torque and speed, FEA. These are in the project blueprint.

---

## Appendix A. File inventory

| File | Content |
|---|---|
| `leg_model.py` | the model, search, CSV writer  |
| `base_s115_duty75_*` (motor 1, motor 2, foot path) | **baseline gait**, new frame, start foot (122.24, -188.43, 53.77) |
| `base3_s115_duty75_sway30_*` (motor 1, motor 2, roll, foot path) | baseline plus a 30 mm lateral foot sway through the roll (test pattern) |
| `signtest_*` (motor 1, motor 2, roll, expected foot) | staged +10 degree sign test, 11 s |
| `poses_*` (motor 1, motor 2, roll, schedule) | 12 poses, each held 1 s, for interference inspection, 18.5 s (clean: no interference at plus or minus 20 deg roll) |
| `soft_*` (planar, sway, roll-zero and force tables) | soft-start versions of the baseline tables for motion-analysis torque runs; 8.5 s |
| `p2_1p5kgf_*`, `p2_2p0kgf_*`, `p2_2p25kgf_*` (force table, expected torque) | P2 foot-force tables (14.7, 19.6 and 22.1 N in stance) and the expected static torques from the foot force alone |
| `d_stride100_*`, `d_s140_duty50_*`, `d_s100_duty75_*`, `d_s115_duty75_*` | earlier validated sets, old frame and old start pose |
| `d3_s115_duty75_sway30_*` | superseded (old frame, old roll sign) |
| `crawl_stability.py` | four-leg stability margin and foot loads |
| `sweep_ramp_plus.csv`, `sweep_ramp_minus.csv`, `sweep_hold_zero.csv` | single-servo limit sweep tables (5 deg/s ramps, all-zero hold) |

## Appendix B. Source

The source is `leg_model.py` in the project files. It is no longer copied here, so there is only one version to maintain.

## Appendix C. Rebuilding `leg_model.py` from scratch (checklist)

1. Define `PINS`, `S1 = -1`, `S2 = +1`, and the helper functions `u`, `ang`, `rot`, `circ`, `side`, `angle_at` (section 4.1).
2. Build a `Leg` class that derives all constants and branch flags from `PINS` (4.2).
3. Implement `fk` (4.3) and `ik` (4.4). Return `None` when an intersection has no solution.
4. Implement `metrics` for the four transmission angles and the knee angle (4.5).
5. Implement `d_path` (section 5), `evaluate` (IK along a path, unwrap, FK for metrics, displacements per 4.6), `foot_jacobian` / `static_torque_kgfcm` (4.5a), `roll_foot` / `roll_ik` (4.8) and `search`.
6. Implement `write_tables` per 6.1: no header on the motor files, CRLF, strictly increasing time, closing row, `round(x, 4) + 0.0`.
7. Add the CLI: `--check`, `--selftest`, `--stride`, `--lift`, `--duty`, `--period`, `--cycles`, `--samples`, `--prefix`, `--header`, `--mu-min`, `--max-range`, `--load-kgf`, `--start-foot`, `--sway`, `--signtest`, `--poses`, `--p2force`, `--softstart`.
8. Acceptance tests: `--selftest` round trip about 1e-13 deg; `--check` differences under about 0.4 mm; the baseline command prints servo 1 travel 0 to +28.0 deg, servo 2 -47.4 to +0.6 deg, smallest joint angle about 54 deg; with `--load-kgf 5.0` the stance torques read servo 1 peak 57.9, servo 2 peak 45.5 kgf*cm.
