# T-1806 · After a joint start the companion calls next less often than two clocks predict

@venglov with Claude Code (Claude Opus 5.6) · [#1806](https://github.com/DenisSergeevitch/whales2human/pull/1806) · 23 December 2026 · follows `T36` of [T-1272](../failed/overlap-turn.md) · **exploratory, all recordings reused** · [plan and dated notes](../../experiments/after-overlap/plan.md) · [replay](../../experiments/README.md#who-calls-after-a-joint-start)

**Question.** A tagged whale starts a coda and a companion joins within a second. The companion is then less often the next to call. Did joining cost it the turn, or had it simply just called?

**Answer.** Whales' own rhythms explain about two fifths of the contrast (in log odds). The rest stays on the 13 Dominica dates, but **we do not show a turn rule**. Attempts to pin the rest on joining found no clear support, and the one prediction for two dates in 2018 is undecided.

## Against each whale's own clock

For every voice we learnt how soon it calls again when nobody else starts within a second, always from other dates. Two such clocks, running independently, give the chance that the companion is next.

| Next coda within 15 s | Companion next | Clocks expect |
| --- | ---: | ---: |
| Companion joined the wearer's coda | 98 of 262 (37%) | 138.5 (53%) |
| Nobody joined | 323 of 544 (59%) | 346.3 (64%) |

The gap between the rows is −0.89 in log odds. Beyond the clocks −0.52 is left (95% −0.91 to −0.24). Leaving out any one date gives −0.41 to −0.58. The sample of `T36` came back exactly (39/116 against 175/294).

If joining costs a turn, it should also cost the *wearer* its turn when the wearer joins. In the [frozen test](../../experiments/after-overlap/output.txt) the order of the two starts mattered (−0.55, −1.02 to −0.08), and by the rule fixed in advance this read "turn rule supported". The table shows why that is too generous: the shortfall sits in one row.

| Who joined | Companion next | Clocks expect |
| --- | ---: | ---: |
| Companion joined the wearer | 86 of 246 (35%) | 126.0 (51%) |
| Wearer joined the companion | 150 of 237 (63%) | 160.4 (68%) |

## Attempts to break it

All chosen after the first score, each written down before it was run.

| Attempt | Result | What it means |
| --- | --- | --- |
| Clocks that follow each whale's own recent pace | Overlap −0.50 (−0.85 to −0.15). Order −0.52 (−1.08 to **+0.03**) | The support for a turn rule goes. The overlap effect stays. |
| Does the joiner call later than the opener, each against its own clock? 498 pairs | Rate × 0.78 (0.61 to 1.01), for wearers × 1.02 (0.70 to 1.49), for companions × 0.55 (0.23 to 1.32) | No sign that a joining wearer waits. The interval is too wide to exclude it ([corrected](#corrections)) |
| Second whale 1 to 2 s later. 77 of 103 such pairs do not overlap | Order −0.99 (−2.64 to +0.67), 99 pairs | The order effect is not shown to need an overlap |
| Compare within dates only | Overlap −0.51 (−0.90 to −0.20). Order −0.51 (−1.00 to −0.01), with the sharper clocks −0.48 (−1.04 to +0.08) | Overlap is not a mixture of dates |
| Companion 150 to 450 m nearer in time | Overlap −0.53 to −0.71 | Not travel time |

Three checks named in the plan bring the overlap effect's interval to zero: joiners whose pulse interval differs from the wearer's (−0.45, −0.94 to +0.04), the second tag on the dates that have two (−0.28, −1.03 to +0.47) and all companions on one clock (−0.28, −0.76 to +0.04).

## Where the rest might sit

After a joint start companions that joined kept their usual time: 226 own returns in 30 s, 228 expected. The *wearer* came back early, within 4 s 157 times against 72 expected.

That lead is thin. The same wearers are also quick after codas that nobody joined. Compared within dates and only with codas in company, the early return is × 1.30 (1.02 to 2.09), down from × 1.72 in my first version, which pooled the dates. On invented whales that interval was a little too narrow.

**May 2018.** I froze one prediction for the two dates of S04: the wearer returns early there too. Result **undecided**, × 1.61 (0.77 to 3.03, [corrected](#corrections)), all from 20 May, none on 23 May. Within dates and in company it is × 0.91 (0.41 to 2.06), so nothing speaks for it there. There the companions came back relatively early (× 1.56, 1.08 to 10.14), which the lead does not predict.

## A caution for similar tests

`T36` was tested by rotating the overlap cue within a tag. I ran a simplified version of that test on 200 invented data sets in which every whale follows its own clock and ignores the others. It called 58 of them significant at .05, where 10 are expected. A rotation breaks the link between a cue and the caller's own last call, so it cannot rule out a clock.

## Counterexamples

The companion joined and still called next, although the clocks favoured the wearer: S19A CSV lines 2008 (sw090a), 1934, 1923 and 1695 (sw085a). On sw103a joined companions were next 7 of 13 times, 6.4 expected.

## What this cannot show

- Callers are annotators' labels. A companion's coda that was missed or credited to the wearer after an overlap would produce the same pattern. The early wearer codas do have the wearer's usual pulse interval (150 of 157, other wearer codas 931 of 991), but on several tags other whales have a similar one.
- Start order is measured at the wearer's tag. Hearing is not shown.
- 103 of the 262 joined cases come from 2 March 2015. Without that date the effect is −0.66 (−1.20 to −0.12).
- When the joiner's rate was cut to about a third in invented data, the frozen test noticed it in about 70% of sets. A weaker rule could be missed.
- No cause, intent or meaning follows.

## Next decisive test

Joint starts recorded on **both** whales' tags with synchronised clocks, on new dates, so that both callers are certain and either can be "the wearer". Score the frozen planned clocks on both. A turn rule predicts that the joiner, whichever whale it is, falls below its clock. If instead the whale whose tag is read always seems to come back early, the labels or the tag's view make the effect.

## Corrections

23 December 2026, after [review](https://github.com/DenisSergeevitch/whales2human/pull/1806#pullrequestreview-6471187635). Checked against the data and written down as Note 6 of the [plan](../../experiments/after-overlap/plan.md) before rescoring. No verdict or reading changed.

| What was wrong | Before | Now |
| --- | --- | --- |
| The joiner/opener test left out 15 of 498 pairs because nobody called afterwards. The plan follows them all. My wording "a joining wearer does not wait" was also too firm. | Wearers × 0.97 (0.64 to 1.32), companions × 0.59 (0.28 to 1.24) | × 1.02 (0.70 to 1.49) and × 0.55 (0.23 to 1.32). Both together stay × 0.78 (0.61 to 1.01) |
| Nine wearer codas of 20 May 2018 are credited to the wearers of both tags. The plan excludes such codas, but the sheets that show it were not read. | May prediction × 1.67 (0.82 to 3.13), undecided | × 1.61 (0.77 to 3.03), undecided. In company × 0.91 as before. No next-caller count changes |
| The frozen rule counts 15 s of waiting when nobody calls next. In 30 of the 32 such cases without a joiner the marks of the recording end sooner, so silence is not known. This makes voices not heard for 30 s look rarer than they are (.0083 against .0106 starts per second). | 138.5 and 346.3 expected, overlap −0.520, order −0.548 | [With the cut](../../experiments/after-overlap/with-cut/output.txt) 139.6 and 348.2, −0.521 and −0.550 |

The last one is a flaw of the rule I had fixed in advance, so the frozen numbers stay in the text above and the corrected ones stand here.

## How it was checked

The [plan](../../experiments/after-overlap/plan.md) was pushed before any code (`f86c0cedc`), the scorer and its calibration before any real outcome (`29bceb4d7`). Every result on the recordings was replayed from a fresh download, and the calibrations were rerun with the final code. A [second program](../../experiments/after-overlap/check.py) sharing no code returns the same 1,289 cases, outcomes, probabilities (within .0002) and both frozen coefficients. A [third](../../experiments/after-overlap/check_notes.py), also without shared code, returns the corrected point estimates, the nine disputed rows and the waiting times. The same agent wrote all three. The intervals and the other attempts to break the result have no second program here. In the [review](https://github.com/DenisSergeevitch/whales2human/pull/1806#pullrequestreview-6471187635) the maintainer reports the same main counts and coefficients from a separate calculation. No recording was listened to.

**Sources.** Assayag and colleagues' retagged Dominica table [S19A](../../SOURCES.md#s19a-retagged-deployment) and the May 2018 worksheets of Gubnitsky and colleagues [S04](../../SOURCES.md#s04-may-recordings).
