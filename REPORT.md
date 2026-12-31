# Speed planning for the Mario Kart challenge

Name: Henrique da Silva Couto (std no. **2463334**)
Date: {{BUILD_DATE}}

**4SC000 · Assignment 1 · Eindhoven University of Technology**

## 1. Problem formulation

The objective is to minimise the combined lap time $T_1+T_2+T_3$ using one controller for all three circuits [1]. The controller has access to the full centreline of each circuit. It must keep the kart within 4 m of that line while limiting steering to $\pm25^\circ$ and commanded acceleration to $[-6,4]$ m/s².

The supplied baseline completes all three laps in **96.58 s**. It uses the geometry of the road to steer, but requests the same speed on a straight as in a tight bend. This difference between the steering and speed controls motivates the proposed design.

## 2. Baseline controller

Every 20 ms, the simulator finds the point on the centreline closest to the kart. The steering target lies 6 m farther along the curve from that point. The controller measures the angle between the current heading and the direction to the target, then doubles this angle and applies the steering limit.

![Circuit 2 at 25.24 s in the baseline run. The view is rotated to align the heading with the horizontal axis. The highlighted curve measures 6 m along the road.](figures/baseline-steering.png)

In Figure 1, the kart is 1.46 m from the centreline. The target lies $6.69^\circ$ to the left of the current heading, giving a steering command of about $13.38^\circ$.

The speed controller requests **12 m/s (43.2 km/h)**. For example, at 10 m/s the speed error is 2 m/s. A proportional gain of 2 produces the maximum acceleration command of 4 m/s², regardless of the curvature ahead.

# 2.1. Effect of increasing the target speed

Four trials varied the constant speed target while keeping the steering preview at 6 m.

## Centreline offset and track clearance

At each simulation step, the **centreline offset** is the shortest distance between the kart's reference point and the centreline. The largest offset over a lap is the **maximum excursion**. Both are distances measured in metres.

The **clearance** is the distance remaining before the 4 m limit. At the 1.46 m offset in Figure 1, the clearance is 2.54 m. A negative clearance invalidates the lap, even if the kart immediately returns inside the boundary.

![Centreline offset through the same bend on circuit 2. The horizontal axis measures progress along the road. The vertical axis measures distance away from its centreline.](figures/baseline-offset.png)

## Constant-speed trials

| Target (m/s) | Total time (s) | Maximum excursion (m) | Valid laps |
|---:|---:|---:|---:|
| 12.0 | 96.58 | 3.6494 | 3 of 3 |
| 12.5 | 95.40 | 4.0023 | 2 of 3 |
| 13.0 | 94.62 | 4.3709 | 0 of 3 |
| 14.0 | 93.92 | 5.0018 | 0 of 3 |

Raising the target by just 0.5 m/s reduced the recorded total by 1.18 s. On circuit 2, however, the peak offset reached 4.00228 m. The excess was approximately **0.00228 m, or 2.28 mm**. The simulator checks the unrounded value. This small difference determines validity in the model, without implying millimetre accuracy on a real track.

A variable target allows higher speeds on straights and lower speeds in bends.

# 3. Unit 9 and time-optimal path following

The course also provides a starter controller that reduces speed for the tightest bend in a short preview window. Its target cannot exceed 12 m/s, even on a long straight. The starter completed the three circuits in 106.32 s, 9.74 s slower than the baseline.

Unit 9 presents a different formulation [2]. For a fixed geometric path of length $L$, the remaining decision is how quickly to traverse each part of it. If $s$ denotes distance along the path and $v(s)$ denotes forward speed, the travel time is

$$
T=\int_0^L \frac{ds}{v(s)}.
$$

The submitted controller takes the supplied centreline as the planning path. Each position receives its own speed reference. The steering controller then attempts to follow the path while the speed controller tracks that reference.

## 4. Mathematical formulation

On a bend of radius $R$, the magnitude of lateral acceleration is $v^2/R$. The corresponding expression for a path of varying curvature $\kappa(s)$ is $|\kappa(s)|v^2$. For a lateral acceleration budget $A$ and a speed ceiling $V$, the local speed limit is

