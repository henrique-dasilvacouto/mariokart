# Speed planning for the Mario Kart challenge

Name: Henrique da Silva Couto (std no. **2463334**)
Date: {{BUILD_DATE}}

**4SC000 · Assignment 1 · Eindhoven University of Technology**

## 1. Problem formulation

One controller must complete all three circuits in the shortest combined time $T_1+T_2+T_3$ [1]. The fastest valid configuration tested reduced the baseline time from **96.58 s to 86.26 s**, a saving of **10.32 s (10.69%)**. The experiments examine how the planning line, speed profile and feedback affect this time.

![Circuit boundaries, dashed centrelines and orange finish lines.](figures/circuits.png)

### 1.1 Constraints and design choices

Every 20 ms the controller returns a front-wheel angle and a longitudinal acceleration command [2]. All circuits share one parameter set.

| Fixed by the simulator | Chosen by the controller designer |
|:---|:---|
| Track edges 4 m either side of the centreline | Planning line within the track |
| Steering from $-25^\circ$ to $+25^\circ$ | Steering preview and gain |
| Acceleration command from $-6$ to $+4$ m/s² | Speed reference, preview and feedback law |
| Update interval of 0.02 s | Distance between speed planning points |

### 1.2 Track compliance

Excursion is the shortest distance from the sampled kart position to the **official centreline**. Moving the planning line leaves this reference fixed. Any excursion above 4 m invalidates the run.

The selected controller came closest to the boundary on Circuit 3. Its maximum excursion left a clearance of $4-2.49069=1.50931$ m.

<!-- pagebreak -->

## 2. Baseline controller

The supplied baseline [2] uses two proportional controllers. Each multiplies a tracking error by a gain and clips the result to the available command range. The steering target moves with the kart. The speed target stays at 12 m/s even as the measured speed changes.

![Baseline feedback loops. Each error is the reference minus the measured value. Both commands act on the same kart.](figures/feedback.png)

### 2.1 Steering geometry

The controller projects the kart onto the centreline and advances 6 m along the curve. The signed angle from the current heading to the resulting target is the steering error $e_\psi$. The steering request is $2e_\psi$.

![Circuit 2 at 25.24 s. The horizontal arrow shows the kart heading. The orange line points to the target.](figures/baseline-steering.png){width=60%}

In Figure 3 the target lies $6.69^\circ$ to the left, so the steering command is $13.38^\circ$. A $15^\circ$ error would request $30^\circ$, of which the actuator permits $25^\circ$.

### 2.2 Longitudinal feedback

At 10 m/s the baseline requests $2(12-10)=4$ m/s². Conversely, if a bend calls for 7 m/s while the kart travels at 12 m/s, the same gain of 2 s$^{-1}$ gives $2(7-12)=-10$ m/s². The controller limits this request to $-6$ m/s². A larger error cannot increase the braking command further.

Raising the constant target to 12.5 m/s reduced the total to 95.40 s but exceeded the Circuit 2 boundary by 2.28 mm. This failure motivates a speed reference that varies along the lap.

<!-- pagebreak -->

## 3. Mathematical formulation and controller design

### 3.1 Travel time along a fixed path

The supplied starter controller [2] examines the tightest bend in a short window and can only reduce the baseline target. It completed the three circuits in 106.32 s. A full-lap plan can also raise the target above 12 m/s where the road permits.

Unit 9 [3] separates the geometry of a path from the timing of motion along it. Let $s$ measure distance along a path of length $L$ and let $v(s)=ds/dt$ denote the planned speed. For positive speed, an element of distance $ds$ takes time $ds/v(s)$, giving the ideal traversal time

$$T=\int_0^L \frac{1}{v(s)}\,ds.$$

At constant speed, a 60 m straight takes 5 s at 12 m/s and 4 s at 15 m/s. Achieving the full second of saving would require entering the straight at 15 m/s and maintaining that speed to its end. The next bend can require braking before the straight ends.

### 3.2 Local speed limits

Following a circular arc of radius $R$ at speed $v$ requires lateral acceleration $v^2/R$. Doubling speed quadruples this demand. The planner assigns a lateral acceleration budget $A$ to estimate corner speeds. The simulator's longitudinal command limits govern acceleration and braking along the direction of travel.

With curvature magnitude $|\kappa|=1/R$ and a speed ceiling $V$, the local speed limit is

$$v_{\mathrm{lim}}(s)=\min\left(V,\sqrt{A/|\kappa(s)|}\right).$$

Both terms are speeds. On a straight, curvature imposes no restriction. The initial centreline plan used $A=8$ m/s² and $V=20$ m/s. Two illustrative bends show which restriction determines the target.

| Radius | Speed allowed by curvature | Local limit | Active restriction |
|:---|:---|:---|:---|
| 18 m | $\sqrt{8\times18}=12$ m/s | 12 m/s | Lateral budget |
| 72 m | $\sqrt{8\times72}=24$ m/s | 20 m/s | Speed ceiling |

The budget is a design choice. It provides a reason to brake for the 18 m bend, but it cannot guarantee track compliance. That depends on the trajectory produced by the steering and speed loops together.

<!-- pagebreak -->

### 3.3 Acceleration and braking along the path

Unit 9 uses squared speed $b(s)=v(s)^2$ [3]. The chain rule relates its spatial derivative to tangential acceleration $a$,

$$a=\frac{dv}{dt}=\frac{dv}{ds}\frac{ds}{dt}=v\frac{dv}{ds}=\frac{1}{2}\frac{db}{ds}.$$

For constant $a$ over a distance $h$, this gives $b_{i+1}=b_i+2ah$. Starting from the local limits, the planner lowers speeds in two passes.

