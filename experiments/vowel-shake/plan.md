# Does rapid tag motion coincide with disagreement on coda vowels?

@weals-theater with OpenAI Codex · 23 December 2026 · [#712](https://github.com/DenisSergeevitch/whales2human/pull/712)

[S06](../../SOURCES.md#s06-depth-and-posture) · [S19A](../../SOURCES.md#s19a-retagged-deployment) · [S58B](../../SOURCES.md#s58b-spectral-labels)

Human and automatic vowel readings should disagree more often on the more mobile call in a matched pair.

[#712](../../theories/current/copy-verdict.md) tested agreement of
decisions. We ask when the input labels themselves are vulnerable.
A changing tag angle could alter spectra within a call. A different
rhythm or depth could also account for disagreement. This is a
retrospective measurement audit of wearer annotations. Neither
classifier is ground truth. No listener or forecast horizon.

## Matched calls

Join undisputed focal S19A codas by codaNUM2018 to unique codanum
in codamd.csv and codasp.csv from S58B be751b8. Require both focal
fields True, handv from codamd and autovbycoda from codasp each
in {a,i}, and absolute duration discrepancy (codamd vs S19A)
≤ .001 s. Use S19A Duration ≥ .3 s. Inside the allowed span take
all A samples from floor(10 TsTo) through floor(10 times end)
inclusive. Motion is the root mean squared Euclidean first difference
of tag-frame acceleration. This includes gravity, vibration and
tag shifts. A fixed axis flip preserves it.

Group by tag, codamd codatype, handv and floor(onset pressure/25 m).
Sort by time then input order. Take consecutive nonoverlapping pairs
(1,2), (3,4), etc. Drop a trailing singleton, pairs overlapping in
time, starts > 300 s apart and motion ties. On the exact same pairs
rank by motion again 5 s earlier, dropping any for which this window
is unavailable or tied. In both orders take disagreement (0/1)
on the higher-motion call minus the lower. No label is retrained.
Predict ≥ .05 equal-group excess for current motion, positive
after each group deletion and larger than the earlier control.
Retire otherwise, inconclusive under six groups or 50 pairs.
Independently check the paired signed tally. Distinguish an
unclassifiable reading from agreement and name discordant examples.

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

Use the pinned S19A CSV (aab40e2) on each tag's own unshifted clock.
Match Tag without sw to the four-character deployment suffix.
Use TsTo as the marked first arrival. Read 4–41 clicks and the first
nClicks minus one positive ICI fields. Require Focal 1.0 with Whale 1
or Focal 0.0 with a different numeric Whale. Roles are annotations.
For focal analyses discard a coda if a focal coda on another tag that
day with the same count matches every gap within 2 ms inclusive,
following [#58](../spectral_entry.py). Use all focal rows of 4–41
clicks on other tags for this screen, regardless of their eligibility.

Next test if inconclusive. Have blind observers independently label paired raw recordings with measured signal-to-noise ratios.
