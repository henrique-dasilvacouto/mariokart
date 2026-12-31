# CLAUDE.md

Instructions for Claude Code working in this repository.

## Git: the user controls version control

- Do **not** run `git commit`, `git commit --amend`, or any command that writes history.
- Do **not** run `git add`, `git rm`, `git mv`, `git stash`, `git reset`, `git checkout -- <file>`, `git restore`, `git rebase`, `git merge`, `git cherry-pick`, `git tag`, `git branch` (create or delete), `git switch`, `git push`, or `git pull`.
- Read-only commands are fine and encouraged: `git status`, `git diff`, `git log`, `git show`, `git ls-files`, `git check-ignore`.
- Make edits to files in the working tree. The user reviews them with `git status` and `git diff` and commits them step by step.
- When you finish a change, list the files you touched so the user can track what was edited.
- Do not add Co-Authored-By or attribution lines anywhere, since no commits are made by Claude.

## Assignment scope (Mario Kart challenge, 4SC000)

- The only function that may be changed is `time_optimal_controller` in `mariokart.py`. Do not modify the simulator, the dynamics, the tracks, or the constants in `PARAMS` and `DT`.
- One controller must drive all three circuits. Never branch on the circuit identity.
- Clip all returned commands to steering ±25 degrees and acceleration -6 to +4 m/s^2.
- Plans and notes live in `notes/`. The current roadmap is `notes/assignment-runbook.md`.

## Working style

- Explain changes briefly before making large edits, so the user can follow along.
- Do not run `test_mariokart.py` without telling the user, since it writes `trajectories.png` in the current directory. Run it from `figures/` to update the tracked copy.

**IMPORTANT** - for all context on this course material, start with this document: `/Users/henriquedasilvacouto/workspace/TUe-Master_AI_and_ES/Masters-database/4SC000_2026-GS2/Course Overview and units.pdf`

- and then, you'll need the downloaded files - they're all currently saved on disk:
  - PART I material (covering from units 1 to 9): `/Users/henriquedasilvacouto/workspace/TUe-Master_AI_and_ES/Masters-database/4SC000_2026-GS2/Part I – Model-based optimal control`
  - PART II material (covering from units 10 to 14): `/Users/henriquedasilvacouto/workspace/TUe-Master_AI_and_ES/Masters-database/4SC000_2026-GS2/Part II – Reinforcement learning`