- **Forward.** With at most 4 m/s² available, the next squared speed cannot exceed $b_i+2(4)h$.
- **Backward.** To reach the next speed with braking magnitude at most 6 m/s², the current squared speed cannot exceed $b_{i+1}+2(6)h$.

For the 18 m bend, slowing from 18 to 12 m/s under ideal constant braking requires $(18^2-12^2)/(2\times6)=15$ m. The backward pass therefore reserves **30 intervals of 0.5 m** before the bend.

![Initial centreline plan on Circuit 2. The shaded gap shows where acceleration or braking requires a speed below the local limit.](figures/speed-plan.png)

The Unit 9 notebook [4] uses a rest-to-rest manoeuvre with zero speed at both ends. The kart may cross the finish line at speed. The planner repeats the speed limits over two laps, starts the first profile at zero and retains the second lap. This reduces the influence of the artificial start on the reference. The simulator itself starts at 0.1 m/s [2].

### 3.4 Sampling and preview

At 12 m/s the kart travels about $12\times0.02=0.24$ m per update. The planner stores speeds every 0.5 m and interpolates between them. The selected controller aims 2.5 m ahead for steering and reads the planned speed 7.5 m ahead. That preview shifts the feedback response earlier. The braking distance is already accounted for in the backward pass.

<!-- pagebreak -->

## 4. Computational design of experiments

Each experiment varied a small set of factors together. Promising settings became controls for later comparisons. This reduced the simulation count but risked discarding settings that could become competitive after tuning.

![Evaluation of a candidate with one parameter set across all three circuits.](figures/doe-workflow.png)

Experiment 1 checks six references. Experiments 2–10 evaluate 550 combinations, including repeated controls. Experiment 11 adds three runs per circuit to isolate the effect of spatial sampling. The runner rejects incomplete laps, invalid commands and track violations before ranking total time in 20 ms steps. Clearance breaks ties in final selection.

### Sequence of engineering decisions

The first four experiments keep the kart aimed at the official centreline. They examine when to accelerate and brake, then how far ahead to steer. A preview is the distance along the path from the kart's projected position to a reference point.

| Experiment | Observation | Implication for the next comparison |
|:--------------|:----------------------------|:---------------------------------|
| 1. Constant speed | Raising the target from 12 to 12.5 m/s saved 1.18 s but crossed the Circuit 2 boundary by 2.28 mm. | A single target applies on straights and in bends. Plan slower corner entries while allowing faster straights. |
| 2. Braking | The fastest valid plan left 2.68 cm. Requiring 20 cm eliminated it and cost 0.08 s. | Enforce the official track limit. Examine whether the voluntary speed ceiling also costs time. |
| 3. Speed ceiling | Removing the ceiling helped with a 5 m steering preview and hurt at 1.5 m. | The effect of extra speed depends on steering. Compare a fixed target distance with one that shortens in bends. |
| 4. Steering | At the same lateral budget, variable preview saved 0.08 s. Both policies still followed the centreline. | Before selecting a policy, check whether its advantage survives a change of planning line. |

<!-- pagebreak -->

### From path geometry to controller selection

Changing the line changes the bends seen by the speed planner and the targets seen by the steering loop. The remaining comparisons revisit settings that looked settled while the centreline was fixed.

| Experiment | Observation | Engineering decision |
|:--------------|:----------------------------|:---------------------------------|
| 5. Planning line | With a 1 m offset amplitude, fixed preview overtook variable preview. The fixed policy saved 3.24 s against its own centreline run. | Keep both policies during tuning. A choice based only on the centreline would have eliminated the faster one. |
| 6. Feedback gains | Tuning the gains on the best fixed plan saved 1.30 s. That plan used the largest lateral budget tested. | Extend the budget range and bring back a path that ranked second at the previous budget. |
| 7. Path and budget | At 9.5 m/s², the 1 m amplitude failed on Circuit 3. Increasing amplitude to 1.2 m enabled a valid 87.20 s run. | Check whether any curvature limit is needed once the line and feedback have been tuned. |
| 8. Corner limits | Removing the limit caused all three laps to fail. Three bounded settings tied at 87.20 s. | Retain a corner limit. Use the tied setting with the greatest clearance for the feedback comparison. |
| 9. Speed feedback | Adding integral or derivative action cost one or two steps with both previews at 4 m. | Retain proportional feedback and test whether steering and speed need different preview distances. |
| 10. Separate previews | The 2.5 m steering and 7.5 m speed previews saved 0.94 s and left 1.509 m of clearance. | Freeze this candidate for verification. A separate question remains about the 0.5 m planning grid. |
| 11. Spatial grid | Redistributing the same points towards slow bends changed clearance but tied the uniform grid on time. | Retain the original grid. This sensitivity check uses the Experiment 3 plan and leaves the selection unchanged. |

<!-- pagebreak -->

### Experiment 1 — Baseline and reference checks

`python doe.py --experiment_1`

**Hypothesis.** A small increase in constant speed may improve total time while preserving track compliance.

**Method.** A 0.5 m/s increment tests this possibility with the original 6 m steering preview and both gains unchanged.

| Target | Total time | Minimum clearance | Outcome |
|:---|---:|---:|:---|
| 12.0 m/s | 96.58 s | 35.059 cm | Valid |
| 12.5 m/s | 95.40 s | $-0.228$ cm | C2 off track |

**Results.** The second run gained 1.18 s on the clock. Rounding its maximum excursion to two decimals would give 4.00 m and conceal the violation. The simulator checks the unrounded distance. The result rules out this particular increase at the original preview. It leaves open the possibility of gaining time on straights without carrying the same speed into bends.

