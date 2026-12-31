# Course methodology context for the Mario Kart project

Written 2026-11-29 for future reference. Index of sources: [course-index.md](course-index.md). Assignment roadmap: [2026-11-29 - assignment-roadmap.md](assignment-runbook.md).

Read this before justifying any method in the report or video. The rubric asks for "justification of the choices in relation to the course material", so the links to units are the part to remember.

**> IMPORTANT UPDATE 2026-12-31** - for all context on this course material, start with this document: `/Users/henriquedasilvacouto/workspace/TUe-Master_AI_and_ES/Masters-database/4SC000_2026-GS2/Course Overview and units.pdf`

- and then, you'll need the downloaded files - they're all currently saved on disk:
  - PART I material (covering from units 1 to 9): `/Users/henriquedasilvacouto/workspace/TUe-Master_AI_and_ES/Masters-database/4SC000_2026-GS2/Part I – Model-based optimal control`
  - PART II material (covering from units 10 to 14): `/Users/henriquedasilvacouto/workspace/TUe-Master_AI_and_ES/Masters-database/4SC000_2026-GS2/Part II – Reinforcement learning`

Coverage of this note

- **Read in full:** Unit 9 notes (https://duarteantunes.com/optimalcontrol/notes/unit9-notes.html). Sections 1-6.
- **Read in part:** Unit 8 notes, sections 2 (approximate DP) and 3.5 (why MPC). Unit 6, 7 and 10 notes: section headings only.
- **From your own workbooks:** Units 1-5, from your week 1-3 workbooks and the Unit 5 README. I have not re-read the Unit 1-5 PDFs.
- **Not read:** Lecture slides for any unit, the exercise sheets for U6+, and the notebooks for U6+.

## 1. The problem, in course terms

- Mario Kart is a nonlinear optimal control problem: continuous state (X, Y, psi, vx, vy, r), nonlinear dynamics (bicycle model), a cost (lap time), and constraints on states (track half-width 4 m) and inputs (steering ±25°, acceleration -6 to +4 m/s²). See the assignment PDF.
- Unit 9 names this class directly: "A vehicle ... continuous states, nonlinear dynamics, a cost that is whatever the application says it is, and constraints on both states and inputs. The Riccati recursion no longer applies." (U9 notes, section 1.)
- Our planned method (curvature speed limit + forward-backward pass + pure pursuit) is a **heuristic feedback policy**. It is not one of the U9 methods. Justify it as a fast, explainable approximation, and say what the U9 methods would do better (below).

## 2. Methods from the course, and how they map to Mario Kart

| Course method                              | Unit | What it gives                                                          | Mario Kart role                                                                     |
| ------------------------------------------ | ---- | ---------------------------------------------------------------------- | ----------------------------------------------------------------------------------- |
| Dynamic programming, backward sweep        | U1   | Cost-to-go computed backward from the goal                             | Backward pass over the speed profile, the same idea as braking planning             |
| Shortest path / A*                         | U3   | Optimal path on a graph                                                | Analogy only; the track is continuous                                               |
| LQR and Riccati recursion                  | U5   | Exact feedback gains for linear, quadratic problems                    | Local tracking gains; not exact here                                                |
| Certainty equivalent control, MPC, rollout | U8   | Re-plan from the current state, apply first decision                   | Possible upgrade: receding-horizon speed planning                                   |
| Shooting (single, multiple)                | U9   | Optimize controls, simulate states                                     | Would be the "optimize steering and throttle directly" option                       |
| Collocation (trapezoidal, Hermite-Simpson) | U9   | Optimize states and controls at nodes, enforce dynamics as constraints | The most common production method. Reports lap time and track constraints naturally |
| iLQR / DDP                                 | U9   | Local feedback policy, fast convergence                                | Would give a feedback policy like ours, but optimized                               |

## 3. Lessons from Unit 9 that apply directly

1. **Simulate the answer through the true dynamics.** U9 section 5.2: a solver's reported cost can be wrong because the trajectory is infeasible. Mario Kart's `simulate()` does exactly this, so your reported lap time is an honest score. Keep it that way and say so in the report.
2. **Restriction vs relaxation.** U9 section 3.4 and the time-optimal example: a restricted (hard-constrained, coarse) discretization gives a cost that is too high; a relaxed (penalty) one gives a cost that is too low. A number from a relaxation is not evidence that a method works. Relevant if you introduce penalties for track excursions.
3. **Local optima and the initial guess.** U9 section 4.5: all these methods find local optima, and the initial guess decides which one. Relevant to racing line choices (inside vs outside line through a corner). Try more than one initial line and report it.
4. **Feedback policy vs open-loop trajectory.** U9 section 4.6-4.7: iLQR returns a feedback policy, shooting and collocation return open-loop trajectories. Your controller is a feedback policy, which is what you want for robustness to the simulator's Euler integration and model error.
5. **Numerical scheme must match the cost integral.** U9 section 6: the quadrature for the cost should match the quadrature for the dynamics. Relevant if you ever compute lap time by discrete sums; `simulate()` uses explicit Euler with dt = 0.02 s, so compute lap time the same way.
6. **Scaling.** U9 section 6: badly scaled variables break SQP. Relevant if you ever run an optimizer on Mario Kart; the variables span different orders of magnitude (metres, m/s, rad).
7. **Time-optimal problems are bang-bang.** U9 section 5.3: when the cost is time, the optimal input often sits on its bounds (here, accelerate flat out, then brake at -6 m/s²). Your speed planner has this shape too, so you can cite it.

## 4. Lessons from Unit 8 that apply directly

- **Online replanning (CEC) and MPC.** U8 section 2.2-2.3: plan from the current state, apply the first decision, repeat. This is the feedback mechanism that makes a planner work despite model error.
- **Why short horizons can beat long ones.** U8 section 3.5: "the model is typically not extremely accurate, and planning far into the future on the basis of a model you do not trust can produce worse results than planning a short way ahead." Justifies a short look-ahead in your controller, and also the `look_ahead` tuning in Step 5 of the roadmap.
- **Rollout.** U8 section 2.4: optimize over a short horizon, then simulate a base policy beyond it. Possible upgrade for the speed profile.

## 5. Lessons from Units 1-5 (from your workbooks)

- **Backward sweep (U1).** The principle of optimality: compute costs-to-go backward. Your braking pass uses the same logic.
- **Open vs closed loop (U1).** Your controller is closed loop; the speed profile is a plan, executed in closed loop.
- **Riccati and LQR (U5).** The same backward-recursion structure appears again in iLQR (U9 section 4.2). Mention this in the video as the reason you chose a backward pass.
- **Bayes filter and POMDP (U4).** Not needed for Mario Kart, since the state is fully observed in the simulator.

## 6. How to justify the method in the video (methodology, 30%)

Suggested argument, in order:

1. The problem is nonlinear, with a time cost and state and input constraints (U9 section 1). Exact DP and the Riccati recursion do not apply.
2. Direct collocation or shooting is the standard course method (U9). We chose a planner that uses the same backward-pass logic as DP (U1) and iLQR (U9 section 4.2), for speed and explainability.
3. We check feasibility by simulating through the true dynamics (U9 section 5.2), so the reported lap times are honest.
4. Limitation: the planner ignores the dynamics when choosing speeds, so it is not optimal. A collocation or iLQR solve would be the next step (U9), and an MPC version (U8) would handle model error.

## 7. Caveats to state in the report

- The tyre model is linear with no grip limit (Project PDF, page 1-2). The lateral acceleration limit is a choice, not a physical result. Cite this as a limitation.
- Results depend on dt = 0.02 s and explicit Euler. The lap-time comparison is valid only within this simulator.
- The Unit 9 notebooks and code are a useful cross-check, but they are a different system (a pendulum and an electric vehicle). Do not present numbers from them as Mario Kart results.

## Open items

- The Unit 9 lecture slides and notebook code were not read in detail. Check them before finalizing the methodology section.
- Your course notes for U6-U8 (wrap-ups) do not exist yet. Create them if you want more material for the methodology section.
