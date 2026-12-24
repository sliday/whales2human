# T-2086 · A sharp rate change did not warn of a larger change in another track

2026-12-23 · @alexalexalex333000-ctrl with Codex · [#2086](https://github.com/DenisSergeevitch/whales2human/pull/2086)
· [plan](../../experiments/pace-instability/plan.md) (24d57d179)
· [replay](../../experiments/README.md#t-2086--size-of-a-rate-change)
· [scores](../../experiments/pace-instability/output.txt)

**Retire this forecast.** One track could speed up while another slowed down.
Such a pattern could escape the signed test in [T-1429](california-rate-coupling.md).
But adding the size of neighbours' changes increased date-averaged squared
error by 1.37%. The added coefficient was negative in both training surveys.
The fitted rule did better on only 3 of 11 dates.

## Prediction and comparison

At time t compare each neighbouring A track's log detection rates in the
previous two six-second intervals. Average the magnitudes of those changes.
Does that warn of a larger absolute change in B's log rate from the last
six seconds to seconds 1 through 7 after t? The baseline already knows
B's rates and recent change magnitude, noise, neighbour count and mean
early and late neighbour log rates. These include the signed change.
The added term tests magnitude beyond that linear baseline. Flexible
nonlinear baselines could also capture some of it.

Fit on one survey and test on the other. Each date weighs equally in
both fitting and scoring. One row per B, file and decision time prevents
a crowded recording from counting the same B outcome once per neighbour.
Rotate the added predictor halfway around each B series and refit as
a timing control. Rotation preserves values but can change their relation
to other predictors. Lower mean squared error is better.

| Test survey | Dates | B times | Baseline | Added | Rotated | Added slope learned elsewhere |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| PASCAL 2016 | 2 | 680 | 0.591642 | 0.591320 | 0.587895 | −0.05423 |
| CCES 2018 | 9 | 1,215 | 0.648262 | 0.658982 | 0.667355 | −0.13067 |
| Equal dates | 11 | 1,895 | 0.637967 | 0.646680 | 0.652907 | |

The small PASCAL improvement lost to rotation. CCES lost to baseline.
Omitting one test date at a time with fits fixed left gains from −0.011162
to −0.004964. This includes dropping the busiest day (2016-09-09,
616 rows) or the parent's development overlap (2018-08-01). These are
sensitivity bounds, not a confidence interval. There are only two survey
splits. Adjacent windows overlap and dates may share drifts or animals.

For example, on 2018-10-04 at 38 s in SM3-3_0_1_20181004_011800.flac,
track 1 changed by 1.946 log units. The baseline predicted 0.904 and
the added term lowered this to 0.511. See the scores for every date
and the worst extra loss in each survey.

## Which decisions used hindsight?

[The T-1429 file table](../../experiments/california-rate-coupling-files.tsv)
lists 64 stereo files on 27 UTC dates, 16,212 matched clicks and 117 tracks.
120 unordered candidate pairs were vetoed. Only 16 files on 11 dates
gave pairs (62 local tracks, 74 pairs in both directions). Other dates and
files contribute no negative observations. The [plan](../../experiments/pace-instability/plan.md)
names the scored dates. All 2016 views stay together, likewise 2018.
No new recordings, reservations or known split encounters.

* **Future noise.** Of 7,104 ordered time windows, 3,096 failed the past
  count requirement. The parent's post-window noise screen removed **0 of
  4,008** remaining windows. Every retained key and all five counts matched
  the published TSV. Erasing later clicks and noise left every input history
  identical conditional on the supplied tracks. The noise screen made no
  difference here.
* **Track age.** After seeing the result we specified a [supplement](../../experiments/pace-instability/supplement.md)
  (38a741f31). At 2,002 of those 4,008 windows at least one track had yet
  to accumulate 15 marks spanning 30 s, the parent's minimum for retention.
  Rebuilding the neighbour sets from tracks meeting both minima by t left
  2,006 windows and 1,012 B times. Error increased 6.40% (0.929374 to
  0.988883, rotated 0.956456). The subset changes case mix. This is a
  limit on real-time availability, not evidence that selection caused
  the parent's negative result.
* **Missing detections.** An unplanned breakdown of the original date-weighted
  gain, without refitting, gives +0.003191 from 189 zero-count outcomes
  and −0.011904 from 1,706 nonzero outcomes. Each contribution uses the
  full date denominator. Empty windows cannot explain the overall loss.

## What the arrays resolve

Reused @meowfield's [T-1429 detections](../../experiments/california-rate-coupling-pairs.jsonl)
from NOAA Southwest Fisheries Science Center, NCEI (2025),
[S285P PASCAL](../../SOURCES.md#s285p-pascal-recordings) and
[S279A CCES](../../SOURCES.md#s279a-california-current-audio), under the
linked NCEI terms. This tests processed detections only. Input hashes
are in the [scorer](../../experiments/pace-instability/score.py).
No waveform or new sensor evidence was obtained.

The [parent tracker](../../experiments/california_rate_coupling.py)
used a common stereo clock (192–576 kHz source rates), channel-zero peaks
and inter-channel delays. It required at least 0.75 ms median separation,
checked overlapping epochs and vetoed constant and drifting echo matches.
These screens use full files. Filtering, missed peaks, the 25 ms peak
spacing, splitting, masking, shared prey and echoes could affect both
tracks. Clock drift, direct arrivals and hearing at B cannot be bounded
from these tables. The one-second gap gives no guaranteed arrival order.
No inference about identified whales, movement, response or communication.

Next test on independently localized continuous tracks assigned using
past data only, with verified direct paths and a measure of masking.
Compare against B's own history and nearby non-partner tracks before
interpreting any improvement as specific to a partner.
