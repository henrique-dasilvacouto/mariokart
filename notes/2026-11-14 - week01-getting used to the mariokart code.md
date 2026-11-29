This is a good time to scope it. I ran the supplied Python tests and reproduced the figure: **both starter controllers finish all three circuits within the track boundaries**. The baseline totals **96.58 s**, and the `time_optimal_controller` stub totals **106.32 s**. The baseline is your first benchmark. It comes within **0.35 m** of the track boundary at its closest point, so there’s little margin for simply raising its target speed.

### What the assignment requires

|Requirement|What it means for your Python implementation|
|---|---|
|One controller for all three circuits|Change only `time_optimal_controller` in `mariokart.py`. Use the supplied centerline geometry to adapt to each circuit.|
|Three valid laps|Check `finished`, `on_track`, and `max_excursion ≤ 4 m`. Also check the commands you return: the simulator loop passes them directly to the dynamics, so your function needs to enforce **±25° steering** and **−6 to +4 m/s²** acceleration.|
|Reproducible submission|Submit the function, report the three lap times and their sum, and explain the method, results, and trade-offs in a **video of at most four minutes**.|

Methodology and video are worth **30% each**, performance **25%**, and code quality and reproducibility **15%**. A controller you can explain and validate across all three tracks is a good first milestone. Project1_MarioKart_Challenge.pdf

### Where I’d start

**Keep the centerline steering for the first experiment and improve when the kart brakes.** The stub finds the tightest curve in a short window and applies that curve’s speed cap immediately. That can slow the kart while it still has room to brake. Instead, compute a speed cap from curvature along the centerline, then work backward from tighter corners to determine how fast the kart can approach them given a braking distance. On a straight, allow the kart to accelerate again. Use the same logic and settings for all three circuits.

That’s a direct connection to **Unit 1**: a constraint farther ahead changes what’s feasible now, so you propagate its effect backward. The speed profile is a simplified planning model. The supplied bicycle simulator is where you check whether those speeds actually produce valid, faster laps.

For the first coding session, I’d test **that one change** and compare lap time and maximum excursion on all three tracks. Circuit 2 is the clearest place to see whether the braking logic helps, because of its long straight into a hairpin. Racing-line optimization can wait until you know what speed planning alone buys you.