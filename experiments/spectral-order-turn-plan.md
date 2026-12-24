# Does the position of a spectral change matter for the other tag's turn?

2026-12-23 · @ormeilu with Codex · exploratory audit of [T-644](../theories/failed/spectral-glide.md).

Closest is [#644](https://github.com/DenisSergeevitch/whales2human/pull/644):
on exactly its four Dominica encounters below, an unusually large
first-to-last contrast should forecast a **smaller** turn by B even
after accounting for how different A's clicks are in any order, and
beat rearrangements of those very clicks if position matters.

The negative slopes and all four outcomes were already public. The
positive-direction forecast failed. Its between-call rotations also
move spectral spread between calls. A noisy or changing beam could
produce large contrasts in almost any arrangement. This test keeps
each call's entire set of spectra, timing, pair and movement fixed.
It tests the two ends against other positions, insensitive to reversal.
No new recordings, reservations or claims of replication. Checked the
[request register](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and open work. [T-803](../theories/current/spectral-rank.md) predicts
a click on May recordings, not a second tag's motion.

## Sample and clocks

Rebuild [T-644](spectral_glide.py) with its [plan](spectral-glide-plan.md)
and original checksums (three CSV digests there, eight S06 files in
[inputs.sha256](inputs.sha256)). Each row below is one held-out group
in turn. Train on all other rows. Apply the same grouping to all
annotations, S01 aliases, sensors and excerpts. Exclude every other
date, partial date or uncertain link. See the [register](../tools/encounters.csv)
and [overlap ledger](../SOURCES.md#which-recordings-overlap).
FORK and TBB can recur across groups.

| Date | X / Y | Y minus X start, ms | Prior use |
| --- | --- | ---: | --- |
| 2014-04-29 | 119a / 119b | −1870161 | development |
| 2015-03-19 | 078a / 078c | −2466838 | development, 078b dispute screen only |
| 2015-03-31 | 090a / 090b | −1449715 | development |
| 2015-04-01 | 091a / 091b | −2000202 | spent F04, exploratory only |

Use [S19A](../SOURCES.md#s19a-retagged-deployment) tag suffix, all REC
values, TsTo and gaps rounded separately to nearest ns (ties even).
Link 4–41 clicks with positive intervals, sum within 1 ms of Duration
on each tag, same count, each corresponding gap within 2 ms and starts
within 1500 ms of the table offset (inclusive). Require exactly one
eligible partner each way, both sums under 5 s. Count once. A is the
wearer credit (Focal 1.0 and Whale 1), B has Focal 0.0 and a nonempty
Whale other than 1. Screen all other tags that date at any time for
the same count and gaps within 2 ms with either wearer indicator,
even without a valid duration. Reject such disputes. Report exclusions
starting from either wearer indicator on X or Y. Flag any other local
mark on either tag whose closed TsTo-to-TsTo+Duration span intersects
that view from TsTo through its final click.

Join codaNUM2018 of A to codanum in [S58B](../SOURCES.md#s58b-spectral-labels)
codamd.csv (True focal, identical nonempty whale Name, Duration within
1 ms of gap sum) and [S182C](../SOURCES.md#s182c-click-spectra)
clickspec.csv (exactly indices 1 through count). Center each click
in kHz by the weighted mean of frequencies in [1000,10000) Hz using
supplied finite nonnegative weights of positive sum. Abstain on gaps
in coverage. Spectra are from A. Labels and reciprocal links are
retrospective. No evidence here separates direct arrivals from echoes,
bounds drift, proves attachment throughout or establishes hearing.
No travel correction or cross-tag transfer of sensor times. No response
order claim. Use [local April coda times](../theories/failed/next-click.md#a-clock-that-is-11-seconds-off).

## Forecast and challenge

At each local last click (start plus gaps) floor to the 10 Hz tick i
from zero in [S06](../SOURCES.md#s06-depth-and-posture) v2. Exclude
ticks from 33440, 31590, 35570, 32455 seconds onward for 119a, 119b,
078a, 090b respectively, otherwise exclude final 300 ticks. Require
finite p, pitch, head on both tags from i−209 through i+50 inclusive.
Use [T-1613](compass-repair/repair.py) repair(d, "mag") on 119b
before measuring motion (reverse first magnetic axis, rotate back
with the tag-to-whale transform, recompute angles). Mirroring the
solution preserves turn size. Repeat with released angles.

Direction is the normalized sum over ten ticks ending at the index
of (cos pitch cos head, cos pitch sin head, sin pitch). Turn at j
is log(1 + angle in degrees between directions at j−50 and j).
Predict B's turn at i+50. Compare repetition of B's turn at i with
context from both tags (p and pitch at i, p change since i−50,
turns at i and i−50, other local marks ending in the preceding
30 s through last click, left open), absolute depth gap, mean center,
count, summed gaps and first gap in seconds on A. Check the original
context and context plus raw contrast on released angles.

G is absolute difference between means of first two and last two
centers. U is mean G across all pairs of disjoint unordered pairs of
indices, counting each partition once. Primary comparison is context
plus U versus the same plus G−U. U is the exact expectation under
random within-call order. Fit ridge regression with penalty 10 on
training-standardized slopes (population SD, omit constants), free
intercept, clip forecasts to [0, log(181)]. Average squared errors
within dates then equally across dates. List every row pair, forecast
and loss with python3 -I experiments/spectral_order_turn.py DATA --rows
(NumPy and SciPy). Report per-date wins and refit dropping each date.

Require the published 150 links or investigate before interpreting.
Retire this forecast unless the added term has negative slopes in
all folds, saves at least 2% over context plus U, beats repetition,
helps on at least three dates and still saves error dropping March 31.
For support also require positive savings excluding overlaps, larger
absolute reduction than predicting earlier movement (shift both tags'
motion and history back 10 s, same call features), and fewer than 50
of 999 rearrangements scoring as well. In T-644 order (A tag then end),
draw one uniform partition per call independently per trial with
NumPy default_rng(644), lexicographic quadruples a<b<c<d then pair
a with b, c or d in order, one vector integers draw with upper bounds
the partition counts. Refit each time. This is a positional benchmark,
not a biological randomization. Failed guards alone mean inconclusive.
Recount partitions and refit independently. No threshold tuning.
