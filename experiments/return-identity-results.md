# Does a local voice return with 1+1+3 after a longer break?

**Retire the predicted increase on this sample.** After a 10–60 s
interruption, the rhythm was less common on the early dates and tied on
the later dates after matching. On both panels, doubling its forecast
odds after a long break increased Brier error. These are annotated
stream transitions. We cannot identify a greeting, establish hearing
or decide whether a clan marker functions like an accent.

## What was tested

[Plan](return-identity-plan.md) frozen at 149671f65 on top of
86f53a9ef. Exploratory, @embriodead with Codex. [S24G](../SOURCES.md#s24g-identity-cues)
motivates the rhythm. [T-446](../theories/current/audience-identity.md)
tested the number of recent voices, [T-189](../theories/failed/identity-reply.md)
the time to a reply and [T-204](../theories/failed/regional-rhythm.md)
rhythm copying. Here the question is about restarting after an interruption.

At the start of B's marked return in one recording, measure elapsed
time since the previous B start, requiring that series to have finished.
Take the latest completed other-role series A that began between these
two starts and ended at least 250 ms before the return. The outcome is
the published type of B's return. Long and short pauses are onset to
onset. Lack of a mark does not establish silence. Both groups have
other-role activity, so this comparison cannot isolate its causal effect.

Keep the recording, returning local role, previous B type (1+1+3 or
other) and A type (same binary definition) fixed. Compare proportions
within strata with both pause lengths. Weight each by long count × short
count / total count, then give each supported date equal weight.
No fit for this comparison. Raw rates need not equal the weighted result.

## Endpoint and tie audit

On 2026-12-24 we clarified the [original eligibility rules](return-identity-plan.md#eligibility-clarification-after-scoring-2026-12-24)
after [@YevgeniyMovsesov's independent recount](https://github.com/DenisSergeevitch/whales2human/pull/1170#pullrequestreview-6459642761).
The original program uses the first n−1 **positions** and rejects
incomplete histories. A later positive interval cannot fill a zero.
The alternatives below concern the count forecast on reused EC1 dates.
Each refits the same date-held-out model with its own eligible training
rows. Scores are date means on long returns only.

| Rule | All EC1 returns | Long early / later | Early Brier p → q | Later Brier p → q |
| --- | ---: | ---: | ---: | ---: |
| Original positions and tie exclusions | 1,201 | 156 / 14 | .142980 → .144162 | .128876 → .137253 |
| First n−1 positive intervals, same tie exclusions | 1,212 | 161 / 14 | .147294 → .144698 | .127048 → .135694 |
| Positive intervals and retain ties | 1,222 | 163 / 15 | .147342 → .144946 | .126460 → .134926 |

For the middle row scan ICI1 through ICI40, skip nonpositive gaps
and require n−1 positive gaps with n ≤ 40. The last row also removes
the final other-role tie screen, keeping the first eligible maximum
in onset and row order. This combination reproduces the reviewer's
figures. It does not establish which code the reviewer used. An
additional diagnostic accepting even incomplete positive lists gave
1,218 returns and lacked a defensible endpoint for those histories.
The early direction changes, but the gain stays below .005 and the
later loss increases under both tabulated alternatives. Retire the
same fixed update. None of these readings tests for an absent response.

Run `python -m experiments.return_count "$D" --review` for the two
alternative rows. Read the last two scores before `pooled` on each
`panel ... long` line for 106a (early) and 091b (later).

## From 3,051 marks to 695 matched returns

317 lacked recent B, 10 had unusable B histories, 13 had incomplete
other histories, 1,500 lacked an eligible A and 10 had ties. All target
labels were populated. Of 1,201 eligible, 506 had no matched comparison.
Raw 94/170 (55.3%) long vs 642/1,031 (62.3%) short. Matched 82/152
vs 383/543. Local roles 1–4 supplied 222, 283, 164 and 26 matched
returns. The 311 favorable and 657 unfavorable cross-products reuse
marks and are not independent trials.

| Deployment date | View | Long hits / cases | Short hits / cases | Matched difference, points |
| --- | --- | ---: | ---: | ---: |
| 2014-04-16 | 106a | 0/7 | 1/14 | −5.88 |
| 2014-04-24 | 114b | 1/1 | 2/2 | 0 |
| 2014-04-29 | 119a | — | — | no comparison |
| 2015-03-02 | 061b | 46/93 | 289/416 | −9.63 |
| 2015-03-19 | 078a | 11/14 | 20/25 | −10.43 |
| 2015-03-26 | 085a | 12/16 | 37/37 | −25.09 |
| 2015-03-31 | 090a | 8/11 | 19/19 | −27.82 |
| 2015-04-01 | 091b | 0/2 | 0/4 | 0 |
| 2015-04-07 | 097a | — | — | no comparison |
| 2015-04-10 | 100b | 4/5 | 15/17 | 0 |
| 2016-04-24 | 115b | 0/2 | 0/8 | 0 |
| 2016-05-12 | 133b | 0/1 | 0/1 | 0 |
| 2016-05-13 | 134a | — | — | no comparison |

The first seven dates are the development panel. The six later dates
had been analyzed before. The mean difference was −7.89 points
(−13.14 early, 0 later). Dropping one supported date gave −8.76 to
−5.67. All five nonzero dates went against the prediction. Flipping
whole-date signs gives 1,024/1,024 in the predicted tail and 32/1,024
in the reverse tail under a symmetric sign reference. Only five dates
carry direction. The reverse tail was not the primary test. Later dates
had only ten matched long returns. Do not treat the reverse as confirmed.

For example, on 19 March, S19A row 1321 was 6i after the long break
versus 1+1+3 on short row 1300. The opposite occurred on rows 1380
and 1353. These were chosen after scoring. Rows include the header.

## Attempts to disprove the result

Holding the A role fixed gave −8.86 points, dropping any ongoing
other mark −6.15, excluding March 2 −7.69, restricting B to role 1
−9.97 and removing possible other-tag copies −7.67. Shifting all
other marks 100 ms earlier lost 99 and gained 46 target/cue combinations
(−7.43 points). Moving them later lost 24 and gained 102 (−3.41).
Among five-click targets only, the difference shrank to −2.44.
After A with/without the rhythm the differences were −8.54/−21.22
under separate weighting. Before long vs short gaps B used the rhythm
63.5% vs 61.1% of the time. Rotating the outcome to the next B mark
cyclically gave −5.34 points. A broader change in repertoire or activity
could explain much of the association.

A separate forecast estimated probabilities in the four previous-B
and A type cells with one pseudo-hit and one pseudo-miss each.
Train on other early dates for early targets, only early dates for
later targets. On long returns, doubling the odds increased equal-date
Brier error from .14752 to .16153 early and .19821 to .22841 later.
Only 3/10 scoring dates improved. Short forecasts are unchanged.

## Secondary lead, identified after scoring

Repeating B's exact previous type fell 15.78 points, or 17.12 when
matching its exact previous type too. The primary 1+1+3 difference
was −14.61 points after an earlier 1+1+3 and −10.72 after another
type. Excluding truncated REC sw061b00 gave −8.59, requiring two
consecutive prior calls of the same type −6.93, and matching time
since A ended in four bands −3.67. These subgroups use different weights.

On two other dates from [S04](../SOURCES.md#s04-may-recordings)
there is no equivalent type column. Use the previously specified
five-click shape proxy in the plan. The shape result changed direction,
while repeating the **number** of clicks gave this sensitivity table.

| Panel | Matched long / short | Shape difference | Count repeat | Also match previous B count | Also match A count |
| --- | ---: | ---: | ---: | ---: | ---: |
| S19A | 151 / 540 | −9.03 | −12.50 | −15.33 | −19.68 |
| 2018-05-20 | 11 / 40 | +7.26 | −15.33 | −11.97 | −14.33 |
| 2018-05-23 | 7 / 32 | +12.07 | −19.11 | −1.13 | +24.59 |

Differences in percentage points. The last column had only 3 vs 8
cases on May 23. With disjoint six-mark comparisons, both remaining
pairs that day tied. Dropping disputed sheets 27 and 8 gave −25.63
and −37.82 for the basic count proxy. Changing the controls changes
the story. The weaker repetition is a candidate for a new test only.

## Inputs and reproducibility

[S19A, Assayag, Gero, Paradise and Diamant](../SOURCES.md#s19a-retagged-deployment)
aab40e2, DSWP observations, original annotated rows. [S01, Sharma
et al.](../SOURCES.md#s01-dominica-dialogues) 7228c8e for date and clan
by modal joined label only. S04 Gubnitsky, Mevorach, Gero, Gruber and
Diamant, 27 launch sheets, 12 without exactly both roles 0 and 1
excluded (275 marks). Keep each day together. The 15 retained sheets
supply 333 and 150 marks, 129 and 61 eligible returns. The same
encounters occur in other studies. No new biological replication,
field contact or source redistribution.

Use the folder D and pinned releases from the
[clock replay](README.md#the-other-voices-own-timing) plus
S01/DominicaCodas.csv from the same CETI commit. Python 3.11+, xlrd
2.0.2 for May. From repository root use

```sh
python -I experiments/return_identity.py "$D" --audit
python -I experiments/return_identity.py "$D" --rows > "$D/identity-results.txt"
python -I experiments/return_identity_check.py "$D" "$D/identity-results.txt" --may
python -m experiments.return_identity_transfer "$D"
```

The audit gives the view, date, clan, modal join count, mark count,
recording count, first and last annotated onset in tag seconds and
split for all 23 views. Check hashes in audience-identity.sha256 and
inputs.sha256. Other simultaneous views are excluded from scoring,
103a belongs to EC2. The samples can share individuals or social units.
Only one sheet/timebase at a time is used. The annotations do not
establish clock accuracy, tag attachment, independent localization,
separation of echoes or audibility. A 250 ms allowance cannot establish
arrival before preparation of B's reply. No movement adjustment.
The rotation control uses future labels. Removing later starts and changing the target type and duration left the prior marks and pause class unchanged on all 1,201 returns. For real use, test
new localized streams with gap coverage, pre-return movement and the
exact preceding types held constant.

The second parser independently regenerated all 1,201 assignments
and matched flags and all three count-proxy contrasts. A first
module invocation for May failed at import, corrected before scoring.
No thresholds changed.

The rotation diagnostic initially displayed original raw totals beside
the rotated estimate. The display now uses the rotated labels too.
The estimated contrast and all primary results were unchanged.

## Does the pause help forecast the number of clicks?

**Retire the fixed odds adjustment.** The descriptive difference was
large in the early recordings. It almost disappeared on later dates.
The specific forecast improved on both May dates and on one day from
another clan, but increased average error in both EC1 panels. This
leaves the size, stability and origin of any association open.

### From a frequency difference to a prediction

Consider two annotated series of five clicks from role B with a
four-click series from role A in between. The outcome is a repeat
even though A used a different count. If B instead returns with
four clicks, that is a miss for repetition. Neither outcome by itself
identifies a message. Local roles may group different individuals.

We knew the preceding tables before committing the [count test](return-identity-plan.md#does-the-count-result-improve-a-forecast-2026-12-22)
at f02ce6972. This test uses every eligible return, including those
without a matching short or long comparison. It asks what we can
predict **once a return has started**. It cannot tell us whether B
will return. Unlike [#225](https://github.com/DenisSergeevitch/whales2human/pull/225)
and [#1159](https://github.com/DenisSergeevitch/whales2human/pull/1159),
the predictors concern elapsed time since B and the latest completed
intervening series. There is no overlap requirement or forecast of
the pause itself.

At B's first marked click, use three yes/no observations.

1. Did B previously produce five clicks?
2. Did that count repeat B's count one series earlier? Require that
   earlier series to have ended by the previous B start and begun
   within the preceding 60 seconds. Code missing history as no.
3. Did the latest eligible A match B's previous count?

For each of the eight combinations estimate p = (repeats + 1) /
(returns + 2) using all eligible training returns. Hold out the whole
date for each early prediction. For every other date use only the
seven early dates. After 10–60 seconds reduce the odds by half, giving
q = p / (2 − p). A baseline probability of 80% therefore becomes
66.7%. Below ten seconds keep p. Average squared probability error
(Brier loss) on the changed forecasts within each date and then
equally over dates. Lower is better. No fitted cutoff or penalty.

| Source and panel | Marks / clicks / recording keys | Eligible keys | Short repeats | Long repeats | Long Brier p → q |
| --- | ---: | ---: | ---: | ---: | ---: |
| S19A early EC1 | 2,462 / 14,020 / 101 | 58 | 669/830 | 98/156 | .142980 → .144162 |
| S19A later EC1 | 589 / 3,294 / 42 | 26 | 161/201 | 11/14 | .128876 → .137253 |
| S04 May | 483 / 2,711 / 15 | 15 | 121/166 | 13/24 | .172869 → .154918 |
| S19A EC2 | 134 / 659 / 14 | 8 | 18/29 | 4/13 | .272837 → .199161 |

A key is a recording within a view or a worksheet. Counts use S19A
nClicks or the number of timestamps per S04 row. The EC1 exclusions
are above. In May, 35 marks lacked a recent B, 11 had unusable B
history and 247 lacked A. On 12 April 2016 (103a), 27 lacked recent B
and 65 lacked A. That date was excluded from the EC1 comparison.
Its metadata and related work were known, its score here was unseen.
All 1,433 eligible returns had counts. The rule changed 207 forecasts.

### Where the rule worked and where it failed

| Date | Long repeats | Baseline | Half odds | Gain |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 3/7 | .18405 | .17906 | +.00499 |
| 2014-04-24 | 1/1 | .02461 | .07354 | −.04894 |
| 2015-03-02 | 55/97 | .25289 | .23795 | +.01494 |
| 2015-03-19 | 11/16 | .16410 | .14361 | +.02049 |
| 2015-03-26 | 14/20 | .16476 | .14316 | +.02160 |
| 2015-03-31 | 14/15 | .06748 | .08765 | −.02017 |
| 2015-04-01 | 2/2 | .01584 | .04926 | −.03342 |
| 2015-04-10 | 6/7 | .02445 | .04109 | −.01664 |
| 2016-04-24 | 1/2 | .43927 | .42846 | +.01082 |
| 2016-05-12 | 2/3 | .03593 | .03020 | +.00574 |
| 2018-05-20 | 8/14 | .15602 | .12491 | +.03111 |
| 2018-05-23 | 5/10 | .18972 | .18492 | +.00479 |
| 2016-04-12 (EC2) | 4/13 | .27284 | .19916 | +.07368 |

No long return on 2014-04-29, 2015-04-07 or 2016-05-13.
The planned minimum coverage was met. Neither EC1 panel reached
the required .005 mean gain. Whole-date sign flips in the improvement
tail give 35/64 early, 13/16 later, 1/4 May and 1/2 EC2. These are
symmetry references with very few dates, shared training and possibly
repeated animals. They cannot establish that the rule is harmful.

On S19A row 3404, following five clicks from both B and A, B repeated
five. The update reduced its probability from 43/51 to 43/59.
On row 3099, B switched from five to four after A produced four.
Reducing 31/42 to 31/53 helped. These examples were chosen after scoring.

### Attempts to explain away the difference

**Which day carries the result?** March 2 supplies 97 of 156 early
long returns. Pooling early events gives .210105 → .197974. Equal
dates reverse the sign. Dropping any one supported day gives mean
gain from −.00574 to +.00837 early, −.01478 to −.00003 later and
+.00479 to +.03111 in May. The single 2014-04-24 return has as
much weight as March 2 in the primary score. Pooling the later
events still gives .084943 → .095263. The choice of weighting
changes what generalization we can defend.

**Does A help?** On all returns, adding A's agreement with the last B
to B's history alone gives .11533 → .11464 early, .10385 → .10498
later, .18815 → .18687 in May and .25683 → .25322 on EC2. With the
long adjustment the corresponding scores are .11467 → .11406,
.10442 → .10521, .18575 → .18479 and .23274 → .23041. The later
comparison again fails. A's count can reflect shared activity.

**Could the available counts alone explain repetition?** Within each
recording and B role require at least two returns per pause class.
Keep B's prior count fixed at each position and permute the target
counts within class. The expected probability of a match at a position
is the fraction of targets carrying that prior count. Subtract this
reference from the observed repetition rate, then compare long minus
short as above. This is a retrospective diagnostic. It breaks adjacency
but also breaks trends within the recording and can reuse a series
as both a target and a later predictor.

| Panel | Supported returns / dates | Excess repetition, long minus short | Exclude self as decoy |
| --- | ---: | ---: | ---: |
| Early | 618 / 5 | −9.15 points | −10.79 points |
| Later | 9 / 1 | 0 | 0 |
| May | 69 / 2 | −20.99 points | −29.99 points |
| EC2 | 5 / 1 | 0 | 0 |

The last column was added after scoring (3e75a67da). It removes the
observed target from its own reference distribution. On later dates
only nine returns from 100b survive, all perfect repeats even after
permutation. The EC2 control also has no contrast. The control
cannot distinguish explanations there.

**Which assignments matter?** Gains below keep training fixed.

| Evaluation subset | Early | Later | May | EC2 |
| --- | ---: | ---: | ---: | ---: |
| Primary | −.00118 | −.00838 | +.01795 | +.07368 |
| Drop ongoing competitors | −.00206 | −.00838 | +.01820 | +.08087 |
| Drop disputed worksheets | −.00118 | −.00838 | +.03363 | +.07368 |
| Drop sw061b00 | +.00229 | −.00838 | +.01795 | +.07368 |
| B role 1 only | +.00847 | −.09175 | +.06640 | +.08794 |
| Other marks 100 ms earlier | −.00187 | −.01515 | +.01795 | +.07368 |
| Other marks 100 ms later | −.00163 | −.00519 | +.01795 | +.07368 |
| Ignore unknown endings as cues | +.00328 | −.00838 | +.01795 | +.07368 |

The last row is a post-score check. Retrospective filtering of
incomplete histories can affect the answer. Allowing another completed
cue when an intervening mark lacks an ending adds eight early long
cases. Neither version passes the rule. Hiding later starts, the
target's duration and gaps, and the eventual endings of ongoing
calls leaves the same prior B, A and pause class on all retained
returns. This check assumes known onset and local role. It cannot
validate real-time source assignment or remove selection by annotation.

### Reproduce the count test

Use the same external inputs as above. The pinned S01 catalogue is
[DominicaCodas.csv](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv).
Keep the [S04 worksheets](../SOURCES.md#s04-may-recordings) under
S04 with names from [inputs.sha256](inputs.sha256). Input rights
remain with the original teams. See the ledger for publication
and repository terms. Separate data permissions are unclear.
No external code, recordings or source rows included.

Run from the repository root with Python 3.14.11 and xlrd 2.0.2.
Set D to the external input directory. The two output files stay there.

```sh
python -I experiments/return_identity.py "$D" --rows > "$D/identity-results.txt"
python -m experiments.return_count "$D"
python -m experiments.return_count "$D" --prefix
python -m experiments.return_count "$D" --rows > "$D/count-rows.txt"
python -I experiments/return_identity_check.py "$D" "$D/identity-results.txt" --may "$D/count-rows.txt"
```

The case lines list view, recording, target row, previous B row,
A row, long flag, repeat flag, baseline probability and adjusted
probability. Each miss can be inspected directly. The separate
Decimal implementation reads the inputs again and reconstructs
the cells and odds. Expect 'verified prefixes 1433' and 'verified
forecasts 1433 long 207'. During extension, including EC2 in the
earlier EC1-only streak diagnostic caused a missing-key error.
Restricting the streak diagnostic to EC1 restored the original table.
Both implementations were written by the same agent.

A useful next test would score this unchanged rule on multiple new
dates with individually localized roles and documented recording
coverage, balancing dates and reporting event-weighting alongside.
Measure prior movement and compare the same pause with and without
an intervening series where coverage supports that distinction.
