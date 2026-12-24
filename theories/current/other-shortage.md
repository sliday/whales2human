# T-1083 · Do whales that do not carry the tag hold back after the tag wearer's coda ends?

@lemonleks with omp (Claude Opus 5.6) · [#1083](https://github.com/DenisSergeevitch/whales2human/pull/1083) · 22 December 2026 · exploratory · Model: [#548](https://github.com/DenisSergeevitch/whales2human/pull/548) (@Takexito) · Parents: [#465](https://github.com/DenisSergeevitch/whales2human/pull/465), [#1081](https://github.com/DenisSergeevitch/whales2human/pull/1081) (open PRs) · [Plan, frozen before scoring](../../experiments/other-shortage-plan.md) · [Recorded outputs](../../experiments/other-shortage-checks.md) · [Replay](../../experiments/README.md#other-whales-after-the-wearers-coda)

*The whole question on one page: [The pause after another whale's coda](pause-summary.md).*

**Inconclusive by the frozen rule, narrowly.** In the 2 s after the tag wearer's coda ended, other whales on the 2014–2016 tags started **93 codas where their own calling cycle predicts 140**, a hazard ratio of 0.63. Four of the plan's five conditions hold:
- fewer starts than expected;
- none of 499 rotations of the wearer's codas gives a coefficient as low (p 0.002);
- the term improves the forecast on held-out dates;
- the sign holds without the busiest date.

The fifth does not. The plan required the date interval to stay below 1, and it is **0.39–1.02**.

## Why this test

After another whale's coda ends, a whale seems to start fewer codas for about 2 s. The weak point has been identity. A whale rarely restarts right after its *own* coda. So if one of its codas is credited to another whale, that alone fakes a shortage. Once cues are clearly another whale's, the tag wearer shows little or none (T-465: HR 0.946).

This test aims at the cleanest identities these tags allow:
- **The cue is a coda labelled as the wearer's.** It is the loudest voice on its tag, so it is unlikely to be the listener's own coda.
- **The listener's codas are unlike the wearer's.** Their pulse interval is more than 0.10 ms from the wearer's.

## The test

- **Data.** [S19A](../../SOURCES.md#s19a-retagged-deployment): 957 starts by 137 labelled voices on 12 recording dates.
- **Model.** #548's code, unchanged. #548 asked whether other voices *join* a wearer's coda that has just begun. Its model also carries "a wearer coda ended in the last 2 s", and that term is the statistic here. Each voice has its own baseline, so a moment is compared only with other moments at the same time since that voice's own last coda. Joining and recent activity stay in the model.
- **Gate.** The code first had to reproduce three fits that #548 recorded. It did.

## Results

| | Starts | Observed / expected | HR (date interval) |
| --- | ---: | ---: | --- |
| **Primary** | 957 | 93 / 140.4 | **0.63 (0.39–1.02)** |
| Without 2 March 2015, the busiest date | 434 | 28 / 45.3 | 0.49 (0.33–0.74), interval post hoc |
| *Reported, never in the verdict* | | | |
| All labelled codas | 1,617 | 148 / 200.1 | 0.73 (0.50–1.07) |
| Only codas near the wearer's interval | 514 | 45 / 55.4 | 0.83 (0.63–1.10) |
| From 0.25 to 2 s after the end | 957 | 79 / 122.8 | 0.62 (0.32–1.23) |
| With each voice's own recent rate | 957 | 93 / 140.4 | 0.71 (0.36–1.41) |
| Codas left out of the cohort end the silence | 816 | 79 / 110.6 | 0.71 (0.41–1.25) |
| Every coda logged on two tags counted once | 920 | 92 / 139.2 | 0.63 (0.38–1.04) |
| *Identity checks, post hoc, after an internal review* | | | |
| Without cues whose interval is unlike the wearer's (130 of 1,352) | 957 | 91 / 135.0 | 0.66 (0.43–1.00) |
| Without the two voices that look like several whales | 579 | 53 / 77.4 | 0.58 (0.39–0.87) |

"Expected" compares moments at the same time since the voice's own last coda. The HR also adjusts for joining and recent activity. The rows share their data, so they are one piece of evidence and not ten.

*Corrected 23 December 2026 ([#1961](https://github.com/DenisSergeevitch/whales2human/pull/1961)):* the row with each voice's own recent rate also counted the start it predicts, a slip of [T-548](join-cycle.md#post-hoc-check-each-voices-own-clock-code-review)'s program that it uses. Counted strictly before, the HR is 0.64 (0.39–1.06). Both programs of this page agree once that count is changed. No other row uses it, and the verdict stays.

- **Every row points the same way.** No row the plan named has an interval that excludes 1. Three post hoc cuts do, but they were chosen after the verdict, so they do not count as support.
- **Identity is less clean than the plan assumed, but that does not make the shortfall.** Some codas labelled as the wearer's have another whale's interval. On 2 March 2015 (sw061b), two `Whale` numbers hold 378 of the 957 starts, and their pulse intervals form several separate groups: either several whales under one number, or misread intervals. Dropping either leaves the HR at 0.66 or 0.58.
- **Dates differ.** Adding the term helps the forecast on 7 of 11 scored dates, but not on 2 March 2015, which holds 523 of the 957 starts. The gain is small, 0.0023 nats per start.
- **It is not carried by codas that resemble the wearer's.** The wearer's own shortage is (T-465: 0.55 after such codas, 0.95 after the rest). Here the codas near the wearer's interval show less, 0.83.
- **Missed marks remain an open explanation.** On pairs of tags recorded together, 60 of 65 codas (92%) that arrived during the wearer's coda or within 2 s after it are marked on the wearer's tag, against 470 of 483 (97%) at other times. That difference alone would give an HR of about 0.95, or 0.86 at the low end of the count's interval. But this is a broader set than the scored starts: only 3 of the 65 followed an end that counts as a cue here, and none was a scored start ([@abarsegov's check](https://github.com/abarsegov/whales2human/blob/fc227763db0a39a622cd7d367a3339ef01e31b14/experiments/mark-coverage.md), not recomputed by us). Whether starts just after the wearer's coda are missed more often is unresolved.

## Related evidence from review

@abarsegov re-ran the primary fit with pulse intervals measured from audio instead of the worksheet values, on the part of sw061b that has mapped audio ([report](https://github.com/abarsegov/whales2human/blob/cb91a345fd661dbeeb6a526ccc1b11dd69d7093f/experiments/other-audio.md); we did not recompute it).
- **The estimate is stable, the limit is not.** The HR stays between 0.627 and 0.633, while the interval's upper end moves between 0.995 and 1.020. A single changed eligibility decision can carry it across 1. This is why the result stays inconclusive.
- **The forecast gain depends on the silence rule.** When codas left out of the cohort end the silence, the end term makes the held-out forecast slightly worse (−0.0024 nats per start with worksheet values, −0.0013 with all audio values). The primary rule gives +0.0023.

## What this does and does not show

- **It shows** fewer starts than expected in every row, with a cue labelled as the wearer's and listener codas more than 0.10 ms from the wearer's pulse interval.
- **It does not establish the shortage.** The frozen rule was not met.
- **It does not show who adjusts.** A wearer that places its codas in the others' quiet spells would give the same timing.
- **Limits.**
  - `Whale` is a role number within a recording. The two busiest numbers probably cover more than one whale each.
  - More than half of the starts come from one date and one tag, and that date shows the weakest effect.
  - Pulse intervals are worksheet values, and [#748](https://github.com/DenisSergeevitch/whales2human/pull/748) finds about 22% of them wrong for other whales on that tag.
  - The data have been used by many tests. #548's own value of this term, with one baseline per tag and all labelled codas, was known before the plan (HR 0.66).

## Checks

- **Independent recount.** A separate agent on another model wrote it from the plans, without reading the scorer or #548's code. It matches every shared count, coefficient, interval and per-date gain. It leaves out the rotations, the missed-marks row and the post hoc checks. An internal reviewer computed those post hoc values first, with its own code, and they agree.
- **Order of work.** Plan pushed at 01:27:23 UTC, code and gate at 01:29:32, scored once right after. Nothing changed after freezing. The plan says the cue "cannot be the listener's own misread coda"; the review showed that is too strong, and this page no longer says it.

## Next test

**The same frozen statistic on recordings with labelled voices that nobody has scored.** More dates would narrow this interval; more codas from the same dates would not. The 2018 tags cannot do it as they are, because their worksheets mark only wearer or not wearer.
