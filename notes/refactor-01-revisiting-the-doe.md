# Refactor 01 — Revisiting the design of experiments

## A note to future Henrique

If you only reopen one development note from this project, start here. This is where the assignment became fun again.

The kart was already finishing in 92.64 seconds. The report looked finished. Then you took it to the iPad, slowed down and came back with questions in the margins. We worked through one page at a time. Why was the top of that speed curve flat? Who decided we needed another 20 cm? Could the spacing between points change with speed? And why aim for the middle of the road in the first place?

Those questions changed the experiment. Removing the ceiling and revisiting a steering setting we had discarded gave a valid 92.20 s trial. The adaptive grid you proposed also taught us something. It changed clearance, but the equal-point comparison tied on time. Both findings were worth keeping.

Remember how good it felt to understand the plots well enough to disagree with the decisions behind them. That was the Convergence Manifest in practice. Make room to think, let the computer do the repetitive work, and enjoy finding out when an idea is wrong. The most useful thing to take into the next project is that habit.

## Report versions and scope

**Refactor 01 takes the project from v1 to v2.** The refactor number counts redesigns. The report number counts completed editions.

- **v1 — [Archived report](../reference/REPORT-v1.pdf).** This is the exact PDF reviewed on the iPad, preserved from `main` at `5e3655b`. It documents the 92.64 s controller. The [runbook](assignment-runbook.md) records that first iteration.
- **v2 — [Completed report](../mariokart-henrique/REPORT.pdf).** The selected controller at `2c94b3d` completes the three circuits in 86.26 s. The 19-page report was completed at `2b10538`. See [Milestone D](#milestone-d--report-v2-ready-for-final-reading) for verification. Earlier entries preserve the reasoning at each stage.

Keep [REPORT.md](../REPORT.md) as the editable source and `REPORT.pdf` as the current hand-in. Leave archived PDFs unchanged. If a third edition is planned, save the completed v2 PDF as `reference/REPORT-v2.pdf` before starting Refactor 02. Record the source commit and verified result alongside its link.

The original 18 review notes follow this plan unchanged. Where earlier suggestions disagree, the decisions below describe the proposed direction.

### Second iPad review — reproducibility and interpretation

The first v2 PDF remains recoverable at `2b10538`. The current revision
has 24 pages. The decision tables on pages 5–6 and the time contributions
on page 15 serve different purposes. The former explain the next question.
The latter separate changes between winners from matched comparisons.

The review exposed a reproducibility gap in the exploratory grid check.
Experiment 3 always used the original grid. Experiment 11 now reproduces
the uncapped 5 m centreline comparison with three grids. The matched pair
tied at 92.24 s with 4.637 and 7.700 cm clearance. This check does not
test adaptive spacing on the selected offset line. The older 20 ms grid
variant remains exploratory and outside the report.

The DOE passes settings to the standalone controller. Both planning passes
now use segment lengths, with the original 0.5 m step as the default.
Compared with `2cedc13`, all 4,316 command pairs remained identical,
including in the function-only replacement check. A full replay in an
isolated folder took 263 s and reproduced all eleven CSVs byte for byte.
The 553 sweep rows include 400 valid rows plus 153 rejected rows.
The six reference checks are counted separately.

Appendix C explains student review, AI assistance, Git checkpoints and
verification. The first two commits credit Claude Haiku 5.5. The PDF
contains no private paths or commit identifiers.

## Why revisit a working controller?

The first iteration asked whether a curvature-based speed plan could beat the constant-speed baseline. It did. Reading the report page by page raised a harder question. **Which choices actually save time, and which only survived because other settings were held fixed?**

The clearest example is steering preview. At a constant 12 m/s target, shortening preview from 6 to 4 m cost 1.18 s. With planned speed, 6 m put the kart off track twice. The preferred steering setting depends on the speed law. Optimising one parameter, freezing it and moving to the next can hide those interactions.

The original 20 m/s ceiling and 0.20 m reserve helped establish a conservative first solution. Neither is required by the brief. The reserve even excluded a valid 92.30 s run. Keep both choices in the history so the change in reasoning is visible.

### Working principle from the Convergence Manifest

The iPad review, especially the questions about the flat speed peak and the 20 cm reserve, changed the direction of the work. Use the computer for repeatable comparisons. Use engineering judgement to decide which questions matter and what the evidence supports. Keep ideas that teach something, even when the simpler controller wins. Curiosity does not create an obligation to implement every idea. The goal is a result Henrique can explain and defend without reading a script.

## Evidence at the checkpoint

| Configuration | Combined time | Minimum clearance | Interpretation |
|---|---:|---:|---|
| Supplied baseline, 12 m/s, 6 m steering | 96.58 s | 35.06 cm | Valid reference |
| Supplied starter | 106.32 s | 137.59 cm | Short curvature window |
| First report, 20 m/s ceiling, 4 m steering | 92.64 s | 24.46 cm | Committed solution |
| Same settings, 5 m steering | 92.30 s | 4.63 cm | Valid under the actual rules |
| No ceiling, 4 m steering | 92.56 s | 24.46 cm | Review trial |
| No ceiling, 5 m steering | **92.20 s** | **4.63 cm** | Review candidate, 28.92 + 31.42 + 31.86 s |
| No ceiling, 5 m, matched adaptive grid | 92.24 s | 7.70 cm | Tied its matched uniform control, 92.24 s |

The 92.20 s candidate improves on the original baseline by 4.54%. It is a benchmark to reproduce, not a result of a broad search. A 20% gain would require 77.264 s or less. Treat that as a scale comparison, not a forecast. The review trials ran in memory. Recreate the key comparisons with the new runner before relying on them in a revised report.

## 1. Problem and decision rule

Minimise the sum of the three lap times. Apply the same controller, coefficients and scheduling law to every circuit. Circuit geometry and state are available, circuit identity cannot select the policy. Keep the supplied simulator, dynamics, tracks, integration and test files unchanged.

- A candidate qualifies only if every lap finishes, all inputs are finite and within bounds, and the simulator reports all three laps on track. A timeout, exception or invalid lap must never win on a short elapsed time.
- Compare unrounded excursion against the 4 m limit. Zero clearance passes. Record clearance and failure location for diagnosis. Do not optimise proximity to the edge or enforce an extra reserve.
- Rank valid totals in simulation steps to avoid floating-point tie breaks. Report equal times as ties. Prefer a simpler controller when times tie and show clearance alongside it. If no candidate qualifies, say so.
- Keep the fastest observed valid configuration distinct from any claim of global optimality. A failed trial below 3 m cannot establish a universal lower bound. If a winner lies on a search edge, examine that edge before drawing a conclusion.

## 2. Put the variables before the equations

The report should put a compact version of this inventory immediately after the objective. Distinguish imposed constraints, measured outputs and design decisions.

| Quantity | Current value | Status and purpose |
|---|---|---|
| Steering command | ±25° | Fixed actuator bound |
| Longitudinal command | −6 to +4 m/s² | Fixed actuator bounds |
| Centreline offset | ≤4 m | Fixed validity condition |
| Integration and feedback | 20 ms, 50 Hz | Fixed. Faster sensing belongs in discussion only |
| Position, heading, body speeds, yaw rate, progress, centreline | Provided by simulator | Inputs to feedback and planning |
| Travel time, peak offset, clearance, input extrema | Measured per lap | Outputs, never controller knobs |
| Constant target speed | 12 m/s baseline | Comparator. Test separately from the planned speed law |
| Reference path | Supplied centreline | Compare with a smooth offset line generated from geometry. Always score against the original track |
| Steering preview | 6 m supplied, 4 m reported | Test shorter and longer distances and one adaptive law |
| Speed preview | 4 m | Anticipates speed-loop response. Separate from steering |
| Steering and speed proportional gains | 2 and 2 s⁻¹ | Inherited, tunable independently |
| Lateral acceleration budget | 8 m/s² | Model-based corner limit, not a physical tyre constraint |
| Planned acceleration and braking | +4 and −6 m/s² | Bounds in the profile. Test conservative braking without changing actuator limits |
| Speed ceiling | 20 m/s | Reference case. Uncapped is a candidate |
| Planning grid and curvature offset | 0.5 m and ±1 m | Separate numerical choices. Compare equal point counts before varying density |
| Profile initialisation | Two passes over a duplicated lap, retain second lap | Hold fixed initially. Check wraparound and the last interval |
| PI or PID terms | Absent | Conditional experiment only if the error histories show a reason |

## 3. Equations and hypotheses

Unit 9 separates path geometry from timing. The corner bound comes from $|a_y|=|\kappa|v^2$. The forward and backward passes use $\Delta(v^2)=2a\Delta s$. Neither equation enforces actual track clearance. That check belongs to the nonlinear simulation.

**Is steering preview necessary?** In the present law the target is ahead of the nearest centreline point. At zero preview the direction is undefined on the line and points sideways off it. Zero is not a meaningful control case. A genuine alternative would use local tangent heading and signed cross-track error. Keep it separate from a positive-preview sweep.

**Does a shorter preview help specifically in bends?** Compare a fixed distance with a smooth geometry-based policy, for example

$$
L_\delta(s)=L_{\rm bend}+\frac{L_{\rm straight}-L_{\rm bend}}{1+|\kappa(s)|/\kappa_0}.
$$

Use a positive curvature scale in inverse metres and positive distances. The scale sets the halfway point. Equal distances recover the fixed controller exactly. Include a reversed pair to challenge the assumption that shorter is always better in bends. Compare against the best fixed preview under the same speed settings. A separate speed-based option is $L_\delta=\mathrm{clip}(v_x\tau,L_{\min},L_{\max})$ with $\tau$ in seconds. Do not combine both laws in the first test.

**Is the centreline a restriction?** The assignment bounds the kart’s position relative to the centreline. It does not require the kart to follow it. Preview already allows the driven trajectory to cut across bends. The untested decision is using the centreline for both aiming and calculating the speed limits. A wider arc may permit more speed but also add distance. Compare elapsed time, not radius alone.

For a first test, let $p(s)$ be the supplied centreline, $n(s)$ its unit normal and $d(s)$ a smooth signed lateral offset. The candidate path is $q(s)=p(s)+d(s)n(s)$. Setting $d=0$ must reproduce the existing planner. Use one geometry-based rule for every circuit, with no hand-picked corners. Start with one amplitude controlling a smooth outside–inside–outside line around isolated bends. Blend or suppress conflicting offsets in linked bends. Limit offsets to the track and reject discontinuities, self-intersections and invalid geometry.

Keep the original centreline for official progress, boundary checks and lap timing. For planning, recompute curvature and segment lengths on the candidate line. Map the simulator’s centreline progress to the corresponding candidate arc length before applying preview distances in metres. Check the lap seam. A feasible reference line does not guarantee a feasible driven trajectory.

**Does feedback need more than P?** Inspect speed error, heading error and saturation along the lap. Persistent bias motivates testing an integral term. Oscillation may justify a filtered derivative. Test one loop at a time against a tuned P control. Reset state per lap, limit integral windup, handle angle wrapping and avoid derivative kick. Setting added gains to zero should reproduce P. Do not assume PID wins. Compare simple P with PI and PID only where the extra state answers a specific question.

**Does the grid matter after steering changes?** Repeat the fixed versus speed-dependent grid comparison for finalists. Keep the same point count, curvature estimator, lap seam treatment and feedback. Use actual segment lengths in both passes. The first matched comparison in note 18 tied on time. No further grid complexity is justified by that result alone.

## 4. Computational DOE proposal

The current [doe.py](../mariokart-henrique/doe.py) already enumerates a Cartesian product. Extend that script rather than creating a second framework. Each row describes a controller and its active settings. Evaluate each row on all three circuits. Time integration within a lap is sequential. Independent rows are the natural unit of parallel work if timing warrants it.

### A. Reproduce and benchmark

Run the supplied comparators, 92.64 s reference, 92.20 s candidate and a known invalid case. Verify that they receive the expected classifications. Record wall time per three-lap configuration. Keep fixed-target tests on a consistent timeout basis because the simulator derives its default timeout from vx_ref. Do not change the supplied simulator.

### B. First crossed pilot

Proposed settings for discussion, not physical limits. Cross steering preview {1.5, 3, 4, 5, 6, 8} m with lateral budget {7, 8, 8.5} m/s² and ceiling {20 m/s, none}. That is **36 configurations and 108 laps**. Keep the original 0.5 m grid, 4 m speed preview, 6 m/s² planned braking and both gains at 2. This includes the two reference solutions and probes both sides of the earlier preview range.

Inspect per-circuit results and a preview-versus-budget heatmap with invalid cells marked. Keep promising regions, near-boundary failures and some contrasting configurations. Do not freeze only the first winner. Extend the range if an edge looks promising.

### C. Refine and compare steering policies

Use the pilot to select finer preview and lateral-budget values. Cross those with speed preview and planned braking, then vary both P gains around 2. Include a few wider combinations to check for missed interactions. Test the adaptive steering hypothesis above on the same settings. Compare the best fixed and adaptive designs with similar search effort. Keep exploratory findings separate from matched comparisons.

### D. Test the reference line separately

First compare the centreline and offset line with identical steering and speed settings. Then cross the path choice with fixed and adaptive preview. Include the zero-offset control and a few nonzero amplitudes in both preview families. This tests whether changing the line adds anything beyond the corner cutting already induced by preview. Only refine the line if results warrant it.

For each circuit record lap time, peak offset from the original centreline, driven distance and speed through the affected bends. Compare actual paths on the same plot with the official boundaries. A faster individual corner is evidence to inspect, not a reason to accept a slower or invalid three-lap total.

### E. Decide whether to expand

Review the error traces and results before deciding on PI/PID, alternate guidance or another grid study. A full grid with six values for eight independent factors has 1,679,616 configurations and 5,038,848 laps. Estimate runtime from the pilot before expanding. A matrix makes results easier to analyse but does not remove those simulations. Avoid duplicate rows for gains that are inactive in a given controller. Use a fixed seed if sampling wider regions. Stop when a further stage has no clear question or practical payoff.

### F. Verify the selected controller

Rerun the winning candidate from a clean process on the unchanged simulator. Reverse circuit order to check for state leakage. Reconcile command bounds, all three lap times, maximum excursions and the total with the recorded row. Test the function transplanted into the original simulator. Preserve the old reference in the results. Only then change the submitted defaults and regenerate figures. These circuits are both the tuning and evaluation set, so this is a reproducibility check, not an unseen-track test.

## 5. What the examiner should be able to reproduce

### One folder to submit, one copy to maintain

The [submission folder](../mariokart-henrique/README.md) contains the controller, unmodified simulator, experiment runner and report. The [root README](../README.md) covers authoring tools, local CSVs and manual packaging. The original report and development notes stay outside the hand-in.

### Examiner workflow

From the extracted hand-in with the environment active, use
`python time_optimal_controller.py` for the submitted controller.
The [examiner README](../mariokart-henrique/README.md) lists the separate
DOE commands. Start with `python doe.py --experiment_1` and reproduce all implemented
stages with `python doe.py --all`. See decision 4.1 for the report and video.

Proposed flow for a single figure in the report and a brief explanation in the video:

```text
Select factors and controller family
               ↓
Generate unique configurations
               ↓
Run the same policy on all three circuits
               ↓
Check completion, inputs and track bounds ── failed → record reason
               ↓ valid
Rank totals and show ties → rerun selected configuration
```

Record settings, controller family, time and excursion per circuit, input extrema, feasibility, failure reason, total and minimum clearance. Retain full precision in the data. Print a short summary with the number tested, number valid and best tested settings. Include a fast verification command and a documented optional full search. Keep generated scratch data out of the hand-in.

Report order: problem and constraints → parameter inventory → Unit 9 derivation and control diagram → computational experiment design → valid results, rejected alternatives and interactions → limitations. Use neutral language and keep internal notes out of the academic report. For the four-minute video, demonstrate the winning run and one comparison that changed the design. Show the search flow rather than reading loops or running a long sweep live.

## 6. Review gates and proposed commits

Commit this note and `reference/REPORT-v1.pdf` together on `main` first. Then create `experiment/controller-doe` from that commit. Keep the original report and validated controller available on main until the revised work has been reviewed. Henrique controls all Git operations.

| Checkpoint | Evidence to review before proceeding | Suggested commit subject |
|---|---|---|
| 0. Plan | Agree on the objective, pilot, path comparison and hand-in | `docs: archive report v1 and plan the computational DOE for v2` |
| 1. Layout | Run the existing controller and sweep from the renamed folder | `refactor: consolidate the simulator, controller and DOE in mariokart-henrique` |
| 2. Reference checks | Reproduce reference results and reject invalid runs | `test: establish lap-time and feasibility checks for controller comparisons` |
| 3. Pilot | Inspect timings, valid regions and failures | `feat: run reproducible parameter sweeps across all three circuits` |
| 4. Steering | Compare adaptive preview with tuned fixed preview | `feat: evaluate curvature-based steering preview against fixed distances` |
| 5. Path | Compare zero offset with alternative lines at matched settings | `exp: compare centreline and offset paths under fixed and adaptive steering` |
| 6. Refinement | Record gain interactions and reasons for stopping or expanding | `exp: refine feasible settings and compare feedback laws` |
| 7. Selection | Verify independent replay and original simulator compatibility | `feat: apply the best verified controller settings` |
| 8. Communication | Verify the extracted hand-in, timings, report, plots and video | `docs: publish report v2 with reproducible experiments and validated results` |

## Report v2 agreed structure

This expands checkpoint 8. Commit the plan separately before drafting A.
Aim for 16–19 pages including references and appendices. Let the evidence
determine the final length. Use descriptive headings, formal third-person
prose and SI units. Keep development history, Git references and personal
notes outside the submitted report.

**Central question.** How did changes to the speed plan, planning line and
feedback affect the fastest valid three-circuit time? Open with the measured
result, then show how the evidence led to it. Keep the experiment numbers
identical in the report, code, CSVs and video.

| Section | Purpose and evidence | Target pages |
|---|---|---:|
| 1. Problem formulation | Define the common controller, summed lap time, mandatory limits and measured outputs. Show the three circuits and separate fixed constraints from design choices. | 1 |
| 2. Baseline controller | Draw both proportional feedback loops acting on one kart. Follow with steering geometry and the constant-target failure on C2. | 1 |
| 3. Mathematical formulation and controller design | Connect Unit 9 to traversal time, curvature, squared speed and the two planning passes. Show the speed profile. Introduce offset geometry when Experiment 5 motivates it. | 2 |
| 4. Computational design of experiments | Explain simulation, rejection and ranking. Give the ten experiments 5–7 pages including the decision table, a workflow diagram and the key matched comparisons. | 5–7 |
| 5. Experimental results | Compare milestone times and clearance. Show trajectories and speed against official distance for the baseline, initial plan and selected controller. Highlight the Experiment 10 interaction. | 2 |
| 6. Controller selection and verification | Give the final parameters, per-circuit results, independent geometry check, command comparison and steering saturation. | 1 |
| 7. Discussion and limitations | Explain unsuccessful trials, range sensitivity, stopping rationale, limits on generalisation and prioritised further work. | 1 |
| 8. Conclusion | State the 10.32 s saving and the strongest supported design conclusions. Describe the fastest feasible setting tested. Global optimality remains unproven. | ½ |
| Appendices and references | A covers reproduction, runtimes and CSVs. B records factor levels, units, rationale, controls and counts. Cite the brief, supplied code and course sources where used. | 2–3 |

### Writing the mathematical examples

For each central equation, introduce the driving situation, define symbols
and units, substitute numbers, then explain the physical consequence.
Distinguish illustrative calculations from sampled simulation results.
Reuse the same bend where possible so the reader can follow one decision.

| Concept | Worked example and interpretation |
|---|---|
| Steering feedback | A target 6.69° left of the heading gives 13.38° with gain 2. A 15° error requests 30°, so the kart receives the 25° limit. Label the target bearing and steering command separately. |
| Speed feedback | At 12 m/s, a 7 m/s reference gives −5 m/s error. Gain 2 s⁻¹ requests −10 m/s². The brake command saturates at −6 m/s². Explain why pressing harder cannot increase the command. |
| Traversal time | An ideal 60 m straight takes 5 s at 12 m/s and 4 s at 15 m/s. State the constant-speed assumption before introducing acceleration and braking. |
| Corner speed | At 8 m/s² and radius 18 m the local limit is 12 m/s. At radius 72 m it is 24 m/s, reduced to 20 m/s by the initial ceiling. Both arguments of the minimum are speeds. |
| Squared speed and braking | Derive the spatial update from the chain rule. Entering the 18 m bend at 12 m/s from 18 m/s requires (18² − 12²)/(2 × 6) = 15 m under ideal constant deceleration. Show the backward pass reserving 30 half-metre intervals. |
| Sampling and preview | At 12 m/s the kart travels about 0.24 m in 20 ms. Separate that displacement from the 0.5 m grid and the selected 2.5 m steering and 7.5 m speed previews. The latter is not the braking distance. |
| Track compliance | On C3 the maximum official excursion was 2.49069 m, leaving 4 − 2.49069 = 1.50931 m. Show official boundaries, centreline, planning line and actual trajectory on one bend. |

### How the experiments carry the argument

Use the [decision table](#report-draft--how-the-investigation-evolved) as
the backbone of Section 4. Each entry leads into a short investigation.
Embed the engineering question in the hypothesis, justify ranges and fixed
controls, present measured results and rejection reasons, then identify the
uncertainty that motivates the next experiment. Place the individual command
beside the comparison. Give the strongest interactions space in the main
text and move exhaustive factor inventories to Appendix B.

- **1–3.** A constant target fails at a bend. Speed planning introduces
  a voluntary clearance reserve and ceiling. Removing the ceiling has
  opposite effects at different steering previews.
- **4–5.** Adaptive steering wins on the centreline. Changing the planning
  line reverses the ranking at the matched budget. Explain the distinction
  between path tracking and official track compliance here.
- **6–8.** Tuning only the best plans can discard a useful runner-up.
  Reintroducing it reveals a path–budget interaction. Removing the budget
  entirely eliminates anticipatory braking in this planner.
- **9–10.** P wins the tested speed-loop comparison at 4 m previews.
  Reopening both previews after tuning yields 86.26 s. The feedback ranking
  remains conditional on the earlier previews. Quantify the increase in
  steering saturation and the one-tick difference between the two finalists.

Explain the adaptive-grid tie as an exploratory check outside the numbered
runner. Distinguish retrospective range rationales from hypotheses actually
tested. Count the 550 sweep rows as evaluations, including repeated controls.
Keep invalid runs visible and separate from the feasible ranking.

### Review and commit sequence

| Milestone | Review before committing | Suggested commit subject |
|---|---|---|
| Plan | Agree on scope, examples and review sequence. Only this note changes. | `docs: agree report v2 structure and experiment-led writing plan` |
| A | Sections 1–3. Check worked calculations, physical meaning, course references, two feedback loops and planning diagrams. | `docs: explain the kart dynamics and speed planner with worked examples` |
| B | Section 4. Trace all ten hypotheses, controls, findings and transitions to the runner and CSV evidence. | `docs: connect ten controller experiments through their design decisions` |
| C | Sections 5–6. Open Section 5 with the full three-circuit summary from `python doe.py --all` covering all ten experiments, strategy variants, total time, minimum clearance and percentage saved against the baseline. Check figures against the saved data, 4316 command pairs and independent centreline distances. | `docs: compare controller performance and verify the selected trajectory` |
| D | Sections 7–8, appendices and references. Check the build, figure labels, page flow, hand-in instructions and final PDF. | `docs: complete report v2 with limitations and reproduction guidance` |

For validation, record that the official arrays were read-only during
replay. Distances recomputed independently at all 4316 sampled positions
agreed within 10⁻¹⁴ m. Closed track-edge polygons also contained all
samples. Limit the claim to the simulator's sampled kart positions.

Appendix A should distinguish the short controller run from the roughly
six-minute DOE replay. Explain how to inspect a failed row and a matched
pair in `output-experiments/`, including Experiment 6's two files. For the
four-minute video, prepare the full summary beforehand and demonstrate a
short comparison live. Keep the archived PDF unchanged.

### Milestone A — Draft ready for review

Sections 1–3 occupy four pages, followed by working references. The active
draft replaces the previous results narrative. The complete first edition
remains in `reference/REPORT-v1.pdf`. The circuit overview and feedback
diagram are generated by `experiments/controller_figures.py`.

The examples distinguish measured steering and clearance from illustrative
braking calculations. The 18 m bend connects the 12 m/s corner limit to
15 m of ideal braking and 30 planning intervals. The speed profile shows
the initial capped plan. Section 4 will explain why the ceiling was removed
and why the steering and speed previews were tuned separately.

Checked the course brief, supplied baseline, Unit 9 slides and path-speed
notebook. Built with `sh build-report.sh` and inspected the five rendered
pages. The trajectory overlay and independent distance check belong in C.

### Milestone B — Computational DOE ready for review

Section 4 occupies pages 5–11. The workflow and decision table introduce
the ten experiments. Each command sits beside its hypothesis. The path
comparison on page 8 and the preview comparison on page 11 show why the
ranking of a design choice depends on what else is held fixed.

Checked the 550 sweep rows in the ten existing CSVs, including repeated
controls. Verified lap sums and minimum clearance for feasible rows.
The six reference cases and exploratory equal-point grid comparison are
separate. No simulator rerun was needed for this writing milestone.
Rebuilt the PDF and checked page flow. Milestone C adds the trajectory
comparisons and independent validation of the selected controller.

### Milestone C — Results and verification ready for review

Pages 12–14 compare the 16 replay summary rows, align three controllers by
official distance and show C3 at maximum excursion. At 80 m on C2, the
selected kart was already down to 14.2 m/s against 18.2 m/s for the initial
plan. The comparison uses interpolated forward speed at the same progress.

Replayed the three controllers and compared the selected defaults with
the winning Experiment 10 CSV settings through the DOE wrapper. All 4,316
command pairs matched. The official arrays were read-only. Independent
segment distances differed by at most 9.16 × 10⁻¹⁵ m and every sampled
position lay between the track-edge polygons. Steering saturated on
129, 64 and 205 updates respectively. Rebuilt and inspected the PDF.
The earlier comparison with the pre-deployment policy is recorded below.

### Milestone D — Report v2 ready for final reading

The 19-page PDF closes with limitations, stopping rationale, future work,
conclusion and references (15–16), reproduction instructions (17) and
factor levels and counts (18–19). Experiment 10's median valid clearance
was 1.502 m, close to the winning 1.509 m. At 2.5/8 m previews, increasing
the budget from 9.5 to 10 m/s² cost 0.08 s despite ample clearance.

Rebuilt the PDF and checked page flow. Confirmed 397 valid evaluations in
550 saved rows. Replayed the standalone controller and six reference checks.
Replacing only the function in an in-memory copy of the supplied simulator
reproduced 29.84, 29.74 and 26.68 s in reverse order. No full sweep rerun
or change to simulator files. The course brief (p. 4) requires the function
and a video of at most four minutes. Record the video after final reading,
include the local CSV folder in the manual archive and omit Python caches.

## Decision log

### Stage 1 — Self-contained hand-in

Starting from `2f76b11`, renamed `submission/` to [mariokart-henrique/](../mariokart-henrique/README.md) and moved the original DOE there. Historical paths in the appendix refer to v1. The controller, simulator, tests, tracks, environment and current PDF are byte-identical to the checkpoint. The DOE now writes its CSV beside the script.

An isolated copy reproduced 28.86, 31.76 and 32.02 s (92.64 s total). The eight-setting sweep produced seven on-track configurations, six meeting the old reserve. The fastest on-track row took 92.56 s with 0.03 m clearance. Applying the v1 reserve recovered 92.64 s. The report build produced nine pages at the new location in a temporary workspace.

### Stage 2 — Reference and feasibility checks

Starting from `086a3bb`, run `python doe.py --experiment_1` inside the hand-in folder. An isolated run took 2.71 s for 18 laps, about 0.45 s per three-lap configuration. The 36-row pilot should take roughly 16 s sequentially at this rate. No CSV is written by the check.

| Case | Total (s) | Minimum clearance (m) | Expected result |
|---|---:|---:|---|
| Baseline | 96.58 | 0.35059 | Valid |
| Starter | 106.32 | 1.37595 | Valid |
| Report v1 | 92.64 | 0.24457 | Valid |
| Uncapped, 5 m preview | 92.20 | 0.04632 | Fastest valid reference |
| Capped, 6 m preview | 91.84 | −0.16236 | Reject C2 and C3 |
| Baseline target 12.5 m/s | 95.40 | −0.00228 | Reject C2 before rounding |

The starter's peak offset was 2.62405 m, correcting the earlier clearance and runbook entries. The original eight-row sweep still ranked 92.56 s first and rejected 92.38 s on C3. Separate in-memory checks covered exact boundary equality, excess by 1 µm, incomplete laps, exceptions and invalid commands. No controller defaults changed.

### 3. Crossed pilot

Starting from `427b23f`, run `python doe.py --experiment_3` in the hand-in folder.
Section B’s full grid gave 36 distinct settings and 108 laps. An isolated
rerun took 14.07 s and produced a byte-identical CSV. At that rate the
eight-factor example above would take about 7.6 days sequentially.

**Total time in seconds** · Each budget (m/s²) pairs a 20 m/s ceiling with
no ceiling (∞). 🟢 valid under 93 s · 🟡 valid at least 93 s · 🔴 invalid.
The colours help locate quick runs. Only simulator feasibility determines eligibility.

| Preview (m) | 7 / 20 | 7 / ∞ | 8 / 20 | 8 / ∞ | 8.5 / 20 | 8.5 / ∞ |
|---|---|---|---|---|---|---|
| 1.5 | 🟡 100.18 | 🟡 100.44 | 🟡 103.24 | 🟡 103.82 | 🟡 104.72 | 🔴 105.22 |
| 3 | 🟡 93.76 | 🟡 93.68 | 🟢 92.92 | 🟢 92.84 | 🟢 92.78 | 🟢 92.72 |
| 4 | 🟡 93.68 | 🟡 93.58 | 🟢 92.64 | 🟢 92.56 | 🔴 92.38 | 🔴 92.30 |
| 5 | 🟡 93.50 | 🟡 93.40 | 🟢 92.30 | 🟢 92.20 | 🔴 91.98 | 🔴 91.88 |
| 6 | 🟡 93.12 | 🟡 93.02 | 🔴 91.84 | 🔴 91.74 | 🔴 91.48 | 🔴 91.38 |
| 8 | 🔴 91.72 | 🔴 91.60 | 🔴 90.34 | 🔴 90.24 | 🔴 89.96 | 🔴 89.86 |

**21 of 36 passed.** The earlier uncapped candidate remains fastest at
5 m and 8 m/s². Moving from 4 to 5 m at the original ceiling saved 0.34 s.
Removing the ceiling at 5 m saved another 0.10 s. Together these explain
the 0.44 s improvement over v1.

| Circuit | Lap (s) | Maximum excursion (m) | Clearance (m) |
|---|---|---|---|
| 1 | 28.92 | 3.47457 | 0.52543 |
| 2 | 31.42 | 3.76035 | 0.23965 |
| 3 | 31.86 | 3.95368 | 0.04632 |

**Why vary preview?** With no ceiling, the fastest valid preview shifts
from 6 to 5 to 3 m as the budget increases. At 8.5 m/s², 4 m misses C3
by just 10.8 mm. At 8 m/s², 6 m fails on C2 and C3. Even the effect of
the ceiling changes sign. At 1.5 m and 8 m/s² removing it costs 0.58 s,
whereas at 5 m it saves 0.10 s. These totals alone cannot identify the cause.

**Next checkpoint** — refine fixed preview around 3–6 m, especially near
the C3 boundary. Probe above 8.5 at 3 m because that edge still has
0.594 m clearance. Compare curvature-based preview on matched settings
and search budgets. Keep the 1.5 m case for trace inspection and the
92.20 s run as the reference. Controller selection remains open.

### 4. Does shorter preview in bends help?

From `7a04b02`, run `python doe.py --experiment_4` inside the hand-in folder.
Use the curvature law above with κ₀ = 0.05 m⁻¹, putting the midpoint at
a 20 m radius. This is a trial scale. The bend endpoint is approached as
curvature increases. It is not a switch at the entrance to a bend.

Test fixed distances 3–6 m in 0.5 m steps against (straight, bend) pairs
(5,3), (6,3), (6,4), (7,3), (7,4), (7,5) and the reversed (3,6) in metres.
Keep the pilot's uncapped speed settings. Each family gets 42 trials.
The reversed pair never won. One reversed pair cannot rule out that strategy.

| Budget (m/s²) | Best fixed (m) | Time (s) | Best adaptive (m) | Time (s) |
|---|---|---|---|---|
| 7 | 6 | 93.02 | 7 → 5 | 92.94 |
| 7.5 | 6 | 92.26 | 7 → 5 | 92.22 |
| 8 | 5 | 92.20 | 7 → 3 | 92.12 |
| 8.25 | 4 | 92.42 | 6 → 4 | 91.96 |
| 8.5 | 3.5 | 92.56 | 5 → 3 | 92.32 |
| 9 | 3.5 | 92.54 | None valid | — |

**What did steering alone buy?** Holding the budget at 8, adaptive preview
saved 0.08 s and increased minimum clearance from 46.32 to 63.76 mm.
The best settings across budgets saved 0.24 s over fixed preview. That
comparison changes both steering and budget. At 8.25 the 6 → 4 policy
took 28.80, 31.36 and 31.80 s. C3 reached 3.997689 m excursion, leaving
2.31 mm. This passes the supplied test. Repeatability says little about
tolerance to disturbances. At 9 all adaptive trials failed.

**Checks.** 26 fixed and 23 adaptive settings passed. All 12 overlapping
fixed rows matched pilot lap times, excursions and failure diagnostics.
An isolated rerun reproduced the CSV byte for byte in 57.39 s. A separate
replay of the winner in C3, C2, C1 order confirmed all three results.

**Next checkpoint** — compare offset paths against zero offset at matched
settings. Carry forward the 5 m fixed and 7 → 3 adaptive cases at 8, plus
the 6 → 4 candidate at 8.25. Keep official timing and boundaries unchanged.
Reserve gain and braking refinement for the later stage.

### 4.1. Make the experiment the thread through the report and video

Starting from `77002b5`, preserve the questions that changed the design.
The iPad review exposed how easily an assumption such as the 20 cm reserve
can disappear behind a final number. Give the reader a way to challenge
each decision by running the same comparison.

| Command after `python doe.py` | Question for the report | Evidence to show |
|---|---|---|
| `--experiment_1` | Can the results and failures be reproduced? | 96.58 s baseline and the 12.5 m/s rejection on C2 |
| `--experiment_2` | What did the extra reserve cost in this grid? | 92.64 s selected versus 92.56 s feasible |
| `--experiment_3` | How do preview and ceiling interact? | 92.64 → 92.30 → 92.20 s at 8 m/s² |
| `--experiment_4` | Does adaptation help at the same budget? | 92.20 → 92.12 s at 8 m/s², then 91.96 s at 8.25 |
| `--all` | Can the investigation be replayed independently? | Live summary of stage winners, clearance and savings from baseline |

**Submission decision.** Keep the archived PDF in reference/ only. Identify
the 92.64 s initial design by its 4 m steering preview and 20 m/s speed cap
in both the reference checks and the summary. Explain the original 0.20 m
selection reserve in the report alongside the braking sweep. This preserves
the reasoning without requiring the reader to consult an earlier edition.

**Report v2.** Open with the objective, physical limits and baseline feedback
loops. Put the quick check beside the baseline. Follow with the variable
inventory, Unit 9 equations and DOE flow diagram. For each experiment give
the hypothesis, controlled comparison, measured outcome and question it
raised next. Print the relevant command next to the evidence. Include
rejections and the matched grid tie, clearly identifying any exploratory
results outside the runner. Close with the performance progression,
clearance, limitations, selected controller and the full replay command.
Keep v1 archived and revise the report after controller selection.

**Video.** Open the hand-in folder, run the quick check and explain one
rejection. Start the full replay while showing the report's controller
diagram and experiment table. Return to the live summary and explain why
0.08 s and 0.24 s answer different questions. End on the selected solution.
Use the report as a visual aid. The existing recording cues cover v1.

**Verification.** An isolated replay completed in 80.21 s. All three CSVs
matched the individual runs byte for byte.

**Maintenance.** Register each new experiment once in `EXPERIMENTS` so
the individual command and full replay use the same code. Add refinement
when implemented. No extra summary file or packaging step.

### 5. Is the centreline restricting performance?

From `3219f76`, run `python doe.py --experiment_5`. Compare the four finalists below
at identical signed amplitudes. Both families initially won at the largest
amplitude tested (1 m), so extend the same grid through 3 m. The final sweep
includes the original trials. It yielded 43 valid settings out of 48 in
34.40 s (144 laps). All four zero-offset rows exactly matched Stage 4.
An isolated `--all` replay took 111.30 s and reproduced all four CSVs byte for byte.

| Steering (m) | Budget (m/s²) | Centreline (s) | 1 m amplitude (s) | Saved (s) |
|---|---|---|---|---|
| Fixed 5 | 8 | 92.20 | 89.56 | 2.64 |
| Adaptive 7 → 3 | 8 | 92.12 | 89.58 | 2.54 |
| Fixed 4 | 8.25 | 92.42 | 89.18 | 3.24 |
| Adaptive 6 → 4 | 8.25 | 91.96 | 89.32 | 2.64 |

**Geometry.** Estimate signed curvature from successive edge headings.
At the nearly uniform course waypoints, smooth it with two periodic Gaussian
kernels (standard deviations 4 and 12 m). Apply the left normal shift
`A tanh((k4 − k12) / 0.02)` with curvature in inverse metres. The difference
emphasises local bends and blends nearby turns. These scales are exploratory
choices. The sign of the curvature handles both directions. The shape does
not guarantee an ideal apex. Reclose the loop, reject collapsed or crossing
segments and map official progress to cumulative distance on the new line.
Recompute steering and speed limits there. Keep scoring on the supplied track.

**Interpretation.** At 8.25 m/s² the adaptive policy won on the centreline
by 0.46 s. Fixed preview won by 0.14 s at 1 m. The winning laps took
27.84, 30.48 and 30.86 s with 0.37053 m minimum clearance on C3. Changing
the path changes both targets and planned speeds, so the 3.24 s matched
gain cannot be attributed solely to distance. Across all three circuits the
planned line shrank from 935.15 m at amplitude 1 to 922.77 m at 3, yet
the three-circuit fixed 4 m total rose to 96.34 s. At 6 → 4, amplitude
0.5 failed on C3 while 1 passed. Feasibility is not monotonic.

**Next checkpoint.** Refine near 1 m with both steering families and test
speed preview and braking before selecting a controller. These results rank
the tested combinations only. Preserve the centreline comparisons.

### Presentation checkpoint after Stage 5

Starting from `e9ab0b5`, use one experiment number in the code, examiner
README, future report and video. The earlier stage numbers in these notes
track development work. Keep them separate from examiner-facing numbers.
Use `python doe.py --experiment_N` for one comparison or `python doe.py --all`
for the complete argument. Choose an explicit experiment to avoid starting a sweep by accident.

1. **Baseline.** Raising the constant target saves time but breaks the C2
   boundary. Use the other references as checks for the experiments ahead.
2. **Braking.** Compare feasible plans with and without the extra 20 cm
   reserve. Separate that selection decision from the physical braking limit.
3. **Preview and ceiling.** At the same lateral budget, show why removing
   the ceiling has opposite effects at 1.5 m and 5 m preview.
4. **Variable steering.** Compare at 8 m/s² before discussing the best
   adaptive setting at 8.25 m/s².
5. **Planning line.** Compare each winning path to its own zero-offset
   control. Revisit which steering family wins when geometry changes.

**Code walkthrough.** Open `doe.py` with the five experiment functions folded.
Expand Experiment 5 to show the four plans, offset range and comparison
with the matching zero-offset run. Open `doe_utils.py` only to explain
a specific calculation such as the path normal or arc-length mapping.
Keep the simulator constants and submitted policy in their original files.

**Verification.** After removing the aliases and implicit braking sweep, an isolated
`python doe.py --all` run took 110.70 s. All four CSVs matched the pre-refactor results byte for
byte.

For the video, run the full sequence and use the findings as prompts.
Show a matched pair in the CSV if a change needs explanation. The final
table compares milestones against the original baseline. The next comparison
will be Experiment 6. Keep these numbers stable when adding it.

### 6. Planning and feedback refinement

Starting from `50bc223`, run `python doe.py --experiment_6`. The speed gain
is now an optional controller argument with the supplied default of 2 s⁻¹.
The simulator and default policy are unchanged.

**Part A.** Retain fixed 4 m and adaptive 6 → 4 m steering. Cross amplitudes
0.8, 1 and 1.2 m with budgets 8.25, 8.5 and 9 m/s², speed preview 3 or 4 m
and braking magnitude 5 or 6 m/s². Both gains stay at 2. Of 72 trials, 41
passed. Each winning plan kept 4 m speed preview and 6 m/s² braking.
Fixed kept 1 m amplitude and raised the budget to 9. Adaptive used 1.2 m
and 8.5. Both Experiment 5 controls reproduced their original times.

**Part B.** The first 3 × 3 gain sweep peaked at the upper corner (2.5, 2.5)
for both plans. Its 88.02 s fixed result justified extending the grid.
Cross steering and speed gains at 1.5, 2, 2.5, 3, 4, 5 and 6 independently.
The expanded sweep includes the pilot and repeats both Part A winners.
80 of 98 passed. Total runtime for both parts was 130 s on this machine.

| Preview | Control | Best plan | Best tuned | Planning gain | Feedback gain |
|---|---:|---:|---:|---:|---:|
| Fixed | 89.18 | 88.66 | 87.36 | 0.52 | 1.30 |
| Adaptive | 89.32 | 89.24 | 87.78 | 0.08 | 1.46 |

All times in seconds. Feedback gains are conditional on the selected plans.
The comparison between families also changes the plan. A reverse-order
gain sweep independently recovered both sets of ties, including adaptive
(4, 5) and (4, 6). No exhaustive joint optimum is claimed.

**Why keep both fixed results?** At steering gain 5, speed gain 4 produced
26.86 / 30.16 / 30.34 s. Gain 5 gained one tick on C1 and lost it on C2.
C3 limited clearance to 15.22 and 12.94 cm respectively. A separate C3,
C2, C1 replay confirmed both. Both touched the steering limit for 28 updates
on C1. Carry (5, 4) forward for its larger margin at equal time. The runner
still prints every tie and imposes no extra reserve.

**Next decision.** The fixed lateral budget reached the tested upper edge.
Recheck nearby budgets with tuned gains before selection. Inspect steering
saturation and the path at the lap seam before deciding on further complexity.
The result is experimental until verified in the standalone controller.

### 7. Does the path change the feasible lateral budget?

From `0588d06`, run `python doe.py --experiment_7`. This is a follow-up
to the two-stage selection in Experiment 6. With the original gains,
1.2 m lost to 1 m at a budget of 9 by just 0.04 s. The second stage only
retuned the winner. That saved computation but left a plausible alternative
unexamined. Cross both amplitudes with the original and tuned gain pairs.
Keep steering and speed preview at 4 m, braking at 6 m/s² and no speed cap.

| Budget (m/s²) | Original, 1 m | Original, 1.2 m | Tuned, 1 m | Tuned, 1.2 m |
|---|---:|---:|---:|---:|
| 9 | 88.66 | 88.70 | 87.36 | 87.38 |
| 9.5 | C3 failed | 88.36 | C3 failed | **87.20** |
| 10 | C3 failed | C3 failed | C3 failed | C3 failed |

Six of twelve settings passed. At 9.5 the offset determined feasibility
for both gain pairs. The tuned gains saved 1.16 s at 1.2 m and 9.5.
Compared with Experiment 6 the net saving was 0.16 s, split across C1
(0.00), C2 (0.06) and C3 (0.10). Minimum clearance fell from 15.22 to
3.32 cm. This passes the supplied test. No robustness claim follows.

### Report draft — how the investigation evolved

These are sequential experiments. Each result informed the next question.
The early ranges were engineering choices. The table explains their
rationale retrospectively where the original selection was undocumented.
Only simulator constraints are hard limits. Keep these distinctions in v2.

| Experiment | Why start there? | What could that choice hide? | Evidence and next decision |
|---|---|---|---|
| 1. Baseline | Keep the supplied steering and raise 12 to 12.5 m/s. A single setpoint change isolates speed from guidance. | A constant target asks the same of a straight and a bend. One failed increment cannot locate the maximum feasible target. | C2 failed by 2.28 mm. Use geometry to vary speed before changing the steering law. |
| 2. Braking | Test 7–8.5 m/s² around the nominal lateral budget of 8. Compare braking at the 6 m/s² limit with 5, which requires more distance. | The voluntary 20 cm reserve removes valid trials before ranking. Keeping preview at 4 m and the ceiling at 20 m/s confounds their effect with planning. | The reserve cost 0.08 s on this grid. Retain all physically valid runs and cross the two fixed settings. |
| 3. Preview and ceiling | Span 1.5–8 m around the initial 4 m and supplied 6 m. Compare 20 m/s directly with no ceiling. | A single preview would conceal an interaction. Removing a ceiling changes the speeds at which the steering loop must track. | At budget 8, uncapping saved 0.10 s at 5 m but cost 0.58 s at 1.5 m. Test whether preview should vary around the lap. |
| 4. Variable steering | Refine 3–6 m in 0.5 m steps where the pilot found viable winners. Match seven variable policies including a reversed pair. | Changing preview alters where the kart aims, but every target is still on the same centreline. Only one curvature scale was tried. | Adaptive saved 0.08 s at budget 8. Check if the advantage survives a different planning line. |
| 5. Path | Include zero and reversed shifts. Extend the initial 1 m edge to 3 m to look for reversal. | The same offset changes both path length and curvature. A shorter line can require slower bends. The offset shape stayed fixed. | At 1 m and budget 8.25 fixed beat adaptive by 0.14 s. Revisit inherited feedback gains on the new path. |
| 6. Refinement | Bracket 1 m by ±0.2 m. Extend the budget to 9. Expand both P gains beyond 2.5 after the first sweep peaked there. | Selecting plans at gains (2, 2) saves computation but permanently excludes plans that may improve more after tuning. | Fixed reached 87.36 s. The 1.2 m plan had lost by just 0.04 s before tuning. Bring it back at higher budgets. |
| 7. Joint check | Cross both gain pairs and both offsets. Step above 9 twice by 0.5 to see whether both paths fail together. | Extending one variable at a time would have stopped at the first failure for 1 m. The lateral budget is still a design choice. | Only 1.2 m passed at 9.5. Both failed at 10. Ask whether braking passes can work without a corner target. |
| 8. Corner limits | Remove the budget outright, then halve local steps to 0.1 m and 0.25 m/s². | Track validity is observed after the manoeuvre. With no future speed reduction the backward pass has no reason to brake. A tie also hides different circuit margins. | The unrestricted run requested full acceleration throughout. Three finite settings tied. Keep the 7.78 cm case and test the feedback structure separately. |
| 9. Feedback | Gains mattered in Experiment 6. Persistent speed error and frequent saturation justify testing speed before steering. Hold the selected path fixed. | A small tracking error can coexist with a slower lap. Higher gains cannot command more than +4 m/s². Testing only one path limits generalisation. | P at 6 reduced mean absolute error from 3.316 to 3.278 m/s versus P at 4 but lost 0.04 s. Keep P at 4 for independent verification. |
| 10. Preview interaction | Earlier tuning kept steering and speed preview at or near 4 m. Cross them again after changing gains and geometry. | A short steering target and an early speed reference serve different purposes. Varying one alone can hide a useful combination. | At budget 9.5, changing steering alone from 4 to 2.5 m cost 0.04 s. With speed preview at 8 m the same change saved 0.64 s. |

**Figure for v2.** Use the three valid tuned cases (1 m, 9), (1.2 m, 9)
and (1.2 m, 9.5). The first pair isolates geometry and the second isolates
budget. Plot speed and signed lateral displacement against official
centreline distance on C3, with ±4 m boundaries. Zoom in around the
largest excursion and label curves directly. Mark the failed fourth
combination in the table. Use a separate compact milestone chart for
total times. Avoid overlaying seven trajectories on each circuit.

**Stopping proposal, pending discussion.** One local confirmation grid
with offsets 1.1, 1.2 and 1.3 m, budgets 9.25, 9.5 and 9.75 m/s² and both
tied fixed gain pairs (5, 4) and (5, 5). This halves the previous steps
and costs 18 configurations. Freeze the search after that budget, record
any unresolved edge, and replay the best feasible settings independently.
Report the fastest observed result. A finite grid on three known circuits
cannot establish a global optimum or generalisation to unseen tracks.

### 8. Remove the lateral budget and confirm the local result

Starting from `8445e10`, run `python doe.py --experiment_8`. CSV filenames
now follow the experiment number. Experiment 1 checks references without a
file. Experiment 6 uses `experiment_6a.csv` and `experiment_6b.csv`.

**Question.** Can the simulator alone decide how fast to take a bend?
It decides whether the lap was valid. The planner still needs a reason to
brake before reaching the bend. Its estimate is v²|κ| ≤ A. The budget A
is a design variable, independent of the simulator's acceleration commands.

Keep Experiment 7's settings and set only A to infinity. With the global
ceiling already removed, the speed reference becomes an acceleration ramp
from the warm-up lap. In a separate command trace, every update requested
+4 m/s² on C1, C2 and C3 (1556, 2078 and 1683 samples). Maximum excursions
were 10.65, 39.41 and 8.30 m. All failed. This rejects removing the rule
without replacing its anticipatory braking function in this planner.

**Local confirmation.** The planned 18-row grid includes the Experiment 7
control. Nine settings passed. The three fastest used 9.5 m/s² and steering
gain 5. All times are in seconds and clearance is in centimetres.

| Amplitude (m) | Speed gain (1/s) | C1 | C2 | C3 | Total | Clearance |
|---|---|---|---|---|---|---|
| 1.2 | 4 | 26.86 | 30.10 | 30.24 | 87.20 | 3.32 |
| 1.3 | 4 | 27.02 | 30.02 | 30.16 | 87.20 | 7.78 |
| 1.3 | 5 | 27.00 | 30.04 | 30.16 | 87.20 | 4.44 |

The 1.3 m, (5, 4) candidate trades 0.16 s on C1 for 0.08 s each on C2
and C3. Select it for independent verification on clearance at equal time.
The amplitude is at the grid edge. Honour the proposed stopping budget
and retain this as a limitation. No claim of global optimality.
### 9. Does more feedback improve the selected speed plan?

From `4afd80d`, run `python doe.py --experiment_9`. The path search stopped
at Experiment 8. This separate comparison changes only the longitudinal
feedback law. Holding steering fixed makes the comparison interpretable.
The original P loop offered a cheap, reproducible reference while the path
was changing. Testing integral memory earlier would have mixed the effect
of a changing target with the effect of a different feedback law.

**Diagnostic before selecting ranges.** In the 1.3 m reference run the
positive acceleration command saturated on 734/1352, 1200/1502 and
1133/1509 updates on C1–C3. Steering hit its limit on 73, 7 and 6 updates.
After excluding the first five seconds, mean signed speed errors were
+0.86, +2.82 and +2.75 m/s. This motivates a speed test, but a moving
reference and saturation can produce persistent error without steady-state
bias. Integrating such error indiscriminately could delay braking.

| Parameter | Selected levels | Reason and limitation |
|---|---|---|
| Speed Kp (s⁻¹) | 1, 2, 4, 6, 8, 12 | Extend both ends of 1.5–6, retain 2 and 4. In the ideal unsaturated speed integrator, 1/Kp ranges from 1 s to 0.083 s, still about four updates at the fast end. This is a scale estimate, not a stability proof. |
| Integral time Ti | 1, 3 s | At Kp = 4 these are four and twelve nominal response times. Compare faster and slower accumulation over 50 and 150 samples. Ki = Kp/Ti. Freeze integration when it would worsen saturation. |
| Derivative time Td | 0.02, 0.06 s | One and three samples give modest damping relative to 0.25 s at Kp = 4. Kd = Kp × Td. Use negative measured speed rate to avoid reference kick. |
| Filter time | 0.08 s fixed | Four sample periods give a first-order smoothing weight of 0.2. Holding it fixed avoids another factor. Other filter settings remain untested. |

**Matched evidence.** Every family winner uses Kp = 4. PI and PID also
share Ti = 3 s. PID uses Td = 0.02 s. These comparisons isolate each added
term. The six P, twelve PI and twenty-four PID rows are nested, so their
valid counts alone cannot measure robustness. All 31 rejected rows failed
C3, and five also failed C2.

| Law | Valid | Total (s) | Clearance (cm) | Mean absolute speed error (m/s) | Saturation |
|---|---:|---:|---:|---:|---:|
| P | 4/6 | 87.20 | 7.78 | 3.316 | 72.7% |
| PI | 5/12 | 87.24 | 6.15 | 3.340 | 75.4% |
| PID | 2/24 | 87.22 | 1.05 | 3.357 | 74.9% |

Adding I cost two simulator ticks. D recovered one tick but reduced C3
clearance. Frequent saturation limits how much changing the gains can change
acceleration. This is a plausible mechanism, not proof of the cause of each
time difference. Retain P for selection on this grid. No conclusion about
PI/PID steering or a jointly retuned path follows.

**Verification.** Experiment 1 passed. Isolated runs of Experiments 8 and 9
reproduced their CSVs byte for byte. Additional checks exercised both signs
of sustained saturation, zero initial derivative and a reference step at
constant measured speed. The default controller still uses proportional
feedback. Controller selection remains a separate checkpoint.
### 10. Final preview comparison and selection recommendation

Starting from `b2eac55`, run `python doe.py --experiment_10`. The original
stopping rule closed the offset search. A specific unresolved interaction
justified one further check. Experiment 6 used only 3 and 4 m speed preview
at the original gains. Experiments 7–9 kept both distances at 4 m. The
speed reference can anticipate braking while the steering target stays
close. Both also affect the driven line and the speed entering each turn.

**Design.** The initial 3.5–4.5 m steering and 3–5 m speed check improved
towards shorter steering and longer speed preview. Widen the grid to
1.5–4 m steering in 0.5 m steps and 4, 6, 8, 9, 10, 11, 12 m speed.
Cross budgets 9, 9.5 and 10 m/s² to bracket the previous setting. Keep
the offset at 1.3 m and gains at (5, 4). Of 126 grid trials, 125 passed.
The 4 m / 4 m case at 10 failed on C3. The best grid point was interior.

**Matched comparison at 9.5 m/s².** Times in seconds.

| Steering preview | Speed preview 4 m | Speed preview 8 m |
|---|---:|---:|
| 4 m | 87.20 | 86.92 |
| 2.5 m | 87.24 | 86.28 |

The 0.68 s difference between the two steering effects is evidence of
interaction. This is a useful four-cell graphic for the report. Earlier
speed lookup affects acceleration as well as braking, so timing alone
cannot identify which transient caused each gain.

**Five exploratory checks.** At 2.5 m steering, speed previews 7, 7.5
and 8.5 m returned 86.36, 86.26 and 86.38 s. At 8 m speed, steering
previews 2.25 and 2.75 m returned 86.48 and 86.50 s. These were chosen
after observing the grid. They are not independent validation data.

**Selection.** Require completion and valid commands and track position on
all three circuits. Minimise summed simulator ticks. Prefer greater minimum
clearance on exact ties. The fastest tested row uses 2.5 m steering, 7.5 m
speed, lateral budget 9.5 m/s², 6 m/s² planned braking, no top-speed cap,
the 0.5 m grid, 1.3 m amplitude and proportional gains (5, 4). Replaying
C3, C2, C1 independently gave 29.84, 29.74, 26.68 s. C3 limited clearance
to 1.5093 m. Steering reached its bound on 398/4316 updates versus 86/4363
for the reference. Record this cost, even though no steering-rate penalty
is specified. The 8 m speed alternative is one tick slower.

Freeze the search. No global optimum or robustness claim follows from
these deterministic tests. Earlier PI/PID results were conditional on
4 m previews. Next, reproduce the selected row in the standalone controller
and verify all three laps against the original simulator. For the video,
prepare the full replay in advance and show the summary. The full run
exceeds the recording time limit.

### Post-search review — interpreting clearance and preserving evidence

At `da91531`, Experiment 10's best clearance looked unusual alongside
the earlier winners. Comparing all valid rows answers a different question.
The median was 1.5022 m, 103 of 130 valid rows had at least 1 m, and the
winner had 1.5093 m. These counts describe the sampled grid, not a probability
of staying on track. The grid was selected after exploratory runs.

| Steering / speed preview (m) | Total (s) | Minimum clearance (m) |
|---|---:|---:|
| 4 / 4 | 87.20 | 0.0778 |
| 2.5 / 4 | 87.24 | 0.9897 |
| 4 / 8 | 86.92 | 0.7908 |
| 2.5 / 8 | 86.28 | 1.5920 |
| 2.5 / 7.5 | 86.26 | 1.5093 |

At the same 9.5 m/s² budget, both shorter steering preview and longer
speed preview increased the margin. The 8 m speed case had more clearance
but lost one tick. Clearance is an observed outcome. It cannot be converted
directly into time. At 2.5 / 8 increasing the budget to 10 still left
1.422 m but slowed the kart to 86.36 s. Keep the current selection rule.

**Further work in priority order**

1. Recheck the speed gain and lateral budget together on the final path.
   Experiment 9 used 4 / 4 previews. A small matched grid at 2.5 / 7.5
   could reveal whether the feedback ranking changed. Include the current
   gains as a control and record saturation as well as elapsed time.
2. Locate steering saturation on C3. Test a reduced steering gain or a
   steering-rate penalty at matched previews. Plot steering versus distance
   and report the time cost of reducing rapid changes. A rate penalty would
   change the objective and belongs in a sensitivity study.
3. Test the final spatial grid at 0.25, 0.5 and 1 m and inspect the lap
   seam. Repeat the adaptive-grid comparison at equal point counts only
   if timing or clearance is sensitive to spacing.
4. Vary the two smoothing widths and offset amplitude together. Recompute
   path distance and curvature, reject invalid lines, and compare the
   driven trajectory with the planned line. A more ambitious alternative
   is joint path and speed optimisation under the original constraints.
5. For robustness, freeze the selected policy before testing unseen
   layouts or small initial-state perturbations in a separate study.
   Keep the supplied three-circuit score separate. Clearance alone does
   not establish robustness.

**Hand-in decision.** Include the ten generated CSVs under
`mariokart-henrique/output-experiments/` in the manual ZIP. Their 550
evaluation rows include repeated controls and rejected trials. They support
matched comparisons that cannot be reconstructed from winners alone.
Keep generated files out of Git. A fresh clone regenerates them with
`python -B doe.py --all` from the hand-in directory. Exclude bytecode.
### Standalone controller verification

Starting from `ab9052d`, adopt the fastest valid Experiment 10 row.
Keep geometry and planning inside `time_optimal_controller` so the grader
can copy a single function. The DOE passes explicit earlier settings to
the same implementation. The course simulator and tracks remain identical
to the supplied files.

| Circuit | Baseline (s) | Selected (s) | Saved (s) | Excursion (m) | Command pairs |
|---|---:|---:|---:|---:|---:|
| 1 | 29.44 | 26.68 | 2.76 | 1.94604 | 1335 |
| 2 | 33.82 | 29.74 | 4.08 | 2.21456 | 1488 |
| 3 | 33.32 | 29.84 | 3.48 | 2.49069 | 1493 |

**Checks.** A separate copy of the supplied simulator with only the controller
function replaced finished C3, C2 and C1 in reverse order. Every command
was finite and inside the steering and acceleration limits. A second test
compared the standalone controller without DOE dependencies against the
previous Experiment 10 policy from `ab9052d`. All 4316 command pairs
matched exactly. The total is 86.26 s, a 10.69% time reduction. All ten
numbered experiments ran individually in a clean temporary copy. All ten
CSV outputs matched the saved results byte for byte.

**Next milestone.** Update the report and figures to distinguish the
original design from the selected controller. Keep the archived PDF intact.


---

# Appendix — Original page-by-page review and exploratory evidence

The following is the original suggestions file. It records how the reasoning evolved, including ideas later revised or set aside.

# Report review notes

## 1. Page 1 — Show both proportional feedback loops before the steering geometry

Proposed Figure 1. Draw two side-by-side loops with a reference, error calculation, proportional gain, saturation, kart dynamics and measured feedback. Both commands act on the same kart.

- **Steering** — Direction to the point 6 m ahead minus measured heading, wrapped to the shortest signed angle → gain 2 → steering limited to ±25°. Feed back position and heading to update the target direction and error.
- **Speed** — Target speed minus measured longitudinal speed → gain 2 s⁻¹ → acceleration limited to −6 through +4 m/s². Feed back longitudinal speed.

Keep the current steering diagram immediately afterwards as the worked example.

**Discussion prompt.** At 12 m/s, the baseline still requests 12 m/s and commands zero acceleration. Changing the reference to 7 m/s gives an error of −5 m/s, a requested −10 m/s² and a saturated command of −6 m/s². The planner changes the reference while retaining proportional feedback.

## 2. Page 2 — Explain why steering preview stayed at 6 m

Holding the baseline steering preview fixed isolates the effect of target speed. Cross-reference the later 3–6 m steering sweep with planned speed. The earlier constant-target check at 12.5 m/s also illustrates the interaction. At 4 m preview all three laps counted (96.98 s, 0.0699 m clearance). At 6 m the total was 95.40 s but circuit 2 failed.

Optional follow-up only. Compare 4, 5, 6, 7 and 8 m previews at 12 and 12.5 m/s on all circuits. Reuse existing measurements. Does any combination beat 96.58 s and retain 0.20 m clearance? Report validity separately from the extra reserve. Leave the original four trials intact.

## 3. Page 2 — Separate the two figure examples

Identify the 1.46 m offset as a single instant in the steering diagram on the preceding page. Move “Constant-speed trials” above the current Figure 2 and introduce the plot before displaying it. Refer to it again when interpreting the 4.00228 m peak. Update figure numbers if the feedback diagram is inserted.

Suggested lead-in: “Figure 2 compares two runs through the same bend on circuit 2. The dashed line marks the 4 m limit. The table below summarises all three circuits.”

## 4. Page 2 — Connect the result to Unit 9

Suggested closing paragraph: “At the original 6 m steering preview, none of the higher constant targets completed three valid laps. Figure 2 shows where the smallest increase, from 12 to 12.5 m/s, exhausted the available clearance. This motivates a speed target that varies along the circuit, allowing faster travel on straights and earlier braking before tight bends.”

## 5. Page 3 — Identify the supplied starter

Cite [1, p. 4] for the two supplied functions and cite the supplied Python simulator for the implementation details. Distinguish the fixed-target baseline, the starter in `submission/mariokart.py` (lines 159–189) and the submitted function in `submission/time_optimal_controller.py`. The starter already varies its target. It samples 20 positions over the next 12 m at the default settings and cannot exceed 12 m/s. The reported 106.32 s is a simulation result.

## 6. Page 3 — Give each distance a distinct meaning

Use s for position along the centreline, L for total lap length and Δs = sᵢ₊₁ − sᵢ = 0.5 m for the grid spacing (currently h). Distinguish the 6 m baseline steering preview, 12 m starter curvature window and separate 4 m steering and speed previews in the submitted solution. A small distance scale could show that a 4 m lookup spans eight grid intervals. Explain travel time by adding segment times Δs/v.

## 7. Page 3 — Show what changes in the control system

Add a short comparison table beside the Unit 9 discussion. Steering reduces heading error by commanding a front-wheel angle. Speed feedback reduces speed error by commanding longitudinal acceleration or braking. Both proportional gains stay at 2 in their respective units. Steering preview changes from 6 to 4 m. The main addition is a whole-lap speed reference derived from geometry and acceleration limits. Refer back to the feedback diagram and show where the planner supplies the speed setpoint.

## 8. Page 3 — Explain the lateral budget and the minimum

Separate the commanded longitudinal range [−6, +4] m/s² from the chosen lateral planning budget of 8 m/s². Lateral demand depends on speed and path curvature. The budget cannot guarantee track clearance. Convert it to a speed before comparing with the 20 m/s ceiling. At radius 12.5 m the corner limit is 10 m/s. At radius 72 m it is 24 m/s, so the ceiling applies. These are local caps before the two passes, not pedal commands.

## 9. Page 3 — Motivate squared speed before giving the formula

Cite Unit 9 method A [2]. Define b(s) = v(s)² as a change of variable. Show that lateral demand becomes |κ|b and that db/ds = 2a for forward motion. A 0.5 m step at +4 m/s² adds 4 m²/s² to squared speed. This explains why the forward and backward passes use distance increments.

## 10. Page 4 — Define rest-to-rest and the position–speed grid

Unit 9's example starts at (s, v) = (0, 0) and finishes at (L, 0). Distance is given, time is minimised. A grid point represents a possible speed at a particular position. The example searches among those states. The kart starts at 0.1 m/s and only needs to cross the finish line. There is no terminal speed or acceleration requirement. Initialising the first planning pass at zero and keeping the second lap is an implementation choice, not a second physical lap or a demand to stop.

## 11. Page 4 — Separate supplied constraints, inherited settings and design decisions

| Quantity | Value | Basis |
|---|---|---|
| Steering command | ±25° | Supplied limit |
| Longitudinal command | −6 to +4 m/s² | Supplied limits |
| Maximum centreline offset | 4 m | Supplied validity rule |
| Integration and feedback period | 0.020 s (50 Hz) | Fixed simulator DT |
| Steering and speed gains | 2 and 2 s⁻¹ | Inherited from baseline, retained without a gain sweep |
| Lateral budget | 8 m/s² | Tuned with braking and steering in Sections 6–7, not a tyre limit |
| Planned braking magnitude | 6 m/s² | Selected over 5, equal to available magnitude |
| Steering preview | 4 m | Tested 3–6 m |
| Speed preview | 4 m | Separate tuning choice, no claim of optimality |
| Curvature estimation offset | ±1 m | Three-point geometry estimate, independent of grid spacing |
| Spatial grid spacing | 0.5 m | Design choice, sensitivity below |
| Reference speed ceiling | 20 m/s | Original design choice, sensitivity below |
| Extra clearance reserve | 0.20 m | Voluntary 5% of half-width, not derived from an uncertainty model. At 5 m steering preview, 0.34 s saved but only 0.046 m clearance. |

## 12. Page 4 — Test whether the flat speed ceiling limits performance

Follow-up during review. No defaults changed. Use the submitted function with v_top varied, ds=0.5 m, all other defaults unchanged. Simulate all three circuits. Compare the maximum cached second-lap reference with the maximum longitudinal speed sampled at each feedback call. No ceiling means v_top = float("inf"), retaining curvature and both passes. These are exploratory results, separate from the original tuning.

| Ceiling (m/s) | C1 (s) | C2 (s) | C3 (s) | Total (s) |
|---:|---:|---:|---:|---:|
| 18 | 28.90 | 31.94 | 32.02 | 92.86 |
| 20 | 28.86 | 31.76 | 32.02 | 92.64 |
| 21 | 28.86 | 31.72 | 32.02 | 92.60 |
| 22, 23, 24, 25, 30, 40, uncapped (each) | 28.86 | 31.68 | 32.02 | 92.56 |

All laps valid, worst clearance 0.2446 m rounded for every setting. Without the ceiling, planned peaks on circuits 1–3 were 20.0605, 24.8043 and 19.8239 m/s. Actual peaks were 18.4248, 21.7114 and 16.7188 m/s. Circuit 2's reference peaks at s = 53.5 m. Consider overlaying capped and uncapped profiles on Figure 3. The 22 m/s setting is the smallest tested ceiling tying the best measured time, not a proven optimum. A common ceiling of 25 m/s clears all three uncapped peaks for this configuration. No circuit-specific switching.

Decision pending after review. Keep 92.64 s as the documented 20 m/s baseline for now. If selecting a new ceiling, revalidate all reported comparisons, figures, controller defaults and documentation before submission. The original “fastest” claim must be scoped to the original sweeps.

## 13. Page 4 — Temporal sampling, spatial resolution and sensitivity

Feedback and integration occur every 20 ms. The plan is tabulated every 0.5 m and interpolated at s + 4 m. At 12 and 20 m/s, nominal travel per update is 0.24 and 0.40 m. Actual projected progress varies. Distinguish the grid, original waypoint spacing, curvature offset and preview. Include the 13 m braking example as 26 grid intervals, with the lookup eight intervals ahead.

Hold v_top=20 m/s and change only ds. All runs finished on track.

| Δs (m) | Total (s) | Worst clearance (m) |
|---:|---:|---:|
| 1 | 92.58 | 0.1281 |
| 0.5 | 92.64 | 0.2446 |
| 0.25 | 92.74 | 0.3399 |
| 0.125 | 92.82 | 0.3663 |
| 0.0625 | 92.84 | 0.3914 |

The coarsest grid misses the voluntary reserve. At 0.5 m the planner is fastest among the tested spacings meeting it. Halving to 0.25 m buys about 9.5 cm for 0.10 s. Refinement changes the sampled curvature limits and resulting reference. This is sensitivity evidence, not proof of aliasing or convergence. A strict Nyquist argument needs a known signal bandwidth. The simulator step is fixed, and interpolation of the supplied geometry cannot recover unmeasured features. Ceiling and spacing were varied separately, not jointly.

## 14. Pages 4–5 — Separate required clearance from measured clearance

Choose a reserve r before comparing candidates. Minimise total time subject to finishing every lap, respecting inputs and achieving measured minimum clearance C ≥ r across all three circuits. Only r = 0 is required by the assignment. For a clearance-first study, maximise C subject to a stated total time budget. Do not reward proximity to the boundary for its own sake.

Existing steering sweep at A = 8 m/s² and 20 m/s ceiling, using unrounded clearance for selection:

| Required reserve | Fastest eligible preview in this subset | Measured clearance | Total |
|---:|---:|---:|---:|
| 0 m | 5 m | 0.0463 m | 92.30 s |
| 0.20 m | 4 m | 0.2446 m | 92.64 s |
| 0.50 m | 3 m | 0.7961 m | 92.92 s |

Compare the time–clearance trade-off across settings. The 22 m/s ceiling trial gained 0.08 s without reducing the worst clearance because the gain was on circuit 2 and the limiting offset remained on circuit 3. Clearance is a geometric metric, not a complete safety assessment.

## 15. Page 4 — Adaptive spatial grid (proposed experiment)

Use one rule for all circuits. Start with moderate intervals and subdivide where curvature or the planned speed changes rapidly, especially before bends. Check interior samples so a short bend between similar endpoints is not missed. Keep a maximum spacing and account for the final segment across the lap boundary. In both passes use each segment’s actual length Δsᵢ = sᵢ₊₁ − sᵢ in the squared-speed update. Interpolate by distance as before.

Compare uniform and adaptive grids at the same required clearance and similar point counts. Record valid lap times, measured clearance, grid points and planning cost. Compare against a fine uniform reference as a cross-check. A finer grid does not add track information or feedback updates. No adaptive-grid results yet.

## 16. Page 4 — Distinguish feedback rate, sensing and integration

The simulator provides state and advances dynamics every 20 ms (50 Hz). It specifies no physical sensor hardware. At 20 m/s the kart travels approximately 0.40 m per update. A 1 cm planning grid would span about 40 intervals per update. The planner can still anticipate a bend while generating the profile, but only one command is applied per step. No evidence yet that 50 Hz limits the score. Keep DT fixed. A future study outside the assignment would separate sensor rate, controller rate and integration accuracy and compare performance under the same clearance requirement.

## 17. Page 4 — Simplify the design before adding anything else

Preferred direction for the later revision. The 20 m/s ceiling and 0.20 m reserve were conservative starting assumptions. Neither is required by the assignment. Drop the fixed ceiling and let the curvature limits and forward/backward passes determine the speed profile. Rank runs by combined time across three valid laps with one controller. Report clearance as a measurement. Zero passes, negative fails. There is no reward for aiming at the edge.

The planner uses an assumed lateral budget, so its calculated bounds alone cannot certify track compliance. Check actual excursions and commands in the supplied simulator. The uncapped 92.56 s run and the valid 92.30 s run at 5 m preview were separate trials. Their gains cannot be added. Keep the existing results as the design history until the simplified choice is verified.

This supersedes the extra reserve as a selection rule. Leave adaptive grids and faster sampling as discussion ideas, not additional tasks.

## 18. Page 4 — Speed-dependent spacing tested in memory

Revisit of item 15. Higher feedback rates remain discussion only. Fixed simulator period 20 ms, lateral budget 8 m/s², braking 6 m/s², speed preview 4 m. All 48 laps passed. No implementation changes.

Start with the existing 0.5 m plan. Estimate interval travel time as 2Δs/(vᵢ + vᵢ₊₁), including the wrap to the start. Invert cumulative time by linear interpolation at equal time intervals. This gives Δs ≈ vΔt, or density ≈ 1/(vΔt). Recompute curvature at the new positions and repeat both passes with actual segment lengths, including the lap seam. Use the same feedback and speed interpolation. Speeds are planned, not measured.

The original grid steps by 0.5 m and assumes that length across the seam. The uniform control divides the lap exactly into N equal segments. Matched adaptive uses the same N (578, 672, 653) and redistributes them. The 20 ms variant uses round(planned time / 0.020) segments. This changes point count as well as spacing.

| Grid | Cap 20, steering 4 m | Cap 20, steering 5 m | Uncapped, steering 4 m | Uncapped, steering 5 m |
|---|---:|---:|---:|---:|
| Original | 92.64 | 92.30 | 92.56 | 92.20 |
| Uniform control | 92.68 | 92.32 | 92.60 | 92.24 |
| Matched adaptive | 92.70 | 92.36 | 92.60 | 92.24 |
| Adaptive 20 ms | 92.80 | 92.42 | 92.70 | 92.34 |

Totals in seconds. Uncapped at 5 m, the matched comparison tied on time and improved minimum clearance from 4.64 to 7.70 cm. Circuit 1 lost 0.02 s, circuit 2 gained 0.02 s, circuit 3 unchanged. No speed gain from redistribution here. Keep the simpler original grid for now. A direct uncapped run at 5 m steering on the existing grid gave 28.92 + 31.42 + 31.86 = 92.20 s with 4.63 cm remaining. Treat it as a candidate, pending the rest of the report review. The gain over 92.64 s came from changing ceiling and preview, not adaptive spacing.
