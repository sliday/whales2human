# Does worksheet order also suppress changes of label outside the retagged catalogue?

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory transfer audit

[#1886](https://github.com/DenisSergeevitch/whales2human/pull/1886) found a 56.22-point deficit of adjacent Focal changes when sorting by codaNUM2018. No dates are shared with it. If the loss generalizes to export order, physical worksheet indices should also suppress switches in clock-defined blocks. An export written by start time should preserve them. Neither later source has the parent field. [#1459](../../theories/failed/session-trend.md) found missing time information in older keys. We require independent time and order columns or locators in the same release.

### Two exports

Use [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky et al., DSWP and CETI. Take every first sheet of the 27 May cuts in [the manifest](../inputs.sha256). Verify bytes before reading. Exclude sw140b 19, 21 and 26 as overlapping views. Keep a cut separate from all other clocks. Both sw140 tags belong to 20 May 2018, sw143a to 23 May 2018. Keep both dates together for any encounter claim. Never transfer an animal identity. As a further screen discard the later file's row for every pair on different tags that day with equal click count and all corresponding gaps differing by strictly less than 2 ms. Compare all valid rows before filtering binary roles, using file stem order then worksheet row. No within-tag deduplication across cuts is inferred.

For this screen and the analysis read column A as integer click count 2–40, column B as local Focal and all nonblank cells from column E onward as times in seconds since cut start. Require the listed number of finite strictly increasing times. Take decimal representations of numeric cells, with no clock offset or correction. Include only Focal equal to 0 or 1 in the scored sequences. Ignore the single IPI value in column D, which is a series field. Neither a blank label nor a missing mark demonstrates silence.

In [S05](../../SOURCES.md#s05-birth-encounter), Aluma et al., use the Haifa CSV pinned in [inputs](../inputs.sha256). Keep all 17 Recording segments of 8 July 2023 on their own clocks and count them as a single encounter. Require finite start TfS and positive integer SegmentWhale. These numbers reflect local overlap layers [as #159 showed](../../theories/failed/third-click.md#why-we-withdrew-the-birth-encounter-as-a-listener-test). Never interpret them as Focal or caller ID. This is an order control only. Check Coda for positive integer keys unique within each qualifying block and report how often such a key is available. Do not substitute it for the physical row.

### Matched blocks

The main S04 start is the first listed mark. For each source, separately in each file or segment sort eligible rows by start. Cut before a start following a gap greater than 10 seconds. Drop the entire block on any repeated start, then require at least three starts and exactly two distinct labels. The two S05 labels may be any two distinct numbers, with no binary recoding across blocks. For S05 also repeat the calculation after excluding whole otherwise qualifying blocks if any of their rows shares an exact click time with a different row in that segment. For that screen add ICI1 through ICI39 to TfS in sequence, with blanks and NaN treated as zero, preserving internal zeros and taking a set per row. See [#183](../../theories/failed/overlap-audit.md).

Count adjacent label changes in start order and in source row order inside identical blocks. Include as controls a stable grouping by label then time (one switch) and the uniform permutation expectation 2ab/n switches for counts a,b. Count unordered neighbor pairs present in both orders, and how many of those switched. Sum switches within date, divide by summed n−1, then weight dates equally within each source. Report sources separately. Positive deficit means time minus row. Report one-file deletions within each date and date deletions where defined.

The parent required 50 opportunities over five dates, a deficit of at least 0.10 and positive leave-one-date results. The date minimum is impossible here. No direct replication verdict. For a narrower descriptive check with at least 50 steps per source, if either source falls below 0.10, the ten-point loss does not characterize both exports. Also test for individual mixed blocks with two or more switches in export order, impossible under exact label grouping. Otherwise the generalization remains open. A row index is a locator, never a verified clock.

### Custody and replay

The input schemas, related scores and some May waveform measurements were known. Neither comparison below has been fitted or tuned on these outcomes. These dates are outside the parent's 2014–16 sample. They have been used elsewhere, including work on May clicks, and overlap other transfer checks including [#1887](https://github.com/DenisSergeevitch/whales2human/pull/1887) on S04. They are neither a blinded sample nor evidence independent of those other checks. [Issue #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) describes missing synchronized observations. Treat the task as retrospective measurement validation. No claim of caller identity, hearing, behavior or translation.

Run from the project root with external input locations. Report contributing dates, losses and sensitivity to removing a date where defined. A second implementation will recount the decisive contrasts. Preserve failures and abstain where evidence is missing.

```sh
python3 -I experiments/export-runs/run.py "$S04" "$BIRTH"
python3 -I experiments/export-runs/check.py "$S04" "$BIRTH"
```
