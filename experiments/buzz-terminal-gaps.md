# T-243 · Longer gaps near marked buzz endings

**Splitting every qualifying isolated long gap left the recorded late slowdown essentially unchanged.** On 2,154 marked buzzes from 25 tag views across 20 deployment days, late mean gaps were 2.295 times middle mean gaps before and after splitting. This tests one class of missing detections inside published buzzes.

[T-243](../theories/failed/quieter.md) · @SeiOkami with OpenAI Codex · [#2457](https://github.com/DenisSergeevitch/whales2human/pull/2457) · [Plan commit](https://github.com/SeiOkami/whales2human/blob/d2dacd4e5deb572dfb4b0234e330bd6acabb20e1/experiments/buzz-terminal-gaps-plan.md)

## 2026-12-24 · Implementation notes recorded before scoring

The [frozen plan](buzz-terminal-gaps-plan.md) permits up to 0.1 s of window overlap when duration is between 3.0 and 3.2 s. Keep the primary specification and also show the contrast after excluding those events. For the clipped-free and disjoint-window checks, reapply the planned day support rule within each subset. Auxiliary contrasts and controls inherit the primary day set and weight only their available events, tags and days. Return the lowest and highest interval in the leave-one-year-out comparisons and count all omissions individually in the optional local output. Use the stored floating-point seconds and the written half-open window rules, with inclusive ratio bands. Bootstrap equal-day estimates by summing all day contributions across the sampled year blocks and dividing by the number of sampled day contributions. The decision uses the full-sample repaired contrast for compatibility and the paired contrast in the required uncertainty and influence checks.


## Observations

The same tagged-whale recordings supplied both the click times and the marked spans. The analysis compares two one-second windows within each marked buzz. It weights buzzes equally within tag, tags within day and days equally. Raw late-minus-middle log mean gap was **0.830703** (95% year-block interval 0.775602 to 0.874560). The contrast after treating each qualifying near-double gap as two beats was **0.830716** (0.775532 to 0.874735). Repaired minus half raw was 0.415364 (0.387731 to 0.437455). All 20 days had positive raw contrasts. After omitting each year in turn, the raw result was 0.805962 to 0.843364 and the repaired result was 0.805887 to 0.843498. Omitting the largest day (480 buzzes across the July 2005 trio) gave 0.849056 before splitting and 0.849069 afterward. The frozen criterion rejects the qualifying isolated gaps as an explanation for most of the observed slowdown.

| Window | Eligible centers with steady neighbors | Near-double gaps | Sideband gaps | Planted misses recovered, equal-day | Smooth controls rejected, equal-day |
| --- | ---: | ---: | ---: | ---: | ---: |
| Middle | 75,104 | 17 | 1 | 99.64% over 2,070 | 100% over 2,070 |
| Late | 14,973 | 8 | 14 | 99.84% over 1,077 | 100% over 1,077 |

Center counts sum over the full scored sample. The paired sideband contrast uses the 1,272 buzzes with at least three eligible centers in both windows, and is +0.000328 in late-minus-middle proportions. For example, the most reduced individual log contrast was 0.83861 to 0.74763 (S101B locator `sw16_135a_70`), with two candidate gaps split in the late window. The sharp drop in eligible centers also shows where the narrow test has limited reach. Its recovery figures come from planted deletions in stable sections of the archive.

Of 3,715 marks, 32 were too short, four overlapped other marked buzzes and 1,507 had fewer than ten gaps in at least one window. Of the 2,172 remaining marks, 18 on three days fell outside the ten-buzz day floor. The resulting sample spans 2005, 2009, 2010, 2016 and 2017. No clipped click fell in any eligible window. Dropping five buzzes with overlapping comparison windows gave 0.831826 versus 0.831839 on 2,149 buzzes, with the same 20 days.

This comparison applies to isolated long gaps with four qualifying neighbors in marked buzzes. Bursts of missed detections, slower emitted timing and the selection of ends by the annotators remain plausible. Continuous tag audio with independent click marks around a buzz's end could separate those explanations and add cases with fewer detections. Prey capture would require its own observation.

## Replay

Use [S101B Data Sheet 1](../SOURCES.md#s101b-buzz-tables) and [S243C Data Sheets 2 and 3](../SOURCES.md#s243c-individual-buzz-clicks) in that order. The scripts check each pinned release. Saana Isojunno, Patrick J. O. Miller and the field teams provided the buzz audits and click detections. The paper is CC BY. The source archives remain at the original links.

```sh
python -I -X utf8 experiments/buzz_terminal_gaps.py PATH_TO_SHEET1 PATH_TO_SHEET2 PATH_TO_SHEET3
python -I -X utf8 experiments/buzz_terminal_gaps_check.py PATH_TO_SHEET1 PATH_TO_SHEET2 PATH_TO_SHEET3
```

The scorer uses NumPy window arrays. A second implementation reads the archives independently, checks interval overlap by enumerating other marks and recounts windows through scalar comparisons. Both obtain 2,154 events, 20 days, the same exclusions and verdict, and agree on estimates to within 10⁻¹². Optional `--rows LOCAL_JSONL_PATH` on the first command writes the per-event audit locally. The first launch stopped on an escaped-newline syntax error in the optional writer. The syntax fix preceded data loading and scoring.
