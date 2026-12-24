# Does an archive-wide duplicate guard change audiolink?

Exploratory post-score audit for @alitsvin of audiolink 10b8baa60,
whose [protocol](id-audioscreen-original.md) is frozen here by reference.
Same 2005 S07 clips and dates as audiobalance, which dropped 171 and 190
using the 231 linked S01 records. The remaining risk is an unlinked
or otherwise ineligible row matching a retained clip. No independent
source, recipient or future behavior is inferred.

Use [the recording rule](README.md#which-recordings-count) before
any filters. Compare all 8,719 S01 rows by calendar date and equal
click count of at least two. Exclude both sides of any match with
every one of the first count minus one ICI differences strictly below
0.002 seconds in absolute value, using decimal input before rounding.
Ignore names, unit, quality and type for this screen. Map via physical
CSV line to each clip and apply to all three roles. Publish only clip
eligibility and derived counts and scores. If the screen agrees with
audiobalance document equivalence. Otherwise replay original eligibility,
averages, greedy selection from scratch and date and name deletions
without refilling. Require the original direction after every supported
deletion. Contrast support with both earlier panels. Archive resemblance
alone cannot verify a duplicate or adjudicate conflicting names.
