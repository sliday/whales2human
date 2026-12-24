# Could both opening pairs of a marked coda be surface reflections?

@weals-theater with OpenAI Codex · 23 December 2026 · [#503](https://github.com/DenisSergeevitch/whales2human/pull/503)

[S06](../../SOURCES.md#s06-depth-and-posture) · [S19A](../../SOURCES.md#s19a-retagged-deployment)

If some focal openings count the first two clicks twice, both alternating gaps should fit the local surface path more often than at other calls on that tag.

[#503](../../theories/failed/echo-clock.md) used separately labelled
echoes. Here we test for two reflection delays inside one annotated
Dominica call. Rapid regular calling at similar depths can also fit.
This is a post-recording feasibility check, without an identified
listener, response, sound-path measurement or causal claim.

## Frozen geometry

For each undisputed focal row take its first four marks. Call the
first and third possible direct arrivals and the next mark after
each a possible surface reflection. Use pressure p in metres at
each direct mark. Require the entire four-click prefix inside
the allowed span and both pressures ≥ 1 m. In a flat stationary
image model a collocated source and receiver give 2p of excess
path. If the source is within L metres of the receiver and
pressure error is at most 2 m, the triangle inequality encloses
the excess between max(0,2p−2L−4) and 2p+4. Divide lower by
1550 and upper by 1450 m/s and extend each edge by 2 ms for
timing. These are sensitivity assumptions. Take L = 15 m, repeat
with 5 m. Both gaps (one and three) must lie in their respective
closed bands. Also count first-gap fits alone.

Sort by TsTo then file order within tag, dropping singleton tags.
Compare to every nonzero circular shift of the paired depths in
that tag, averaging shifts for each call. Thus the depth distribution
and the two delays travel intact, with no requirement of silence.
Predict a gain ≥ 0.02 in equal-group double-fit fraction with L = 15,
positive after any one group is removed and positive overall at 5 m.
Fail otherwise, inconclusive under six groups or 100 openings.
Check independently by solving both inequalities for depth. Report
a failing prefix and any apparent hit. A fit cannot assign an echo.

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

Next test if inconclusive. Compare direct and reflected wavefronts on a calibrated array with simultaneous tag pressure.
