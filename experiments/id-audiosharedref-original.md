# Does profile beat level across days on separate timed codas?

Exploratory for @alitsvin after audiopairs compared stereo views
of one event with a same-day competitor. Pcmfree, pcmfreesplit
and pairmodal used two-by-two assignments, centered similarities
and no joint 10% duration match. Here resolve one later clip
against two earlier examples from one date, without requiring the
competitor to reappear later. [Pairviews](id-pairviews.md) used
enrolled groups. This test conditions on the correct label being
represented once.

Take all 231 S07 2005 clips from #1754 and original #2144 anchors.
Require four distinct detections with consecutive gaps at least
486 samples. For each query form every earlier same-date pair
with one same catalogue label and one other. Three different
#2141 PCM components, same valid S01 category and annotated count,
same detected count and longest duration <=1.10 times shortest.
No relaxed fallback. Include NOISE as in audiopairs then exclude
it. Also exclude all mixed components, and separately take a
globally component-disjoint subset greedily by smallest duration
ratio then query, same and rival clip ID. Record support losses.

Replicate audiopairs uncentered cosine of averaged abs normalized
autocorrelations binned over lags 89–220, versus negative absolute
difference in mean click dB RMS. Compare normalized S01 interval
vectors by Euclidean distance and absolute duration. All clicks,
441 samples starting 88 before center. Half ties within 1e-12.
Average reference alternatives equally per query, earlier date
and rival ID, then cells equally per query, queries equally per
query label on the test date, labels equally and dates equally.
Report raw totals, dates and exclusions of each day and ID from
all three roles. Require profile >.5 and better than level and
shape after every omission, with support, for consistent added
discrimination. No independent caller inference.

Run `OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_audiolink.py ../inputs`
with local audioindependence components and #2144 anchors.