The remaining checks reproduce the starter, two feasible speed plans and a planned run that leaves the track on C2 and C3. These checks cover both acceptance and rejection before the parameter sweeps begin.

### Experiment 2 — Braking and clearance

`python doe.py --experiment_2`

**Hypothesis.** The fastest feasible plan may already leave the 20 cm reserve adopted in the initial design.

**Method.** Comparing two selection rules on the same eight runs isolates the cost of imposing that reserve.

Both previews remained at 4 m with a 20 m/s ceiling. Four lateral budgets from 7 to 8.5 m/s² bracketed the initial 8 m/s². Planning with 5 or 6 m/s² of braking compared an earlier braking onset with use of the full available command.

**Results.** Seven combinations passed.

| Required clearance | Budget | Braking | Time | Actual clearance |
|:---|---:|---:|---:|---:|
| 20 cm | 8 m/s² | 6 m/s² | 92.64 s | 24.457 cm |
| 0 cm | 8.5 m/s² | 5 m/s² | 92.56 s | 2.677 cm |

Relaxing the selection rule saved 0.08 s. Both winning parameters changed, so the comparison cannot assign that saving to braking alone. Subsequent experiments report clearance and enforce the official boundary. The 20 m/s ceiling remained another voluntary restriction.

<!-- pagebreak -->

### Experiment 3 — Steering preview and speed ceiling

`python doe.py --experiment_3`

**Hypothesis.** Removing the ceiling may save time on straights, provided the steering preview remains suitable at the resulting speeds.

**Method.** The initial 20 m/s ceiling provided a conservative starting point for the straight sections. Removing it lets the next bend and the available braking distance determine how fast the kart can approach. The acceleration limits remain fixed. Six previews from 1.5 to 8 m spanned targets closer and farther than the baseline's 6 m. Crossing them with three lateral budgets and two ceiling settings produced 36 evaluations. Planned braking remained at 6 m/s².

**Results.** 21 combinations passed. At a common budget of 8 m/s², two matched pairs illustrate the interaction.

| Steering preview | 20 m/s ceiling | Uncapped | Change |
|:---|---:|---:|---:|
| 1.5 m | 103.24 s | 103.82 s | +0.58 s |
| 5 m | 92.30 s | 92.20 s | $-0.10$ s |

A trial at 1.5 m alone would have favoured retaining the ceiling. At 5 m the uncapped plan produced the fastest valid result in this sweep. The change in sign suggested testing whether the target distance should also vary within a lap.

### Experiment 4 — Fixed and variable steering preview

`python doe.py --experiment_4`

**Hypothesis.** A distant target on straights and a closer target in bends may improve on a fixed distance at equal lateral budget.

**Method.** For straight and bend settings $D_s$ and $D_b$, the preview is

$$D(\kappa)=D_b+\frac{D_s-D_b}{1+|\kappa|/\kappa_0},\qquad \kappa_0=0.05\ \mathrm{m}^{-1}.$$

At a radius of 20 m the preview is halfway between the settings. A 6 m straight setting and 4 m bend setting therefore give 5 m. Equal settings recover fixed preview.

Each of six budgets received seven fixed and seven variable trials, including a reversed 3 m straight and 6 m bend pair.

**Results.** Of 84 trials, 49 passed. At 8 m/s² the best variable preview took 92.12 s against 92.20 s for fixed preview. Raising the budget to 8.25 m/s² gave **91.96 s** with the 6 m and 4 m pair, leaving only 2.31 mm clearance.

The 0.24 s gap between the overall winners includes a budget change. Only 0.08 s separated the policies at 8 m/s². Both still aimed at the same centreline.

<!-- pagebreak -->

### Experiment 5 — Alternative planning lines

`python doe.py --experiment_5`

**Hypothesis.** Moving the steering target towards the inside of a bend and away from it on approach may improve time for both preview policies.

**Method.** The track limits remain fixed. Let $\mathbf{c}(s)$ denote the centreline and $\mathbf{n}(s)$ its left unit normal. Gaussian smoothing of signed curvature over two length scales gives a local estimate $\kappa_4$ and a broader estimate $\kappa_{12}$, with widths of 4 and 12 m. The candidate line is

$$\mathbf{p}(s)=\mathbf{c}(s)+d(s)\mathbf{n}(s),\qquad
d(s)=D\tanh\!\left(\frac{\kappa_4(s)-\kappa_{12}(s)}{0.02\ \mathrm{m}^{-1}}\right).$$

At a left bend, a curvature difference of $0.02$ m$^{-1}$ and $D=1$ m shift the target 0.76 m left. On approach the difference can reverse sign.

![Circuit 2, moving left to right. The 1 m amplitude shifts the target outside on entry and inside through the bend.](figures/planning-line.png){width=67%}

A wider entry can ease the turn. The planner recomputes curvature and speed for each line. Figure 10 compares the selected line with the driven trajectory.

Four plans received 12 amplitudes each. Zero retains the centreline.

**Results.** 43 of 48 runs passed. At a common budget of 8.25 m/s², the ranking reversed.

| Preview policy | Centreline | 1 m amplitude | Saving |
|:---|---:|---:|---:|
| Fixed 4 m | 92.42 s | 89.18 s | 3.24 s |
| Variable 6 m / 4 m | 91.96 s | 89.32 s | 2.64 s |

Variable preview led by 0.46 s on the centreline. With the shift, fixed preview led by 0.14 s and left 37.05 cm clearance against 2.92 cm.

<!-- pagebreak -->

### Experiment 6 — Planning and feedback refinement

