# Speed planning for the Mario Kart challenge

Name: Henrique da Silva Couto (std no. **2463334**)
Date: {{BUILD_DATE}}

**4SC000 · Assignment 1 · Eindhoven University of Technology**

One feedback controller completed all three circuits in **92.64 s**, improving on the supplied baseline by **3.94 s (4.08%)**. The largest gain came on circuit 2, where the kart could accelerate well above the baseline target early in the lap. Circuit 3 determined how little clearance we could afford.

| Circuit         |    Baseline (s) |     Planner (s) |      Saved (s) | Peak excursion (m) |
| :-------------- | --------------: | --------------: | -------------: | -----------------: |
| 1               |           29.44 |           28.86 |           0.58 |             3.2822 |
| 2               |           33.82 |           31.76 |           2.06 |             3.4116 |
| 3               |           33.32 |           32.02 |           1.30 |             3.7554 |
| **Total** | **96.58** | **92.64** | **3.94** |                    |

## Objective and constraints

The assignment [1] asks for one policy $\pi$ that minimises the sum of three lap times. Each lap starts from the supplied initial state and ends at the simulator's first valid finish crossing. For centreline $p_i$ and Cartesian position $P_i(t)$, the objective and track constraint are

$$
\min_\pi \sum_{i=1}^{3}T_i(\pi),\qquad
\min_s\|P_i(t)-p_i(s)\|_2 \leq 4\ \mathrm{m}.
$$

Steering is limited to $\pm25^\circ$ and commanded acceleration to $[-6,4]$ m/s². The same code and parameters apply to every circuit. The controller receives the centreline samples and progress along them, so it can anticipate a bend without identifying the circuit.

## Design choice

The baseline aims 6 m ahead and requests 12 m/s everywhere. That target leaves speed available on straights and gives no warning that the kart may need to brake before a tight turn. We use the centreline to compute a speed reference in advance and track it with feedback.

The key question is how fast the kart can travel **now** while still being able to slow down for the next bend. Unit 9 gives a useful way to express that question in distance coordinates.

# 1. From path geometry to speed

## Why square the speed?

In Unit 9, method A [2], the path is fixed and its timing is free. Let $s$ denote arc length, $L$ the path length and $\kappa(s)$ its signed curvature. For forward motion, define $b(s)=\dot{s}^2$. The travel time is

$$
T=\int_0^L \frac{ds}{\sqrt{b(s)}}.
$$

Larger $b$ reduces travel time wherever the constraints allow it. By the chain rule, $db/dt=2\dot{s}\ddot{s}$ and $db/dt=b'(s)\dot{s}$. For $\dot{s}>0$ this gives

$$
a_{\mathrm{tan}}=\tfrac12 b'(s),\qquad
|a_{\mathrm{lat}}|=|\kappa(s)|b(s).
$$

The first relation bounds how quickly squared speed may change with distance. The second gives a speed ceiling at each location. For lateral budget $A$ and top speed $V$, we initialise each grid point with

$$
b_i^{\mathrm{cap}}=\min\left(V^2,\frac{A}{|\kappa_i|}\right).
$$

On a straight the curvature term imposes no limit. With $A=8$ m/s² and $V=20$ m/s, a 12.5 m radius bend limits the reference to $\sqrt{8\times12.5}=10$ m/s. Doubling the radius increases speed by a factor of $\sqrt{2}$.

## How this relates to the Unit 9 example

The companion notebook [3] searches a position–speed grid by dynamic programming. It minimises the number of fixed time steps from rest to rest under speed, acceleration and centripetal constraints. We borrow the physical constraints and the separation of geometry from timing.

Our controller samples **distance** at fixed intervals and propagates speed bounds twice. It allows a moving finish. The actual kart can deviate from the reference path, so the fixed-path calculation alone cannot establish feasibility or minimum time for the full vehicle.

# 2. Planning and feedback