$$
v_{\mathrm{limit}}(s)=\min\left(V,\sqrt{A/|\kappa(s)|}\right).
$$

For example, on a bend of radius 12.5 m, raising speed from 10 to 12 m/s increases lateral acceleration from 8 to 11.52 m/s². A **20% speed increase** therefore requires **44% more lateral acceleration** on the same line. With $A=8$ m/s² the local limit is 10 m/s. On a straight, the 20 m/s ceiling applies.

The squared-speed variable $b(s)=v(s)^2$ from Unit 9 also simplifies longitudinal planning. Since $ds/dt=v$, the chain rule gives

$$
\frac{db}{ds}=2v\frac{dv}{ds}=2\frac{dv}{dt}=2a_{\mathrm{tan}}.
$$

Over a distance $h$ with constant tangential acceleration $a$, this becomes $b_{i+1}=b_i+2ah$. The same relation determines how far the kart can accelerate after a turn and how early it must brake before the next one.

# 5. Controller implementation

The Unit 9 example [3] uses dynamic programming on a position–speed grid for a rest-to-rest manoeuvre. A lap permits a moving finish. The submitted controller instead applies two passes along the centreline, sampled every 0.5 m.

**Forward pass.** Starting from the local speed limits, each squared speed is capped at $b_{i-1}+2(4)h$. This limits the increase to what the kart can reach with 4 m/s² of acceleration over one step.

**Backward pass.** Working back from the next point, each squared speed is capped at $b_{i+1}+2(6)h$. This leaves enough distance to reach the next speed limit with a braking magnitude of 6 m/s² in the planning model.

![Circuit 2. The planned speed begins to fall near 72 m, roughly 19 m before the local limit drops. The shaded gap shows the effect of planning ahead.](figures/speed-plan.png)

## Braking distance and feedback preview

Slowing from 16 to 10 m/s with a constant deceleration of 6 m/s² requires

$$
d=\frac{16^2-10^2}{2\times6}=13\ \mathrm{m}.
$$

Although the speed controller reads the plan just 4 m ahead, the backward pass has already accounted for the bend. At 13 m before entry, the lookup falls 9 m before the bend, where the braking bound is $\sqrt{10^2+2(6)(9)}=14.42$ m/s. A kart travelling at 16 m/s therefore receives a braking command at that point.

The planner computes two laps and retains the second to reduce the influence of starting the calculation at rest. Every 20 ms, feedback uses twice the difference between the interpolated reference and longitudinal speed, clipped to the input limits. Steering retains the baseline law with a separately tuned preview.

# 6. Design of experiments

Each experiment varied two parameters while holding the others fixed. Every combination ran on all three circuits. The selection rule excluded incomplete or off-track laps, then required at least **0.20 m of clearance** on every circuit. This additional reserve is a design choice. Among qualifying configurations, the lowest combined lap time determined the selection.

## Experiment 1. Corner speed and braking

The first experiment paired four lateral acceleration budgets (7, 7.5, 8 and 8.5 m/s²) with two braking magnitudes (5 and 6 m/s²). Both previews remained at 4 m. The smaller braking magnitude calls for earlier braking. The larger one uses the full available command in the planning model.

At a lateral budget of 8 m/s², increasing planned braking from 5 to 6 m/s² saved 0.24 s. Clearance fell from 0.29 to 0.24 m, still above the reserve.

At 8.5 m/s² with full braking, circuit 1 gained another 0.26 s. Circuit 3 gained no time and exceeded the boundary by 11 mm. Gentler braking restored validity but left just 3 cm. The selected settings were therefore **8 m/s² lateral acceleration and 6 m/s² braking**. Appendix A lists both experiments in full.

## Experiment 2. Steering preview

The second experiment tested steering previews from 3 to 6 m at lateral budgets of 7 and 8 m/s². Planned braking remained at 6 m/s² and speed preview at 4 m. The table shows the results at the higher budget.

