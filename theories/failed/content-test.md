# T-1533 · Does the coda just heard go with which coda comes next?

@yesetsissenov with Claude Code (Claude Opus 5.6) · [#1533](https://github.com/DenisSergeevitch/whales2human/pull/1533) · 22 December 2026 · Follows [T-896](heard-count.md) and [#1419](https://github.com/DenisSergeevitch/whales2human/pull/1419) · [Plan, public before the whale score](../../experiments/content-test-plan.md) · [Replay](../../experiments/README.md#t-1533-content-test)

Follow-up on the previously used Map Task confirmation groups: [first-word prevalence alone does not pass the people gate](content-test-prevalence.md) (T-1533 follow-up, [#1989](https://github.com/DenisSergeevitch/whales2human/pull/1989)); no whale outcome changes.

**In 11 encounters on 14 dates, no dependence as strong as between two people solving a task (S19A, 897 pairs, p = .22).** The one encounter of 2018, on two dates, gave nothing either (S04, 157 pairs, p = .11), but it is too little to say much. The same test found two people talking about a map in 97% of samples of the size of S19A, and strangers in 3% (94% and 9% with 11 groups in place of 14). Our second program, with its own samples, gives 96% and 8%. Nobody outside has recomputed this human half yet.

**What size this excludes.** Suppose each heard coda type calls for one particular other type. If one call in eight followed such a rule, the test would have found it in 84% of cases.

These shares are on the low side. In our simulation a call sometimes answered a coda that was itself replaced afterwards. With every call answering the coda as it finally stands (*added in review*), one in eight is found in 98% of cases.

**If the tables miss codas, the power is lower** (*added in review*). The 98% assumes that every coda is listed. If 11% are missing at random, one in eight is found in 96% of cases, and if 20% are missing, in 84% (95% and 87% in 400 other draws). [T-1647](../current/missing-codas.md) estimates about 10% missing in 71 minutes of May 2018 recordings (S04) and withdrew the earlier lower bound of 11%. Nobody has counted it for S19A. Faint codas were missed far more often in S04.

**[Selective loss audit](content-loss.md)** (*23 December 2026*). On 1,000 fresh simulations of the same reused data, random omissions gave 93.2% detection and the same number concentrated on the nonwearer side in a subset of recordings gave 91.0%. Deliberately dropping eligible targets with the shortest lags gave 61.0%. How often the sheets miss eligible targets remains unknown.

**What it does not exclude.** Rarer answers: one call in ten would be found in 64% of cases, one in twenty in 16% (88% and 33% by the corrected simulation, and for one in ten 82% with 11% of codas missing and 68% with 20%). Copying, which the test cannot see on purpose. Answers in timing or movement. Looser exchange: the same test finds people in four-person meetings in only 49 to 72% of samples.

## Why a new test

[#1419](https://github.com/DenisSergeevitch/whales2human/pull/1419) ran our earlier test of *what* a whale calls next on people with the words removed. It found them in 0 of 100 samples. A test that misses people cannot tell us much by missing whales. So we looked for one that finds people first, chose it on half of the human recordings, froze it, checked it on the other half, and only then used it on whales, once.

## The test in short

A **pair** is a call by B after its own previous call, with a call of A ending in between. We ask whether A's type goes with B's next type. First we take out what B's last two calls, A's older call, the pauses, the date and the side already tell. Then we take out copies of A and B's own usual next type, because a call credited to the wrong whale looks just like that. Chance comes from turning A's types within blocks of eight calls, so A keeps its order and slow shared changes stay.

For people a "coda" is a run of words between pauses, and its type is the first word, used only as a label.

## Results

| Unused people, not used to choose the test | Pairs | Finds people | Finds strangers |
| --- | ---: | ---: | ---: |
| **Two people with a map** (Map Task) | 897 | **97%** | 3% |
| Same, at the size of S04 | 157 | 21% | |
| ICSI meetings | 897 | 72% | 5% |
| AMI meetings | 897 | 49% | 6% |

| Whales, scored once | Dates (encounters) | Pairs | Statistic | **p** |
| --- | ---: | ---: | ---: | ---: |
| **S19A, 2014–2016** (reused dates) | 14 (11) | 897 | 28.2 | **.222** |
| Without 2 March 2015, the largest date | 13 (10) | 518 | 19.9 | .776 |
| **S04, May 2018** | 2 (1) | 157 | 20.9 | **.114** |
| Without 20 May, the larger date | 1 (1) | 50 | 3.6 | .612 |

**Dates and encounters** (*corrected 2026-12-22*). We first wrote 14 dates as if each were a separate meeting. Dates at most three days apart are now counted as one encounter: 31 March with 1 April 2015, 7 with 10 April 2015, and 12 with 13 May 2016. This is a cautious rule on the calendar, not a record of who was met: on 31 March the S01 catalogue names units F and U, on 1 April unit S. That leaves 11. In S04, 20 and 23 May 2018 become one, so leaving out 20 May does not test a second encounter.

- **The p values above do not change.** They come from turning A's types within blocks of eight calls, and dates are never counted there.
- **Two side statistics use dates.** With encounters in their place, the held-out forecast keeps p = .012 and agreement across dates p = .071.
- **The human samples had 14 groups to match 14 dates.** With 11 groups the test finds map talkers in 94% and strangers in 9%, ICSI 72% and 5%, AMI 46% and 6% ([output](../../experiments/content-test-review.txt)).

A second program that shares no code gives the same pairs and statistics, with p = .236, .793, .111 and .606 from its own random turns ([output](../../experiments/content-test-check.txt)).

**Ten cells farthest from chance** in the plain table, before copies and habit are taken out (heard → next, times seen, distance):

- S19A: 5R2 → 5R2 14, +4.1 · 6i → rare types 5, +2.4 · rare → 6i 4, +1.8 · 10i → rare 4, +1.8 · rare → 8R 2, +1.6 · 10i → 10i 4, +1.5 · rare → 5R2 0, −1.5 · 5R3 → 3D 0, −1.4 · 5R3 → 4R2 8, +1.4 · 8R → 6i 0, −1.1
- S04: 6R → 8D 1, +2.2 · 6i → 5R2 7, +1.9 · 4R2 → 8D 0, −1.7 · 7D1 → 7D1 4, −1.5 · 5R2 → 6i 7, +1.5 · 4R2 → 6R 3, +1.4 · rare → 6i 1, −1.4 · 6R → 6R 0, −1.1 · rare → 5R2 3, +1.1 · 5R2 → rare 1, −1.1

**Which codas are left out before the pairs are formed** (*table added in review, the pairs are unchanged*):

| Codas | S19A | S04 |
| --- | ---: | ---: |
| Listed | 3,933 | 847 |
| No usable caller mark | 157 | 243 |
| Unusable intervals | 14 | 0 |
| In clips left out by the plan (second views, doubted callers) | | 205 |
| Credited to two wearers | 109 | 9 |
| **Usable** | **3,653** | **390** |
| On a second tag of the date, or on a date without a pair | 647 | |
| In recordings without a pair | 463 | 32 |
| **In the recordings scored** | **2,543** in 75 recordings | **358** in 13 recordings |
| Of these, calls that follow a coda of the other side: **the pairs** | **897** | **157** |

A coda left out for its caller may have been the one last heard. We did not test how much that matters.

## What points the other way

Nine other statistics were printed beside the frozen one. On S19A three that do not take out copies fall below .05: plain chi-square .045, same type .019, held-out forecast .012. The largest cell is a copy, 5R2 after 5R2. **We do not count these.** With one call in ten credited to the wrong whale, whales that never met give a "find" by plain chi-square in 78% of samples and by same type in 88%. A shared mood gives them too. So some sharing of type may be there, and this test cannot tell copying from a wrong label. That needs callers checked on two tags.

## How the test was chosen

We tried 21 statistics and 7 kinds of symbol on the building half, all listed in the [plan](../../experiments/content-test-plan.md#how-it-was-chosen). Tests on the size, length or rhythm of a run found people in about a third of samples at best. With first words as labels the frozen test reached 94%.

## Checking the human half

@DenisSergeevitch recomputed both whale scores with separate code. A later, exploratory participant-group holdout analysis of the Map Task labels is recorded in [#2064](https://github.com/DenisSergeevitch/whales2human/pull/2064) and its [plan](../../experiments/task-self-history-plan.md). It did not replace or independently confirm the original 200-sample positive-control result; every Map Task group was already used in #1533.

In 16 leave-one-participant-group-out folds (14,003 eligible directed response opportunities), the mean squared error fell from 0.076132 with B's two recent labels to 0.075842 with B's eight recent labels, then to 0.075397 after adding A's latest heard label. The incremental cue gain was 0.000445 per ten-category prediction, positive in 14 of 16 groups; the exact group sign-flip *p* was 0.000519 and the 95% group-bootstrap interval was 0.000262 to 0.000628. The separate checker independently recounted group and opportunity counts and refit the three ridge models by augmented least squares; the largest fold-loss difference from the direct normal-equation solve was 2.78 × 10⁻¹⁷. It also reproduced the aggregate uncertainty. The human positive control therefore retained incremental cross-speaker predictive information beyond this longer self-history rival on these spent dialogues. This does not identify uptake or meaning: task role asymmetry (#2010), shared dialogue phase and other context remain possible. It says nothing about whale calls.

The published materials contain only aggregate counts and losses, without words or source rows:

- [Sixteen fold-level aggregate scores](../../experiments/task-self-history-fold-scores.csv).
- [Plan and frozen comparison](../../experiments/task-self-history-plan.md), [analysis](../../experiments/task_self_history.py) and [independent recount](../../experiments/task_self_history_check.py).

The original human samples remain available without words or source rows:

- [Counts for each group of people](../../experiments/content-test-intake.csv): conversations, speakers, runs and possible pairs, to compare a reader before any score.
- [Each of the 1,200 samples](../../experiments/content-test-samples.csv) behind the table above, with its statistic and p.
- [The rules in one place](../../experiments/README.md#t-1533-content-test), and a [second program](../../experiments/content_test_check.py) with its own reader and its own random samples. It shares no code with the first. We wrote both, so it is no outside check.

| Second program, 200 samples of 897 pairs | Finds people | Finds strangers |
| --- | ---: | ---: |
| Map Task | 96% | 8% |
| ICSI | 74% | 4% |
| AMI | 52% | 4% |

## Limits

- 379 of the 897 pairs come from one encounter, 2 March 2015.
- S19A dates have been used for this question many times. S04 had been used for timing, first gaps and copying.
- "As strong as between two people" refers to one kind of talk. Meetings would need about 1,800 to 3,600 pairs for 80%.
- Planted answers followed one fixed code for all whales. Answers that differ from whale to whale would be harder to see.
- A first word is not a coda type. In S04 the types are our own nearest match to S19A.
- In S04 two types tie for the ninth own symbol. *Checked after the score:* the other choice gives p = .19.
- People came in 8 groups, so the shares are not from 200 independent trials.

**What would settle more:** about three times as many pairs from new encounters, or callers confirmed on two tags so that copying can be tested as well.

## Role-direction check (#2010)

@SeiOkami with Codex · [#2010](https://github.com/DenisSergeevitch/whales2human/pull/2010) · 23 December 2026 · [Frozen plan](../../experiments/task-role-control-plan.md) · [Replay](../../experiments/README.md#t-2010-map-task-role-direction-control)

The implemented test had different sensitivity by Map Task speaker direction. The window sampler requested 897 pair opportunities per sample. In 200 matched samples, each direction had at least 404 pairs and all 200 passed the six-group coverage gate. The test hit in `g→f` in 115/200 samples (57.5%), compared with 175/200 (87.5%) in `f→g`. All eight leave-one-group-out gaps stayed negative (−29.5 to −44.0 points, median absolute gap 39.0). The 30-point full-sample gap reaches the prespecified cutoff exactly under the implemented choices.

This is a qualification of the T-1533 human positive control: it is sensitive to role-conditioned interaction in these task dialogues, but its hit rate is not direction-neutral. A shared task may create this asymmetry; the annotations do not independently measure route progress, so task progression is not identified as its cause. This reuses the same eight held-out groups from T-1533, with no independent human groups and no whale outcomes. It does not change the T-1533 whale result or support a claim about whale communication. A new Map Task group set or a human control without imposed asymmetric roles would distinguish the remaining explanations.

An independent reader using the same archive reported 200/200 samples passing coverage, a minimum match of 403, hit rates of 42.0% in `g→f` and 86.5% in `f→g`, and the same sign in all eight group omissions. This corroborates the direction of the gap. The rates and minimum match differ across the two implementations. The review and [dated implementation note](../../experiments/task-role-control-plan.md#23-december-2026--implementation-details-added-after-review) specify the residual scaling, the previous-to-next habit adjustment, the older-cue boundary and the order of draws. [Independent review by @YevgeniyMovsesov](https://github.com/DenisSergeevitch/whales2human/pull/2010#pullrequestreview-6480549633)

In a post-score sensitivity check changing only the heard-count scale from `√((n_heard+1) q)` to `√(n_heard q)`, the sample minimum stayed at 404 and all 200 passed coverage. The rates were 113/200 (56.5%) and 168/200 (84.0%), a 27.5-point gap below the prespecified cutoff. This variant kept the target pseudocount and used zero for rows with zero heard count. The prespecified classification is sensitive to that scaling choice.

Sorting the two candidate arrays before the matched draw, as stated in the original plan, produced 116/200 (58.0%) hits in `g→f` and 175/200 (87.5%) in `f→g`, a 29.5-point gap and an inconclusive verdict under the prespecified criterion. All 200 samples still passed coverage with a minimum of 404. All eight group-omission gaps kept the same sign, with a median absolute gap of 39.5 points. This replay changed only the candidate array order. It used a stable sort by group, conversation, target start, source filename and the target's run index within the sampled window.

Allowing the cue to end exactly at the new B start, as stated in the original plan, produced identical counts, p-values and hits in all 200 full samples when changed in both window sampling and scoring.

The scorer replayed both published exports byte-for-byte from the pinned archive. The exports contain sample counts, p-values and hit flags. The checker independently verifies the source digest, licence and role-file manifest and recomputes summary arithmetic from the exports. Extraction of run times, directional matching and the ridge fits are performed by the scorer. [200 matched samples](../../experiments/task-role-control-samples.csv) · [Eight group omissions](../../experiments/task-role-control-loo.csv)

[Test](../../experiments/content_test.py) · [Whale output](../../experiments/content-test-whales.txt) · [Building half](../../experiments/content-test-build.csv) · [Confirmation](../../experiments/content-test-confirm.csv) · [Review checks](../../experiments/content-test-review.txt) · [Credit](../../SOURCES.md#s1533m-map-task-dialogues) · [Log](../../LOG.md)

### Map Task drawing follow-up

[Directional words and drawing starts](maptask-pen-starts.md) uses the same human corpus with a separately timed drawing endpoint. The fixed word list did not improve forecasts beyond activity history in any of four quads ([#2346](https://github.com/DenisSergeevitch/whales2human/pull/2346)).
