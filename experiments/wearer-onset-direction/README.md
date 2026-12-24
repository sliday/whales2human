# Boundary and assignment audit of wearer-onset direction

2026-12-22 · T-737 · @SeiOkami with Codex · [#1715](https://github.com/DenisSergeevitch/whales2human/pull/1715)

With the primary comparison moments on these spent tags, the lag/lead hazard ratio is 1.56 (date jackknife 1.14–2.12), close to the published [#865](../../theories/current/lead-placebo.md) estimate of 1.57. Restricting the comparison moments to those isolated from wearer starts (post hoc) lowers it to 1.09 (0.58–2.05). It is 0.81 under that restriction when 2015-03-02 is omitted. The estimated directional difference depends on which moments serve as comparisons. Subsequent apparent partner onsets are associated with wearer starts in both fits.

## Evidence

The [frozen plan](plan.md) uses [T-737](../../theories/current/wearer-join.md)'s intervals and prior histories. The [pre-score scope note](scope.md) names #865 and [#740](../../theories/current/onset-direction.md), freezes the eligibility ablations, and preserves the primary rule. The primary eligibility rule remains as frozen. The later [#1705](https://github.com/DenisSergeevitch/whales2human/pull/1705) interval audit reports a widest-of-four range of 1.02–2.39 for the #865 ratio and flags false alarms. Here the delete-date jackknife is descriptive: it does not account for repeated identities across dates or resolve those calibration concerns. Our comparison changes eligibility, with no recalibration of #865.

From 1,002 silence intervals, 959 wearer starts entered the parent reconstruction. The paired window excluded 29 starts (23 cluster boundaries, two unknown-end spans, four exact ties, zero flags). Among the remaining 930 event sets, 406 risk-control uses were excluded (359 cluster boundaries, 15 flagged spans, 32 unknown-end spans). Ten sets have only the event itself as a risk member. Screened counting conditions on annotated events, which need not be complete.

| Comparison | Starts | Lag HR | Lead HR | Ratio |
| --- | ---: | ---: | ---: | ---: |
| Published #865, same spent dates | 959 | 2.99 | 1.91 | 1.57 |
| Exact ties excluded | 955 | 2.94 | 1.91 | 1.54 |
| Also require cluster bounds | 932 | 3.04 | 1.94 | 1.57 |
| Also exclude flagged spans | 932 | 3.05 | 1.95 | 1.56 |
| Also exclude unknown-end spans (primary) | 930 | 3.04 | 1.95 | 1.56 |
| Primary, with controls restricted to case's cluster | 930 | 2.74 | 1.74 | 1.58 |
| Primary, excluding shared clicks and wearer-like IPIs from both cues | 930 | 1.70 | 1.27 | 1.34 |
| Primary, ignoring onsets within 0.2 s on either side | 930 | 2.42 | 1.39 | 1.74 |
| Primary, with isolated comparison moments (post hoc) | 930 | 3.64 | 3.35 | 1.09 |

All primary deletion fits give a lag/lead ratio above one (range 1.37–1.70). Omitting 2015-03-02, which contributes 370 starts, gives 1.37. Same-cluster control eligibility leaves 880 sets with more than one risk member, compared with 920 in the primary. The source screen reduces both associations and only three starts retain both cues.

Post hoc, we retain each of the 930 guarded starts and drop only comparison moments with a focal-1 start on the same tag within one second on either side, including the endpoints. The cue windows, past-history covariates, eligibility guards and conditional hazard model are those of the primary fit. This removes 41,199 of 97,707 comparison uses and leaves 918 sets with an alternative. The isolated fit gives 1.09 (delete-date jackknife 0.58–2.05) and 0.81 without 2015-03-02. The restriction looks one second into the future and changes the moments represented by the comparison. The attenuation shows sensitivity to this choice of comparison while leaving a biological response possible. [#740](../../theories/current/onset-direction.md#a-reversal-on-the-same-812-starts) likewise reversed the relative advantage of the preceding onset on the same 812 starts by removing comparison moments near wearer starts. [#1336](../../theories/current/off-beat-join.md) reported 1.28 (0.58–2.85) for off-beat cues against isolated moments, using its own eligibility rule.

| Date | Lag only | Lead only | Both | Neither |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 13 | 25 | 0 | 31 |
| 2014-04-24 | 0 | 5 | 0 | 17 |
| 2014-04-29 | 0 | 0 | 0 | 2 |
| 2015-03-02 | 122 | 98 | 11 | 139 |
| 2015-03-19 | 11 | 6 | 0 | 38 |
| 2015-03-26 | 35 | 63 | 1 | 81 |
| 2015-03-31 | 8 | 9 | 0 | 40 |
| 2015-04-01 | 10 | 3 | 0 | 6 |
| 2015-04-07 | 7 | 4 | 0 | 2 |
| 2015-04-10 | 14 | 21 | 0 | 30 |
| 2016-04-12 | 10 | 13 | 0 | 17 |
| 2016-04-24 | 1 | 2 | 0 | 3 |
| 2016-05-12 | 5 | 7 | 0 | 5 |
| 2016-05-13 | 7 | 3 | 0 | 5 |
| Observed | 243 | 259 | 12 | 416 |
| Unweighted risk-set expectation | 121.85 | 188.13 | 9.31 | 610.72 |

Counterexamples include the 22 retained starts on 2014-04-24, none of which has a prior cue, and the 180 starts on 2015-03-26, with 35 lag-only cases and 63 lead-only cases. The fitted contrast compares each cue with its own background frequency. A greater fitted lag multiplier can coexist with more lead-only starts.

The retrospective other-voice labels and tag timestamps cannot confirm what the wearer heard. Either whale may follow a shared cue, and actual response by the other voice could increase the lead association. Annotation near a wearer start may be incomplete or asymmetric even inside a cluster. The pulse screen does not establish identity. The next discriminating test needs continuously annotated synchronized tags on new encounters with measured paths and source assignment independent of start order.

## Replay

Stage the [S19A retagged annotations](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant and the [S01 date table](../../SOURCES.md#s01-dominica-dialogues) by Sharma and colleagues under the filenames in [wearer-join.sha256](../wearer-join.sha256) inside an external DATA_ROOT. The Dominica Sperm Whale Project collected the recordings. Separate terms for these tables are unclear. This contribution includes code and aggregate counts only.

From the repository root run with Python 3.11+:

    python -I experiments/wearer-onset-direction/score.py
    python -I experiments/wearer-onset-direction/score.py DATA_ROOT

The first command tests exact cue and guard edges. The second checks the two input digests and prints the counts, date results, ablations and all deletion estimates. Expect 930 starts in both the primary and the post hoc isolated fit, with ratios 1.55602400 and 1.08764662 respectively. A separate direct scan using T-737's independent input reader and interval builder matched all event categories exactly and all date expectations to 1e−8. The independently accumulated model matched the primary coefficients to the printed precision. A direct scan for the isolated comparison also reproduced the support, fit and estimate without 2015-03-02. These checks reuse the same observations.

## Post hoc review of nine disputed wearer assignments

2026-12-22 · [@abarsegov's review](https://github.com/DenisSergeevitch/whales2human/pull/1715#issuecomment-7965778130) questioned whether nine sw106a codas were made by the wearer. All nine have the 1+1+3 mark and begin after 30,000 s on the tag clock. Eight entered the original fit as wearer starts and all eight survived the symmetric screen. Eight of the nine supplied own-interval origins. None of the nine was already duplicate-flagged. Among the eight surviving starts, two had a prior apparent other onset only and six had neither cue. The [review plan](review-plan.md) froze these stress tests before scoring. Both tables are the same pinned inputs used above.

| Treatment | Intervals | Guarded starts | Lag HR | Lead HR | Ratio |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 1,002 | 930 | 3.039 | 1.953 | 1.556 |
| Omit disputed starts from fit only | 1,002 | 922 | 3.042 | 1.969 | 1.545 |
| Censor around disputed marks | 986 | 914 | 3.013 | 1.940 | 1.553 |
| Reassign all nine to apparent other voice | 994 | 922 | 2.979 | 1.955 | 1.524 |
| Remove entire sw106a deployment | 956 | 888 | 3.038 | 1.906 | 1.594 |

Censoring removes 16 intervals, changes one retained interval and changes 24 of the surviving risk sets. Reassignment removes eight intervals, changes three retained intervals and changes 33 surviving risk sets. Removing sw106a removes 46 intervals and 42 guarded starts, with no change in retained risk sets on other tags. No scenario adds an interval or risk set. The eight-outcome omission leaves all remaining risk sets intact.

The fitted ratio stays between 1.524 and 1.594 across these four post hoc perturbations. This bounds the observed sensitivity to the specified marks under these treatments. It leaves source and annotation uncertainties on other marks, and the fitted lead association remains substantial. Independently localized sources on new recordings remain the next test.

Replay from the repository root, using the same DATA_ROOT:

    python -I experiments/wearer-onset-direction/review_roles.py DATA_ROOT

The separate direct-scan checker reproduced the guarded event counts, contrast and interval/risk-set changes for all four variants.

## Post hoc diagnostic of the shared-click screen

In review, [@lwroo](https://github.com/DenisSergeevitch/whales2human/pull/1715) observed that the shared-click screen can remove an earlier apparent onset because a later click of the same coda coincides with a wearer click. In S19A sw061b, row 498 begins 833.6 ms before wearer row 499, but its fourth click falls only 35.3 µs before the wearer start. On the 930 guarded starts the IPI screen alone leaves prior and future cues at 154 and 143 starts respectively (counting each side independently). Screening all clicks of each apparent other coda against all annotated wearer clicks within ±1 ms removes 26 prior and 20 future cues. Ignoring the target wearer's coda in that screen restores all 46 lost cue flags. Comparing only the other coda's first click against all wearer clicks removes zero prior and 11 future cues. This reviewer diagnostic identifies an outcome-dependent assignment screen for the next audit. Whether any of the coincident clicks are duplicate annotations, genuine overlaps or different sources remains open.
