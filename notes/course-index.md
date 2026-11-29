# 4SC000 course index (for future reference)

Written 2026-11-29. Lets you, or Claude, find course methodology quickly. Context and summaries are in [course-methodology-context.md](course-methodology-context.md).

## Access: what can and cannot be reached

| Source | Reachable by Claude? | Notes |
|---|---|---|
| Canvas module (https://canvas.tue.nl/courses/34404/modules/items/794969) | No | Redirects to a Microsoft sign-in page. Needs your login. |
| Public course site (https://duarteantunes.com/optimalcontrol/) | Yes | Lecturer's site, linked from your course note. Holds the lectures, notes, exercises and code for every unit. |
| Local files in `4SC000_2026-GS2/` | Yes | Units 1-5 PDFs and notebooks, week wrap-ups, course overview, schedule. |

The public site is the easiest route. Its pages are HTML, so they can be read as text.

## Public site page pattern

Base: `https://duarteantunes.com/optimalcontrol/`

- Lectures: `lectures/lectureNN-<topic>.html` (NN = 01 to 14)
- Notes: `notes/unitN-notes.html` (N = 1 to 14)
- Exercises: `exercises/unitN-exercises.html` (listed for units 1-8, 10, 11, 13; not 9, 12 or 14)
- Code: `code/unitN/notebooks.html` (listed for units 1-13)

## Unit map

| Unit | Topic (from the site) | Local files? | Week | Mario Kart use |
|---|---|---|---|---|
| U1 | Introduction and dynamic programming (DP) | Yes, `unit_01/` | 1 | Backward sweep idea |
| U2 | Stochastic DP | Yes, `unit_02/` | 2 | Background |
| U3 | Graph search (shortest paths, Dijkstra, A*) | Yes, `unit_03/` | 2 | Background |
| U4 | POMDPs and Bayes filter | Yes, `unit_04/` | 3 | Background |
| U5 | Linear quadratic regulator (LQR), Riccati recursion | Yes, `unit_05/` | 3 | Background, feedback gains |
| U6 | Stochastic LQR, Kalman filter, LQG | No (site) | 4 | Background |
| U7 | Discretization, static optimization, curse of dimensionality | No (site) | 5 | Shooting, gradient methods |
| U8 | Approximate DP: online replanning, MPC, rollout | No (site) | 5 | MPC, receding horizon |
| U9 | Numerical methods in optimal control (shooting, collocation, iLQR) | No (site) | after midterm | **The Mario Kart unit** |
| U10 | Reinforcement learning, Q-learning | No (site) | 7 | Later |
| U11 | Policy iteration, SARSA | No (site) | 7 | Later |
| U12 | Function approximation, deep Q-learning | No (site) | 7 | Later |
| U13 | Policy gradient, actor-critic | No (site) | 8 | Later |
| U14 | TRPO, PPO, SAC | No (site) | 8 | Later |

Per the study plan in your course note, Mario Kart is covered by U9, with U10 previewed.

## Unit 9 links (Mario Kart)

- Notes: https://duarteantunes.com/optimalcontrol/notes/unit9-notes.html
- Lecture: https://duarteantunes.com/optimalcontrol/lectures/lecture09-numerical-methods.html
- Code: https://duarteantunes.com/optimalcontrol/code/unit9/notebooks.html
- No exercise page is listed for U9 on the site.

## Unit 8 links (MPC, rollout; useful for the controller design)

- Notes: https://duarteantunes.com/optimalcontrol/notes/unit8-notes.html
- Exercises: https://duarteantunes.com/optimalcontrol/exercises/unit8-exercises.html

## Local files in this course folder

Path: `/Users/henriquedasilvacouto/workspace/TUe-Master_AI_and_ES/Masters-database/4SC000_2026-GS2/`

- `4SC000 (2026-GS2) Optimal Control and Reinforcement Learning.md`: your study plan and week 3 workbook prompt
- `Course Overview and units.pdf`, `ScheduleOptimalControl2026-2027.pdf`, `Course modules_ 4SC000 (2026-GS2) Optimal control and reinforcement learning.pdf`: course overview, schedule, module list
- `4SC000 (2026-GS2) Optimal control and reinforcement learning.pdf`: printed index (as you noted)
- `4SC000_week01_wrapup.md`, `4SC000_week02_exercises.md`, `4SC000_week03_exercises.md`: your weekly study workbooks (Week 1 covers U1, Week 2 covers U2-3, Week 3 covers U4-5)
- `unit_01/` to `unit_05/`: lecture PDF, notes PDF, exercises PDF, Jupyter notebooks. `unit_05/` also has `riccati.py`.
- `System Theory/`: four slide PDFs from a systems theory course (4K580), a prerequisite refresher
- `week01-lectures and exercises/`: lecture transcripts (`.docx`), errata, a GSS exercise sheet

Note: the week 1-3 workbooks in the course folder cover Units 1-5 together. There are no separate workbooks for Units 6 onwards yet.

## Shortcuts for Claude

- Public site pages can be read with `curl` and converted to text. Use the same pattern as for `notes/unit9-notes.html`.
- Local PDFs can be read with the Read tool, using the `pages` argument for long files.
- Canvas cannot be read without your sign-in. Download any Canvas file yourself and drop it in the course folder.