`python doe.py --experiment_6`

**Hypothesis.** Feedback gains suited to the baseline may leave time available after the path changes.

**Method.** Two stages separate the effect of refining the speed plan from the effect of tuning feedback on that plan.

**Planning.** Amplitudes of 0.8, 1.0 and 1.2 m bracketed the preceding winner. The search extended the lateral budget to 9 m/s² and crossed it with 3 or 4 m speed preview and 5 or 6 m/s² braking. Both gains retained their baseline values.

**Feedback.** The fastest valid plan for each policy received all 49 pairs of seven gain levels from 1.5 to 6. The range included the original gain of 2 and extended beyond an exploratory upper value of 2.5. Steering gain is dimensionless and speed gain has units of s$^{-1}$.

| Preview | Experiment 5 | Refined plan | Tuned gains | Gain saving |
|:---|---:|---:|---:|---:|
| Fixed | 89.18 s | 88.66 s | 87.36 s | 1.30 s |
| Variable | 89.32 s | 89.24 s | 87.78 s | 1.46 s |

**Results.** 41 of 72 plans and 80 of 98 gain pairs passed. With fixed preview, steering gain 5 tied at speed gains 4 and 5 s$^{-1}$. The former left 15.22 cm clearance against 12.94 cm. The winning plan reached the largest budget tested. Only two plans had received the gain sweep.

### Experiment 7 — Path amplitude and lateral budget

`python doe.py --experiment_7`

**Hypothesis.** The discarded 1.2 m amplitude may allow a larger budget after tuning.

**Method.** Crossing two amplitudes, three budgets and the original and tuned gain pairs gave twelve combinations.

**Results.** Six passed. With tuned gains $(5,4)$ and both previews at 4 m, the result depended on the budget.

| Lateral budget | 1.0 m amplitude | 1.2 m amplitude |
|:---|---:|---:|
| 9.0 m/s² | 87.36 s | 87.38 s |
| 9.5 m/s² | C3 off track | 87.20 s |
| 10.0 m/s² | C3 off track | C3 off track |

The slower alternative at 9 m/s² became the only valid one at 9.5 m/s², saving 0.16 s. This raised the question of what the lateral budget contributes beyond the longitudinal limits.

<!-- pagebreak -->

### Experiment 8 — Curvature-based speed limits

`python doe.py --experiment_8`

**Hypothesis.** The acceleration and braking passes alone may suffice to keep the kart on track without a curvature-based speed limit.

**Method.** One run removed only the lateral budget from the Experiment 7 winner. A separate local comparison halved the amplitude and budget increments and tested both tied speed gains from Experiment 6.

**Results.** The unrestricted kart left the track on **all three circuits**. The acceleration pass limits how fast the kart can gain speed. The backward pass needs a lower speed ahead to trigger braking. With neither a global ceiling nor a corner limit, no bend supplied that trigger.

Nine of the 18 bounded trials passed. Three matched 87.20 s. At speed gain 4 s$^{-1}$, increasing amplitude from 1.2 to 1.3 m raised clearance from 3.32 to 7.78 cm. This provided a common plan for comparing feedback laws.

### Experiment 9 — Speed feedback with P, PI and PID

`python doe.py --experiment_9`

**Hypothesis.** Integral action may reduce persistent speed error, while derivative action may improve braking transitions.

**Method.** Both previews stayed at 4 m. Six proportional gains from 1 to 12 s$^{-1}$ extended the earlier range. Integral times of 1 and 3 s set how long a constant error takes to build one proportional contribution. Derivative times of 20 and 60 ms spanned one and three updates, with an 80 ms filter.

| Speed law | Valid / tested | Best time | Clearance |
|:---|---:|---:|---:|
| P | 4 / 6 | 87.20 s | 7.78 cm |
| PI | 5 / 12 | 87.24 s | 6.15 cm |
| PID | 2 / 24 | 87.22 s | 1.05 cm |

**Results.** The best P run reached an acceleration limit on 72.7% of updates. Extra control effort in the same direction cannot increase a saturated command. The observed gaps were only one or two simulation steps. The comparison supports retaining P for this plan while leaving the ranking at other previews open.

<!-- pagebreak -->

### Experiment 10 — Independent steering and speed previews

`python doe.py --experiment_10`

**Hypothesis.** With tuned gains, steering may benefit from a nearer target while speed feedback benefits from earlier warning.

**Method.** The search crossed six steering distances from 1.5 to 4 m, seven speed distances from 4 to 12 m and three budgets around 9.5 m/s². Five additional trials refined the best region.

**Results.** Of 131 evaluations, 130 passed.

Four matched runs isolate the preview effects at a budget of 9.5 m/s², amplitude of 1.3 m and proportional gains $(5,4)$.

| Steering preview | Speed preview 4 m | Speed preview 8 m |
|:---|---:|---:|
| 4.0 m | 87.20 s | 86.92 s |
| 2.5 m | 87.24 s | 86.28 s |

Shortening the steering preview alone cost 0.04 s. With the speed preview at 8 m, the same change saved 0.64 s. A search that accepted only immediate improvements from the 4 m pair could have rejected the shorter steering distance. The difference between the two effects was **0.68 s**.

The best coarse combination used 2.5 m for steering and 8 m for speed. Refinement reduced the speed preview to 7.5 m. The total fell from 86.28 to **86.26 s**, one simulation step. The 8 m setting retained slightly more clearance, 1.592 m against 1.509 m. The shorter speed preview won on measured time.

The selected combination saved 0.94 s relative to Experiment 9. Steering reached its limit on 9.2% of updates, up from 2.0% at the original preview pair. The improved clearance therefore coincided with more frequent use of the steering limit.

