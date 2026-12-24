# Can one coda type predict another's change in gap ratios between recordings?

T-1882 · @SeiOkami with OpenAI Codex · 2026-12-24 · exploratory registration

[#1882](../../theories/current/file-tempo.md) found that different coda types tend to rank files in the same order by duration within a visit. [#1921](../../theories/current/tempo-weights.md) varied the weighting and [#1924](../../theories/failed/tempo-edges.md) compared positions in unnormalized time. We reuse their S782M encounters to test a separate implication. A single multiplicative pace factor from production or clock rate changes duration while preserving gap ratios. A reproducible change in ratios could instead be shared across types in the same pair of recordings. Changes in marking, selection and caller mix could all produce this result. The caller and recipient are unknown.

## Input and eligibility

Use the [S782M analyzed coda table](../../SOURCES.md#s782m-mediterranean-dialects), Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell (2026), Balearic and Hellenic survey teams, OSF W39RM, CC BY-SA 4.0. Verify SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` before parsing. Use `nclicks=4` and parse `ICI1` through `ICI3` as finite positive decimals in seconds. Require a valid calendar date from integer year, month and day and nonempty `loc`, `grpvar`, `file` and `codatype` codes. Drop every copy of an exact numeric gap vector repeated among eligible rows in the same area and calendar date before retaining `codacontam=clean`. Use all eligible dates in one exploratory sample. Only header, coverage and eligibility were inspected for this test. All recordings were available to prior studies including the alias S28M. No dates are reserved. No source rows or coordinates will be redistributed.

Within each area, calendar date and repertoire, enumerate every unordered pair of files and orient the contrast as lexically later file code minus earlier file code. Retain types with at least two calls in each file. A file pair qualifies with at least two shared types. Use the four annotated clicks, from the first mark to the fourth, with no between-file arrival clock or order assumed. The estimate is a retrospective prediction of another type's file contrast, with no forecast horizon for a live caller or listener.

## Prediction and controls

For each call take the natural log of each gap in seconds and subtract the mean of the three logs. For each file and type take the componentwise medians of the resulting vectors, averaging middle values for even counts. Subtract the earlier-code medians from the later-code medians for each shared type. Hold out each type in turn as the target. Predict its vector of differences using half the componentwise mean contrast across the other shared types in that pair. Compare against the all-zero vector for pure scale and against the sign-reversed donor prediction. Score mean absolute error across coordinates, preserving ties as zero gain. The predicted advantage is lower error than both controls. Average errors across target types per pair, pairs per calendar date and dates equally, keeping any same-day visits and regions in the same date block. Also repeat the aggregation within each region.

A fixed offset at the second click changes the first two gaps in opposite directions. Merging those gaps removes this perturbation. Repeat with that merge and separately with a merge of the last two gaps to remove the third mark. For each deletion keep the original calls, labels and pairs, substitute the two remaining gaps and center their two logs. Report both zero-control gains on these matched cases. Positive gains after both deletions limit a single displaced interior mark as the sole direct explanation with fixed labels. They cannot exclude a shared endpoint error, several displaced marks, mark-dependent labels or recording selection. Recording IDs define the comparison and do not identify whales. The file effects hold survey area fixed, with recording conditions and the mix of callers unresolved.

## Decision and replay

Require at least 16 calendar dates overall and six dates in each region. Use 10,000 paired bootstrap draws of whole dates with replacement, seed 1882 in Python's `random.Random`, starting with dates sorted chronologically. Use sorted draws 250 and 9,750 (one-based). Require a mean zero-control gain of at least 0.005 log-gap units, a strict mean gain against reversal, a zero-control lower bound above zero, and strictly positive zero-control gains in both regions and on every single-date omission. An upper bound below 0.005 rules out that predictive gain in this comparison. Other supported failures are inconclusive. Deletion comparisons are mechanism diagnostics and do not change the primary verdict. Print support, losses, by-date gains, type-and-file pair misses and the omission of the date with the most eligible file pairs (earliest date on ties). Use Python 3.11+ standard library and an independent calculation.

```sh
python3 -I experiments/file-shape-transfer/run.py "$D/S782M/med.csv"
python3 -I experiments/file-shape-transfer/check.py "$D/S782M/med.csv"
```
