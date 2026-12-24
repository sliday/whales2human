# Plan: could the pooled-course test have seen a whale attend to its neighbours?

Frozen 2026-12-23, before any program of this check was written or run. Owner @Anarh2404, agent-written (Claude Code).
Exploratory audit of [T-1522](../discoveries/group-keeps-course.md). Every row was scored before, and its published numbers are known to me.

## The suspected error

T-1522 forecasts the sideways speed of whale B over the next two minutes. The partial correlation of the neighbours' present movement (M) with it is

1. **+0.2251** given B's own movement;
2. **+0.0999** given also the older course (O);
3. **+0.0129** (-0.0299 to 0.0555) given instead the pooled course (P).

Row 3 carries the title and the README row. The page reads it as "no sign that its present movement counts for more" and
"room for an extra correlation of at most about 0.06". **But P is made from the older whales and M itself** (`velocity(before + now)`).
Holding P still removes part of M. No effect of known size was ever planted to see what row 3 would show if B did attend to M. The
simulation in `season_checks.py` contains only whales that ignore each other.

**Closest result:** row 3 of T-1522. **Shared encounters:** all 54 station-days, nothing new or independent.
**What separates the explanations:** the value row 3 takes when a known part of the link in row 1 is direct attention to the neighbours.
If such worlds give a row 3 clearly above +0.0129, the page is right and gains a bound. If they give about the same, row 3 cannot tell.

## Inputs

`adeon/season-forecasts.csv` (432 rows) and `adeon/later-forecasts.csv` (865 rows), as merged. No audio. No row is dropped.
M = neighbours_x * axis_x + neighbours_y * axis_y. own_last, own_mean, O, P, M and the next speed Y are clipped to ±2.5, as published.
There is no intercept, as published. Intervals resample whole station-days (2.5 to 97.5%). The program must first return the three rows above to four decimals, or it stops.

## Worlds planted in the real rows

Regressors stay as they are. Only Y is replaced:

Y* = own part + (1 - f) g P + f c T + noise, clipped to ±2.5.

- **own part:** least-squares fit of Y on own_last and own_mean.
- **noise:** residuals of Y on own_last, own_mean, O, M and P. Each station-day keeps its residuals together and gets one random sign per draw.
- **g P, the page's reading:** B follows the pooled course and the neighbours are one more sample of it.
- **c T, attention:** B follows what the neighbours really do now.
- g and c are each set so that alone (f = 1 or f = 0, all signs +) they give row 1 = +0.2251. So f is the part of the published link that is direct attention.
- **What the neighbours really do.** M has measurement error. Let rho be the share of var(M | own) that is real movement. Error independent of B, O and the truth
  gives the best estimate T = M - L * res(M | own, O), L = min(1, (1 - rho) var(M | own) / var(M | own, O)).
  rho is not known. I run 1, 0.75 and 0.5. For scale, the season plan says single-window speeds at 8 and 16 kHz correlate at about 0.65.
  **rho = 1 is the case kindest to the page and decides the verdict.** The others show how far the answer leans on it.

f = 0, 0.1 ... 1. 1,000 draws each, seed 20261223, 400 bootstrap samples per draw.

## Scores

- **Detection:** share of draws in which the interval of row 3 lies above 0. At f = 0 it should be near 2.5%. Above 10% the run is void.
- **Largest part not excluded:** largest f at which at least 5% of draws give row 3 at or below the published +0.0129.
- Described, no verdict: var(M | own, P) / var(M | own); mean rows 1 to 3 in each world; the weights of O and M in the pool against their weights in Y.

## Verdict, at rho = 1

| Outcome | Reading |
| --- | --- |
| detection at f = 0.5 at least 80% and largest part not excluded at most 0.25 | **the page is right**, and now has a bound |
| detection at f = 1 below 80% | **row 3 is blind.** It may not be used as evidence against attention |
| anything else | **partly blind.** The page needs the bound in f beside row 3 |

If rho = 1 supports the page and rho = 0.5 does not, I say so in the same sentence.

## Limits known now

This cannot show that whales attend to each other. It says what row 3 can exclude. Planted worlds are linear and keep one strength for all whales.
A whale that attends to the pooled course by listening for hours is the same as f = 0 here. One site. A second program, standard library only,
recomputes the three rows and the mean of row 3 in the worlds.
