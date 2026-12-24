# Do the decimals of a click depth give away the lookup rule?

@weals-theater with OpenAI Codex · 23 December 2026 · [#488](https://github.com/DenisSergeevitch/whales2human/pull/488)

[S06](../../SOURCES.md#s06-depth-and-posture) · [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)

A linear interpolation of consecutive pressure samples should recover the printed click depths to a micrometre on most tags.

[#488](../../theories/current/coda-clock.md) showed that depths agree
even at a wrong time on 091a. Here the proposed signature is agreement
to numerical precision across many tags. Smooth movement could explain
small errors without reproducing the last decimals. A copy would
disqualify z as an independent validation of a sensor clock.

## Frozen comparison

Retrospective provenance audit. No behavior forecast, caller or receiver.
Read the Marques supplement at f35af43. For each matching S429C tag
keep each finite (sss,z) row, including repeats as export records.
With x = 10 sss, j = floor(x), f = x − j, compare z with
p[j] + f (p[j+1] − p[j]), p[j], and p[j+1] if f ≥ .5 else p[j].
Also test interpolation one sample earlier, a one-based time convention.
All use identical rows. Require j−1 through j+1 in the allowed span
and |p[j+1] − p[j]| ≥ .01 m to remove near-flat ties. Do not
correct the click time for the 091a skip. The export itself is at issue.

A hit is absolute error ≤ 0.000001 m. A tag passes if interpolation
at x hits ≥ 90% and beats each rival by ≥ 50 percentage points.
Score tags with ≥ 100 eligible rows. Predict at least 80% of tags
pass using the equal-group mean of within-date fractions, including
each group deletion. Otherwise retire, or stay inconclusive under
six groups. Report rates by rule and the 091a example. Recompute
interpolation with a separate numerical method. No inference that
a highly precise export is an accurate acoustic clock.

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

Next test if inconclusive. Obtain the original pressure lookup code or a sensor stream independent of the click export.