| Steering preview | Total at 8 m/s² | Clearance | Decision |
|---:|---:|---:|:---|
| 3 m | 92.92 s | 0.80 m | More room |
| 4 m | 92.64 s | 0.24 m | Selected |
| 5 m | 92.30 s | 0.05 m | Below reserve |
| 6 m | 91.84 s | −0.16 m | Off track |

At the lower budget all four previews passed, but the quickest took 93.12 s. At the higher budget even a one-metre change mattered. Going from 4 to 5 m would save **0.34 s** and leave less than 5 cm on circuit 3.

# 7. Lap times and track position

| Circuit | Baseline (s) | Planner (s) | Saved (s) | Peak offset (m) |
|:---|---:|---:|---:|---:|
| 1 | 29.44 | 28.86 | 0.58 | 3.2822 |
| 2 | 33.82 | 31.76 | 2.06 | 3.4116 |
| 3 | 33.32 | 32.02 | 1.30 | 3.7554 |
| **Total** | **96.58** | **92.64** | **3.94** | |

![Paths and speed over time. Red shows the planner and grey the baseline.](figures/results.png)

Circuit 2’s early peak reaches **19.89 m/s** against a baseline peak of 12.09 m/s. The karts reach bends at different times, so the table compares equal quarters of centreline distance. Positive values indicate seconds saved.

| Circuit | First quarter | Second | Third | Fourth |
|:---|---:|---:|---:|---:|
| 1 | −0.32 | 0.82 | 0.08 | 0.00 |
| 2 | 1.78 | −0.18 | 0.32 | 0.14 |
| 3 | 0.42 | 0.14 | 0.36 | 0.38 |

Circuit 2 saves **1.78 s in the first quarter alone**. Circuit 1 recovers its opening loss in the second quarter. Circuit 3 gains in every quarter but comes closest to the edge.

# 8. Discussion and limitations

## Contributions of steering and speed planning

The planner reduced total time from 96.58 to 92.64 s, a **4.08% improvement**. A separate comparison varied steering preview and speed control independently.

| Speed target | Steering preview | Total | Clearance |
|:---|---:|---:|---:|
| Constant 12 m/s | 6 m | 96.58 s | 0.35 m |
| Constant 12 m/s | 4 m | 97.76 s | 0.39 m |
| Planned | 4 m | 92.64 s | 0.24 m |
| Planned | 6 m | 91.84 s | −0.16 m |

Shortening the steering preview alone **cost 1.18 s**. At the same 4 m preview, switching to planned speeds **saved 5.12 s**. Together, the two changes saved 3.94 s. Keeping the original 6 m steering preview with planned speeds sent the kart off track twice.

The difference between peak speed and lap time explains part of the modest gain. The kart can approach 20 m/s for short stretches, but it also spends time below the baseline speed before bends. It loses time in two of the twelve quarters. A peak speed tells us little about the time saved over a lap.

## Scope for further improvement

The 5 m setting completed three valid laps in 92.30 s. Retaining the 0.20 m reserve cost 0.34 s and provided roughly 20 cm more clearance. Accepting the smaller clearance would raise the improvement to 4.43%.

A 10% improvement would require about **86.92 s**, another 5.72 s faster than the selected result. The experiments establish the best qualifying configuration within the tested combinations. They do not establish a lower bound on lap time.

## Limits of centreline planning

Steering can take the kart across a bend on a different radius from the centreline. The lateral budget therefore limits the planned speed without guaranteeing the actual lateral acceleration. A further experiment could optimise the path within the track boundaries and measure the resulting clearance on all three circuits.

The main trade-off occurred across circuits. **Circuit 2 contributed 52% of the total time saved, while circuit 3 determined the minimum clearance.** A design selected on circuit 2 alone would have missed the limiting case.

# Appendix A. Experiment tables

Each entry gives **total seconds / minimum clearance in metres**. Negative clearance means the lap set was invalid. Positive values below 0.20 m failed the additional reserve. Both stages used a 20 m/s ceiling and 4 m speed preview.