<!-- pagebreak -->

### Experiment 11 — Spatial grid sensitivity

`python doe.py --experiment_11`

**Hypothesis.** Allocating more planning points to slow bends may improve lap time without increasing the total number of points.

**Method.** Experiment 3 varied the speed ceiling and steering preview while keeping the 0.5 m grid fixed. This check returns to its uncapped centreline plan with 5 m steering preview, 4 m speed preview and an 8 m/s² budget. The selected offset controller remains unchanged.

For each segment of length $\Delta s_i$, the original plan gives an estimated travel time $2\Delta s_i/(v_i+v_{i+1})$. Summing these times gives a clock along the lap. Interpolating position at equal intervals on this clock moves points closer together where the kart travels slowly. At 10 m/s the kart covers half the distance it covers at 20 m/s in the same time.

![Circuit 2 approaching the bend from the left. Every third planning point is shown. Both grids have 672 points around the lap. The simulator still updates every 20 ms.](figures/spatial-grid.png)

Both matched grids use actual segment lengths through the closing interval. They retain 578, 672 and 653 points on the three circuits. The original controller assumes a full 0.5 m step across the lap boundary.

| Grid | C1 (s) | C2 (s) | C3 (s) | Total (s) | Clearance (cm) |
|:---|---:|---:|---:|---:|---:|
| Original | 28.92 | 31.42 | 31.86 | 92.20 | 4.632 |
| Uniform | 28.96 | 31.42 | 31.86 | 92.24 | 4.637 |
| Adaptive | 28.98 | 31.40 | 31.86 | 92.24 | 7.700 |

**Results.** Redistribution lost one step on Circuit 1 and gained one on Circuit 2. The 0.04 s gap to the original includes the change in closing interval treatment. Only the last two rows isolate redistribution. Neither had a time advantage.

<!-- pagebreak -->

## 5. Experimental results

### 5.1 Three-circuit comparison

The full replay reports the baseline, the initial plan, the fastest valid representatives of the controller comparisons and three grid controls. Clearance is the smallest margin across all three circuits. Savings use the same 96.58 s baseline throughout. Several experiments deliberately repeat a control, so successive savings cannot be added.

| Experiment and policy | Time (s) | Clearance (cm) | Time saved |
|:-----------------------------------|----------:|----------------:|--------------:|
| 1. Baseline | 96.58 | 35.059 | 0.00% |
| 1. Initial speed plan | 92.64 | 24.457 | 4.08% |
| 2. Braking | 92.56 | 2.677 | 4.16% |
| 3. Preview and ceiling | 92.20 | 4.632 | 4.54% |
| 4. Fixed preview | 92.20 | 4.632 | 4.54% |
| 4. Variable preview | 91.96 | 0.231 | 4.78% |
| 5. Offset, fixed preview | 89.18 | 37.053 | 7.66% |
| 5. Offset, variable preview | 89.32 | 2.915 | 7.52% |
| 6. Tuning, fixed preview | 87.36 | 15.217 | 9.55% |
| 6. Tuning, variable preview | 87.78 | 11.924 | 9.11% |
| 7. Path and budget | 87.20 | 3.316 | 9.71% |
| 8. Corner limits | 87.20 | 7.777 | 9.71% |
| 9. Speed P | 87.20 | 7.777 | 9.71% |
| 9. Speed PI | 87.24 | 6.147 | 9.67% |
| 9. Speed PID | 87.22 | 1.047 | 9.69% |
| **10. Preview tuning** | **86.26** | **150.931** | **10.69%** |
| 11. Original grid | 92.20 | 4.632 | 4.54% |
| 11. Uniform grid | 92.24 | 4.637 | 4.49% |
| 11. Adaptive grid | 92.24 | 7.700 | 4.49% |

Experiment 11 revisits the centreline reference. Its rows measure sensitivity to grid spacing and do not replace the Experiment 10 winner.

<!-- pagebreak -->

### 5.2 Where the lap time was saved

The table follows the fastest valid result available after each stage. The savings in seconds add to 10.32 s. The percentages in Section 5.1 are cumulative. A change between winners can include several settings, so the matched comparisons in Section 4 are needed to separate their effects.

| Design change | Time gained | What changed for the driver |
|:------------------|:-----------|:--------------------------------------------|
| Baseline to initial plan | 3.94 s | A constant speed request became a sequence of targets. The kart could accelerate along a straight and start braking before reaching a bend. Steering preview also shortened from 6 to 4 m. |
| Initial plan to Experiment 4 | 0.68 s | Removing the extra clearance rule admitted more plans. Removing the speed ceiling allowed higher targets on straights. Steering preview then varied with curvature. |
| Experiment 4 to 5 | 2.78 s | The driver could use the width of the road to set up a turn. A different approach changed both the steering targets and the speed plan. Fixed preview became faster. |
| Experiment 5 to 6 | 1.82 s | Refining the fixed plan saved 0.52 s. Stronger feedback saved another 1.30 s by changing the command for a given error. A 1 m/s speed deficit now requested 4 rather than 2 m/s². |
| Experiment 6 to 9 | 0.16 s | A larger path offset allowed a higher lateral budget. Several settings then tied. More complex speed feedback failed to improve that time. |
| Experiment 9 to 10 | 0.94 s | A driver can aim at a nearby point while anticipating the next change of speed farther down the road. Steering used 2.5 m and speed used 7.5 m. |

