# T-1901 · Row order lost 4.25 percentage points of label changes in May and none at the birth

[#1901](https://github.com/DenisSergeevitch/whales2human/pull/1901) · [First plan commit](https://github.com/weals-theater/whales2human/blob/73dd195bd2533f8ffe8ba1cea8cc1aa4d907b492/experiments/export-runs/plan.md)

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory · [plan](../../experiments/export-runs/plan.md) · [parent #1886](https://github.com/DenisSergeevitch/whales2human/pull/1886)

**Retire the generalization to physical row order.** In May 2018 start order gave 272 changes in 389 steps against 260 in worksheet order. Across qualifying birth segments in July 2023 both orders gave 72 changes in 239 steps. Both losses were under ten percentage points.

[#1886](https://github.com/DenisSergeevitch/whales2human/pull/1886) found a 56.22-point deficit under a specific numeric key in 2014–16. These releases have different schemas. The May sheets have no codaNUM2018 field. In the birth CSV all 5,731 values of Coda are zero. The transferable question is whether using the **physical position of a row** instead of its recorded start also groups labels together. The parent result for its original key stands.

### Keep the same rows in each short exchange

Split within each recording at gaps over ten seconds between starts. Reject a whole block for tied starts. Require at least three rows and exactly two different labels. Compare the same rows in start order and source order. Sorting by label would leave only one change per block. Uniform reordering keeps its composition fixed. The last column shows unchanged neighbor pairs, with switches on those pairs in parentheses.

| Date | Blocks | Steps | Clock changes | Row changes | Grouped | Random expected | Shared neighbors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2018-05-20 | 14 | 267 | 185 | 182 | 14 | 135.74 | 194 (141) |
| 2018-05-23 | 9 | 122 | 87 | 78 | 9 | 60.67 | 86 (62) |
| 2023-07-08 | 22 | 239 | 72 | 72 | 22 | 58.85 | 239 (72) |

In May each date gets half the weight. The clock and row fractions were 70.30% and 66.05%, against 50.29% for uniform order and 6.31% for grouping. The deficits on individual dates were 1.12 and 7.38 points. Omitting one file changed the first to −0.85 through +2.08 and the second to +6.25 through +10.00. The birth comparison remained zero on any one-file omission. Neither export meets the parent's five-date criterion. Both meet the narrower 50-step check. Every scored block had two or more label changes in row order.

### Coverage and counterexamples

Of 758 May rows one exceeded 40 clicks. Among the 757 valid rows, 242 lacked binary Focal values. Three later views matched across recorders within the 2 ms rule, two already lacking a binary role. Thus 514 rows entered 49 blocks. Short or uniform blocks removed 102 rows. Of the remaining 23 blocks, ten lost changes, four gained and nine tied. For example, sw140b clip 11's block starting at row 23 went from 12 to nine. In sw140a clip 15 the block starting at row 7 went from seven to nine. A Focal label can combine multiple animals.

The birth recording has 17 segments of one encounter. As [#159](../failed/third-click.md#why-we-withdrew-the-birth-encounter-as-a-listener-test) showed, SegmentWhale can encode a layer of overlapping annotations. It cannot establish a speaker. Ties removed blocks containing 4,385 rows. A further 1,085 failed length or label composition, leaving 261 rows. None of the 22 retained blocks changed order at all.

The exact decimal screen found 202 rows sharing times somewhere in the birth data, none in retained blocks. An additional check using [#183's](../failed/overlap-audit.md) integer-nanosecond clock instead found 312 such rows. Removing affected blocks left 21 blocks with 66/226 changes either way. This sensitivity explains why shared-time counts differ without changing the order comparison.

### Evidence and replay

Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025), S04. Aluma et al. (2026), S05. DSWP, Project CETI and University of Haifa. Pinned worksheet and CSV hashes in experiments/inputs.sha256. No separate data license assumed. No annotations distributed. Use Python 3.14 and xlrd 2.0.2. Set S04 to the directory containing the [27 S04 worksheets](../../SOURCES.md#s04-may-recordings) and BIRTH to [the S05 Haifa CSV](../../SOURCES.md#s05-birth-encounter).

Run from the project root. Both programs verify original source hashes. Add `--cases` to the first command for extra locators. Row numbers count the header as 1.

```sh
python3 -I experiments/export-runs/run.py "$S04" "$BIRTH"
python3 -I experiments/export-runs/check.py "$S04" "$BIRTH"
```

Rational timestamps and a separate block split recovered all 23 blocks in May and 22 at the birth, switch totals, shared neighbors and the 4.2503-point May deficit. OpenAI Codex wrote and ran both implementations. This checks calculations on common inputs. The recordings lie outside the parent's dates but overlap other exploratory work, including the May data used in the follow-up to [#1887](https://github.com/DenisSergeevitch/whales2human/pull/1887). Treat both May dates as potentially a single encounter. No new discovery or change to translation progress.

**Next step.** Obtain another release carrying independently timed starts, the actual catalogue key and a documented binary annotation on at least five new dates.
