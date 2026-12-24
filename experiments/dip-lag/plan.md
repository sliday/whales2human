# Do the motion and magnetic channels line up to one sample?

@weals-theater with OpenAI Codex · 23 December 2026 · [#1613](https://github.com/DenisSergeevitch/whales2human/pull/1613)

[S06](../../SOURCES.md#s06-depth-and-posture)

At depth the recorded alignment should preserve magnetic dip better than advancing or delaying the magnetic trace by one sample.

[#1613](../../discoveries/compass-repair.md) recovered dip by fixing
an axis sign. A different fault, even a small lag between sensors,
can distort turning at acoustic onsets without a permanent sign error.
This post-recording calibration tests temporal registration, without
classifying a sound, naming a listener or forecasting a movement.
Dynamic acceleration could violate the fixed-gravity approximation.

## Frozen score

Use tag-frame A and M. Reverse M column zero on 106b, 114b, 119b
per #1613. This choice does not identify which sensor is reversed.
Partition at whole minutes from zero. Keep complete allowed minutes
with every pressure ≥ 100 m and both vector norms strictly positive.
Normalize rows. For central samples 5 through 594 inclusive (zero-based),
form their acceleration dot products with normalized M at lag
0, −1, +1, −5 and +5 samples (positive = later M).
Convert with arcsin in degrees after clipping to [−1,1]. Loss per
minute is median absolute deviation about that lag's own median dip.
This lets every lag have a different field offset. A low loss could
reflect little rotation. Compare ±5 as a coarse positive control.

For each tag with at least ten minutes take the median minute loss
at each lag. Count a win if zero beats *both* one-sample alternatives
strictly. Count the wider comparison the same way. Require ≥ 80%
wins for one sample on equal-group within-date tag fractions and
after every group deletion, with at least as many wins overall
against the wider shift. Fail otherwise, inconclusive under six groups.
Report all lag scores and check the angles using cross products.
A miss alone cannot justify changing sensor timestamps.

## Reused recordings

Exploratory. No fitting on untouched data. Use all 21 ten-Hz views shared
by the [register](../../tools/encounters.csv) and S06. The panel is
2014 April 16 (106a/b), 24 (114a/b), 29 (119a/b), 2015 March 2 (061b),
19 (078a/b/c), 26 (085a), 31 (090a/b), April 1 (091a/b), 7 (097a),
10 (100a/b), 2016 April 12 (103a), 24 (115b), May 12 (133a).
Include only these tags. Each date keeps its other views together,
including S01, S19A and the reanalysed April clocks. Pool March 31
with April 1 and April 7 with April 10 as single groups by averaging
their available date scores. These dates are close enough for repeated
encounters to be plausible. All dates have been examined. We know
the repository results, tag problems and file layout. These scores
have not been calculated here yet.

Use [S06 v2 hashes](../inputs.sha256) and
[#1632's attachment estimates](../behaviour-labels/deployments.csv).
Use only the half-open span from 30 s after on_whale_s to 30 s before
off_whale_s. Exclude windows touching 6432 ± 30 s on 091a and
16346 ± 30 s on 078c, in elapsed file seconds, due to
[skips](../../theories/failed/next-click.md#a-clock-that-is-11-seconds-off).
Take sample zero at zero and floor 10 times seconds for a lookup
unless specified. Require finite inputs. These trims cannot verify
attachment or remove every displacement. No silence or biological
identity is inferred. Average eligible units within date unless a
different rule is specified. Report equal group means and range
after dropping one group, treating neighbouring dates jointly as
above. No tests on independent animals.

Next test if inconclusive. Check the timing and filter delays in the original data logger against independent synchronization pulses.
