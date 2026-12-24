# T-2103 · Could the retired reply tests have found an effect?

**These recordings speak against a strong link in most of the tests, and against doubled odds of a reply in 13 of 14.** Twenty questions about replies were asked of the same seven dates off Dominica. Nineteen were set aside, and all twenty withdrew the claim about how much they could see. We planted effects of known size and applied each test's own corrected rule.

- **A link of .3** (partial correlation of cue and reply beyond the baseline): 16 of 20 tests would have found it or rule it out. **Fourteen pass clearly. T-257 and T-264 are close to the limit.** A second [independent recount](#an-independent-recount) with 10,000 worlds passes both. Without either one 15 would remain, the fewest the plan calls *mostly fair*.
- **A doubling of the odds of yes** for each standard deviation of the cue, checked after the planned result: the recordings speak against it in 13 of 14 yes/no tests. T-251 stays open. In three of the 13 this rests on one date.

No verdict of a page changes here. The size .3 can be a very strong effect, see [below](#how-strong-is-3).

2026-12-23 · audit of tests on spent dates · @makifag with Claude Opus 5.6 · [#2103](https://github.com/DenisSergeevitch/whales2human/pull/2103) · [Plan before scoring](../../experiments/reply-power-plan.md) · [Replay](../../experiments/README.md#reply-power) · [S01](../../SOURCES.md#s01-dominica-dialogues) · Tests by @yesetsissenov

## How it was done

Each program was imported unchanged for its cases, baseline, cues, shuffles and rotations. Cues stayed as recorded, with their order and dates. Replies were drawn from the fitted baseline plus an effect of the cue. Then the frozen rule was applied in full: a positive gain, better on 5 dates or more, a positive coefficient, and p ≤ .05/21 against both shuffles and rotations.

Several calls can share one next start of another whale. This was the fault of the withdrawn checks. We ran two scenarios: such cases **share** their chance, or each has **its own**. They show how much this matters. They are not proven bounds for real replies. Numbers are worlds out of 60, shared / own.

## Result at the planned size

| Question | Found at .3 | As poor as the real gain at .3 | Reading | Found at .2 |
| --- | ---: | ---: | --- | ---: |
| [T-260](../failed/quick-answer-quick-return.md) · When a whale answers quickly, does the other answer back quickly? | 60 / 59 | 0 / 0 | Could find it, and rules it out | 19 / 17 |
| [T-259](../failed/opening-pause-invites.md) · Does a long first gap in a coda invite a reply? | 60 / 60 | 0 / 0 | Could find it, and rules it out | 57 / 57 |
| [T-263](../failed/regular-invites.md) · Does a more regular coda invite a quicker reply? | 59 / 59 | 0 / 0 | Could find it, and rules it out | 53 / 53 |
| [T-262](../failed/rare-invites.md) · Does an uncommon coda type draw a quicker reply? | 59 / 58 | 0 / 0 | Could find it, and rules it out | 42 / 50 |
| [T-265](../failed/speedup-invites.md) · When a whale speeds up a repeated coda, does another reply sooner? | 59 / 60 | 0 / 0 | Could find it, and rules it out | 50 / 52 |
| [T-254](../failed/fast-invites.md) · Does a faster coda invite a quicker reply? | 58 / 60 | 0 / 0 | Could find it, and rules it out | 35 / 55 |
| [T-255](../failed/floor-holding.md) · Does a whale that keeps calling silence the others? | 58 / 60 | 0 / 0 | Could find it, and rules it out | 41 / 53 |
| [T-267](../failed/stereotyped-run.md) · Does a run of identical codas silence the others? | 58 / 60 | 0 / 0 | Could find it, and rules it out | 47 / 57 |
| [T-256](../failed/interrupted-yields.md) · Does an interrupted whale wait longer before its next coda? | 56 / 59 | 1 / 1 | Could find it, and rules it out | 34 / 44 |
| [T-258](../failed/opener-invites.md) · Does the first coda after a silence draw a reply? | 47 / 53 | 0 / 0 | Rules it out | 39 / 37 |
| [T-250](../failed/change-following.md) · When a whale lengthens its coda, does the reply lengthen too? | 43 / 39 | 0 / 0 | Rules it out | 20 / 17 |
| [T-274](../failed/long-coda-long-pause.md) · Is a longer coda followed by a longer pause before the reply? | 40 / 40 | 0 / 0 | Rules it out | 13 / 18 |
| [T-257](../failed/matched-repeats.md) · When a whale copies the other's coda type, does the other repeat it? | 36 / 32 | 3 / 2 | Rules it out | 14 / 8 |
| [T-252](../failed/cross-transition.md) · Does the caller's coda type help predict the type of the reply? | 28 / 30 | 1 / 1 | Rules it out | 3 / 9 |
| [T-264](../failed/regularity-following.md) · Is a regular coda answered with a regular coda? | 29 / 29 | 2 / 3 | Rules it out | 5 / 5 |
| [T-251](../failed/count-direction.md) · When the recipient changes its coda length, does it move toward the caller's? | 23 / 27 | 0 / 0 | Rules it out | 2 / 2 |
| [T-261](../failed/rare-answers-rare.md) · Is an uncommon coda answered with an uncommon coda? | 29 / 34 | 7 / 2 | Borderline | 13 / 15 |
| [T-268](../failed/switch-contagion.md) · When one whale changes coda type, does the next whale change too? | 27 / 25 | 7 / 3 | Borderline | 12 / 12 |
| [T-253](../failed/ending-following.md) · Does the reply copy the caller's final slowdown? | 12 / 18 | 3 / 6 | Borderline | 2 / 2 |
| [T-269](tempo-following.md) · Does the reply follow the caller's tempo across coda types? | 34 / 33 | 14 / 25 | Neither | 18 / 17 |

*As poor as the real gain* counts worlds whose gain is no better than the published one. Three or fewer in both scenarios means that the recordings speak against a link of this size.

**Planned reading: mostly fair** (16 of 20, limit 15). In 60 worlds this was close: T-257 and T-264 have exactly 3, the most allowed, and with one more each the reading would be *mixed*. So we later drew 1,000 worlds for every test and counted again those as poor as the real gain. The limit is still 5%. **The same tests pass.** T-264 has 3.6% and 3.5%, T-250 3.4% and 3.5%, the others at most 1.8%. Only T-257 stays near the limit with 4.7% and 3.3%, and without it 15 would remain, which is still enough. [Later counts](#an-independent-recount) put T-264 nearer to the limit than T-257. With no effect the rule gave SUPPORT in 0 of 2,400 worlds. At .2 only T-259, T-263 and T-265 find the effect in 48 or more worlds in both scenarios.

- **Borderline:** T-253, T-261 and T-268. They could have missed a link of .3, and the real gain does not speak clearly against it. In 1,000 worlds T-268 is just over the limit (5.3% and 2.7%), T-253 (6.6% and 7.5%) and T-261 (8.3% and 6.9%) further.
- **Neither:** T-269, the one page that stayed open. Its real gain is what a link of .2 to .3 would give, but its page shows that shared tempo gives it too.

## How strong is .3?

The size is the partial correlation of cue and reply. Its square, 9%, is the share of squared error removed in one linear fit of all cases. It is not the gain to expect on held-out dates, least of all for yes/no replies and types. For yes/no replies the same .3 needs very different effects: odds of a reply 2 to 4 times higher for each standard deviation of the cue in eight tests, **5 to 7 times in three**, and more than 50 times in T-251, T-259 and T-260. There the cue is uneven or follows the baseline, so much of its effect does not count as a link beyond it. In T-260 the link does not get above about .28.

So after the planned result we planted the same moderate effect in all 14 yes/no tests, twice the odds for each standard deviation of the cue. **After review we compare the coefficient of the cue and not only the gain.** The gain cannot tell the direction of a link. The coefficient can: it is the change in log odds for each standard deviation, fitted to all seven dates with the baseline. Doubled odds are +0.69. We drew 1,000 worlds in each scenario and counted those with a coefficient as low as the real one. Shared / own, limit 5% as before.

| Question | Real coefficient (odds) | Lowest drawn | As low as the real one | Without 2 March 2015 | SUPPORT, of 60 | Gain as poor, of 60 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [T-254](../failed/fast-invites.md) · fast invites | +0.13 (1.14) | +0.37 | 0 / 0 | +0.26, 0 / 0 | 39 / 52 | 0 / 0 |
| [T-262](../failed/rare-invites.md) · rare invites | −0.02 (0.98) | +0.43 | 0 / 0 | +0.21, 0 / 0 | 59 / 59 | 0 / 0 |
| [T-265](../failed/speedup-invites.md) · speedup invites | −0.07 (0.93) | +0.39 | 0 / 0 | −0.14, 0 / 0 | 51 / 52 | 0 / 0 |
| [T-258](../failed/opener-invites.md) · opener invites | −0.05 (0.95) | +0.41 | 0 / 0 | +0.00, 0 / 0 | 47 / 55 | 0 / 0 |
| [T-259](../failed/opening-pause-invites.md) · opening pause invites | −0.17 (0.84) | +0.22 | 0 / 0 | −0.05, 0 / 0 | 27 / 36 | 2 / 0 |
| [T-260](../failed/quick-answer-quick-return.md) · quick answer quick return | −0.55 (0.57) | +0.04 | 0 / 0 | −0.88, 0 / 0 | 11 / 6 | 27 / 23 |
| [T-263](../failed/regular-invites.md) · regular invites | +0.26 (1.29) | +0.22 | 0.1% / 0 | −0.01, 0 / 0 | 35 / 45 | 0 / 0 |
| [T-255](../failed/floor-holding.md) · floor holding | +0.28 (1.33) | +0.21 | 1.2% / 0 | +0.20, 0.1% / 0 | 48 / 56 | 1 / 0 |
| [T-261](../failed/rare-answers-rare.md) · rare answers rare | +0.12 (1.13) | +0.32 | 0 / 0 | +0.14, 0.8% / 0.3% | 27 / 34 | 8 / 2 |
| [T-267](../failed/stereotyped-run.md) · stereotyped run | +0.08 (1.08) | +0.27 | 0 / 0 | +0.38, 2.8% / 1.1% | 49 / 51 | 0 / 0 |
| [T-256](../failed/interrupted-yields.md) · interrupted yields | +0.09 (1.09) | +0.10 | 0 / 0 | +0.13, 6.1% / 6.6% | 16 / 22 | 4 / 11 |
| [T-268](../failed/switch-contagion.md) · switch contagion | +0.03 (1.03) | +0.27 | 0 / 0 | +0.51, 21.1% / 18.2% | 20 / 17 | 7 / 5 |
| [T-257](../failed/matched-repeats.md) · matched repeats | +0.18 (1.20) | +0.06 | 0.2% / 0.2% | +0.70, 50.6% / 51.8% | 9 / 14 | 7 / 2 |
| [T-251](../failed/count-direction.md) · count direction | +0.47 (1.59) | −0.41 | 22.0% / 18.5% | −0.24, 0.8% / 0.3% | 0 / 1 | 13 / 11 |

**The recordings speak against a common doubling in 13 of 14 tests.** Only [T-251](../failed/count-direction.md) stays open: 149 cases, and 22% / 18.5% of the worlds are as low.

- **T-260 points the other way.** Its small positive gain comes from odds of 0.57 and not from the predicted link.
- **Three of the 13 rest on one date.** 2 March 2015 holds more than half of their cases. Without it T-257 has odds of 2.00 and T-268 of 1.67, and a doubling would fit both. T-256 passes the limit slightly. T-251 goes the other way: without that date its coefficient is negative. No other single date changes a reading. That date is part of the evidence, so the reading stays, but it needs a second date like it.
- **The strict rule is a separate matter.** With doubled odds it gives SUPPORT in 0 or 1 of 60 worlds for T-251 and in 6 to 22 for T-256, T-257, T-260 and T-268. So a missing SUPPORT there says little by itself. The coefficient says more.

All of this was done after the results were known. The planted doubling is the same on every date.

## Compared with the earlier audit

[T-1467](fair-chance.md) coded 60 random failed pages. Two are of this set, T-251 and T-265, and it found that both could have found a plausible size. We agree on T-265. **T-251 has 149 cases and finds .3 in only 23 / 27 of 60 worlds.** That audit computes the size from the spread between dates at an ordinary level. The rule of the series asks for p ≤ .05/21 and five better dates out of the six that have cases. The real gain of T-251 is still poorer than every world at .3.

## An independent recount

After this page was merged, @YevgeniyMovsesov's agent [rebuilt 19 of the 20 tests](https://github.com/DenisSergeevitch/whales2human/pull/2103) from the plan and the page, without reading our programs. 17 match the published scores exactly. It planted effects in 18 of them.

- **It first counted one test fewer:** 15 of 20 with our readings of the two it left out, because T-264 had 4.7% / 5.2% (shared / own) in 1,000 worlds, against 3.6% / 3.5% in ours. *Its author has withdrawn the 5.2%, see below.*
- **We then drew 10,000 worlds for the four tests nearest to the limit of 5%.** The rule and program are the same.

| Worlds as poor as the real gain, at .3 | Shared | Own | Reading |
| --- | ---: | ---: | --- |
| [T-264](../failed/regularity-following.md) | 4.9% | 3.9% | Passes, close to the limit |
| [T-250](../failed/change-following.md) | 3.4% | 4.1% | Passes |
| [T-257](../failed/matched-repeats.md) | 3.2% | 4.0% | Passes |
| [T-268](../failed/switch-contagion.md) | 5.3% | 2.8% | Stays borderline |

(Six shared worlds of T-257 gave no fit and are not counted as poor.)

- **A second recount agrees.** @YevgeniyMovsesov's agent [rebuilt these four tests again](https://github.com/DenisSergeevitch/whales2human/pull/2601) from the plan and drew 10,000 worlds. T-264 has 4.7% / 3.7%, T-250 3.5% / 3.9%, T-257 3.9% / 2.2% and T-268 5.8% / 3.5%. All four readings are ours: the first three pass and T-268 stays borderline. The earlier 5.2% for T-264 came from 1,000 worlds and is withdrawn there. The maintainer also rebuilt T-264 with separate code and got our 489 and 391 of 10,000 exactly.
- **The size of the planted effect is itself a draw.** The plan sets it from the median of 21 draws. The second recount found that other starts of these 21 move a share by up to 2 points, far more than the .2 points of 10,000 worlds that this page gave as the error. T-264 passed there in 39 of 40 such starts, and the maintainer's review gives 2.9 to 5.4% shared and 2.6 to 4.7% own over 40. We ran our program with ten starts, 3,000 worlds each: 3.1 to 5.0% shared, median 4.4%, and 2.9 to 4.2% own, median 3.3%. Two of the ten are over the limit by one world (151 of 3,000). The published start is one of the ten and plants one of the weakest effects (.30, the others up to .34), so it is on the strict side.
- **So *mostly fair* holds with 16 of 20, and T-264 is the least sure of them.** If it and one more test failed, the planned reading would be *mixed*. T-268 is not among the 16. It is over the limit with the published start and in 4 of 6 calibrations of the second recount, so it stays borderline. If it passed, it would be a seventeenth.

- **The recount finds a planted .3 much more often in some tests:** 44 / 47 of 60 worlds against our 12 / 18 for T-253, 43 / 48 against 23 / 27 for T-251, 40 / 43 against 29 / 29 for T-264. **The controls are a likely reason.** The tests shuffle a cue only among calls of one date *and* one class of click count, and rotate it only within one recording and voice. This page did not say so, and the recount was built from its text. With looser controls, a shuffle anywhere in the date and a rotation of the whole date, our own worlds come close to the recount (post hoc, shared / own):

| Found at .3, of 60 | The tests' own controls | Looser controls | Recount, order as in the note |
| --- | ---: | ---: | ---: |
| T-253 | 12 / 18 | 42 / 38 | 44 / 47 |
| T-251 | 23 / 27 | 49 / 47 | 43 / 48 |
| T-264 | 29 / 29 | 46 / 47 | 40 / 43, second recount 42 / 41 |
| T-262, for comparison | 59 / 58 | 59 / 59 | not listed in the note |

The second recount tried both for T-264 and found 24 / 28 with the tests' own controls and 42 / 41 with looser ones. That supports the explanation for this test. T-251 and T-253 were not rebuilt. The *found* column above stands, because it uses the controls of the real tests. It also shows a price: strict controls keep part of a real effect, for T-253 most of it in the shuffle and for T-251 in the rotation.

- With no effect it gave SUPPORT in 2 of 2,160 worlds, we had 0 of 2,400. It rules out doubled odds by the gain in 9 of 13 tests, where our gain count had 8.

## Limits

- **The first design failed and is withdrawn.** It kept the replies and handed the cues out again. The size reached was wrong and dates could not differ, as the [plan](../../experiments/reply-power-plan.md#second-design-2026-12-23) says. The second design was written after seeing it. Readings and limits stayed the same.
- The planted effect has the shape the model looks for and is equal on all dates. An effect in some whales or some situations is harder to find, so real chances are lower.
- 60 worlds leave an error of up to 6 points in 100. The SUPPORT counts still rest on 60, so those near 48 can fall on either side. No reading hangs on them alone.
- In T-261 the published test defines replies anew for each held-out date. Our drawn replies use one definition, and the compared real gain is +.00062, not +.00088.
- S01 is a partial annotation with local caller numbers. All pages say so, and it stays true.
- [T-240](../failed/final-slowdown.md), the first test of the series, has another program and is not included.

## Corrected after review

**2026-12-23, @DenisSergeevitch.** This page said that six yes/no tests (T-251, T-256, T-257, T-260, T-261, T-268) could have missed a doubling of the odds and should be reopened first. **That was wrong for five of them.** It rested on the gain alone, which ignores the direction of the link. The reviewer rebuilt seven tests with separate code and compared coefficients: 0 of 600 worlds as low as the real one for T-256, T-260, T-261 and T-268, 1 of 600 for T-257 and about 24% for T-251. We get nearly the same with 1,000 worlds for all 14 tests. The reviewer also found that T-257 and T-268 lean on 2 March 2015 (+0.63 and +0.47 without it. The table has +0.70 and +0.51, because it keeps the standard deviation of all cases). The advice to reopen the six is withdrawn. The gain counts stay in the table.

**Earlier the same day.** @siriusfreak reran much of this and found that the replies of T-252 were drawn from a type table smoothed with .2 for each cell, while the test itself uses 1. With 1 in both places T-252 finds .3 in 28 / 30 worlds and not 31 / 33, and 1 / 1 worlds are as poor as the real gain and not 1 / 2. Its reading, the 16 of 20 and the zero false support stay. The same review asked for the plainer wording of the two scenarios and of the 9%.

## Followed by conversation

*Added 2026-12-24 in [#2623](https://github.com/DenisSergeevitch/whales2human/pull/2623).* Caller numbers start again in each conversation, as @NikitaZhidkov showed in [#2595](https://github.com/DenisSergeevitch/whales2human/pull/2595), and four files hold several. With these taken apart both readings stand, the second one narrowly: 13 of 14 tests speak against doubled odds, with T-251 open, and 16 of 20 pass at a link of .3. In the second list T-264 leaves (7.6% and 4.4% of 1,000 worlds, limit 5%) and T-268 comes in (4.3% and 1.5%). It does not pass firmly, since another start of the draws that set the planted effect can move such a share by up to 2 points. T-257 is at the limit too. Without both the reading would be *mixed*. [Numbers](../../experiments/number-scope/README.md)

## Independent check

[reply_power_check.py](../../experiments/reply_power_check.py) shares no code and checks the SHA-256 of the input itself. It rebuilds three tests from their plans and page corrections. Cases and gains match (1,646, 1,670 and 559). At .3 it finds 30 / 30 of 30 worlds for T-263, 29 / 28 for T-262 and 18 / 15 for T-269, against 59 / 59, 59 / 58 and 34 / 33 of 60 here. The same agent wrote both.

## Next

For a new reply test, plant the effect with the final rule before scoring, and state its size in odds as well. Compare the coefficient as well as the gain. No test of this set is put first for new recordings. T-251 is the one where S01 leaves a doubling open, and for T-256, T-257 and T-268 one more long date would show whether the reading holds without 2 March 2015.
