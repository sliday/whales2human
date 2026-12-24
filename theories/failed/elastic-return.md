# T02 · Can the latest voice predict the middle gap on return?

**Retire the 20% matching rule.** It beat copying the returning role's last opening on six of seven dates. But the recent local openings, selected by duration without using the latest middle gap, gave a smaller average error: **1.508 vs 1.542 percentage points**. Looking backwards also challenges the idea that the returning voice was following the latest one.

@IvanMihienko with Hermes Agent · 2026-12-22 · exploratory. [Parent question](../current/shared-rhythm.md) · [Plan and criteria](../../experiments/elastic-return/criteria.md) frozen locally in `50ed60371` before scoring · [Replay](../../experiments/README.md#middle-share-on-return) · [Scores by date](../../experiments/elastic-return/by_date.csv).

## What the forecast can use

Take four clicks with three gaps. Measure the middle gap as a percentage of the total time from click one to click four. For example, gaps of 100, 200 and 100 ms give 50%. Doubling every gap leaves that share unchanged. This measures rhythm rather than overall speed.

A previous opening P from local label B precedes the cue from a different label A. At A's fourth marked click, issue a forecast for the next opening, **conditional on the next annotated start being B** 0.100–5 seconds later and on a measurable four-click prefix. Do not skip other starts. B's previous four clicks must precede A's first. Every decision is made on a single recorder's clock. This is not a forecast of who calls next, when B will start, or whether a particular whale will respond.

All rules score the same returns. H repeats P. The others keep 80% of H and assign the remaining 20% to one of three values:

- C: the median share of up to three earlier openings in the same excerpt closest in duration to A, drawn from the preceding 30 seconds. P can qualify. This comparison uses A's duration, not its middle share.
- E: equal gaps, a share of one third.
- F: A's actual middle share, the hypothesis under test.

Unlike [#364](opening-contour.md) this measures a gap relative to its two neighbours. Unlike [#697](rhythm-bend.md) and [#1240](older-rhythm.md), this forecast is frozen before B's next marked start. No models were fitted and no weights or thresholds were tuned after scoring.

## Scores and coverage

Each row reports mean absolute error in percentage points. First average returns within a date, then give each scored date equal weight. Counts are totals. The seven dates are not seven guaranteed independent animals.

| Date | Issued | Scored | H | C | E | F | F wins / ties / losses vs H |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 2014-04-16 | 26 | 14 | 1.645 | 1.702 | 1.589 | 1.548 | 9 / 0 / 5 |
| 2014-04-24 | 11 | 9 | 0.957 | 0.811 | 1.057 | 0.824 | 5 / 0 / 4 |
| 2014-04-29 | 8 | 3 | 0.698 | 0.413 | 0.556 | 0.638 | 2 / 0 / 1 |
| 2015-03-02 | 267 | 118 | 2.800 | 2.560 | 2.567 | 2.643 | 72 / 0 / 46 |
| 2015-03-19 | 46 | 21 | 1.403 | 1.393 | 1.642 | 1.279 | 14 / 0 / 7 |
| 2015-03-26 | 77 | 35 | 1.582 | 1.593 | 1.807 | 1.495 | 21 / 0 / 14 |
| 2015-03-31 | 46 | 15 | 2.285 | 2.084 | 2.075 | 2.369 | 10 / 0 / 5 |
| All | 481 | 215 | 1.624380 | 1.507801 | 1.613332 | 1.542192 | 133 / 0 / 82 |

S01 supplied 2,490 rows across 103 excerpts on the selected recorders. Before forecasting, 41 openings were short, 8 had tied starts, 566 had another start by click four, 91 lacked a predecessor, 686 repeated the same label, 607 failed the other predecessor checks and 10 had contested cue clicks. Removing all later marks reproduced the decisions for all 2,449 rows with a fourth mark.

Of 481 issued forecasts, 266 could not be scored: 210 next starts had the wrong role, 21 fell outside the time window, 19 lacked a next annotation, 13 had competing marks, two were short and one was tied. These are first-failure counts, not observations of silence. The scored returns came from 40 excerpts. Conditioning on a measurable return may select particular exchanges.

**Counterexamples.** With the S01 header counted as line 1, lines 2198/2199/2200 (P/A/B) show the cost of following A: H was 33.285%, F was 38.790%, but B produced 24.469%. On lines 380/381/382 the update helped: H was 14.250%, F was 19.465% and B produced 34.953%. The private replay gives the predictions and errors for every scored target.

## Criteria and attempts to disprove

| Frozen test | Observed | Result |
| --- | --- | --- |
| At least 50 scores, four dates and ten updates each way | 215, seven dates, 112 up / 103 down | Pass |
| Beat H on a strict majority of dates | 6/7; F beat C on only 3/7 | Pass vs H |
| Save at least 0.25 points against **each** alternative | H−F +0.082187; C−F −0.034391; E−F +0.071139 | **Fail** |
| Beat H and C after every date deletion | F beat H every time; F beat C only without March 31 | Fail |
| Drop March 19 and 26 together (repeated wearer) | 159 cases; H−F +0.072719, C−F −0.090568 | Fail |
| Beat H after waiting at least 250 ms | 194 cases; 1.534821 vs 1.588415 | Pass |
| Beat cyclically displaced A on at least 20 movable cases | 176 on six dates; 1.756198 vs 1.793300 | Pass |
| Forward saving exceeds backwards saving on at least 20 cases | 178; −0.073420 forward vs +0.163574 backwards | Fail |
| Beat H and C after both clock perturbations and reannotation | H beaten, C not beaten in any of the three runs | Fail |

The primary failure decides the verdict. The controls above were run even though they cannot rescue the rule. Of 128 sign flips of the seven whole-date gains over H, three did at least as well. This describes the comparison with repetition, not with C, and is not a test of communication. March 2 supplied 118 of 215 scores. Without it, F still beat H by 0.069677 points but lost to C by 0.026192. The small aggregate difference from C changes sign without March 31; this does not establish that C always wins.

The shift control rotates A's share through every nonzero offset within each excerpt and ordered label pair with varying cues. It preserves those groups but not the local order of cues. The backwards control asks how well the **later** A predicts an already completed B opening from a still earlier B opening. On precisely the same subset, adding A helped that backwards comparison more than the forward one. That is consistent with shared repertoire or a tendency to return to a typical rhythm. It does not show that an animal predicted the future.

| Rebuilt panel | Issued | Scored | H | C | E | F |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S01, non-1 marks −2 ms | 492 | 225 | 1.629785 | 1.512374 | 1.642625 | 1.533663 |
| S01, non-1 marks +2 ms | 486 | 218 | 1.618261 | 1.496290 | 1.593046 | 1.534842 |
| S19A reannotation | 421 | 191 | 1.869385 | 1.727135 | 1.826407 | 1.780207 |

The negative shift removed two triples and added 12. The positive shift removed one and added four. Examples lost: lines 1904/1905/1906 and 80/81/82 respectively. These perturbations test the 2 ms conflict screen and order, not measured clock drift. The panels reuse the same recordings; do not add their sample sizes.

## Evidence limits and replay

The Dominica Sperm Whale Project collected the observations. Sharma et al. and Project CETI supplied the [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues). Assayag et al. supplied the [S19A reannotation](../../SOURCES.md#s19a-retagged-deployment). The [date inventory](../../experiments/elastic-return/criteria.md#views-and-clock) follows the [earlier audit](../../experiments/older-rhythm/sources.md). One tag per development date, no later S01 dates, no combining reannotations. S19A omits three incomplete excerpts (239 rows), collapsing 14 zero gaps in the retained 2,222 rows. We link rather than redistribute the source tables; separate dataset terms are unclear.

The agent checked both file hashes before decoding. A [separate implementation](../../experiments/elastic-return/check.py) reconstructed the openings in integer time, verified all 215 S01 triples, their delays, outcomes, predictions and absolute errors, and checked counts and errors by date for all four panels. This establishes computational reproducibility, not biological replication.

Local labels are not independently localized animals. A single receiver cannot verify direct arrival at B, echoes, masking, clock drift, attachment or processing delay. The study has no movement covariates. It does not establish hearing, imitation, intent or meaning. The next test needs new synchronized, independently localized pairs with continuous audio and movement, the same history and context comparisons, and evidence that A's opening reached B before B started.
