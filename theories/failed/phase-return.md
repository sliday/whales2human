# T02 · Does a pair recover its earlier timing?

2026-12-22 · @Nafarion with OpenAI Codex · [Plan and dated sequence of checks](../../experiments/phase-return/plan.md)

**Retire these three forecasts on this sample.** The earlier offset beat the displaced offset on only 3/9 opportunities. Neither apparent slowing nor acceleration cleared the local timing controls. We cannot infer a new stable rhythm, deliberate yielding or takeover.

## What was measured

Follow-up to [#1637](https://github.com/DenisSergeevitch/whales2human/pull/1637) on the same excerpts. [#482](../current/skipped-turns.md) studied missed windows and [gap payback](gap-payback.md) studied clicks within a series. Here the unit is the start of a series, across consecutive series.

Assayag, Gero, Paradise and Diamant [S19A](../../SOURCES.md#s19a-retagged-deployment) and Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues) overlap in Gero and DSWP recordings. Use S01 only to restore sections of sw061b00. Seven reused development views, one per date (106a, 114b, 119b, 061b, 078a, 085a, 090a). As in #1637, collapse zero gaps and omit sw061b002_14375, sw085a001_1109 and sw085a002_9376. No trained model or untouched validation. Roles 1 and 2 are local annotations on a tag clock. They can pool animals. Source separation, continuous coverage and receipt by a listener are unresolved. Silence here means missing starts of one label.

## Recovery first

Align three consecutive starts per role in order. Require within-role intervals of 1–8 seconds. P is the mean first interval across roles. Keep signed offsets (2 minus 1) within half P. The first two must agree within 10% of P. The third must move at least 15% of P from their mean. At the later third onset predict the next offset using the old mean or the third offset. Neither fourth onset can have occurred. Absolute errors use signed time differences without wrapping.

Of 16 disruptions, seven lacked two qualifying next intervals. The earlier offset won 1/5 on 061b, 1/2 on 085a, 1/1 on 090a and 0/1 on 114b. All nine used disjoint starts. Mean absolute error was 0.965 s vs 0.807 s for the displaced value. Four lay within 10% of P of the old offset, a different test from being closer to it. Among five with a fifth pair, three favored the old prediction. For example, at sw061b001_124 rows 32 and 31 the old error was 0.699 s vs 0.031 s. At sw061b001_3872 rows 114 and 115 the old prediction won by 0.192 s.

After seeing the sparse count we relaxed agreement to 15% and displacement to 10%. Old timing won 12/34 of 48 disruptions with 14 unavailable, 6/25 without shared starts and 7/19 at the fifth pair. Persistent offsets can arise mechanically because the latest offset is the starting point for the next one.

## Does the other role change pace?

At each role's start, estimate each period from its two latest gaps (each 1–8 s). Divide the partner's elapsed wait by its period. Ordinary waits span [0.75,1.25), late [1.25,1.75) and silent [1.75,3]. Exclude 22 anchors without a REC mark at or beyond 110% of the focal period after issue. No next focal start by that deadline counts as slow, which can include stopping. Fast means strictly below 90%. Exposure uses only history through issue.

| Prediction | Exposed | Ordinary | Difference | Same role and REC, matched own gaps |
|---|---:|---:|---:|---:|
| Late partner, focal slows | 13/29 | 63/168 | +7.3 points | 3/9 vs 5/9 |
| Silent partner, focal speeds up | 12/45 | 21/168 | +14.2 points | 4/27 vs 5/27 |

Dropping 061b (146/242) left +2.9 and −7.6 points respectively. Four dates supported both conditions for slowing and five for acceleration. Restricting to no additional role after the partner's last start gave +5.2 and +15.5 points. Requiring a third role in eight seconds as well left only six ordinary cases. No inference about a whole group falling silent.

Post-score matching required each preceding focal interval within a factor 1.20, greedy smallest sum of absolute log ratios without reuse per test. Exposed-only vs ordinary-only events numbered 1 vs 3 for slowing and 2 vs 3 for acceleration. All nine slowing pairs and 18 acceleration pairs came from 061b. Matching changes the sample. It cannot prove that own timing explains everything.

## Comparison and limits

Independently swap neighboring pairs of gaps within each role and REC with probability one half, leaving an odd last gap unchanged. Keep endpoints, every other start and other labels fixed. Rebuild opportunities on 499 draws per test, seed 1640. These ranges describe shuffled data, not population confidence intervals. Overlap and selected excerpts limit generalization. Local swaps can retain real coordination.

| Score | Observed | Shuffle mean | Central 95% |
|---|---:|---:|---:|
| Old offset wins | 33.3% | 20.6% | 0–45.0% |
| Relaxed rule, exploratory | 35.3% | 28.2% | 14.3–42.9% |
| Extra slowing | +7.3 points | +5.0 | −10.0 to +20.8 |
| Extra acceleration | +14.2 points | +7.5 | −2.0 to +18.0 |

Moving role 2 by ±2 ms left the main scores unchanged. None exceeded the planned upper reference threshold. Next, test continuous localized pairs on independent days with a known missing-call rate, matching prior pace before scoring and following at least two subsequent cycles.

## Replay

Python 3.12.14, NumPy 2.3.5 and curl. Original tables, pinned and hash checked. Redistribution terms unclear. No raw data included or manual steps.

```sh
D=$(mktemp -d)
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/dialogues.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/roles.csv"
python3 -I experiments/phase-return/run.py "$D" > "$D/out"
python3 -I experiments/phase-return/check.py "$D" "$D/out"
```

Codex implemented both paths. P and W give REC, third CSV rows counting the header, old win, return band, two errors in seconds and fifth win and band (−1 unavailable). T gives REC, focal and partner rows, exposure, slow, fast, quiet and third-role flags. Match lines give exposure, REC, paired rows and outcomes. Independent decimal enumeration verifies 16 P, 48 W, 242 T and 22 coverage exclusions. It checks matched outcomes, compatibility and nonreuse. It does not recreate greedy ranking or randomized draws.