**Interpreting the largest changes.** Changing the line and tuning the plan and gains together accounted for 4.60 s between Experiments 4 and 6. The 2.78 s change between winners in Experiment 5 differs from the 3.24 s gain measured with fixed preview on both lines. The former compares the best available controllers. The latter holds steering policy constant.

<!-- pagebreak -->

### 5.3 Trajectories and speed along the circuits

Figure 8 compares three stages of the design. Each speed sample is located by projecting the kart onto the official centreline. This aligns the same bends across runs even when the controllers reach them at different times or follow lines of different lengths.

![Simulated trajectories within the official boundaries (left) and measured forward speed against centreline distance (right). Each row shows one circuit.](figures/results.png)

**Circuit 2.** At 50 m the selected kart travelled at approximately 19.9 m/s, compared with 19.3 m/s for the initial plan and 12.0 m/s for the baseline. At 80 m the selected kart had already slowed to 14.2 m/s, while the initial plan still carried 18.2 m/s. By 100 m both planned runs were near 7 m/s, below the baseline's 9.4 m/s. These values use linear interpolation between recorded samples.

The selected controller gained 4.08 s on this circuit despite travelling more slowly through part of the bend. Its peak speed of 21.0 m/s occurred about 57 m into the lap. The separate previews allow the kart to respond to the upcoming speed reduction while steering towards a much nearer point.

<!-- pagebreak -->

## 6. Controller selection and verification

The fastest valid run used a fixed steering preview of 2.5 m and a speed preview of 7.5 m. The proportional gains were 5 for steering and 4 s$^{-1}$ for speed. The planner used a 1.3 m offset amplitude, a 0.5 m grid, a lateral budget of 9.5 m/s² and planned braking of 6 m/s² without a global speed ceiling. The same settings applied on all three circuits.

| Circuit | Baseline (s) | Selected (s) | Saved (s) | Max. excursion (m) |
|:---|---:|---:|---:|---:|
| 1 | 29.44 | 26.68 | 2.76 | 1.94604 |
| 2 | 33.82 | 29.74 | 4.08 | 2.21456 |
| 3 | 33.32 | 29.84 | 3.48 | 2.49069 |
| **Total** | **96.58** | **86.26** | **10.32** | |

### 6.1 Independent track check

![Circuit 3 near the maximum excursion (dot). The dark boundaries remain fixed around the dashed official centreline.](figures/clearance.png){width=85%}

During replay the simulator supplied the original geometry. The verification run marked its waypoint and distance arrays read-only. A separate calculation projected every sampled position onto each original line segment, clipped the projection to its endpoints and took the shortest distance. All 4,316 distances agreed with the simulator within $10^{-14}$ m. A second check placed every sample between the closed inner and outer track edges. Circuit 3 left 1.50931 m of clearance. These checks cover sampled positions only.

### 6.2 Steering demand

Steering reached its limit on 398 of 4,316 updates (9.2%), compared with 86 of 4,363 (2.0%) for the 4 m preview pair. The extra clearance therefore came with more frequent use of full steering. Appendix C describes the implementation checks.

<!-- pagebreak -->

### 6.3 Planning and tracking across the three circuits

The maps show the full lap. Where lines overlap, the panels on the right separate them by plotting signed displacement from the centreline. Positive displacement is to the left in the direction of travel. The dashed zero line is the official reference. The track extends to $-4$ and $+4$ m.

![Selected controller on all three circuits. Orange shows the intended line and green the simulated kart position. Both use the same official progress coordinate.](figures/lines.png)

The planned displacement cannot exceed the 1.3 m amplitude. The actual trajectory exceeds that displacement on every circuit. For example, on Circuit 3 the kart reaches 2.49 m from the centreline while following a target within 1.3 m of it. Steering towards a point ahead allows the vehicle to depart from the intended line during a turn. Checking only the planned points would miss this tracking error.

<!-- pagebreak -->

## 7. Discussion and limitations

### 7.1 Clearance and performance

The 1.509 m clearance of the selected controller appears exceptional among the winners in Section 5. Within Experiment 10 it was close to the median of 1.502 m. Of the 130 valid runs, 103 left at least 1 m. These counts describe the chosen combinations. They do not estimate the probability of completing an unfamiliar circuit.

The matched runs below use the same path, gains and lateral budget of 9.5 m/s². Shortening steering preview alone increased clearance by 0.912 m despite costing 0.04 s. Advancing the speed reference alone improved both measures. The combination gave the largest clearance of these four runs.

| Steering (m) | Speed preview (m) | Time (s) | Clearance (m) |
|---:|---:|---:|---:|
| 4.0 | 4 | 87.20 | 0.078 |
| 2.5 | 4 | 87.24 | 0.990 |
| 4.0 | 8 | 86.92 | 0.791 |
| 2.5 | 8 | 86.28 | 1.592 |

A larger margin need not imply an opportunity to travel faster. Raising the budget in the last row to 10 m/s² still left 1.422 m, yet the time rose to 86.36 s. The speed lookup affects acceleration as well as braking. Lap totals alone cannot identify which transition caused the loss.

### 7.2 Search limits and stopping decision

The two-pass planner approximates motion along a prescribed line. It treats the longitudinal command bounds as available tangential accelerations. The simulated kart can deviate from that line, and its measured forward speed can differ from the planned speed. The lateral budget constrains the reference profile. It does not impose a physical limit on the kart's lateral acceleration.

The 550 controller-search evaluations sampled a sequence of restricted grids. For example, Experiment 6 tuned gains on only two plans. Experiment 7 recovered a discarded alternative, and Experiment 10 reversed the effect of shortening steering preview. Both results show why a range selected early in the search can conceal a faster combination.

