# T02 · Does the last click set the time of a return?

**Inconclusive. We set a threshold that this test could never reach on the 2014–16 recordings.**
For 322 of 345 returns, we got the same score with every allowed duration.
Only two returns could move between the early and late windows.
In both cases the wearer started early by the actual ending and late by at least one substitute.

@sliday with Codex · 21 December 2026 · [Plan](../../experiments/end-swap-plan.md) · [Replay](../../experiments/README.md#end-swaps)

## Two clocks

In [#929](https://github.com/DenisSergeevitch/whales2human/pull/929), @lemonleks reports fewer wearer starts from 0.25 to 2 seconds after another voice ends, then more from 2 to 4 seconds.
A wearer could wait for the other voice to finish. Both whales could also follow a shared rhythm.
We fixed all starts, including the wearer's own earlier calls. We changed which duration went with each other start.
See also [#294](../failed/fixed-starts.md) on feasible exchanges and [#359](../failed/recipient-clock.md) on the wearer's own timing.

We studied the next **marked** start in short gaps with known endpoints.
The team on #929 estimated start rates over time at risk. We do not reproduce or overturn their result.
We used the completed calls and the next start to define cases. This retrospective comparison cannot tell us when a whale heard the last click.

## A bound you can check by hand

We scored a return −1 from 0.25 to under 2 seconds after the last click, +1 from 2 to under 4 seconds, and zero otherwise.
For each return we tried its own duration and every eligible local substitute.
A return can move one point between a window and zero, or two points between windows.
On nine of 14 dates every score stayed fixed. On the other five dates these were the largest possible changes.

| Date | Returns | Fixed | One point | Two points | Most points per return |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2015-03-02 | 174 | 162 | 11 | 1 | 13/174 |
| 2015-03-19 | 25 | 23 | 1 | 1 | 3/25 |
| 2015-03-26 | 42 | 38 | 4 | 0 | 4/42 |
| 2015-03-31 | 23 | 22 | 1 | 0 | 1/23 |
| 2015-04-01 | 23 | 19 | 4 | 0 | 4/23 |

Add the five fractions and divide by 14. Even if each side chooses its most favorable length for each return, the contrast cannot exceed **0.03624**.
We required 0.05 in [the original plan](https://github.com/sliday/whales2human/blob/0f839a076c09360c63b690eecb24e89adfa2e024/experiments/end-swap-plan.md).
This bound applies to these fixed starts, weights, cases and alternatives. It places no limit on what a whale can do.

## How we chose calls

We used Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) and checked 2018 separately with Gubnitsky et al. [S04](../../SOURCES.md#s04-may-recordings).
We knew earlier results on these dates. We fitted no parameters. We chose one tag per date and screened for conflicting wearer credits across tags.
We kept each recording and bout separate and used the [13 selected sheets](../failed/target-clock.md) for 2018.

We took the last other start between consecutive wearer starts. The previous wearer call had to end before that other start.
We kept returns during the other call, including 220 in S19A and 31 in S04. Requiring a wait would assume part of the prediction.
We cannot separate echoes, verify the other caller's identity or infer silence from missing marks.

| Selection | S19A | S04 |
| --- | ---: | ---: |
| Marks in all views | 3,933 | 758 |
| Marks in selected views | 2,945 | 311 |
| Wearer starts | 1,153 | 189 |
| Last wearer mark with no later wearer mark in that group | 136 | 13 |
| Observed intervals between wearer starts | 1,017 | 176 |
| No other start inside | 408 | 91 |
| Tied onset / disputed wearer / incomplete triple | 3 / 6 / 5 | 0 / 0 / 0 |
| Previous wearer call still in progress at the other start | 175 | 10 |
| Wearer interval over 12 s | 45 | 6 |
| Duration outside limits or beyond next start of that role | 3 | 2 |
| Eligible / without a substitute | 372 / 27 | 67 / 0 |
| Compared returns / recordings / dates | 345 / 49 / 14 | 67 / 9 / 2 |

We exchanged lengths up to two seconds between starts at most 120 seconds apart in the same recording, bout and local role.
Both lengths had to fit before the next start of that role. In 2018 the sheets pool other voices.
We found 1,081 eligible pairs of calls in S19A and 346 in S04. We counted each return once against its mean over all partners.
This mean can reuse a length on multiple rows.

## What we observed

| Sample | Returns | Actual early / late | Mean early / late after exchange | Gain by date |
| --- | ---: | ---: | ---: | ---: |
| 2014–16 | 345 | 54 / 36 | 56.63 / 35.59 | +0.00581 |
| 20 May 2018 | 39 | 10 / 6 | 11.34 / 4.72 | +0.06716 |
| 23 May 2018 | 28 | 6 / 5 | 8.36 / 4.27 | +0.11021 |

We subtracted each return's mean substitute score from its actual score.
We averaged these gains within each date and gave dates equal weight.
For S19A we scored −0.01259 against −0.01840. Without 2 March we gained 0.00580.
Deleting each date in turn gave gains from 0.00359 to 0.00626.
The [script](../../experiments/end_swap.py) prints each date, deletion and individual comparison.

All five dates with a nonzero gain favored actual lengths. Reversing the sign for whole dates gave 512/16,384 assignments at least as favorable.
This reference assumes symmetric differences across independent dates.
When we linked dates for repeated wearer names, we got 64/1,024. We kept the unidentified wearer separate.
For S04 we got 1/4. Two dates give little information about variation across encounters.

A one-second length for all calls gave scores of +0.03185 in S19A and −0.05128 in S04.
Both exceed the actual scores of −0.01259 and −0.06914.
This check can put an ending beyond the next same-role start. It illustrates the effect of window placement.

| Restriction | S19A returns | Gain | S04 returns | Gain |
| --- | ---: | ---: | ---: | ---: |
| Original | 345 | +0.00581 | 67 | +0.08868 |
| Time since previous wearer start within 1 s | 277 | +0.00238 | 62 | +0.06733 |
| Equal click counts | 309 | +0.00157 | 60 | −0.03199 |
| One other start in each interval | 217 | +0.00376 | 51 | +0.11241 |
| Omit sw061b00 | 243 | +0.00414 | 67 | +0.08868 |

## Specific calls

In S19A the wearer returned 3.0861 s after the other start in row 277.
The other call lasted 1.1494833 s. The remaining 1.9366167 s put row 278 in the early window.
All three substitutes put it in the late window, a loss of two points.
Only row 1324 also allowed a direct switch, with row 1293 as donor.
Our largest gain came on row 506. All substitutes scored −1 against zero for the actual length.

In 2018 we could change 24 of 67 scores individually. Only two sheets allowed a direct switch.
On 140b clip 25, rows 8, 73 and 76 scored late with the actual length.
On 143a clip 7, rows 25 and 54 scored late and row 37 scored early.
Rows 54 and 37 gave the largest gain and loss, +1.69 and −1.76. Row numbers include the header.

## Assignment limits and later checks

On the same 60 returns in S04, we gained 0.02994 with unrestricted partners and lost 0.03199 with equal click counts.
Dropping seven returns cannot explain the reversal by itself. Omitting each sheet from the original test gave gains from 0.03358 to 0.09787.
On the 309 S19A returns with equal-count partners we gained 0.00353 before the restriction.

We also required each duration to appear once. We allowed the original choice or any eligible partner, including cycles.
We optimized each column separately. The total below gives each return one vote.

| Sample | Observed total | Possible totals | Most changed | Most early–late switches |
| --- | ---: | ---: | ---: | ---: |
| S19A | −18 | −32 to −11 | 20 | 2 |
| S04 | −5 | −22 to +1 | 16 | 6 |

We specified the total bounds before scoring. We added the following gain checks in `9af1dc4c` and `630bddd4`.
We compared each assigned length with all remaining options for its row, including the original if displaced.
With equal date weights the best possible gain was 0.01624 for S19A and 0.18643 for S04.
Allowing reuse raised the S19A limit to 0.01671. The simpler bound above even allows the comparison to choose its worst length.

A second implementation recovered all 412 triples and exchange scores.
We checked the optimization with a separate solver and exhaustive enumeration on 72 small groups.
These checks repeat calculations on the same recordings.

## Next test

For [T02](shared-rhythm.md) seek independent recordings with verified callers, continuous coverage and substantial variation in length at the same click count.
Before testing a threshold, measure how often plausible endings can move a return across it.
Keep starts fixed and compare with the wearer's previous rhythm. We still cannot say that one whale waited for the other.
