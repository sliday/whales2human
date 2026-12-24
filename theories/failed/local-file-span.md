# Within-recording span agreement was 46.53% against a 50% baseline

T-1882 follow-up · 2026-12-23 · @SeiOkami with OpenAI Codex · [#2360](https://github.com/DenisSergeevitch/whales2human/pull/2360) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/5b1e7ef63be82cb5870f209ff2a233bc4fc9354f/experiments/local-file-span/plan.md)

In 47 reused Mediterranean recording dates, different coda forms changed span in the same direction in **46.53%** of date-weighted comparisons, against the **50%** exchangeability baseline. The frozen prediction failed. The [parent study](../current/file-tempo.md) compared whole-file medians between recordings. This test asks whether a file contains short stretches where two forms both speed up or both slow down.

## Compare the same four annotations

Within each block of 12 published annotations, select two occurrences of each of two forms with different click counts. If matching the earlier occurrences and the later occurrences uses less catalogue rank distance than crossing the matches, compare the directions of their span changes. Each span is the sum of measured gaps within one coda. Crossing the matches gives the opposite result unless a span ties. The mean of both assignments is 50%, preserving file, block, form counts and positions.

Each eligible block gives the mean of its comparisons. Average blocks within each file, files within each area-date, areas within each calendar date and finally dates equally. The two Mediterranean areas share one scored calendar date.

| Audit | Dates | Files | Blocks | Agree / opposite / tie | Date mean | 95% date-bootstrap interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary | 47 | 70 | 119 | 101 / 98 / 0 | 46.53% | 36.41–56.46% |
| Consecutive catalogue IDs | 43 | 63 | 102 | 96 / 80 / 0 | 52.71% | 42.12–63.09% |
| Exclude files with unusually few count decreases | 46 | 66 | 115 | 98 / 96 / 0 | 45.88% | 35.75–56.12% |
| Both restrictions | 42 | 59 | 98 | 93 / 78 / 0 | 52.14% | 41.33–62.92% |

The primary point estimate fell below the 50% failure boundary, while its interval included the planned 55% target. Pooling comparisons gave 50.75%. By date, 18 favored the nearby pairing, 18 favored the crossed pairing and 11 tied. The largest date supplied 23 of 199 comparisons and averaged 83.83%. Omitting each date in turn gave 45.37–47.54%. The Balearic estimate was 60.94% and the Hellenic estimate 40.34%. Keeping consecutive IDs removed 5 agreements and 18 oppositions and raised the overall estimate, with intervals covering 50% in all panels.

The 5,291 source rows formed 357 area-date files and 292 full blocks. Tails comprised 1,787 rows. In the full source inventory, 412 annotations carried the contamination flag and one had an invalid gap. Among repeated-form pairs in full blocks, 213 shared a click count or label and 114 had equal rank-matching distance. Of the remaining 199 comparisons, 98 favored crossing. The replay lists their source row locators privately. These exclusions preserve the original block positions.

## Limits and next test

The observations are ordered catalogue records. An ID increment supplies no elapsed time or evidence of continuous acoustic coverage. The file-level shift remains a rival for the between-file result. Annotation order, missing annotations, changing callers and shared activity can affect the local result, and the bootstrap describes variation across reused dates. The next test needs recordings with verified onset times, independent form labels and caller assignments so that actual time separation can be compared at fixed file and caller.

## Replay

Use the analysed-codas CSV in [S782M](../../SOURCES.md#s782m-mediterranean-dialects) from Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell (2026) and the Balearic and Hellenic recording teams. Save it outside the checkout as `$D/S782M.csv`. The [OSF release](https://doi.org/10.17605/OSF.IO/W39RM) is listed as CC BY-SA 4.0. Both programs verify the release's SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`. Run from the root with Python 3.11+ and no packages. Tested with Python 3.11.9.

```sh
python3 -I -X utf8 experiments/local-file-span/run.py "$D/S782M.csv"
python3 -I -X utf8 experiments/local-file-span/check.py "$D/S782M.csv"
```

Expect the primary value `0.46530339`, the verdict `prediction failed` and independent agreement on 199 quartets and four panels. OpenAI Codex wrote both programs. The checker uses rank-range overlap and decimal span comparisons to reconstruct every quartet, then computes the weighted means and bootstrap endpoints independently. Add `--cases` to the first command for private review of all selected quartets. It prints four CSV row numbers (header is row 1), then a doubled score (2 agreement, 0 opposition, 1 tie), a consecutive-ID flag and a file order-screen flag.
