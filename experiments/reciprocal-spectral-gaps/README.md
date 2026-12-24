# T-692 · Reciprocal spectral gaps in complete codas

@SeiOkami with OpenAI Codex · 2026-12-24 · [#2393](https://github.com/DenisSergeevitch/whales2human/pull/2393)

The planned test did not support a reliable difference between a→i and i→a gaps. Across 88 codas on 22 dates, the observed directional difference was **+0.011 log units** after accounting for the usual gap by slot. Reversing the codes while leaving timing fixed gave **−0.169**. Half the difference was **+0.090**, above the planned +0.049 minimum, with **439,292 of 4,194,304** date sign assignments as large or larger (0.105, cutoff 0.05).

[Plan committed before scoring](https://github.com/SeiOkami/whales2human/blob/e2b10b09ee02420721a9d23ddc390600c31b1c86/experiments/reciprocal-spectral-gaps/plan.md) · [Original single-switch test](../../theories/current/hinge.md)

## Why compare both directions in one coda?

In a mixed coda with the same first and last spectral code, each crossing from one code to the other must be balanced by a crossing back. This lets the two directions share a coda's timing, boundary code and exact counts of both spectral codes. We centered log gaps within each coda and subtracted the usual gap profile by position, using same-length uniform codas of the boundary letter from other dates. The raw difference of +0.204 fell to +0.011 after this adjustment. Reversing the code string then held the entire measured rhythm, boundary codes, and composition fixed. Averaging the directional difference over mirrored gap slots cancels timing differences that change sign from one end to the other.

| Readout | Equal-date mean, log units |
| --- | ---: |
| Raw a→i minus i→a gap | +0.203626 |
| After removing the usual profile by slot | +0.010852 |
| Reversed codes, same measured gaps and profile | −0.169094 |
| Half the observed-minus-reversed difference | +0.089973 |

## Coverage and counterexamples

Of 687 annotations, 157 did not meet the code length or alphabet criterion, six did not meet gap coverage, 273 were uniform and entered the donor pool, and 152 had unequal endpoints. Eleven of the 99 otherwise eligible target codas lacked enough uniform donors. The 88 scored codas passed the support floor, with 71 nonpalindromic strings on 20 dates. There were no exact repeated annotations among the eligible rows. Thirty-nine codas had positive reversal contrasts, 32 had negative contrasts and 17 tied. We weighted codas equally within each date, then dates equally.

The date-bootstrap 95% descriptive interval was −0.026 to +0.230. The contrast was positive on 11 dates, negative on nine and zero on two. Means after dropping one date ranged from +0.040 to +0.108. The largest date by count, 15 February, contributed 10 codas and its omission gave +0.089. The smallest omission mean came from dropping 29 April, when just one coda yielded a reversal contrast of +1.139. On 20 February, four codas averaged −0.286. By endpoint, the descriptive means were +0.011 on 28 a-boundary codas across 14 dates and +0.126 on 60 i-boundary codas across 20 dates.

This is exploratory reuse of Gašper Beguš's [S03](../../SOURCES.md#s03-galapagos-codas) 2026 release of 2023 Galápagos codas. Other dates supply a positional reference. All dates have been used in prior work and may share animals and recording conditions. Automatic codes can depend on the full coda and the table lacks independently verified click boundaries, acoustic views, caller identity and a recipient. The same measured association could arise from segmentation or propagation. A follow-up needs independently placed boundaries and per-click labels assigned blind to spacing on new acoustic views.

## Replay

Download the pinned CSV from the [S03 source record](../../SOURCES.md#s03-galapagos-codas) and put it in the repository root under its original filename, outside any commit. Python 3.11+ standard library is sufficient. Both programs check the input digest.

```sh
python -I -X utf8 experiments/reciprocal-spectral-gaps/score.py codasp.galapagos.20260423.csv
python -I -X utf8 experiments/reciprocal-spectral-gaps/check.py codasp.galapagos.20260423.csv
```

Expect `decision: unsupported`, `C = +0.089973109` and a sign tail of `439292/4194304`. The independent program rereads the CSV, uses Decimal logarithms and weights mirrored slots directly, and counts the date sign assignments by a separate bounded enumeration. It agrees on coda membership, nonpositive cases, ties, date means and date-omission extremes. Add `--details` to the scorer for local CSV line locators, including every excluded or nonpositive row. No rule changed after scoring.
