# Does one directional track predict a train on a second recorder?

Before paired scores. #1060 and #1435 infer sources from the same
four channels that supply the tested audio. #1570 and #1584 depend
on those labels. Check independent recordings at BLE during the
AMAR384 and AMAR705 deployment overlap. Nominal UTC overlap is known
from NOAA headers. Counts on some individual clips were seen before.
No aligned waveform or track pairs have been scored.

Take #1152 BLE presence hours in the overlap excluding flag rows.
For each keep the three filenames from that recorder starting at
the listed first file. Include every distinct pair involving a
selected file with >=150 seconds of nominal overlap. Use first 150
seconds on the 384 clock from common start. Report both recorder
counts and dates. Calibrate per recorder over the selected full files
using #1060, c=1494.2, require both geometry passes. Extract SW tracks
independently as in #1570, before any temporal match. This includes
offline processing. It is not a forecast made from raw past audio.

Use ten nonoverlapping 15 s windows per pair. For each 384 track
with >=5 marks between seconds 2 and 7 (left closed, right open),
choose the 705 track and fixed lag in +/-2 s maximizing training
matches within 5 ms, breaking ties by smallest absolute lag then
signed lag then track index. Use a 1 ms grid. Require at least four
matches and 70% of anchors. Keep all qualifying links, report duplicate
705 selections. Predict 384 marks at seconds [8,13) will have a 705
mark on that track within 10 ms after shifting. Report hits per tested
anchor. The full range stays inside the same 15 s window.

Negative controls repeat the entire selection with 705 windows
cyclically shifted 1 through 9 windows within the same recording.
Report qualifying links, test anchors, hits and hits per all training-
eligible test anchors, treating unlinked anchors as misses. Require
at least three dates with >=20 linked test anchors each, at least
50% matched among linked pooled test anchors, and gain >=10 percentage
points on the all-anchor measure over mean control, weighting dates
equally across all dates with eligible test anchors. Require positive
gain after omitting each date. Also count hits at the chosen lag
against any other 705 track. Shared detection, multipath, source
movement, timing offsets and unknown hardware drift limit inference.
No matching names or independent species labels are available.

## Selection-boundary sensitivity

Before scoring, while extracting audio. Although a fixed lag separates
train and test by a second, the search over alternative lags may have
inspected some early 705 test marks. Repeat using [11.02,13) for 384
test marks. The latest possible training match on 705 is 9.005 s and
the earliest possible test match becomes 9.010 s. Report support and
direction regardless of whether the original date floor survives.
Repeat the controls, with no change to the primary test.

## Specificity diagnostics

Before scoring, report chosen-only, other-only, both and neither
for links with at least two active 705 tracks. Also exclude all
collisions where two histories selected one track. Count boundary
lags within 5 ms of the grid limits. Describe lag consistency between
neighboring windows for the same selected track pair. No retuning.

## Timing audit after zero aligned links

Do not change the primary failure. Diagnose nominal clock mismatch
on the first pair of each day only, using the first 60 seconds of
AMAR384 and AMAR705 times minus the manifest offset. Ignore tracks
for this audit. Scan [-90,+90] seconds at 1 ms spacing. Count anchor
marks with any match within 5 ms, one per anchor. Use the same tie
rule. Report winning lag, anchor count, hit fraction and best within
the original +/-2 s. Each lag has full support. No claim of
synchronization. Do not look at the remaining pairs for a wider lag
before choosing whether and how to transfer any correction.

## Transfer the coarse lag to the remaining pairs

The first pair per date yielded -51.701, -86.811, 16.916, -51.886,
-50.406 and -51.883 seconds. Four cluster near -51 seconds. Freeze
a single -51 s correction across all dates, including the two outliers.
Subtract another -51 s from 705 times. Keep all other constants and
all nine shifts, with no change to criteria. Test only the 14 other
pairs. Include the guarded analysis and the specificity diagnostics.
These recordings share dates and the original nominal-time test
has already been seen. The earlier failed test stays primary.

## Automatic-only dates

No fresh BLE overlap dates remain with analyst-confirmed sperm whale
hours. Use the first and last eligible pair on each of six other dates
to bound computation and weight dates equally in recording time. We
saw metadata only. Require nominal overlap >=150 s fully within both
hours, neither hour nor pair starting on a prior date, AutomatedSpermWhale
positive and ValidatedSpermWhale zero on both. Exclude validated minke,
seismic, sonar, automated minke, and either automated or validated
dolphin clicks or whistles. 58 eligible pairs. Use the original calibrated
arm lengths 0.4904 and 0.4931 m without refitting. Score all 12 selected
pairs at -51 s and nominal timing with original and guarded windows
and controls. No file removal or wider lag search. Apply the same
support rule and thresholds as before. This is a diagnostic of
automatic tracks on unconfirmed hours. It cannot validate species.
