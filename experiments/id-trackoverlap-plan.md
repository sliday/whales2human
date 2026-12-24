# Do directional train spans track minutes with separate depth tracks?

Exploratory cross-method comparison on shared recordings. #1857 points
to 152 files in #1522, but exact filename joins find zero overlaps
with [season-minutes](adeon/season-minutes.csv). The 152 are actually
the exploratory [first-minutes](adeon/first-minutes.csv) panel of
[#1257](../discoveries/shared-depth.md), 1,176 bins on 15 BLE3 days
in nine encounters. [Vertical minutes](adeon/vertical-minutes.csv)
add 42 BLE4/SAV4 files on nine station-days in eight encounters.
Analyze this later panel separately. No independent ground truth.
#1857 tested synthetic fragmentation, #1257 depth correlations,
#2222 dominant pulse intervals versus track counts. This compares
within-file changes and duplicate screens across two trackers.

## Frozen definitions

Match recording basenames and verify station, date, duration and
distinct keys. Use all indexed 60 s bins from zero, including empty
bins as zero reported depths. Exclude files without any reported depth
because the minute table omits them. Recordings end 1–4 s before the
nominal end. #1257 requires at least 12 paired clicks spanning at
least 36 s and a passing depth fit. Count distinct valid local IDs.
Primary binary target requires at least one co-present pair in the
corresponding first-pairs or heading-pairs table (file-level direction
and copying screen). Also show raw two-ID occupancy.

#1857 provides first and last click times only. Count echo=no spans
overlapping a bin by at least 36 s, mirroring minimum duration, and
flag two or more. This is potential coverage. Gaps, fragmented tracks,
direction merging and simultaneity within the bin are unresolved.
Keep steady spans even if they have some echo_minutes. Separately
exclude all such spans, add echo=yes spans instead, or include all
untested as well. Report explicit echo_of co-coverage. Never call
differences animal counts, verified duplicates or attribution.

## Comparisons

For each file compare binary agreement to its mean over every nonzero
circular shift of the train sequence. Also show raw count absolute
difference versus the same shifts, confusion counts, ties and files
where each series varies. Include constant files. Show minutes with
zero valid depth rows separately. Check removal of first and last bin
and a same-position control pairing different files on the same station
day and duration (every other eligible file, equally weighted).
Retain only files with alternatives for that matched comparison.

Average files equally within station-day, station-days equally within
encounter and encounters equally. Define encounters within site by
chaining dates <=2 days apart over the full #1857 dates.csv calendar.
Also show pooled bins, equal days, each date and encounter and deletion
of each. Require primary binary excess above zero overall and after
each encounter deletion on both panels and a positive same-position
contrast to claim consistent concordance. Compare changes in positive
flags without a qualifying pair when adding echoes. No test of absolute
accuracy or independence from recording conditions.
