# Does the size of the tempo change forecast the end of a rise?

24 December 2026 · [T-1955](https://github.com/DenisSergeevitch/whales2human/pull/1955)
· @sotnik000 with OpenAI Codex · exploratory, frozen before this comparison

[Completed result](../../theories/failed/tempo-magnitude.md) · [Replay](../README.md#size-of-the-tempo-change)
· [Frozen revision](https://github.com/sotnik000/whales2human/blob/f73f23c552599260951c6013a373b90f25ab9821/experiments/tilt-or-travel/magnitude-plan.md)

The [eight later rises](../../theories/failed/rise-duration.md) and
[alternate recorders](../../theories/failed/earlier-end.md) already used
absolute gap contrast **in the baseline**. Their outcomes and the errors
of that model are known. Neither compared it with removing contrast.
On the same dates, ask whether the actual magnitude beats both omitting
it and supplying a typical magnitude. Depth and prior movement, average
tempo, opening direction or an encounter-specific coda type could do
just as well. Unlike [T-2096](../../theories/failed/paired-speed-change.md)
on overlapping March and April dates we forecast time remaining at an
outside third mark. Expect lower absolute error with magnitude. Either
slope is allowed, with no choice between two directional forecasts.

## Recordings

Follow the [date rules](../README.md#which-recordings-count). The
[27 S06 files](../frame-qc/files.tsv) cover 14 dates already screened.
The remaining 114a has only one wearer mark series in S01 and S19A.
061a/c, 090c and 115a have no corresponding labels. 078b was already
empty. No new compatible collection identified in the [archive screen](../paired-speed-change-archive.md)
or [requests](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No blind claim. Bind all views, REC and annotations on a date. Exclude
uncertain dates. Use the same [SHA-256 pins](../inputs.sha256) and
[later pins](../recipient-pace.sha256). S01 except S19A on 103a and
both 133 tags. Combine with S06 v2 pressure and pitch. See the [credits](../../SOURCES.md#s06-depth-and-posture).

| Date | Primary | Other test views | Earlier upper bound, file seconds |
|---|---|---|---|
| 2014-04-16 | fit 106a | A 106b | 30625 / 32145 |
| 2014-04-24 | fit 114b | — | 23360 |
| 2014-04-29 | fit 119a | A 119b | 33440 / 31590 |
| 2015-03-02 | fit 061b | — | 26800 |
| 2015-03-19 | fit 078a | B 078c | 35570 / end |
| 2015-03-26 | fit 085a | — | 34230 |
| 2015-03-31 | fit 090a | B 090b | end / 32455 |
| 2015-04-01 | test 091a | B 091b | end |
| 2015-04-07 | test 097a | — | end |
| 2015-04-10 | test 100b | B 100a | end |
| 2016-04-12 | test 103a | — | end |
| 2016-04-24 | test 115b | — | end |
| 2016-05-12 | excluded | A 133a, C 133b | end |
| 2016-05-13 | test 134a | — | end |

Use one tag per date in each separate analysis. Primary fit on seven
earlier dates, test the six later ones together, excluding the motivating
May pair. A and C fit on 114b, 061b, 078a, 085a and 090a only. B fits
on 114b, 061b and 085a only. Never pool. C has all Focal missing and
is an anonymous diagnostic. Also hold out each of the 13 primary dates
in turn, training on the other 12. This recycles development examples.

## Freeze the opportunities

Copy the [original rise](rise-plan.md) and [reverse rules](earlier-plan.md#replay-detail-and-attachment-check--24-december-2026).
Read REC characters 3–6. Start at file zero, native 10 Hz (12.5 on
133b and 134a), no offset or drift correction, including [091a](../../theories/current/coda-clock.md).
Take TsTo then cumulative ICIs, rounding each input to 0.1 microsecond.
Use Whale > 1 as a provisional outside label on the potential recipient's
recorder. On S19A check Focal = 1 iff Whale = 1 except anonymous 133b,
where all series count. Require three clicks with each opening gap
at least 10 ms. Exclude any mark of another series on that tag from
2 ms before first through third inclusive, across all REC. No later
clicks, no upper limit on opening length. Order by third click then
CSV line (header 1). The third click is the forecast time t.

At any u let D(u), P(u) be medians of depth in metres positive down
and pitch in radians on [u−1,u). Active if D(u) > 1 and D(u−2)−D(u)
≥ 0.20. From integer 3 find runs of active seconds. Require first click
at ≥3 s and third at ≥6 s before the earlier of file end and the
table limit. Require activity at both exact times and all integer seconds
from floor(first) through floor(third) inclusive. Require finite history
for the run and predictors. Take the earliest qualifying issue per run
on each tag even if censored. Outcome is seconds until the first later
inactive integer, surface if D ≤ 1 and slowdown otherwise. No ceiling.
Missing follow-up is unscored.

Apply one additional reliability screen after selection to all fits
and tests. Let k be the first active integer and h the integer stop.
Require [min(k−3,t−6,first−3),h] inside the [wear interval](../behaviour-labels/deployments.csv)
(on_whale_s through off_whale_s, samples strictly before h), with no
overlap with any [pressure fault](../pressure-faults/faults.csv)
(start_s through end_s inclusive). For an offset, move the pressure
times throughout. No replacement of discarded forecasts. These are
retrospective data quality checks. Also report the original unscreened
counts and losses, especially on 133b where the last known outcome
extends past the estimated release. These inferred boundaries cannot
establish actual attachment, direct arrivals or a listener.

## Test and attempts to break it

For positive opening gaps a, b seconds define m = |a−b|/(a+b).
This is also the absolute difference of the two rates divided by their
sum. Reversing the gaps leaves m exactly unchanged. Compare the same
two ridge fits with and without m. No signed contrast. With v =
(D(t−2)−D(t))/2, the shared terms are natural log D(t), v,
(D(t−5)−D(t))/5, P(t), P(t)−P(t−2), log(1+t−k), (D(t)−1)/v,
sum of absolute depth changes over five consecutive one-second steps
ending at t, role 1 and outside start counts in the same REC in
[first−10,first), and log(a+b). Standardize with training means and
population SD, constants zero. Fit to seconds, equal rows, squared
error sum plus 10 times squared slope sum, free intercept. Floor at
zero. Compare also projection (D(t)−1)/v and training median.

Average absolute errors by date, then equally across dates with cases.
Gain = error without m minus error with m. For primary and A/B/C report
every prediction and exclusion count, omit each test date without
refitting, and use 2.5/97.5 percentiles (linear interpolation) of all
ordered date resamples of the original date count when at least two
dates score. Show quicker (a>b) and remaining cases and stop types.
With the trained fit fixed substitute the training mean m on every
test rise, then rotate m in time order within each test date, all
combinations of cyclic shifts including identity, keeping other terms
fixed. Singletons cannot move. Also repeat the comparison with the
sign of a−b (−1, 0, +1) available to both fits.

For the primary comparison refit omitting the most populated training
date (earliest on ties), then separately omit 106, 114, 119 and 061
for known unit overlap and evaluate without unidentified 103a. Rebuild
training and test with the pressure clock shifted by −10 s (placebo),
−0.5 and +0.5 s, then separately with a 0.40 m drop. Check whether
brief pauses matter. Keep the primary issues, replace h with the first
later integer at the surface or beginning three consecutive inactive
seconds, refit on these durations and require clean follow-up through
the confirming reading. Never count them as extra rises. Check full
copies on sibling tags retrospectively (same count, every gap within
2 ms, all same-date series in that release). No future matches in fits.

Require primary gain ≥1 s and ≥5%, lower error than both simple
forecasts and the mean substitution, improvement on a majority of dates,
positive after any single date omission, after removing the busiest fit
date, conditional on sign and at both small shifts. Require smaller gain
at −10 s and observed gain above the 95th percentile of rotations with
at most 5% equalling or exceeding it (tolerance 10⁻¹⁰ s). Retire a failed
forecast. Fewer than three scoring dates, ten rises or two dates with
both directions leaves biological interpretation unresolved. The known
eight-case panel cannot establish confirmation. Report all diagnostics
regardless. Check separately by walking backwards from each third mark
and fitting by augmented least squares.

From the repo root, same environment and files as [earlier end](../README.md#earlier-end-of-a-rise).

```bash
python3 -I experiments/tilt-or-travel/magnitude.py S01.csv S06_FOLDER S19A.csv
python3 -I experiments/tilt-or-travel/magnitude_check.py S01.csv S06_FOLDER S19A.csv
```

### Post-score check on earlier examples · 24 December 2026

The primary result was 40.154 to 40.242 s. The quality screen removed
119b line 3508 and 133b line 3827 for pressure flags and 133b line 3886
for crossing the estimated release. The first is the only slowing series
in the old A comparison. Check whether the pressure flags actually change
the earlier interpretation. Keep the primary exclusions and scores fixed.

For each of those two pressure cases only, keep the original issue.
Map start_s and end_s of each intersecting flagged interval to the
nearest native samples (ties to even). Interpolate linearly between
the nearest good samples, first covering just that closed interval and
then also round(fs) samples on each side as in the [repair](../pressure-faults/README.md).
Rebuild the original one-per-rise decisions on each modified trace,
report whether the line still qualifies, and if so the ordinary and
three-inactive-check stops. Show the two-second drop at the original
end. The wider repair can use future data at issue. Use neither repair
for forecasting. A pressure interpolation cannot restore attachment.

Finally print training mean magnitude and test range per panel. All
eight primary forecasts shifted down despite the positive coefficient.
Check whether the primary test magnitudes all lie below that mean.

### Rounded fault time · 24 December 2026

The planned check leaves the 133b stop at 152.74 s but the 8405.0 s
label sits halfway between two native ticks. Rounding ties to even
chose 8404.96 s (sample 105062). The listed 88.4 m depth agrees with
8405.04 s (105063). Keep the original result and repeat both widths
at that second tick before interpreting the repair. No change to the
conservative exclusions.
