# Mario Kart challenge · recording script

Aim for 3 minutes 40 seconds including pauses. The assignment limit is 4 minutes. Use these as optional prompts and explain the report in your own words. The cues refer to the [report](../mariokart-henrique/REPORT.pdf) and [comparison figure](../figures/results.png). Zoom in on the relevant panel before recording.

## 0:00–0:25 · One controller, three circuits

*Open the submission folder, then show the constant-speed experiment on page 2.*

> How early should a kart start braking for a bend? I used one controller to minimise total time on three circuits. The kart had to stay within four metres of the centreline and obey steering and acceleration limits.

## 0:25–1:00 · Why squared speed helps

*Show the Unit 9 equations on page 3. Point to curvature, then the speed cap.*

> I started with Unit Nine’s idea of separating the shape of the path from the timing. How fast could I follow each part of the centreline?
>
> Lateral acceleration along a path equals curvature times speed squared. A lateral acceleration budget therefore gives a speed limit. With my chosen budget, a bend with a radius of twelve and a half metres gives a target of ten metres per second.

## 1:00–1:40 · How a four-metre preview can handle thirteen metres of braking

*Show the two passes on page 4. Pause on the worked example.*

> Imagine approaching that bend at sixteen metres per second. With six metres per second squared of braking, slowing down to ten takes thirteen metres. My speed controller looks only four metres ahead. How does it brake in time?
>
> I plan speed over the whole circuit first. A forward pass limits how quickly the kart can accelerate. A backward pass works back from each bend, lowering the target speeds on the approach. So the four-metre lookup already contains information about turns much farther ahead.

## 1:40–2:15 · Choosing the steering preview

*Show the preview table on page 5. Highlight the 4 m and 5 m rows.*

> Steering has its own preview distance. I aim at a point ahead on the centreline and steer in proportion to the heading error.
>
> I tested different cornering budgets, braking rates and steering distances. I chose to keep twenty centimetres of clearance. Five metres of steering preview was about a third of a second faster than four, but left under five centimetres on circuit three. Four metres left about twenty-four centimetres.

## 2:15–2:55 · Where the time came from

*Show the full results figure, then zoom into the lower middle panel. Display the lap times from page 6 alongside the figure if space permits.*

> Red is my controller. Grey is the baseline, targeting twelve metres per second. Look at the first speed peak on circuit two. The kart reaches nearly twenty metres per second, then brakes sharply.
>
> Over the first quarter of circuit two, the planner saved almost one point eight seconds. The final lap times were 28.86, 31.76 and 32.02 seconds. All three laps stayed on track, and every steering and acceleration command passed the limits.

## 2:55–3:40 · What the comparison establishes

*Show the four rows on page 7. End on 96.58 s → 92.64 s.*

> To separate the two changes, I tried shorter steering preview with the original speed target. That actually cost just over a second. Keeping steering fixed and switching to planned speeds then saved just over five seconds. Together, the changes brought the total from 96.58 to 92.64 seconds, about four percent faster.
>
> The main limitation is that the kart can cut across bends. Its actual path can have a different curvature from the centreline I used for planning. That’s why I checked the result in the full simulator. Next, I’d investigate whether changing the racing line could save more time while preserving clearance.

## Rehearsal checks

- **Can I derive the braking distance?** In the constant-deceleration approximation, $(16^2-10^2)/(2\cdot6)=13$ m. Actual vehicle response also depends on steering and lateral motion.
- **Did I implement the Unit 9 notebook algorithm?** The notebook searches a position–speed grid using dynamic programming. This controller propagates bounds on a distance grid and crosses the finish at speed.
- **Why does the steering comparison matter?** At 6 m preview the planned-speed controller exceeded the boundary on circuits 2 and 3. The 91.84 s total is invalid.
- **What can I claim?** The chosen setting was fastest among the tested configurations meeting the extra reserve. The experiment establishes no global optimum.
- **Running long?** Shorten the radius example and the opening question. Keep all three results, the trade-off and the limitation. Time the exported file, including any title or closing frames.
