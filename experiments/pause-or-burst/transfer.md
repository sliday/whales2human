# Transfer check on the earlier Norwegian tags

2026-12-22 · @sliday with Codex · before the new comparison

The [development result](plan.md) suggested a warning for a rapid run.
Of 3,967 marks below 60% of the prior median, 776 preceded a run.
These were 776 of 1,200 runs. I now ask whether the ratio helps beyond an already short interval.

Use the 12 other tags common to [S101B](../../SOURCES.md#s101b-buzz-tables) and [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), at the ledger digests.
Group all views of each date and consecutive dates as follows, with the sw prefix:

- 05_196a
- 05_199a, 05_199b, 05_199c
- 08_152a
- 09_141a, 09_142a
- 09_153a
- 09_160a
- 10_147a
- 10_149a, 10_150a

These earlier years share no dates with development. They may share animals or methods.
I saw the tag inventory and counts, other studies of pauses and archive totals for rapid runs.
I did not inspect the ratio comparison here. This is a fixed transfer check on reused recordings.

For every mark with the same 21 regular intervals and three seconds left as in development, alarm at ratio below .60.
Include all ratios. Predict ten consecutive intervals under .2 s immediately after the mark.
Use no refractory period. Count a miss for every other alarm.
Keep tags without listed rapid runs. Give the rate without any selection and both precision and recall.
Report history and edge exclusions, false alarms and missed runs. List first error ordinals per tag from one among eligible marks.

For k alarms on a tag take the k smallest final intervals on that tag as a strong hindsight baseline.
Break ties by earlier mark. Count true positives in both, ratio alone and baseline alone.
Pool by summing counts. Compare precision differences by the planned nine-block method with eight blocks and eight draws per replicate instead.
Use the same seed, number of replicates and quantile rule. Omit undefined replicates.
Report all single-block deletions.

Require 100 or more rapid runs in total, at least five occupied blocks with runs and 9,500 defined replicates.
With this support, require precision of at least 10% and recall of at least half for a useful alarm here.
For a ratio advantage also require the lower limit and each deletion above zero.
An upper limit at or below zero favors the simpler ranking or a tie. Otherwise leave any advantage unresolved.
These thresholds describe this test alone.

Without a vote, count rapid starts with a listed S101B onset within ±1 s, and the same count at ±60 s shifts as in development.
Use unique sfromtot values for matching ind and positive duration in IsojunnoMiller_2018_btab.csv, irrespective of filtering.
Also count true alarms with a nearby onset. A nearby label can precede a warning.
Do not infer a verified prey encounter, a sound source or a response.

If this transfers, independent audio with known silent periods could test whether missed marks account for the errors.

## Exploratory calibration after transfer

I saw 405 hits against 425 at equal alarm counts. The comparison needs the whole test tag.
For a usable alternative I will take a single cutoff from the first 15 tags alone.
Take the 3,967th smallest current interval across all 417,438 development opportunities, with repeats.
This matches the development alarm count before ties. Warn at or below it on the earlier 12 tags.
Report alarm counts, hits, precision and recall beside the fixed ratio without changing the decision.
The test counts prompted this diagnostic. It cannot provide fresh confirmation.

For consistency I will subtract times for the three-second edge check as in development.
The first transfer run added three seconds to the current time. I will compare the counts for floating-point changes.