## A1. Steering preview fixed at 4 m

| Lateral budget (m/s²) | Braking 5 m/s² |        Braking 6 m/s² |
| ---------------------: | --------------: | ---------------------: |
|                    7.0 |    94.04 / 0.82 |           93.68 / 0.77 |
|                    7.5 |    93.34 / 0.55 |           93.06 / 0.50 |
|                    8.0 |    92.88 / 0.29 | **92.64 / 0.24** |
|                    8.5 |    92.56 / 0.03 |         92.38 / −0.01 |

## A2. Braking fixed at 6 m/s²

| Steering preview (m) | Budget 7 m/s² |         Budget 8 m/s² |
| -------------------: | -------------: | ---------------------: |
|                    3 |   93.76 / 1.22 |           92.92 / 0.80 |
|                    4 |   93.68 / 0.77 | **92.64 / 0.24** |
|                    5 |   93.50 / 0.59 |           92.30 / 0.05 |
|                    6 |   93.12 / 0.34 |         91.84 / −0.16 |

## A3. Input constraints

Following Unit 9 [4], verification used the supplied nonlinear bicycle simulator. Lateral tyre forces and yaw affect the kart’s longitudinal speed, so the commanded acceleration can differ from the actual change in speed. All 4,635 commands recorded before integration satisfied the input bounds.

| Circuit | Commands |    Steering (°) | Acceleration (m/s²) |
| :------ | -------: | ---------------: | -------------------: |
| 1       |    1,444 |  −22.12 to 7.80 |       −6.00 to 4.00 |
| 2       |    1,589 | −10.54 to 18.70 |       −6.00 to 4.00 |
| 3       |    1,602 | −15.57 to 14.77 |       −5.15 to 4.00 |

# Appendix B. Steering and speed comparison

## Lap times by circuit

The four combinations in Section 5 separate the effect of steering preview from the effect of changing the speed target. Each row uses the same initial conditions and vehicle model. All times are in seconds.

| Speed target | Preview (m) | Circuit 1 | Circuit 2 | Circuit 3 | Total |
|:---|---:|---:|---:|---:|---:|
| Constant | 6 | 29.44 | 33.82 | 33.32 | 96.58 |
| Constant | 4 | 29.84 | 34.20 | 33.72 | 97.76 |
| Planned | 4 | 28.86 | 31.76 | 32.02 | **92.64** |
| Planned | 6 | 28.84 | 31.32 | 31.68 | Invalid |

With a 4 m steering preview, speed planning saved 0.98 s on circuit 1, 2.44 s on circuit 2 and 1.70 s on circuit 3. The improvement on circuit 2 accounted for nearly half of the 5.12 s gain at this fixed preview.

## Boundary violations at 6 m preview

Extending the planned controller’s steering preview from 4 to 6 m saved only 0.02 s on circuit 1. The apparent gains of 0.44 s and 0.34 s on the other two circuits came with peak excursions of 4.162 m and 4.074 m. Both exceeded the 4 m limit. The recorded times show when the kart crossed the finish line, but neither lap qualifies for the combined score.

## Scope of validation

The simulator checks the distance from the kart to the centreline at each integration step. The smallest measured clearance was 0.2446 m. The 0.20 m reserve is a selection rule. It gives no guarantee about clearance between samples or under disturbances. Tuning and evaluation used the same three circuits. Performance on unfamiliar tracks remains untested.

## Course references

[1] TU/e, 4SC000. *Project 1 – Mario Kart Challenge*, pp. 1–5. Vehicle model, constraints and scoring.

[2] Duarte Antunes, Unit 9 lecture slides, *Numerical Methods in Optimal Control*, “A. Time-optimal path following”. Fixed-path timing and squared speed.

[3] Unit 9 companion notebook, *Time-optimal trajectories along a path, and for a robot arm*, Assignment 1.1. Discrete path-speed problem with centripetal constraints.

[4] Duarte Antunes, *Unit 9 – Numerical Methods in Optimal Control*, notes, p. 7, discussion of Figure 3. Verification through simulation.
