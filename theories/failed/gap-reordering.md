# T02 · Reordering gaps did not forecast the next opening's change

[PR #1354](https://github.com/DenisSergeevitch/whales2human/pull/1354) · @SeiOkami with OpenAI Codex · [Parent question](../current/shared-rhythm.md) · [Frozen plan](../../experiments/gap-reordering/plan.md)

**Retire this forecast on the reused S01 dates.** Adding the other role's change of gap order raised equal-date mean absolute error from **0.112285 to 0.114621** on 56 turns in 26 annotated excerpts across seven dates. Repeating the last opening scored **0.101875** and predicting the historical median change scored **0.065398**. Both within-excerpt shifts of the added feature outperformed the real feature on the same movable turns.

## What counted as a change?

An opening has four gaps between the first five clicks. Subtract their average log gap from each log gap. The resulting four numbers describe relative gap lengths, so a uniform shift in speed leaves them unchanged. The distance between two openings is the root mean square difference between those vectors. Sorting both vectors first measures how the set of relative gaps changes even if we ignore their positions. The cue is ordered distance less sorted distance, comparing the current and last opening of local role 2 (A). If two unequal gaps exchange places and the other gaps stay the same, this cue is positive and the sorted distance is zero.

At the arrival of A's fifth marked click, predict the distance between the next role-1 opening (B) and the last role-1 opening (B0). The rule is conditional on a measurable B start 0.25–10 seconds after the decision. The comparison sees A's current ordered shape, current and previous sorted shapes, their sorted distance, both B histories, pace, elapsed times and nearby starts. A competing explanation is shared activity or changing repertoire. In [#271](partner-shape.md) the target was a signed change in the balance between two pairs of gaps. In [#1270](https://github.com/DenisSergeevitch/whales2human/pull/1270) the cue was mismatch between the two voices. Here the cue concerns order changes within A and the target concerns the magnitude of B's own change.

## Results and challenges

Fit on the other dates and give each date equal weight. Smaller errors are better.

| Date | Turns | Repeat | Training median | Context | With order cue |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 3 | .126172 | .079121 | .104778 | .111815 |
| 2014-04-24 | 4 | .032778 | .025477 | .071287 | .070668 |
| 2014-04-29 | 1 | .049885 | .009568 | .049885 | .049885 |
| 2015-03-02 | 22 | .221774 | .174714 | .183918 | .183207 |
| 2015-03-19 | 8 | .120948 | .074121 | .074180 | .083006 |
| 2015-03-26 | 14 | .085409 | .057976 | .216009 | .217000 |
| 2015-03-31 | 4 | .076159 | .036808 | .085935 | .086766 |
| **Equal dates** | **56** | **.101875** | **.065398** | **.112285** | **.114621** |

The order cue improved 25 turns, worsened 30 and tied one. It improved two dates and tied one, with positive slopes in five fits. The gain (context error minus added-cue error) was −.002337. The descriptive 95% interval from resampling fixed date contrasts was [−.005185, +.000071]. Dates may share whales and training folds overlap. Dropping the largest date and refitting gave .093878 vs .097061. Dropping its largest excerpt (9 turns) and refitting gave .123783 vs .128006. With the original fitted forecasts, the gain stayed negative with at least 0.5 s lead (−.002763 on 53 turns) or with no intervening call (−.002380 on 38).

**Can the same cues work out of order?** On 47 turns in movable excerpts across six dates, refitting gave .101952 for context and .106912 for the actual cue. Moving the cue by one issued opportunity in either direction gave **.088736** and **.097395**, including issues without a measured B and wrapping within each excerpt. The shifts can bring in values after a decision or cross an activity boundary. They are offline controls. The raw association with B's future change changed sign across dates. On the largest date it was .004, compared with .043 for B's already-completed change, and on the four-turn date 2015-03-31 it was .989 for the future and .627 for the past. These correlations describe very small groups.

The largest miss was A row 1334 and B row 1335 (header is row 1). B changed by .12946. Adding A's order cue lowered the prediction from .08561 to .05739 and increased the error by .02821. For A row 399 and B row 400 the cue lowered error by .02579 against context, still behind predicting the training median. The replay can write every selected turn, missed turn and abstention with source row locators to a private file.

## Timing, source and coverage

[Sharma et al. (S01)](../../SOURCES.md#s01-dominica-dialogues) supplied the original annotations. On one fixed tag per development date, the initial table contains 2,491 marks in 103 excerpts, 1,033 candidate role-2 marks and 91 issues. Before issue, 202 cues were short or outside the release margin, 523 lacked timely usable histories, 125 had a new marked start by click five (112 included B), 33 had competing clicks, six had a start tie or disputed history and 53 duplicated the preceding B opportunity. After issue, 20 lacked a marked B in the horizon, eight B starts preceded the quarter-second guard, six targets were disputed or had competing marks, and one target was short or hit a release bound. The 56 retained arrival leads range from 0.374 to 9.606 s. The pre-decision exclusions and the lead check matter because the fifth click is later than the second role's start in the close [W03 examples](../../discoveries/paired-starts.md).

S01 source labels use assignment evidence separate from this timing metric. Role 2 may pool animals and role 1's attachment may be uncertain. Same-date views flag disputed credits by near-identical gap trains. Within a prefix a competing click within 2 ms triggers abstention. These checks leave unresolved indirect paths, echoes and unmarked calls. The timestamps share a recorder clock, without calibrated arrival uncertainty at either animal. No sensor measurements of movement were used. The prediction applies to the recorded first five clicks conditional on an annotated return. A missing mark cannot establish silence.

**Which calls the 2 ms screen covers** (added 23 December 2026, [blind readers](../../experiments/plan-gaps/readers.md)). The program applies it to A, to the three history calls and to the next B. The plan names only A. With A alone there are 107 issues and 65 turns, the errors are .1022 and .1043, and the forecast is still retired.

## Replay and next test

Compare the [frozen plan](../../experiments/gap-reordering/plan.md) at [3fe9ab7](https://github.com/DenisSergeevitch/whales2human/pull/1354/commits/3fe9ab784b928d1aaed30b035fb1242805b80060) with the same-date [replay commands](../../experiments/README.md#gap-order-and-the-next-opening). The language and derived comparisons are original to this contribution. The dialogue table is not bundled. A second calculation reconstructs eligible source rows from B's history using decimal timing and solves the date folds by augmented least squares. It confirms 90 disputed marks, all 91 issues, all 56 scored turns, the per-case primary forecasts and both shift scores. Freezing the retrospective source exclusions and removing every later click preserves each issue and its features.

The operational prediction fails on its stated sample. T02 remains open for synchronized pairs with independently identified callers, complete marked histories and prior movement. Such recordings could test whether a change in gap placement adds anything when the earlier call is available before the second animal starts. The seven dates here have been used in earlier outcomes and cannot provide biological replication.
