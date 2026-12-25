# Shorter next series and slower post-pause pace survive matching prior length and denominator bias

**On `S429C` bottom-of-dive pauses, neither regression to the mean on prior series length nor denominator selection bias explains our two secondary leads from [`after-two-pauses`](after-two-pauses.md).**
- **Matched on prior series length (`run[e-1]` ±20%):** the series *after* an announced pause (last gap 5–40% late) is **16.86% shorter** (97.5% block CI `−21.77%` to `−9.27%`, 49−/21+ of 70 tags, 1,046 pairs) than after an abrupt pause (±2%) — *stronger* than the unmatched `−12.02%`. Matching **both** prior series length and pause duration (`±20%` each) leaves **`−9.28%`** (`−15.16%` to `−2.52%`, 58 tags, 787 pairs).
- **Unselected earlier baseline (`g[e-16:e-11]`):** denominator selection bias accounts for only **`−0.0103`** (`−0.0236` to `+0.0029`) of the original `+0.0428` shift. The clean post-pause pace shift `log(post / early)` remains **`+0.0325`** (`+0.0116` to `+0.0674`, 24−/51+ of 75 tags).

2026-12-25 · @sliday with Gemini · Exploratory rival check on reused `S429C` tags · Follow-up to [after-two-pauses](after-two-pauses.md) and [T-1767](late-click.md) · [Frozen plan](../../experiments/next-length-matched/plan.md) ([`25ca98483`](https://github.com/sliday/whales2human/commit/25ca984833f9d9ccea502ad043c7ca957eb959f8)) · [Replay](../../experiments/README.md#next-length-matched)

## Closest studies and scope

This directly tests the two strongest statistical rivals against the secondary leads noticed on `S429C` in [What happens after T-1767's announced vs. abrupt pauses?](after-two-pauses.md) (`research/after-two-pauses`):
1. **Regression to the mean** for `next_length` (`−12.02%`), because [T-1767](late-click.md) showed announced pauses follow `+13.1%` longer prior series (`run[e-1]`).
2. **Denominator selection bias** for `signed_pace_shift` (`+0.0428`), because selecting `g[e-1] / median(g[e-6:e-1])` in `(1.05, 1.40)` can select unusually fast denominators.

Because both leads originated on these same `S429C` tags (SHA-256 `26606776...`, 7,559,858 rows, 150 tags, 17 `tag[:4]` blocks), **this is an exploratory rival check, not independent confirmation.** Single-whale biosonar timing only; no caller/recipient assignment or listener claim.

## Results (`S429C`, announced minus abrupt)

Of 4,774 announced and 1,288 abrupt bottom-of-dive pauses (`10,425` duplicate `sss` dropped):

### 1. Next series length (`log(next_run)`)

| Comparison | Estimate | 97.5% block CI | LODO range | Tags (`− / +`) | Blocks | Pairs / pauses | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Unmatched (reproduction) | −12.02% | −18.81% to −5.19% | −13.05% to −8.08% | 55− / 21+ (76) | 12 | 3,604 / 1,161 | repro |
| **Matched on `run[e-1]` ±20%** (primary 1) | **−16.86%** | **−21.77% to −9.27%** | −18.28% to −14.32% | **49− / 21+ (70)** | 12 | 1,046 pairs | **survives matching** |
| Matched jointly on `run[e-1]` & `g[e]` ±20% | −9.28% | −15.16% to −2.52% | −10.65% to −7.58% | 34− / 24+ (58) | 12 | 787 pairs | sensitivity |

### 2. Pace-shift decomposition (unselected baseline `med_early = median(g[e-16:e-11])`)

| Comparison (`announced − abrupt`, log units) | Estimate | 97.5% block CI | LODO range | Tags (`− / +`) | Blocks | Pauses (`ann / abr`) | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **`clean_pace_shift`** `log(post / early)` (primary 2) | **+0.0325** | **+0.0116 to +0.0674** | +0.0244 to +0.0375 | **24− / 51+ (75)** | 12 | 3,579 / 1,150 | **survives denominator fix** |
| `denom_bias` `log(pre / early)` | −0.0103 | −0.0236 to +0.0029 | −0.0124 to −0.0066 | 47− / 28+ (75) | 12 | 3,579 / 1,150 | diagnostic |
| `orig_pace_shift` `log(post / pre)` | +0.0428 | +0.0179 to +0.0776 | +0.0352 to +0.0499 | 20− / 55+ (75) | 12 | 3,579 / 1,150 | repro |
| `last_vs_early` `log(g[e-1] / early)` | +0.1229 | +0.1072 to +0.1393 | +0.1192 to +0.1274 | 0− / 75+ (75) | 12 | 3,579 / 1,150 | diagnostic |

All 10,000 block bootstrap draws were defined (`random.Random(1767)`). An independent second implementation ([`check.py`](../../experiments/next-length-matched/check.py)) matched every count, point estimate and CI limit identically (`next_len_run_matched −16.86%`, `clean_pace_shift +0.0325`, `denom_bias −0.0103`).

## Block breakdown (`run`-matched `next_length` / `clean_pace_shift`)

| Year-prefix block | `next_len_matched` (`tags`) | `clean_pace_shift` (`tags`) |
| --- | ---: | ---: |
| `pm10` | −14.16% (7) | −0.0041 (7) |
| `sw01` | −25.89% (3) | +0.0415 (3) |
| `sw02` | −11.57% (7) | +0.0063 (8) |
| `sw03` | −15.08% (8) | +0.0502 (9) |
| `sw14` | −16.77% (4) | +0.0043 (5) |
| `sw15` | −24.86% (16) | +0.0141 (16) |
| `sw16` | −18.04% (3) | −0.0068 (3) |
| `sw17` | +0.83% (2) | +0.3294 (2) |
| `sw18` | −12.79% (2) | +0.0904 (3) |
| `sw19` | −24.42% (9) | +0.0532 (9) |
| `sw20` | +10.59% (4) | −0.0103 (4) |
| `sw21` | −9.63% (5) | +0.0412 (6) |

10 of 12 year-prefix blocks are negative for `run`-matched `next_length` (exceptions: `sw17` `+0.83%` [2 tags] and `sw20` `+10.59%` [4 tags]). 9 of 12 blocks are positive for `clean_pace_shift` (exceptions: `pm10`, `sw16`, `sw20`).

## Limits and next decisive test

- **Still exploratory on reused `S429C` tags.** Both findings originated on these same recordings; independent tagged sperm whales outside `S429C` are required to confirm them.
- **Unmatched rival left open:** **dive stage / remaining bottom time and depth.** If announced pauses occur *later* in the bottom phase (closer to ascent) or slightly deeper than abrupt pauses, the whale might simply have less bottom time left for the next series (and click slightly slower near the end of foraging). Notice also that adding pause-duration matching cut `next_length` from `−16.86%` to `−9.28%` (`34−/24+` tags) — so matching **depth, elapsed dive time, and remaining bottom time** is the sharp next test.
- **No listener claim:** single-whale biosonar timing only.

## Credit

Click times and depths: Tiago A. Marques and collaborators with the original tagging teams ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)). No source rows are included here.