## Two passes over the centreline

The controller samples the centreline every $h=0.5$ m and estimates curvature with the supplied helper using a 1 m offset. Starting with the local caps, it applies the following updates in squared-speed form. The code stores speed and takes the square root after each update.

**Forward pass.** With available acceleration $a_+=4$ m/s², each point must be reachable from its predecessor.

$$
b_i\leftarrow\min(b_i,\ b_{i-1}+2a_+h).
$$

**Backward pass.** With braking magnitude $a_-=6$ m/s², the kart must be able to decelerate to the speed at the next point.

$$
b_i\leftarrow\min(b_i,\ b_{i+1}+2a_-h).
$$

For example, slowing from 16 to 10 m/s at 6 m/s² takes $(16^2-10^2)/(2\times6)=13$ m. A controller looking only 4 m ahead for curvature would see this bend too late. Here the backward pass has already lowered the reference upstream, before the feedback loop looks it up.

The planner duplicates the grid, sets the first speed to zero and retains the second lap. This reduces the effect of the artificial start on the reference. The simulator still starts at 0.1 m/s. The profile is cached while the geometry and tuning stay unchanged.

## Feedback every 20 ms

Let $e_\psi$ be the wrapped angle from the kart heading to the line joining its position to a centreline point 4 m ahead. Steering uses the supplied heading-error law. Speed feedback compares longitudinal speed $v_x$ with the interpolated reference another 4 m along the centreline from current progress.

$$
\delta=\mathrm{clip}(2e_\psi,-25^\circ,25^\circ),\qquad
a_x=\mathrm{clip}(2(v_{\mathrm{ref}}-v_x),-6,4).
$$

The two previews have different jobs. Steering preview changes the target point and therefore the driven path. Speed preview anticipates the response time of the speed loop. The speed lookup wraps at the finish line.

# 3. Choosing the parameters

## Selection rule

Each candidate ran on all three circuits. We rejected incomplete or off-track laps, then required an additional 0.20 m of clearance. This reserve is a design choice. The assignment itself allows excursions up to 4 m. We ranked remaining candidates by total time, using unrounded measurements for the checks.

## Stage 1 · Cornering and braking

With both previews at 4 m, we tested four lateral budgets and two braking magnitudes. Six of eight settings passed both checks. At a lateral budget of 8 m/s², raising planned braking from 5 to 6 m/s² saved 0.24 s while reducing clearance from 0.29 to 0.24 m.

Increasing the budget to 8.5 m/s² at the higher braking setting saved a further 0.26 s entirely on circuit 1. Circuit 3 gained no time and exceeded the boundary by 0.011 m. Reducing braking to 5 m/s² restored validity but left just 0.03 m. We retained **8 m/s² lateral and 6 m/s² braking**.

## Stage 2 · Steering preview

At the selected braking setting we tested steering previews from 3 to 6 m at two lateral budgets. The table shows the higher budget. Appendix A includes both sweeps.

| Preview (m) | Total (s) | Clearance (m) | Outcome        |
| ----------: | --------: | ------------: | :------------- |
|           3 |     92.92 |          0.80 | More clearance |
|           4 |     92.64 |          0.24 | Selected       |
|           5 |     92.30 |          0.05 | Below reserve  |
|           6 |     91.84 |        −0.16 | Off track      |

At 4 m, circuit 2 gained 0.32 s relative to 3 m, offset by a 0.02 s loss on each other circuit. At 5 m the controller saved another 0.34 s but left only 0.046 m on circuit 3. At 6 m both circuits 2 and 3 left the track. The lower lateral budget passed at every preview, but its best time was 93.12 s.

# 4. Where the time changed

![Planner (red) and baseline (grey). The upper panels show trajectories between track boundaries. The lower panels show longitudinal speed against elapsed time.](figures/results.png)

## Comparing the same stretch of road

