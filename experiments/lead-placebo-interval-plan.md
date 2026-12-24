# Plan · Does T-865's "directional" verdict survive a sounder range?

Audit of [T-865](../theories/current/lead-placebo.md), after the [T-737 range audit](../theories/current/wearer-join-interval.md). Written before any number below was computed.

## Why this one

T-865 compares two moments. **Heard:** another voice's coda began in the second before the wearer starts. **Not yet heard:** it began in the second after. The ratio of the two hazard ratios is 1.57, with a date-jackknife 95% range of **1.12–2.19**. The verdict *directional* needs the lower end above 1. The T-737 audit found that the same kind of range catches a planted answer too rarely on these 14 dates. Here that could change a verdict, not only a width.

## Closest result and shared encounters

T-865's own audit (@YevgeniyMovsesov) already grouped by whale and got 1.06–2.31, also with ±1.96. Nobody has checked how often either rule says *directional* when there is no direction. Same 14 dates and 959 starts as T-737 and T-865. **No new encounter.**

## Already seen

Everything on the T-865 page. By hand from its rounded ranges: standard errors near 0.171 (dates) and 0.199 (whales), so Student t would give about 1.09–2.27 and 1.03–2.40. **I therefore expect the lower end to stay just above 1.** Not computed by anyone: the independent-starts error, the profile, the sandwich, and every simulation below.

Unlike T-737, the published error here is probably *not* below the independent one. So "too narrow" is judged by false alarms, not by that comparison.

## Data and model

T-865's code builds the silences, risk sets and six covariates, unchanged. δ = β(heard) − β(not yet heard). Penalty 1.

**Gate.** 959 starts, 262 heard, 272 not yet heard, hazard ratios 2.99 and 1.91, ratio 1.57, ranges 1.12–2.19 (dates) and 1.06–2.31 (whales). Otherwise stop.

## Part A · Replacement range

The same rule as in the T-737 audit, fixed before T-865 was looked at: the widest of profile, date sandwich with t, date jackknife with t and whale jackknife with t.

## Part B · False alarms when there is no direction

Refit with β(heard) = β(not yet heard). Keep every risk set and covariate row, and redraw which silence ends at each start. Three worlds without direction:

- **Alike:** the same coefficients everywhere.
- **Dates differ:** in each date δ is shifted by N(0, τ²), half on each cue.
- **Whales differ:** the same by wearer.

τ is not assumed. It is the value in 0, 0.1, …, 1.0 whose mean date-jackknife error over 200 studies of *dates differ* is closest to the published one.

2,000 studies per world, seed 20261223. Report how often each rule puts its lower end above zero, where 2.5% is meant: date and whale jackknife, each with ±1.96 and with t. Also report T-865's full rule, which adds that half of the scored dates favour *heard*.

**Calibrated p:** the share of studies whose δ divided by its jackknife error is at least the observed one, by date and by whale.

## Decision, fixed now

- **The published rule** gives *too many false alarms* in a world if the Monte Carlo 95% interval of its rate lies wholly above 4%, is *adequate* if wholly below 4%, otherwise *unresolved*.
- **Directional falls** if the replacement range includes 1. By T-865's own rule it then becomes *inconclusive*, because the upper end is above 1.5.
- **Directional stands** if the replacement range excludes 1 and all four calibrated p (date and whale, in *dates differ* and *whales differ*) are at most 0.025.
- **Directional is fragile** otherwise.

## Attempts to break the answer

- A second program that imports neither T-865's code nor the first program.
- No penalty. Without the busiest date. τ one step lower and one step higher.
- T-865's own two weaker rows, without sw061b (0.94–2.01) and within 0.5 s (1.04), stay as they are. A *stands* here cannot overrule them.

Limits: risk sets stay fixed, and missed marks after a start would favour *heard* in the real data and in no planted world. Nothing here can show a reaction.
