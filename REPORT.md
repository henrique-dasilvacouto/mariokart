# Speed planning for the Mario Kart challenge

Name: Henrique da Silva Couto (std no. **2463334**)
Date: {{BUILD_DATE}}

**4SC000 · Assignment 1 · Eindhoven University of Technology**

## 1. Problem formulation

One controller must complete all three circuits in the shortest combined time $T_1+T_2+T_3$ [1]. The fastest valid configuration tested reduced the baseline time from **96.58 s to 86.26 s**, a saving of **10.32 s (10.69%)**. The experiments examine how the planning line, speed profile and feedback affect this time.

![Circuit boundaries, dashed centrelines and orange finish lines.](figures/circuits.png)

### 1.1 Constraints and design choices

Every 20 ms the controller returns a front-wheel angle and a longitudinal acceleration command [2]. All circuits share one parameter set.

| Fixed by the simulator | Chosen by the controller designer |
|:---|:---|
| Track edges 4 m either side of the centreline | Planning line within the track |
| Steering from $-25^\circ$ to $+25^\circ$ | Steering preview and gain |
| Acceleration command from $-6$ to $+4$ m/s² | Speed reference, preview and feedback law |
| Update interval of 0.02 s | Distance between speed planning points |

### 1.2 Track compliance

Excursion is the shortest distance from the sampled kart position to the **official centreline**. Moving the planning line leaves this reference fixed. Any excursion above 4 m invalidates the run.

The selected controller came closest to the boundary on Circuit 3. Its maximum excursion left a clearance of $4-2.49069=1.50931$ m.

\newpage

## 2. Baseline controller

The supplied baseline [2] uses two proportional controllers. Each multiplies a tracking error by a gain and clips the result to the available command range. The steering target moves with the kart. The speed target stays at 12 m/s even as the measured speed changes.

![Baseline feedback loops. Each error is the reference minus the measured value. Both commands act on the same kart.](figures/feedback.png)

### 2.1 Steering geometry

The controller projects the kart onto the centreline and advances 6 m along the curve. The signed angle from the current heading to the resulting target is the steering error $e_\psi$. The steering request is $2e_\psi$.

![Circuit 2 at 25.24 s. The horizontal arrow shows the kart heading. The orange line points to the target.](figures/baseline-steering.png){width=60%}

In Figure 3 the target lies $6.69^\circ$ to the left, so the steering command is $13.38^\circ$. A $15^\circ$ error would request $30^\circ$, of which the actuator permits $25^\circ$.

### 2.2 Longitudinal feedback

At 10 m/s the baseline requests $2(12-10)=4$ m/s². Conversely, if a bend calls for 7 m/s while the kart travels at 12 m/s, the same gain of 2 s$^{-1}$ gives $2(7-12)=-10$ m/s². The controller limits this request to $-6$ m/s². A larger error cannot increase the braking command further.

Raising the constant target to 12.5 m/s reduced the total to 95.40 s but exceeded the Circuit 2 boundary by 2.28 mm. This failure motivates a speed reference that varies along the lap.

\newpage

## 3. Mathematical formulation and controller design

### 3.1 Travel time along a fixed path

The supplied starter controller [2] examines the tightest bend in a short window and can only reduce the baseline target. It completed the three circuits in 106.32 s. A full-lap plan can also raise the target above 12 m/s where the road permits.

Unit 9 [3] separates the geometry of a path from the timing of motion along it. Let $s$ measure distance along a path of length $L$ and let $v(s)=ds/dt$ denote the planned speed. For positive speed, an element of distance $ds$ takes time $ds/v(s)$, giving the ideal traversal time

$$T=\int_0^L \frac{1}{v(s)}\,ds.$$

At constant speed, a 60 m straight takes 5 s at 12 m/s and 4 s at 15 m/s. Achieving the full second of saving would require entering the straight at 15 m/s and maintaining that speed to its end. The next bend can require braking before the straight ends.

### 3.2 Local speed limits

Following a circular arc of radius $R$ at speed $v$ requires lateral acceleration $v^2/R$. Doubling speed quadruples this demand. The planner assigns a lateral acceleration budget $A$ to estimate corner speeds. The simulator's longitudinal command limits govern acceleration and braking along the direction of travel.

With curvature magnitude $|\kappa|=1/R$ and a speed ceiling $V$, the local speed limit is

$$v_{\mathrm{lim}}(s)=\min\left(V,\sqrt{A/|\kappa(s)|}\right).$$

Both terms are speeds. On a straight, curvature imposes no restriction. The initial centreline plan used $A=8$ m/s² and $V=20$ m/s. Two illustrative bends show which restriction determines the target.

| Radius | Speed allowed by curvature | Local limit | Active restriction |
|:---|:---|:---|:---|
| 18 m | $\sqrt{8\times18}=12$ m/s | 12 m/s | Lateral budget |
| 72 m | $\sqrt{8\times72}=24$ m/s | 20 m/s | Speed ceiling |

The budget is a design choice. It provides a reason to brake for the 18 m bend, but it cannot guarantee track compliance. That depends on the trajectory produced by the steering and speed loops together.

\newpage

### 3.3 Acceleration and braking along the path

Unit 9 uses squared speed $b(s)=v(s)^2$ [3]. The chain rule relates its spatial derivative to tangential acceleration $a$,

$$a=\frac{dv}{dt}=\frac{dv}{ds}\frac{ds}{dt}=v\frac{dv}{ds}=\frac{1}{2}\frac{db}{ds}.$$

For constant $a$ over a distance $h$, this gives $b_{i+1}=b_i+2ah$. Starting from the local limits, the planner lowers speeds in two passes.

- **Forward.** With at most 4 m/s² available, the next squared speed cannot exceed $b_i+2(4)h$.
- **Backward.** To reach the next speed with braking magnitude at most 6 m/s², the current squared speed cannot exceed $b_{i+1}+2(6)h$.

For the 18 m bend, slowing from 18 to 12 m/s under ideal constant braking requires $(18^2-12^2)/(2\times6)=15$ m. The backward pass therefore reserves **30 intervals of 0.5 m** before the bend.

![Initial centreline plan on Circuit 2. The shaded gap shows where acceleration or braking requires a speed below the local limit.](figures/speed-plan.png)

The Unit 9 notebook [4] uses a rest-to-rest manoeuvre with zero speed at both ends. The kart may cross the finish line at speed. The planner repeats the speed limits over two laps, starts the first profile at zero and retains the second lap. This reduces the influence of the artificial start on the reference. The simulator itself starts at 0.1 m/s [2].

### 3.4 Sampling and preview

At 12 m/s the kart travels about $12\times0.02=0.24$ m per update. The planner stores speeds every 0.5 m and interpolates between them. The selected controller aims 2.5 m ahead for steering and reads the planned speed 7.5 m ahead. That preview shifts the feedback response earlier. The braking distance is already accounted for in the backward pass.

## References

[1] TU/e, 4SC000. *Project 1 – Mario Kart Challenge*, pp. 1–5.

[2] TU/e, 4SC000. Supplied Python simulator and controllers, \texttt{mariokart.py}.

[3] Duarte Antunes, Unit 9 lecture slides, *Numerical Methods in Optimal Control*, “A. Time-optimal path following”.

[4] Unit 9 companion notebook, *Time-optimal trajectories along a path, and for a robot arm*, Assignment 1.1.
