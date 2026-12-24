# T02 · Does a pause reset the previous pace?

2026-12-22 · @Nafarion with OpenAI Codex · [Plan and sequence of challenges](../../experiments/pace-reset/plan.md)

**No fixed reset won.** Repeating the most recent pace beat averaging two to five previous calls. The last two intervals did not improve forecasts of large changes. A post-score comparison found smaller changes across shorter gaps within matched triples. It cannot establish a biological threshold.

## Scope

[#1727](https://github.com/DenisSergeevitch/whales2human/pull/1727) compared differently aged references to the same call. Here we test consecutive marked wearer calls. [#1542](../failed/pace-bracket.md) tested intervening openings. Pace here is the mean interclick interval inside a coda, scored on a natural log scale. A pause runs from the previous last click to the next first click. It is a gap in wearer annotations. Other roles may call. Missing detections or boundaries can mimic silence.

Use [S19A](../../SOURCES.md#s19a-retagged-deployment) from Assayag, Gero, Paradise and Diamant, with the repository's [S06](../../SOURCES.md#s06-depth-and-posture) context derived from Jacobs et al. and [S01](../../SOURCES.md#s01-dominica-dialogues) sections from Sharma et al., Gero and DSWP. Fourteen development or spent tag dates screened, as in [#1572](caller-depth.md) for the depth source. No fresh recordings, verified receipt or claims about communication. All tests require unchanged wearer ID, type and click count. The target type is a retrospective condition, not available at onset. Do not generalize to changes of coda type.

The [plan](../../experiments/pace-reset/plan.md) specifies every screen and cap. Fit on other dates excluding immediate calendar neighbors. Score each date equally. Trials overlap. Primary losses below are mean absolute log errors except for the Brier scores. Lower is better.

## 1 · Hard reset vs gradual change

At onset, forecast the previous pace until a chosen gap, then the median earlier log pace. Compare a gradual exponential transition to the same median, a fixed blend and the last value. Of 298 forecasts across 13 dates, nine dates had examples on both sides of their fitted boundary. Training chose 60 s in 12 folds and 30 s for 19 March 2015.

| Rule | All 298 | Same REC and depth band, 251 |
|---|---:|---:|
| Last only | .04388 | .03511 |
| Earlier median | .08401 | .07866 |
| Fixed blend, selected last | .04388 | .03511 |
| Hard cutoff | .04480 | .03614 |
| Smooth decay | .04388 | .03561 |

Hard lost by 2.1% to last instead of improving by 5%. The date sign-flip upper fractions for improvement were .682 vs last and .856 vs smooth. Without caps, hard still lost (.03563 vs .03449 on 845 targets). Among 27 gaps of at least a minute, hard gave .15376 vs .12925 last and .15713 smooth. Nineteen crossed REC boundaries. The eight within one REC came from only one date. This prevents interpreting a one-minute gap as a measured reset.

| Gap in seconds | Cases | Dates | Last error | Median error |
|---|---:|---:|---:|---:|
| Below 5 | 169 | 13 | .0246 | .0674 |
| 5 to below 15 | 70 | 10 | .0551 | .1083 |
| 15 to below 60 | 32 | 8 | .0644 | .0862 |
| 60 to below 300 | 12 | 7 | .1225 | .0681 |
| At least 300 | 15 | 6 | .1870 | .2797 |

## 2 · How much history helps?

Require six consecutive eligible marks. On 222 targets over 12 dates each training fold selected just the last one. The selected rule therefore tied the last-only baseline. Using the last two improved on only two dates.

| Prior calls averaged on log scale | 1 | 2 | 3 | 4 | 5 | Geometric weights |
|---|---:|---:|---:|---:|---:|---:|
| All | .03515 | .03889 | .04412 | .04790 | .05378 | .04002 |
| Same REC, 155 | .03250 | .03354 | .03723 | .04096 | .04598 | .03433 |

Without caps the same ordering held for 1–5 on 525 cases. A later check extrapolating or damping the last change gave .03612 vs .03515. Models may miss useful history. The result does not measure how many calls a whale remembers.

## 3 · Does the ending flag a jump?

At the previous annotated end, estimate the probability of a pace ratio of at least 1.15 in either direction. No future gap as input. Just 7/279 targets on 12 dates qualified as jumps (CSV rows 17, 1306, 1519, 1977, 2896, 2899 and 2982). Training prevalence alone gave .01818 Brier loss, earlier behavior and context .01842, adding the last-two-gap contrast and its departure from typical .01852. The latter beat context on six dates but failed in aggregate (upper fraction .937). Removing caps yielded 34/828 jumps and losses .02017, .02047 and .02055. The ending did not improve prediction here. Events are sparse.

## Follow-up · Within the same recording

After the primary scores we compared short gaps (<5 s) with longer gaps (5 to below 15 s) within tag, REC, depth band, ID, type and count. Compare the absolute change across each gap. Average within matched groups then by day. The short side had less change in 8/8 dates (15 groups, .02452 vs .07772), also 9/9 without caps (50 groups, .02746 vs .06640). With one case per group per band the direction held on 8/8 dates. Excluding 1+1+3 left 4/4. Clipping at log(1.15) gave .02452 vs .07042. Comparing below 5 with 15 to below 60 had only two groups and opposite directions. Neither longer band had a matched group.

A stricter post-score check used three consecutive calls with one short and one longer gap, without caps. Row IDs 12, 14 and 17 give a short-first example with changes .0230 vs .2135. The reports below use date weights, not individual wins.

| Triples | Count | Dates favoring short | Short error | Longer error |
|---|---:|---:|---:|---:|
| All | 105 | 8/9 | .02737 | .06791 |
| Short first | 49 | 6/9 | .02599 | .06262 |
| Long first | 56 | 8/9 | .02837 | .07426 |
| Greedy, no shared calls | 65 | 9/9 | .02518 | .07031 |

Regrouping two-call cases by onset spacing instead of gap gave the same direction on 10/11 dates. This reduces concern about subtracting the preceding duration. Stable stretches of rapid calling, label selection and changing activity could produce the pattern. The bands were chosen for description and revisited after inspection. No discontinuity at five seconds is established. Test a continuous pause effect against a step in new uninterrupted recordings with independent calling-state and missed-call checks, holding both orders and depth fixed.

## Replay

Python 3.12.14, NumPy 2.3.5 and curl. Hash-checked originals and repository depth derivative. No raw files included, separate redistribution terms unclear. No manual steps.

```sh
D=$(mktemp -d)
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/dialogues.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/roles.csv"
python3 -I experiments/pace-reset/run.py "$D" > "$D/out"
python3 -I experiments/pace-reset/check.py "$D" "$D/out"
```

Case and uncapped rows give test, date, target and prior CSV lines counting the header, gap, observed value and predictions in score-header order. Triple rows list three lines, order and both errors. Codex wrote both paths. Decimal clock enumeration and independent least-squares fits reproduced all main and uncapped cases and predictions, plus the matched first contrast and triples. Additional variant summaries use the primary code.

The independent checker now verifies and prints all three SHA-256 digests before parsing. Missing or changed inputs stop the check.
