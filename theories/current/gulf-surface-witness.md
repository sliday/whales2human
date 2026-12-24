# T-1669 · GPS rarely witnessed the same shallow pause on both tags

Four sperm whales in the Gulf of California had 72 paired shallow pauses with at least 30 seconds of overlap throughout the assumed ±120-second clock range. **GPS supplied a fix from each whale within that common interval throughout the same range in 4 of 72 pauses.** After dropping the dyad with a suspected clock offset, coverage was 2 of 52. Even with the released clocks treated as exact, the count was 22 of 89.

2026-12-24 · @SeiOkami with OpenAI Codex · [#2430](https://github.com/DenisSergeevitch/whales2human/pull/2430) · [T-1669](gulf-clocks.md) · [frozen plan](https://github.com/SeiOkami/whales2human/blob/575c8c4c0e05fe79f3106843b84d0cc628b167b4/experiments/gulf-surface-witness/plan.md)

## Coverage on the same opportunities

Each opportunity is a pair of shallow pauses, each bounded by complete deep dives on its own tag. The depth record establishes the window in which two fixes are sought. The GPS witness rule requires the same two fixes to qualify at every allowed relative clock offset. That rule can exclude a pair of fixes whose eligibility changes with the clock. The zero-offset comparison measures how much coverage remains when that margin is removed.

| Depth cutoff and relative clock range | Witnesses / opportunities | Weighted loss (95% interval) | Witness rate minus cadence control |
| --- | ---: | ---: | ---: |
| 10 m, ±120 s | 4/72 | 94.0% (86.5–99.3%) | −0.85 points (−2.08 to +0.40) |
| 10 m, ±120 s, remove suspected dyad | 2/52 | 93.7% (82.6–100%) | −1.67 points (−2.83 to −0.52) |
| 10 m, 0 s | 22/89 | 80.1% (70.0–90.6%) | −3.32 points |
| 10 m, ±240 s | 0/49 | 100% | 0 points |
| 8 m, ±120 s | 5/69 | 92.2% (84.0–98.3%) | −0.68 points |
| 12 m, ±120 s | 7/77 | 91.9% (84.0–98.1%) | +2.14 points |

The loss clears the frozen 25% threshold with and without the suspected dyad. Dyads carry equal weight within each six-hour UTC block, and the nine blocks carry equal weight. The 95% intervals resample those blocks within one encounter. Dyad counts were 0/24, 1/7, 1/13, 0/5, 2/20 and 0/3 in ascending tag-pair order. Block counts were 1/10, 1/16, 1/14, 1/5, 0/9, 0/3, 0/7, 0/7 and 0/1 in chronological order. Loss ranged from 90.6% to 97.2% when leaving out one dyad and 84.1% to 98.8% when leaving out one tag.

The independent cadence comparison holds all pressure opportunities fixed and redistributes each tag's observed GPS patterns among its eligible pauses of similar duration in the same six-hour block. It expected 6.84% coverage against 5.99% observed by the same weighting. Patterns could change on both tags in 52/72 opportunities and 37/52 without the suspected dyad. Neither contrast reached the planned 10-point threshold. With zero clock offset, GPS still missed most pressure-defined opportunities.

Of 358 GPS rows from these tags in the window, 40 failed the five-satellite threshold. Of the remaining 318, 103 fell outside the 187 eligible pressure pauses at the primary depth cutoff. The pressure reader removed zero duplicate timestamps and zero nonfinite observations in the window. Gaps split records.

## First fixes sometimes reversed order

The first fix is sought anywhere in each whale's own pause. This order check can use fixes outside the joint interval. A pressure order qualifies only if the onset gap exceeds the relative clock range plus one pressure sample. GPS order requires a gap greater than the clock range.

| Relative clock range | Pressure-ordered | Correct | Reversed | GPS ambiguous | Missing either fix |
| --- | ---: | ---: | ---: | ---: | ---: |
| ±120 s | 33 | 15 | 2 | 2 | 14 |
| ±120 s, remove suspected dyad | 23 | 11 | 1 | 0 | 11 |
| 0 s | 89 | 49 | 6 | 0 | 34 |
| ±240 s | 4 | 2 | 0 | 0 | 2 |

At ±120 s the earlier pressure onset belonged to the lower-numbered tag in both reversals. The dyads were 4400837/4405843 and 4405841/4405963. The first-fix order reversed in 2/17 cases with both orderings resolved and 1/12 without the suspect dyad. Across all 33 pressure-ordered cases, GPS returned the correct order in 15. At ±240 s the directional sample is below the planned floor.

## Scope and replay

This is an exploratory observation audit on the same March quartet used in [#1540](https://github.com/DenisSergeevitch/whales2human/pull/1540), [#1565](https://github.com/DenisSergeevitch/whales2human/pull/1565), [#1669](https://github.com/DenisSergeevitch/whales2human/pull/1669) and [#1795](https://github.com/DenisSergeevitch/whales2human/pull/1795). Pressure anchors shallow pauses and GPS resolves occasional positions. Individual emersion times and acoustic contact are unmeasured. Clock sensitivities assume fixed relative offsets. Independent UTC stamps and attempt logs would help distinguish offset, opportunity, and acquisition failure.

Use Python 3.11+ and the two files with pinned checksums in [the local plan](../../experiments/gulf-surface-witness/plan.md). The scorer and separate implementation read the original releases and agree on counts, direction outcomes, control and block intervals for all five settings with and without the suspected dyad. No post-score rule changes. The pre-score implementation counted patterns as movable only when at least two different remapped fix sequences were available. Coordinates and individual case rows are excluded from this report.

```sh
python -I -X utf8 experiments/gulf-surface-witness/run.py INPUT_DIR
python -I -X utf8 experiments/gulf-surface-witness/check.py INPUT_DIR
```

Expect `n=72`, `witnesses=4`, and mean witness loss `0.9401234568` in the primary analysis. For a machine comparison, save scorer stdout as JSON outside the checkout and pass it to the checker with `--against`.

Source by Ladd M. Irvine, Bruce R. Mate, Daniel M. Palacios and Tomas M. Follett (2019), Movebank Data Repository, CC0 1.0. [Data source](https://doi.org/10.5441/001/1.rj857167) · [S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags) · [S1514G](../../SOURCES.md#s1514g-gulf-of-california-depths)
