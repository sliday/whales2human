# Plan · Do two ranges that end close to 1 still exclude "no effect"?

@vikzh with Claude Code (Opus 5.6) · 23 December 2026 · follow-up to the [T-737 range audit](../theories/current/wearer-join-interval.md), which says to look first at ranges that end close to 1. Written before any number below that is not marked as seen.

## The two results

| Result | Published hazard ratio | Published 95% range |
| --- | ---: | ---: |
| [T-548](../theories/current/join-cycle.md): another voice starts within 1 s after the tag wearer starts, each voice against its own silences | 1.9233 | 1.0288–3.5954 |
| [T-465](../theories/current/own-cycle.md): the wearer starts within 2 s after another voice ends | 0.7809 | 0.6332–0.9632 |

Both ranges leave out one date at a time and use ±1.96. **The question is whether they still exclude 1 with a sounder range, and how often such a range excludes 1 when there is no effect.**

T-548's frozen fit, with one baseline per tag, gives 2.0373 (1.1849–3.5031). It is reported and does not decide, because its page shows that it can find an effect where there is none. [T-929](../theories/current/catch-up.md) has a range of the same kind, 0.64–0.99. It is left out because it also needs the 2018 worksheets.

## Already seen

- Everything on the two pages. I reran both published programs to get the digits above.
- **T-548's answer is partly known.** Its published error is .3192. With Student t instead of 1.96 the range over dates is 0.97 to 3.83, by hand. So its replacement range must include 1. Only the simulations below are open for it.
- By hand, T-465 becomes 0.62 to 0.98 over dates.
- Counts: 1,617 starts for T-548 and 959 for T-465, 14 dates and 15 wearers in both. 2 March 2015 holds 791 and 378 of them.
- Not computed by anyone, as far as I found: any range by whale, and any simulation.

These are the 14 dates of the T-737 and T-865 audits. **No new encounter.**

## What "one whale" means

The tag wearer, with everything its tags recorded. In T-548 the starting voices are anonymous roles, so they cannot be left out by name, and one companion may appear under several wearers. One wearer (sw103a) is listed as unidentified and counts as its own whale.

## Part A · Replacement range

The published programs build the silences, risk sets and covariates, unchanged. Penalty 1. **Gate:** starts, hazard ratios and ranges as in the table, otherwise stop.

The rule is the one from the two earlier audits: the widest of profile, date sandwich with t, date jackknife with t (13 degrees of freedom) and wearer jackknife with t (14).

## Part B · Planted worlds

Refit with the cue coefficient held at 0. Keep every risk set and covariate row, and redraw which silence ends at each start. Three worlds without an effect:

- **Alike:** the coefficient is 0 everywhere.
- **Dates differ:** each date has its own coefficient from N(0, τ²).
- **Wearers differ:** the same by wearer.

τ is the value in 0, 0.1, …, 1.5 whose mean date-jackknife error over 200 studies of *dates differ* is closest to the published one.

Two more worlds plant the published effect, with dates or wearers differing by the same τ. They show how often each range catches the planted value and how often it excludes 1. **Without them "includes 1" could simply mean too little data.**

2,000 studies per world, seed 20261224. A range is wrong in the claimed direction when it excludes 1 above for T-548 and below for T-465. 2.5% is meant.

**Calibrated p:** the share of studies without an effect whose coefficient divided by its jackknife error is at least as far in the claimed direction as the observed one. By date and by wearer, in *dates differ* and *wearers differ*, so four values.

## Decision, fixed now

For each result separately, the statement "the range excludes no effect":

- **Falls** if the replacement range includes 1.
- **Holds** if it excludes 1 and all four calibrated p are at most .025.
- **Fragile** otherwise.

If a range includes 1 while all four calibrated p are at most .025, the page says both. The range is then too blunt, and the data would still be unusual without an effect.

**The published ±1.96 rule** gives *too many false alarms* in a world if the Monte Carlo 95% interval of its rate lies wholly above 4%, is *adequate* if wholly below 4%, otherwise *unresolved*.

**What cannot change.** Neither frozen verdict uses its range. Both rest on rotations, held-out gain and dates, and stay as they are. The rotations ask if the timing is chance inside these recordings. The range asks what other dates and whales would show.

## Predictions

- T-548 falls (known from the arithmetic above).
- T-465 falls too: its error by wearer is larger than by date, and the upper end reaches 1.
- The published rule gives too many false alarms when wearers differ, for both.

## Attempts to break the answer

- A second program that imports neither the published programs nor the first one.
- No penalty. Without 2 March 2015. τ one step lower and one step higher.
- Leaving out all starts linked by a shared date or wearer.

## What follows

One dated sentence on each page with the replacement range and what it means, beside the published one. A result that holds is reported in the same way.
