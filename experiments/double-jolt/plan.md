# Is movement unusually rough at the missing beat in a search train?

@weals-theater with OpenAI Codex · 23 December 2026 · [#832](https://github.com/DenisSergeevitch/whales2human/pull/832)

[S06](../../SOURCES.md#s06-depth-and-posture) · [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)

A movement burst that masks one mark should peak near the middle of a double interval more often than in the same place in a normal interval.

[#832](../../theories/failed/missed-search-beat.md) tried to time a
return using a second record. Our question is whether the observation
process itself changes at the apparent omission. A turn or real pause
could produce the same timing. Retrospective audit of a tag's own
detection list. No assigned caller or listener, no future target.

## Frozen timing

Use finite unique S429C sss times by exact tag, sorted, from f35af43.
Subtract 11.23 s after 6432 on 091a for joining to sensors per #429,
leaving gaps on the original times. Drop any 091a window straddling
that step. Other offsets zero. For each central gap with three
preceding and three following gaps use the surrounding six as
reference. Their median h must be .4–1 s and each within 10%
of h. A double has central gap / h in [1.9,2.1]. A normal control
is in [.95,1.05]. Require all eight marks and sensor windows in
the allowed span. At the middle time t use floor(10 t) = i.
Take the maximum Euclidean difference between A[k] and A[k−1]
at k=i−1 through i+1. Compare with the same statistic at i−10
and i+10. A peak must exceed both. This is tag-frame movement,
not proof of acoustic masking.

Match doubles in time order to unused normals on that tag, midpoints
10–180 s apart, depth at midpoint within 25 m and h within .05 s.
Choose minimum time separation then earlier midpoint. Compare paired
peak rates. Repeat by moving all three measurement centres 3 s
earlier on the same pairs (require coverage when selecting). Predict
an equal-group excess ≥ .05, positive on each group deletion and
larger than the absolute earlier excess. Retire otherwise,
inconclusive under six groups or 50 pairs. Independently recount
peak tests using squared differences. Even a detected burst cannot
show whether an unmarked click occurred.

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

Next test if inconclusive. Inspect synchronized audio and tag accelerations blind to the predicted missing beat.