The five local checks in Experiment 10 improved the coarse winner by one 20 ms step. This small gain and the successful independent replay motivated stopping. The checks were chosen after inspecting the grid. They provide no bound on improvements outside it. All three circuits contributed to tuning and evaluation.

<!-- pagebreak -->

### 7.3 Further investigation

**Feedback at the selected previews.** The first priority is to cross speed gain and lateral budget again at 2.5 m steering and 7.5 m speed preview. The current gains provide a control. Recording saturation and speed error alongside time would show whether changing gain alters the available command. Experiment 9 compared P, PI and PID only at 4 m previews.

**Steering demand.** Circuit 3 accounted for 205 of the 398 saturated steering commands. Plotting steering against distance would locate these events. A matched comparison with lower steering gain could quantify the time cost of avoiding saturation. A penalty on steering rate would change the objective and should be evaluated separately.

**Planning resolution and line geometry.** Repeating the final plan at 0.25, 0.5 and 1 m spacing would test sensitivity to curvature sampling and the closing segment. A second comparison could vary both smoothing widths alongside amplitude. The present search held those widths fixed. Joint optimisation of line and speed could explore paths outside this family.

**Transfer to other conditions.** Freezing the controller before testing unseen layouts or perturbed initial states would address a separate question about robustness. A higher feedback rate would also require a separate simulator study because the supplied integration period is fixed.

## 8. Conclusion

One controller completed all three circuits in **86.26 s**, reducing the baseline time by **10.32 s (10.69%)**. Its smallest sampled clearance was 1.509 m on Circuit 3. This was the fastest feasible configuration tested. Global optimality remains unproven.

Two comparisons explain the selection. Changing the planning line saved 3.24 s with fixed steering preview and reversed the ranking of the two preview policies. After gain tuning, shortening steering preview helped only at the longer of the two speed previews in the matched comparison. Reconsidering the two distances together yielded a further 0.94 s over the previous best. The selected design retains proportional feedback and uses separate targets for steering and speed.

## References

[1] TU/e, 4SC000. *Project 1 – Mario Kart Challenge*, pp. 1–5.

[2] TU/e, 4SC000. Supplied Python simulator and controllers, \texttt{mariokart.py}.

[3] Duarte Antunes, Unit 9 lecture slides, *Numerical Methods in Optimal Control*, “A. Time-optimal path following”.

[4] Unit 9 companion notebook, *Time-optimal trajectories along a path, and for a robot arm*, Assignment 1.1.

<!-- pagebreak -->

## Appendix A. Reproduction and experimental evidence

### A.1 Standalone controller

Run the following commands from the extracted `mariokart-henrique` directory. Environment creation is required only once. The environment specifies Python 3.12, NumPy 2.3 and Matplotlib 3.10.

~~~bash
conda env create -f environment.yaml
conda activate 4sc000-mariokart
python time_optimal_controller.py
~~~

The standalone script passes the submitted function directly to the supplied simulator. It requires no CSV input. The expected lap times are 26.68, 29.74 and 29.84 s. To check the replacement procedure in a separate copy of `mariokart.py`, replace only the definition of `time_optimal_controller` with the function of the same name from the standalone file. The supplied simulator already defines the required imports and helpers.

### A.2 Experiment replay

| Command | Approximate runtime | Output |
|:----------------------------------|:---------------|:-----------------------|
| `python time_optimal_controller.py` | Under 1 s | Three laps and total |
| `python doe.py --experiment_1` | 3 s | Six checks, no CSV |
| `python doe.py --experiment_10` | 1.5 min | Final preview sweep |
| `python doe.py --all` | 6 min | Eleven CSVs and summary |

These elapsed runtimes exclude environment setup and vary by computer. An individual experiment prints its hypothesis and detailed results. The full replay prints concise findings and the comparison in Section 5. The runner creates `output-experiments/` beside the script and replaces the corresponding files. Run in a second copy to preserve the supplied CSVs.

### A.3 Reading a result

Experiment 6 separates plans and gains into `experiment_6a.csv` and `experiment_6b.csv`. Other sweeps use the experiment number. In `experiment_10.csv`, filter for `a_lat_max` = 9.5 and `straight_m` = 2.5. Comparing `speed_look` values of 7.5 and 8 isolates the one-step difference between the finalists. The `margin_m` column uses metres.

The last row illustrates rejection. At 4 m for both previews and a budget of 10 m/s², the recorded total is 87.10 s. Circuit 3 reached 4.116 m excursion. The negative margin, `feasible` flag and `failure` field explain why this time is excluded.

<!-- pagebreak -->

## Appendix B. Experimental factors and controls

### B.1 Evaluation counts

Each evaluation applies one setting to all three circuits. The first experiment checks six references separately. The table counts repeated controls each time they appear. Experiment 6 contributes two files.

| Experiment | Construction | Valid / evaluated |
|:-----------------|:--------------------------------------|----------------:|
| 2 | 4 lateral budgets × 2 braking limits | 7 / 8 |
| 3 | 6 previews × 3 budgets × 2 ceilings | 21 / 36 |
| 4 | 14 preview pairs × 6 budgets | 49 / 84 |
| 5 | 4 plans × 12 amplitudes | 43 / 48 |
| 6A | 2 policies × 3 amplitudes × 3 budgets × 2 speed previews × 2 braking limits | 41 / 72 |
| 6B | 2 plans × 7 steering gains × 7 speed gains | 80 / 98 |
| 7 | 2 gain pairs × 2 amplitudes × 3 budgets | 6 / 12 |
| 8 | 1 unrestricted run + 18 local trials | 9 / 19 |
| 9 | 6 P + 12 PI + 24 PID | 11 / 42 |
| 10 | 6 steering × 7 speed previews × 3 budgets + 5 local checks | 130 / 131 |
| 11 | Original, uniform and adaptive grids | 3 / 3 |\n| **Total** | **1,659 circuit runs** | **400 / 553** |

