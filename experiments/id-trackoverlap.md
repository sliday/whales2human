# Only six files per panel let both track flags vary within a recording

T-2239 · @alitsvin with Codex · [Plan 489879e17](id-trackoverlap-plan.md) · [Code](id_trackoverlap.py) · [Checks](id_trackoverlap_check.py) · [Minutes](id-trackoverlap-minutes.csv) · [Dates and encounters](id-trackoverlap-summary.csv) · [Replay](id-trackoverlap-results.txt)

**Agreement beat circular shifts by 0.48 and 0.87 percentage points.**
The planned directional criterion passed, but only 6/152 and 6/42 files
had variation in both binary flags. A directional train span often
covered a minute with no qualifying depth pair. The two methods
cannot independently validate source counts on these tables.

A [post hoc saturation check](id-trackoverlap-saturation.md) limits
the possible excess to 0.75 and 1.96 percentage points at these margins.

## Which files actually overlap?

The [#1857 description](https://github.com/DenisSergeevitch/whales2human/blob/e58f251788759d6118959f4e68bd093876fbbdf1/experiments/adeon-trains/README.md)
points to #1522. Matching exact recording basenames against the
624-file development list found **zero** in
[experiments/adeon/season-minutes.csv](adeon/season-minutes.csv) from
[#1522 merge d2498148f](https://github.com/DenisSergeevitch/whales2human/blob/d2498148f2eaf28292243f18d5033bad544cc47b/experiments/adeon/season-minutes.csv).
This table is byte-identical at repository base 4ba6d7d26.
The 152 overlaps are instead in [#1257](../discoveries/shared-depth.md).
All table tests below refer to these specific versions.

| Local table under experiments/adeon | Separation screen | Files | Minutes | Station-days | Encounters |
|---|---|---:|---:|---:|---:|
| [first-minutes.csv](adeon/first-minutes.csv) | [first-pairs.csv](adeon/first-pairs.csv) | 152 | 1,176 | 15 | 9 |
| [vertical-minutes.csv](adeon/vertical-minutes.csv) | [heading-pairs.csv](adeon/heading-pairs.csv) | 42 | 322 | 9 | 8 |

The first panel is BLE3 and the second BLE4/SAV4. One encounter
contributes 66 files to the first panel. Chain dates up to two days
apart within site over the full #1857 calendar, including intervening
dates. No cross-recorder time alignment is needed for identical files.

## What the flags mean

The [#1857 detector](https://github.com/DenisSergeevitch/whales2human/blob/e58f251788759d6118959f4e68bd093876fbbdf1/experiments/adeon_clicks.py)
and [directional tracker](https://github.com/DenisSergeevitch/whales2human/blob/e58f251788759d6118959f4e68bd093876fbbdf1/experiments/adeon_trains.py)
give first and last click times. Flag two or more echo=no spans each
covering at least 36 seconds in the same 60-second bin. Internal gaps,
specific steady minutes and exact click coincidences cannot be
reconstructed. Fragmentation and merging may both occur.

[The other tracker](adeon/lander.py) uses directions and surface echo
delays on the same four-channel recording. [Depth fits](adeon/vertical.py)
require at least 12 paired clicks spanning 36 seconds, a range within
3.5 km and further fit checks. Count only minutes with a reported depth
for both members of an eligible [separated pair](adeon/heading.py),
with a file-level direction and time-copying screen. [The writer](adeon/vertical_tables.py)
uses zero-based indices. Include empty bins in represented files.
The final bin ends 1–4 seconds beyond the recording. Only recordings
with some reported depth enter. No correspondence of local IDs across
methods is assumed. The shared input and selection mechanisms rule
out treating either flag as ground truth.

## Timing controls

Average within file, equally over files within station-day, over
station-days within encounter, then over encounters. The null averages
every nonzero within-file rotation. Constant files contribute no gain.

| Panel | Agreement | Shifted | Excess | Range dropping one encounter | Mean absolute count difference vs shifted |
|---|---:|---:|---:|---:|---:|
| First | 38.68% | 38.20% | +0.48 pp | +0.19 to +0.53 pp | 2.529 vs 2.550 |
| Vertical | 58.63% | 57.77% | +0.87 pp | +0.42 to +1.09 pp | 1.106 vs 1.133 |

In the first panel four encounters gained and five tied. In the
second three gained, four tied and one lost. Dropping first and last
bins gave +0.47 and +0.92 points. Comparing with the same bin in other
files of the same station-day and duration gave +1.65 and +4.14
points on the 147 and 39 files with alternatives. This second control
also changes recording context. Raw count differences compare spans
against distinct reported depth IDs, regardless of pair eligibility.

## Reflections and partial coverage

| Panel | Both flags | Span only | Depth pair only | Neither | Span flag with zero depths |
|---|---:|---:|---:|---:|---:|
| First | 423 | 685 | 2 | 66 | 302/339 |
| Vertical | 34 | 155 | 2 | 131 | 49/129 |

Removing echo=no trains with any reported echo_minutes removed 19
and six span-only flags without losing a jointly flagged bin. Adding
echo=yes trains to the original spans created 52 and 85 additional
span-only flags and one and two additional joint flags. An echo span
and its named parent each covered at least 36 seconds in 1,134 and 262
bins. This is span co-coverage, with no evidence of exact duplication
in that minute. Including untested spans as well produced 741 and
246 span-only flags. The large raw discrepancies can arise from
different filters even when the underlying sound is identical.

## Replay

Credit @yesetsissenov for #1857, @abarsegov for #1257 and #1522,
UNH and JASCO via [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90)
for [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
Use the committed minute and pair tables plus
[files.csv](https://github.com/DenisSergeevitch/whales2human/blob/e58f251788759d6118959f4e68bd093876fbbdf1/experiments/adeon-trains/files.csv),
[trains.csv](https://github.com/DenisSergeevitch/whales2human/blob/e58f251788759d6118959f4e68bd093876fbbdf1/experiments/adeon-trains/trains.csv)
and [dates.csv](https://github.com/DenisSergeevitch/whales2human/blob/e58f251788759d6118959f4e68bd093876fbbdf1/experiments/adeon-trains/dates.csv)
under ../inputs/trackoverlap. Python 3.11 standard library.
The independent check enumerates rotations and rechecks overlap
durations. In summaries tp, fp, fn and tn are raw flag counts in
the order of the preceding table. No foreign script is needed.

```sh
set -eo pipefail
python3 -IB experiments/id_trackoverlap.py ../inputs/trackoverlap | cmp - experiments/id-trackoverlap-results.txt
python3 -IB experiments/id_trackoverlap_check.py ../inputs/trackoverlap
git diff --exit-code -- 'experiments/id-trackoverlap-*.csv'
```
