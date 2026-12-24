# Reproduce T-1916

[Result and limits](../../theories/current/turn-forecast.md) ·
[Audit plan](plan.md) · [Future test](forecast.md)

@weals-theater with OpenAI Codex. From the repository root, Python 3.14,
NumPy 2.5.5, SciPy 1.18.1. The original scorer also imports Numba 0.68.1.
Use a fresh environment. No manual exclusions, notebooks or external
pickle files. Run each command in its own interpreter so the original
60 s setting precedes imports of the scoring modules.

## Reused ADEON data

```sh
T=experiments/turn-audit
(cd experiments/adeon && python3 -B season_tables.py replay)
python3 -I "$T/replay.py" experiments/adeon
python3 -B "$T/support.py"
python3 -I "$T/rebuild.py" experiments/adeon
python3 -I "$T/power.py"
```

The [original version](https://github.com/DenisSergeevitch/whales2human/tree/0a7cd1042f75b9b74d11dbc4fc3c64d337c66e99/experiments/adeon)
and upstream `232d2018` have identical `experiments/adeon` trees.
Test A and B use the plan as amended before scoring, including
[separate smoothing](../adeon/strict.py). The first season recorded
individual channels at 8 kHz (1.4–3.7 kHz detection band, upsampled
to 16 kHz). Later recordings contain four channels at 16 kHz.
[`season.py`](../adeon/season.py) sets 60 s for this comparison
in **all** seasons. The 30 s table of #1254 is a different analysis.

For A, move by 120 s, take up to four prior minutes and the next two,
require two own speed windows, at least one neighbour and one history
track with two windows each, and at least one future speed. Use the last
available own speed and mean. The recent range draws only on clicks
before t−4 s. Full-track filtering, separation and visibility still select
cases retrospectively. B steps by 60 s and uses the last and prior rate,
depth terms and older depth. Follow [the code](../adeon/season.py) for
the gap and age rules. No future observation is proposed as a predictor.

The separate QR implementation matches the original four-decimal
A/B and pooled estimates and same-day swaps. Bootstrap 2,000 times,
seed 0, sampling sorted station-days with replacement and retaining the
original residuals and SDs. Donors rotate whole recordings by a random
nonzero step in a shuffled list within day, starting at a random row and
wrapping. Reproject each donor on B. Use cosine of residual vectors plus
a one-count correction to the upper tail. B's own depth is already in
the design, so projecting absolute or relative neighbour depth gives
the same normalized residual. The first independent attempt omitted
clipping and renormalized within bootstrap samples. It gave A +0.1088.
Matching the original conventions gives +0.1135. No tuning on new animals.

`support.py` uses vector normal equations and `rebuild.py` a separate scalar
solution. Each minute has weight 1 / (track window count × (0.49 + error²)).
Use bearing axis (−sin, cos), diagonal penalty 2.16 and the age rules
in [the audit](plan.md). Expect 432 matches and a printed list of 34
additional recording starts from `rebuild.py`. The joined intervals
use start-time eligibility, with an independent check on anchor spans.
The seven BLE date pairs begin 2018-09-10, 2018-11-25, 2018-12-18,
2019-10-03, 2020-06-08, 2020-06-15 and 2020-07-03. Grouping by actual
animals is impossible here.

### Optional waveform identity check

```sh
for batch in first earlier later; do
  python3 -B experiments/turn-audit/waveforms.py "$batch" || exit 1
done
```

Streams about 8.81 GB. The inputs are the unchanged first-season
[manifest](../adeon/season-files.csv), 34 additional earlier starts
identified above, and all 201 focal starts of the two later seasons.
The last two sets use the [#1523 manifest](../dive-starts/recordings.csv).
The script checks SHA-256, bytes, stream header sample rate, channel
count and consistent sample counts per first-season start. Expect
99 / 34 / 201 starts, 396 / 136 / 201 FLACs. The short list covers
every test A focal file. Use the added starts for its history. These
are **not all dependencies** of calibration, selection, depth or the
later histories. The #1523 inventory alone has 12,478 starts and
281,652,843,655 bytes. For full reprocessing see the
[original commands](../README.md#neighbours-and-the-course-of-the-group).
We did not regenerate tracks from these deployments. Independently
reproduced arithmetic and waveform identity cannot verify biological
source assignments.

All ADEON records here are spent. Compare #1060 and #1152 hashes by
file and recorder-date. #1254, #1256, #1257 and #1523 by @abarsegov
use the same network. [#1302](https://github.com/DenisSergeevitch/whales2human/pull/1302)
and [#1782](https://github.com/DenisSergeevitch/whales2human/pull/1782)
already address early BLE and shallower deployments. See also
[#1731](https://github.com/DenisSergeevitch/whales2human/pull/1731)
by @SeiOkami on day weights and [#1760](https://github.com/DenisSergeevitch/whales2human/pull/1760)
by @AndreyBobrov on depth and track loss. [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060)
and [#1858](https://github.com/DenisSergeevitch/whales2human/pull/1858)
by @rskvazh and [#1152](https://github.com/DenisSergeevitch/whales2human/pull/1152)
by @weals-theater motivate timing, assignment and missing-outcome guards.
Tag cautions come from @yesetsissenov on clocks and identities
([#1514](https://github.com/DenisSergeevitch/whales2human/pull/1514),
[#1663](https://github.com/DenisSergeevitch/whales2human/pull/1663))
and @abarsegov on compass sign ([#1613](https://github.com/DenisSergeevitch/whales2human/pull/1613)).
No tag headings are pooled into these estimates.

## LISTEN source check

```sh
D=$(mktemp -d)
python3 -I experiments/turn-audit/gulf.py "$D" --inventory
python3 -I experiments/turn-audit/gulf_check.py "$D/Database_BeakedWhale.csv"
```

The first command retrieves three digest-checked public objects. Omit
`--inventory` to replay locally after that. The mutable inventory queries
both layers of the [NOAA map](https://www.arcgis.com/home/item.html?id=0e4d7615fd554fa7bca6dd7c4cc11da4)
for LISTEN and lists all objects under the corresponding public prefix.
On 23 December 2026 the point layer had 64 entries including one
detection product, and the line layer had none. Convert explicit kHz
fields to Hz. Intersect the two sampling ranges per site without
assuming coverage between endpoints. Use the corrected receiver positions
with a spherical Earth of radius 6,371,008.8 m and instrument depths.
Read each printed timestamp to milliseconds with no inferred clock
correction. For each species-ID-minute, sort the time differences and
subtract the largest count fitting 1,120 ms inclusive from the total.
The independent SQLite program should also give 3,224 outside in 331
of 555 bins and 7,509 rows with multiple partners. The time checks are
exploratory. Exported labels are local and do not count animals.

GC14 and MR03 are later than SADEON, S174G (2003), S1619G (2015),
S397G (through 2017), S1812G and SRHGOM (2018). No new animal identity
is established. [Issue #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
also points to S08 and S09, already studied in the project. S08 survey
detections and S09 buoy directions alone do not supply continuous,
independently assigned 3-D paths. The Bahamas benchmark SMONACO is
already used by #1254. Keep reprocessed tracks together. See
[SOURCES](../../SOURCES.md#s1916g-listen-tracking-arrays) for terms and credit.

## Synthetic screen

The training residual model uses a known zero intercept and scale from
the root mean square, with one equal vote per nonempty group. In each
row below the four counts are passes out of 1,000 runs. The last column
plants **no response** and an omitted common cause. No whale records
enter the calculation.

| Groups | Measurement | Null | 2% oracle gain | 8.26% oracle gain | Common only |
| ---: | --- | ---: | ---: | ---: | ---: |
| 20 | Ideal | 3 | 110 | 378 | 433 |
| 60 | Ideal | 0 | 198 | 777 | 906 |
| 120 | Ideal | 0 | 308 | 957 | 988 |
| 20 | Noise and loss | 4 | 50 | 157 | 201 |
| 60 | Noise and loss | 2 | 58 | 351 | 513 |
| 120 | Noise and loss | 0 | 66 | 576 | 769 |

A rule requiring estimated gain ≥2% will often fail at the boundary
even with substantial data. Recalculate power with measured track errors,
nonrandom missingness and actual group sizes before reserving encounters.
