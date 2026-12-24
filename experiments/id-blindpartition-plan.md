# Can eight unordered marks recover two worksheet tracks without seeds?

[#2161](https://github.com/DenisSergeevitch/whales2human/pull/2161)
supplied grouped early and late doublets. [#1472](id-bootstrap.md)
and [#1561](id-stitch.md) used ordered four- and six-mark patterns.
Here withhold both prefixes and the early/late split, giving only
eight isolated waveform cuts. Known selection and #2161 outcomes.
No eight-mark partition scores seen.

Reproduce #2161 channel one, worksheets, time screens, deduplication
and clipping gates for Remote (93 pairs, 30 order reversals) and
S04 (60 inclusive, 20 unclipped, four unclipped reversals). Preserve
every pair and original reversal stratum. This is retrospective
worksheet agreement on a selected 4+4 mixture. No caller inference.

Shuffle eight cuts per trial (default_rng seed 2161). Enumerate all
35 unordered 4+4 partitions. Minimize summed within-cluster squared
Euclidean distance from each centroid, using unit #2161 spectral
magnitudes alone. No filenames, order, timestamps or labels in the
scorer. Repeat over all 127 nonempty two-way splits (1+7 to 4+4)
without a balance penalty. Record selected sizes. Split exact recovery
credit equally across optima within 1e-10 absolute cost. Also report
mean best-label mark agreement. Verify unchanged results reversing
input order. No fitting.

Controls at both sizes: log RMS only, normalized RMS envelope only,
30 ms earlier spectrum and a timing rule. For timing minimize summed
within-track squared deviations of log adjacent gaps from that track's
mean log gap. Singletons contribute zero. Also report alternating
chronological positions as a 4+4 baseline. Translate all spectral
windows by −1 and +1 ms separately on identical pairs.

Primary excludes clipped cuts. Show inclusive separately. Average exact
recovery within file, then across files within each reversal stratum,
then equally over both strata. Show pooled counts, file and #2161
date/undated group omissions and cases by selected size. Require >=10
reversals over >=4 files per panel, >=75% balanced exact accuracy,
>=60% reversed accuracy, >=5 points balanced advantage over every
primary control, >50% balanced after each file omission and >=50%
balanced with unrestricted sizes. No claim beyond two supplied groups.

## Verification after seeing the primary counts

Reshuffle every eight-mark panel with a separate seed (1472).
Check spectral decisions by direct centroid residuals, using no times
or row IDs until evaluating the selected partition. Also report paired
wins and losses against level separately on reversals and ordinary
cases, plus sensitivity to restricting to the first pair per file.
