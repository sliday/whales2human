# A recording-time correction recovered cross-array click trains

T-1600 · [Plan](id-twoarrays-plan.md) · [Data and replay](id-twoarrays-replay.md) · [Counts](id-twoarrays-counts.txt)

**The planned test failed.** Using filename times and searching ±2 s
produced zero links in 320 eligible track windows. A later diagnostic
on one pair per date suggested a coarse timing correction. Applying
it to 14 other pairs, **694 of 810** later anchor clicks on linked
tracks matched the chosen track on a different recorder within 10 ms.
That is **694 of 2331** when eligible but unlinked clicks count as
misses. These agreements cannot certify an animal's identity.

## What was measured

Two four-channel bottom landers recorded at BLE during a deployment
overlap. The 20 pairs cover 50 nominal minutes, including dates seen
in earlier studies. Calibration passed for each unit separately
(effective arms 0.4904 and 0.4931 m). The full files produced 97 and
96 inferred SW tracks with 36920 and 37433 marks. No marks or tracks
were shared during extraction. AMAR384 supplies the anchor.

Each 15 s window uses seconds 2–7 to select a track on AMAR705
and lag maximizing matches within 5 ms. At least five anchor marks,
four matches and 70% agreement are required. The selected lag and
track are then fixed for seconds 8–13. Each of nine cyclic controls
shifts the 705 windows in a file pair and repeats selection. These
are correlated controls. Full-file tracks use later information.
This is an offline comparison of mark times.

## Primary failure and clock diagnostic

[Original plan](id-twoarrays-plan.md) at c06fe7441. The 2986 eligible
test clicks had no linked tracks, making conditional accuracy undefined.
Nine controls produced four links and 1/41 linked hits. No aligned
date met the required 20 linked test anchors.

[Timing screen](id-twoarrays-plan.md#timing-audit-after-zero-aligned-links)
at 2788fc953. On the first pair of each day, maximize pooled matches
within 5 ms over ±90 s during the first 60 s on AMAR384. Counts below
are diagnostic maxima over many lags.

| Date in 2019 | Lag, seconds | Hits / anchors | Best hits within ±2 s |
|---|---:|---:|---:|
| Oct 28 | −51.701 |13/43|5|
| Oct 29 | −86.811 |1/80|0|
| Oct 30 | +16.916 |4/32|2|
| Oct 31 | −51.886 |65/354|25|
| Nov 2 | −50.406 |13/24|6|
| Nov 5 | −51.883 |62/197|12|

## Transfer with the same correction on every date

[Freeze](id-twoarrays-plan.md#transfer-the-coarse-lag-to-the-remaining-pairs)
at f09a34aff. Center the search at −51 seconds for all remaining
file pairs, including days with weak screening results. This is a
post-score check on different files from the same dates. It cannot
determine absolute clock error, travel time or animal position.

| Date | Links / eligible | Hits / linked clicks | All eligible clicks | Hits on another track |
|---|---:|---:|---:|---:|
| Oct 28 |2/15|14/15|239|0|
| Oct 29 |3/3|31/31|31|0|
| Oct 30 |32/56|211/249|522|13|
| Oct 31 |27/71|211/240|590|5|
| Nov 2 |10/36|92/116|420|0|
| Nov 5 |18/64|135/159|529|12|
| Total |92/245|694/810|2331|30|

Five dates reached 20 linked clicks. The conditional rate was 85.68%.
The all-anchor rate was 29.77% pooled and 38.24% with equal dates,
partly because Oct 29 contributed only 31 clicks and matched them all.
Controls linked five windows and hit 2/36 linked marks across nine
shifts. Equal-date gain over mean control was 38.24 percentage points,
25.88–44.71 omitting each date. The transfer cleared the thresholds
that the nominal test missed.

**Separation on both clocks.** The lag search can inspect early test
times under another lag. Restricting test anchors to [11.02,13)
kept 255/302 linked hits out of 889 eligible, four supported dates
and 37.09 points over controls (1/18 linked). This also cleared the
thresholds. It does not undo the offline track construction.

**Competing tracks.** With at least two active 705 tracks, 552 marks
matched only the chosen track, 20 only another, 10 both and 88 neither.
Removing collisions where several 384 tracks selected the same 705
track left 483, 17, 9 and 80 respectively. Six repeat selections
occurred on Oct 30. None of the 92 lags was within 5 ms of a search
edge. Median absolute lag change for 46 adjacent same-track pairs
was 1 ms. [Derived timing tables](id-twoarrays-replay.md#timing-audit-without-recordings)
allow replay without the original recordings.

## Limits

Only one overlapping instrument pair and six dates were tested.
Detection may include echoes, other species or shared interference.
A time match alone cannot disambiguate these or show that a track
keeps one individual throughout a recording. The same six dates
informed the timing correction. Check independent dates and require
a competing track before using cross-array matches as additional
evidence for a single-channel assignment.

## Automatic-only dates did not reach minimum support

[Diagnostic plan](id-twoarrays-plan.md#automatic-only-dates) at cfa8a8282
after the timing result. [Selected pairs](id-twoarrays-extra.csv) and
[all counts](id-twoarrays-extra.txt). Six different dates, first and last
qualifying pair per day. Both automatic detectors flagged the hours,
while both analyst presence fields were zero. There is no positive
species validation. The two original arm lengths were used unchanged.

| November 2019 | Links / eligible histories | Hits / linked anchors | All anchors |
|---|---:|---:|---:|
| 1 |3/5|30/45|89|
| 3 |0/0|–|0|
| 4 |0/2|–|14|
| 6 |1/17|5/6|158|
| 10 |0/0|–|0|
| 11 |0/0|–|0|

Nominal timing gave no links. The frozen correction recovered 35/51
linked marks, or 35/261 overall. None of the nine shifted controls
linked. The equal-date gain was 12.29 points across three dates with
anchors but only 1.58 without November 1. Only one date reached 20
linked anchors, short of the required three. Guarded hits were 8/13
of 99 eligible. All four links had competing tracks and no competing
hits. These dates do not independently establish a species-specific
result or confirm the effect at the required support.