### B.2 Centreline and offset comparisons

Distances are in metres, speeds in m/s and acceleration magnitudes in m/s². The steering gain is dimensionless. Speed gain is in s$^{-1}$. Experiments 1–10 use 0.5 m spacing for the two-pass planner. The ranges below describe the implemented search. Their endpoints are experimental choices.

**1–3.** Section 2 gives the baseline settings. Experiment 1 checks the baseline, starter, constant 12.5 target and three plans with budget 8, braking 6 and speed preview 4. Steering previews 4 and 6 use ceiling 20, while 5 is uncapped. Experiment 2 crosses budgets 7, 7.5, 8 and 8.5 with braking 5 and 6 at two 4 m previews and ceiling 20. Experiment 3 fixes braking at 6 and crosses steering previews 1.5, 3, 4, 5, 6 and 8 with budgets 7, 8 and 8.5, with and without ceiling 20.

<!-- pagebreak -->

**4–5.** The global ceiling remains absent from Experiment 4 onward. Each preview pair gives straight and bend distances, respectively. Fixed distances run from 3 to 6 in 0.5 m steps. Variable pairs are (5, 3), (6, 3), (6, 4), (7, 3), (7, 4), (7, 5) and (3, 6). Budgets are 7, 7.5, 8, 8.25, 8.5 and 9. The reversed pair tests whether shortening preview in bends matters.

Experiment 5 retains (5, 5) and (7, 3) at budget 8, plus (4, 4) and (6, 4) at 8.25. Amplitudes are $-0.5$, $-0.25$, 0, 0.1, 0.25, 0.5, 1, 1.25, 1.5, 2, 2.5 and 3. Both experiments retain speed preview 4, braking 6 and gains (2, 2).

### B.3 Refinement and feedback comparisons

**6–7.** Experiment 6A retains the latter two preview pairs and crosses amplitudes 0.8, 1 and 1.2 with budgets 8.25, 8.5 and 9, speed previews 3 and 4 and braking 5 and 6. Each gain in 6B takes values 1.5, 2, 2.5, 3, 4, 5 and 6. Experiment 7 compares gain pairs (2, 2) and (5, 4), amplitudes 1 and 1.2 and budgets 9, 9.5 and 10. Both previews are 4 and braking is 6.

**8.** The unrestricted control retains amplitude 1.2 and gains (5, 4). Local trials combine amplitudes 1.1, 1.2 and 1.3, budgets 9.25, 9.5 and 9.75 and speed gains 4 and 5. Steering gain remains 5.

**9.** At amplitude 1.3 and budget 9.5, proportional speed gains $K_p$ are 1, 2, 4, 6, 8 and 12. PI uses $K_i=K_p/T_i$ with $T_i$ of 1 or 3 s. PID adds $K_d=K_pT_d$ with $T_d$ of 0.02 or 0.06 s. Each lap starts with fresh feedback state. Both previews remain at 4 m through Experiment 9.

**10.** At amplitude 1.3, braking 6 and gains (5, 4), steering preview ranges from 1.5 to 4 in 0.5 m steps. Speed previews are 4, 6, 8, 9, 10, 11 and 12. Budgets are 9, 9.5 and 10. The five additional steering and speed pairs at budget 9.5 are (2.5, 7), (2.5, 7.5), (2.5, 8.5), (2.25, 8) and (2.75, 8).

**11.** All three grids share the Experiment 3 uncapped control. The uniform grid divides the lap into equal lengths. The adaptive grid uses equal estimated travel times. Both account for the actual distance from the last point back to the start.

<!-- pagebreak -->

## Appendix C. AI-assisted engineering methodology

### C.1 Development and review

The controller and experiments were developed using an AI-assisted approach. Anthropic’s Claude Haiku 5.5 supported the initial project setup. OpenAI Codex (GPT-6) helped explore alternative control strategies, implement and review the Python code, interpret simulation results, prepare figures and revise the report.

Each design cycle combined discussion of a driving problem with a practical check in the simulator. Proposed changes were reviewed and edited before running the comparisons locally. The measured lap times, track excursions and control commands then informed the next design decision.

For example, the first report described a controller that completed the three circuits in 92.64 s. Reading it again raised a question about three choices that had become part of the design. How much time could be saved by relaxing the 20 cm clearance reserve, removing the 20 m/s speed ceiling or allowing the kart to follow a different line? Experiment 1 retained the original plan as a reference. Experiments 2, 3 and 5 examined each choice in turn.

A second review revealed that the comparison of uniform and adaptive grid spacing could only be traced back to exploratory calculations. Adding Experiment 11 made it possible to repeat that comparison directly.

### C.2 Software design and version control

Git preserved the first controller and report while development continued on a separate branch. Recording each experiment alongside its findings made it possible to revisit earlier decisions, recover the settings behind a result and check whether a code change affected the kart’s behaviour.

The experiments and the standalone laps use the same `time_optimal_controller` function. For example, Experiment 11 changes the spacing of the planning points while retaining the same forward and backward passes. This isolates the effect of grid spacing without maintaining a second implementation of the planner.

### C.3 Verification

After integration, the standalone controller reproduced all 4,316 steering and acceleration command pairs from the experimental implementation. Running the circuits in reverse order after replacing only the permitted function in a copy of the supplied simulator gave the same three lap times. Section 6 describes the separate geometric check against the official centreline.