The karts reach each bend at different times. To compare corresponding sections, we recorded the first sample reaching 25%, 50% and 75% of centreline length, then used the simulator finish time. Positive values below are seconds saved against baseline. Timing resolution is 0.02 s.

| Circuit | First quarter | Second | Third | Fourth | Total |
| :------ | ------------: | -----: | ----: | -----: | ----: |
| 1       |        −0.32 |   0.82 |  0.08 |   0.00 |  0.58 |
| 2       |          1.78 | −0.18 |  0.32 |   0.14 |  2.06 |
| 3       |          0.42 |   0.14 |  0.36 |   0.38 |  1.30 |

Circuit 2 accounts for 52% of the total gain. Its early speed peak reached 19.89 m/s, versus a baseline peak of 12.09 m/s. The first quarter alone saved 1.78 s. Circuit 1 started more slowly but recovered the deficit in its second quarter. Circuit 3 improved in all four quarters while leaving the smallest clearance.

# 5. What explains the improvement?

## Separating steering and speed control

The final controller changes two things at once. We reran both speed laws at both steering previews to isolate the effect of each change. The planned speed lookup stayed at 4 m throughout.

| Speed target    | Steering (m) | Total (s) | Minimum clearance (m) |
| :-------------- | -----------: | --------: | --------------------: |
| Constant 12 m/s |            6 |     96.58 |                  0.35 |
| Constant 12 m/s |            4 |     97.76 |                  0.39 |
| Planned         |            4 |     92.64 |                  0.24 |
| Planned         |            6 |     91.84 |                −0.16 |

At constant target speed, shortening steering preview cost 1.18 s. With steering held at 4 m, changing to planned speed saved 5.12 s. Together these changes saved **5.12 − 1.18 = 3.94 s**. The fourth row shows why the effects depend on each other. Keeping the original steering preview with planned speed invalidated two laps.

## Verification and limitations

Following the simulation check discussed in Unit 9 [4], we evaluated the controller in the supplied nonlinear bicycle model. Its state is $(X,Y,\psi,v_x,v_y,r)$, comprising position, heading, body-frame velocities and yaw rate. Lateral tyre forces and yaw couple the motion, so commanded acceleration can differ from the rate of change of $v_x$. Likewise $v_x$ only approximates progress along the centreline.

All 4,635 planner commands passed the input checks. Steering ranged from −22.12° to 18.70° and acceleration reached both limits. The smallest sampled clearance was 0.2446 m. The lateral budget constrains a reference based on centreline curvature. It provides no guarantee about actual lateral acceleration, continuous clearance between samples or performance on unseen tracks.

## Conclusion

The selected controller traded 0.34 s against the faster 5 m preview to retain the chosen reserve. The result is the fastest qualifying setting in these sweeps. A useful next experiment would vary the driven line within the track and repeat the same clearance checks, especially on circuit 3.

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

## A3. Command limits by circuit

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

## Why the fastest combination failed

Extending the planned controller’s steering preview from 4 to 6 m saved only 0.02 s on circuit 1. The apparent gains of 0.44 s and 0.34 s on the other two circuits came with peak excursions of 4.162 m and 4.074 m. Both exceeded the 4 m limit. The recorded times show when the kart crossed the finish line, but neither lap qualifies for the combined score.

## Course references

[1] TU/e, 4SC000. *Project 1 – Mario Kart Challenge*, pp. 1–5. Vehicle model, constraints and scoring.

[2] Duarte Antunes, Unit 9 lecture slides, *Numerical Methods in Optimal Control*, “A. Time-optimal path following”. Fixed-path timing and squared speed.

[3] Unit 9 companion notebook, *Time-optimal trajectories along a path, and for a robot arm*, Assignment 1.1. Discrete path-speed problem with centripetal constraints.

[4] Duarte Antunes, *Unit 9 – Numerical Methods in Optimal Control*, notes, p. 7, discussion of Figure 3. Verification through simulation.
