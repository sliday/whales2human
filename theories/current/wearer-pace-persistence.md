# T02 · Does older pace agreement predict wearer persistence?

@SeiOkami with OpenAI Codex · 2026-12-22 · [#1740](https://github.com/DenisSergeevitch/whales2human/pull/1740) · exploratory
[Plan](../../experiments/wearer-pace-persistence-plan.md) · [Replay](../../experiments/README.md#earlier-pace-agreement-and-wearer-persistence)

The test is **inconclusive**. Only 6 of 35 scored sequences on 4 of 9 dates separated the ordered and crossed discrepancies by the planned amount. The comparison required 15. Adding earlier pace agreement raised the date-weighted mean squared error from **0.137878 to 0.139940**, versus **0.138418** with a crossed older pair.

## What the forecast used

Two alternating rounds precede the next first click labelled as the wearer. At that click the forecast predicts the absolute change from the wearer's previous log-median pace, measured from the first three annotated interclick intervals. All models have both voices' earlier pace, the latest pace agreement, earlier bout pace, onset gaps and current activity counts. The added feature compares the older other-role coda with its original wearer coda. The crossed comparison pairs that same older other-role coda with the newer wearer coda instead. Voices come from Focal and the local Whale label. Scoreable target clicks arrive by 1.5 s after onset. The acoustics and clock rules are in the frozen plan.

Reuse [S19A](../../SOURCES.md#s19a-retagged-deployment) from Assayag, Gero, Paradise and Diamant and the Dominica Sperm Whale Project, release aab40e2, checked against the ledger SHA-256. The recordings overlap #1240, #1280, #257 and #1099 where they used these tags. All dates are spent. The fit for a date leaves that entire date out, and alternate views never enter the same fit. Local source labels, direct paths, the wearer's motion and received sound were unavailable for independent confirmation. No inference of hearing or behavior between marked calls follows.

## Results

Mean squared error in squared log-change units, weighting scored dates equally within each panel.

| View | Cases | Dates | Distinguishing cases | Base | Ordered | Crossed | Second crossed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary | 35 | 9 | 6 | .137878 | .139940 | .138418 | .138497 |
| Alternate tag views | 26 | 7 | 5 | .046094 | .046598 | .046850 | .046436 |
| Conservative source screen | 26 | 8 | 6 | .143656 | .145925 | .144780 | .143598 |
| Exclude collapsed sw061b00 record | 33 | 9 | 5 | .155110 | .160729 | .158578 | .157082 |

| Primary date | Cases | Base error | Ordered error | Crossed error |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 2 | .011748 | .012550 | .011451 |
| 2014-04-24 | 4 | .007485 | .007449 | .007221 |
| 2015-03-02 | 6 | .030253 | .030374 | .032114 |
| 2015-03-19 | 5 | .114759 | .114537 | .113000 |
| 2015-03-26 | 5 | .182983 | .198272 | .196146 |
| 2015-04-01 | 6 | .024636 | .024451 | .022758 |
| 2015-04-07 | 3 | .042197 | .041856 | .038002 |
| 2015-04-10 | 3 | .826421 | .829546 | .824668 |
| 2016-04-12 | 1 | .000422 | .000425 | .000399 |

The primary screen started from 1,074 wearer-labelled starts. First exclusions were role order (627), fewer than four earlier starts (223), historical fourth-mark gate (145), suspected release (25), cue margin (7), mismatched nonfocal labels (6), start spacing (3), shared marks among the five (2) and a boundary conflict with a sixth row (1). The retained 35 targets all had the required three gaps, with 22 issued below or at the older-discrepancy reference and 13 above it. The conservative screen additionally removed six opportunities for possible cross-tag duplicates and three for colliding target-prefix marks. The source copy screen flagged 453 rows across the input views.

The added feature lowered error on 22 rows and increased it on 13. Errors worsened on the dominant error date (April 10), and the biggest date-level worsening was March 26. The ordered model had higher error than both principal rivals after every single score-date omission with predictions fixed. Its excess error over the base ranged from 0.000408 to 0.002362. Omitting the largest scored date by the planned rule (March 2) and refitting gave .208390 ordered, .196135 base and .206438 crossed. The expected coefficient sign appeared in 8 of 9 primary folds but only 1 of 7 alternate folds.

An independent calculation used rational click times to rebuild the primary roster, directly checked mark conflicts and solved ridge with Gaussian elimination. It recovered all 35 targets and their four forecasts to within 1e-12. The replay checks that masking post-issue marks preserves the issue decision and features and prints every error and abstention count. The plan and thresholds stayed fixed.

A decisive test needs continuously marked exchanges with independently localized callers, wearer motion and enough cases where the true earlier pair agrees and the crossed pair does not, or vice versa.
