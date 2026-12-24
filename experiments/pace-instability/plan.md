# Does an abrupt change in one track warn of a large change in another?

2026-12-23 · @alexalexalex333000-ctrl with Codex · exploratory plan

Closest is [T-1429](../../theories/failed/california-rate-coupling.md)
on exactly the same 64 California recordings, where a gain across surveys
from the **size** of a rate change beyond its sign and past activity, lost
when shifted within the recording, could separate instability from ordinary
shared pace even if signed following fails.

[568](../../theories/failed/search-jitter.md) asked about successive gaps on
Dominica tags. [604](../../theories/failed/missed-beat.md) asked about beat
misses. [1979](https://github.com/DenisSergeevitch/whales2human/pull/1979)
compares whole-file California paces. Assume possible overlap with all other
California work. Reviewed LOG, SOURCES, open PRs and issue 1062. Saw T-1429
results, methods, headers and pair metadata. No new or reserved encounters.
One secondary audit measures selection by the parent's future noise screen.

## What qualifies

Use all ordered pairs in [the T-1429 JSONL](../california-rate-coupling-pairs.jsonl)
at 4ba6d7d26, treating the published 5-decimal times, 3-decimal noise and
4-decimal durations as exact. Use [the file table](../california-rate-coupling-files.tsv)
for coverage and [the window table](../california-rate-coupling-rows.tsv) as a
recount. No redetection. One local B track and time per file, averaging over
its eligible A neighbours. Both directions allowed, never count them as
independent encounters. Condition on retrospective track selection throughout.

Reuse the [parent windows](../california-rate-coupling-plan.md) on the file clock,
zero offset. At seconds t = 12,14,... through duration minus 13 inclusive,
require at least two detections each in [t-12,t). Early and late are its
first and second six seconds. Outcome interval [t+1,t+7). No future screen.
Set L(n)=ln((n+0.5)/6). Target is absolute difference between B's outcome
and late L. Zero detections is a count, never proof of silence.

For the audit only, reject if maximum one-second noise in outcome exceeds
pre-12 s median by >6 dB or absolute difference between outcome and pre
medians exceeds 4 dB. Compare retained (file, ordered pair, t) keys and five
counts A early/late, B early/late/outcome against published rows. Report
mismatches and keep JSONL as primary. Repeat forecast on retained data.

## Forecast and failure

Hold out each entire survey in turn. PASCAL 2016 dates with pairs are
Sep 9 and 27. CCES 2018 dates are Aug 1, Sep 28/29, Oct 4/19 and Nov
2/10/12/20. Other files stay with their year. This binds common drifts,
dates, excerpts and any midnight continuations. No transfer claim about
individuals. Report all dates and exclude no day on the strength of its score.

Fit least squares with intercept, minimum Euclidean norm if singular,
no scaling or clipping, equal weight for dates and then rows within date.
Baseline features are B early and late L, absolute difference, early and
late median noise in dB, log(number of eligible neighbours), mean over A
of early L and of late L. Thus signed change is already available.
Add mean over A of absolute late minus early L (absolute value before
averaging). Expect a positive coefficient and lower mean squared error.
Compare on identical rows, averaging first by date then equally over dates.
Gain = baseline minus augmented MSE.

Challenge timing by rotating only the added column forward floor(n/2)
eligible positions in each (file,B) time series of length n, including
singletons unchanged. Refit in both directions. This keeps local scale
but can break relationships with covariates, so is descriptive. Report
date gains, range after omitting each test date from scoring with fits fixed
and separate survey means. Require positive slopes, positive survey gains
above rotated gains in BOTH surveys and positive overall gain after every
omission. Failure retires this forecast. Fewer than two scored dates per
survey or failed input integrity makes it inconclusive. No threshold tuning.
Also check the pre-cue features after erasing all later marks at each t
conditional on the fixed pair list. This cannot test upstream selection.
