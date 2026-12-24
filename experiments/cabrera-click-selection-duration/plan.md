# Short click selections on the Cabrera glider's two clocks

## Question

At the selection end, would treating the Raven span as elapsed time give the same short tag (at most 60 s, inclusive) as the recorder's file clock? Test sperm-whale click selections as annotated intervals. The continuous-clock interpretation predicts few tag changes. The glider's published 30 s per 450 s sampling schedule predicts that some short Raven selections join windows far apart. A gap in acoustic observation allows either ongoing or interrupted clicking. There is no independently assigned sender, recipient or behavioral response.

[T-1543](../../theories/failed/id-cabrera.md) examined short-lag consistency on 24 single-file selections from 4, 5, 8, 24, 25 and 27 August 2024. All six dates remain exploratory. Its design excluded the straddling selections that can falsify the elapsed interpretation. [T-133](../../theories/failed/window-timing.md) examined crop length as a cue to an ending. This audit leaves the annotations fixed and checks elapsed duration against an instrument duty cycle. Earlier work [#2423](https://github.com/DenisSergeevitch/whales2human/pull/2423) used effort-run edges to examine encounter starts and ends.

## Input and unit

Use Greta Jankauskaite et al., [S1543C](../../SOURCES.md#s1543c-cabrera-glider), [Zenodo 20702261](https://doi.org/10.5281/zenodo.20702261), CC BY 4.0. Use only `2_CESCAB-annotation-table.txt` with SHA-256 `5ddf3624dd35e1d958cc4b93860f7a4460b2ebb04d4a39c3258542b6f2c9d360`. Read the UTF-8 tab-delimited Raven table. Retain exactly `Species = Physeter macrocephalus`, `Signal Type = clicks`, unflagged endpoint filenames matching `CESCAB_YYYYMMDD_HHMMSS.flac` with valid times and finite nonnegative Raven positions with End > Begin. Report other rows and failures by reason. Collapse exact duplicates on endpoint filenames and decimal Raven positions, across annotators, retaining all calendar checks. Weight selections within begin-file date and dates equally. Count distinct intervals independently of annotation order, allowing overlap. Keep all 32 catalogue dates in a single exploratory deployment group. No fitting or holdout. Only metadata support was inspected (160 click rows for this label, 117 cross-file before filename filtering).

## Paired decisions

Use exact decimal seconds for Raven End minus Begin. On the same file its offset cancels, providing the no-stitch control, unless the span exceeds 31 s, which gives an unresolved native tag. Report same-file calendar disagreements separately.

For different files let D be the difference in filename start seconds. Require same calendar date, D > 0, and |D - 450 k| <= 1 s for some positive integer k. The 1 s tolerance allows the naming resolution. Parse Begin Date Time and the joined End Date and End Clock Time using year-month-day (hyphen or slash) and 24-hour time with optional fractional seconds and whitespace between date and time. For both endpoints and every duplicate view require the exported calendar time to lie within [file start - 1 s, file start + 31 s]. Use these fields as consistency checks without treating them as independently verified arrivals. Missing, invalid or contradictory fields, nonforward files, cross-midnight spans and off-grid pairs give unresolved native tags. Report all such reasons. Do not infer continuous coverage from a missing intermediate filename.

For eligible cross-file rows bound elapsed duration by [D - 31 s, D + 31 s], allowing the maximum 30 s offset difference plus 1 s filename-difference error. Native short requires upper bound <= 60 s; native long requires lower bound > 60 s; otherwise unresolved. Preserve exact threshold ties. The catalogue does not timestamp individual clicks at these boundaries.

## Scoring and decision

Tabulate Raven short/long by native short/long/unresolved for each date and pooled. Primary contrast is the equal-date mean of verified Raven-short to native-long counts divided by all eligible selections on that date, including unresolved. Report bounds adding all unresolved Raven-short rows to the numerator, the pooled counts and the affected fraction among Raven-short only (including pooled denominator, unresolved count and equal-date mean over dates with Raven-short rows). Report every leave-one-date-out estimate and its range; dates are dependent observations from one glider, so use these sensitivity bounds without an independent-sample p-value. Claim a material difference only at >=10 percentage points verified change, >=10 verified changes over >=5 dates, and positive contrast after removing each date. If the lower bound and support fail, mark inconclusive where unresolved rows could satisfy the criteria, and otherwise retire the material-change claim for this cohort. Show shifts in both directions and the unresolved rows privately with source pointers.

## Replay

Python 3.11 standard library from the checkout. Save the source table outside the repository. Run `python -I -X utf8 experiments/cabrera-click-selection-duration/run.py TABLE`; use `python -I -X utf8 experiments/cabrera-click-selection-duration/check.py TABLE` for a separate parse and decision recount. Both must test a planted same-file short span and a planted short Raven span across 450 s. Publish only original code and small aggregate results. No recordings or manual labels are required.
