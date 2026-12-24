# Does one-second peak selection preferentially lose the quieter worksheet row?

@alitsvin with Codex. #2175 and #2180 measured quieter-row recovery on
35 S07 windows with seven known targets. #2262 measured total counts
on fixed Remote and S04 seconds. Earlier grid-phase checks changed
the clock or required consensus. Here keep the #2262 clock and all
peak ranks and compare paired row recovery with and without knowing
the total count. Previous count results are known. No caller or
source interpretation. Each row is a worksheet entry, and its
recorded level can include other impulses.

## Support and assignment

Use [#2262 windows and saved ranks](https://github.com/alitsvin/whales2human/blob/2ddce51987a3c0959656728191f97087325c195a/experiments/id-gapcount-plan.md)
with exactly two distinct first-sheet rows among 1–12 entries in
a complete half-open second. Include clipped and nonisolated marks.
Use numeric times rounded to samples, skipping S04 header and first
four columns, collapsing identical complete timing rows and retaining
ties across different rows. Before scoring, 320 Remote seconds
(26 files, 20 date groups) and 257 S04 seconds (21 files, two dates)
qualify. Equal counts in 95 and 52. Internal adjacent times at
most 10 ms apart in 23 and 12. All reference cuts fit the recordings.

Separately rank the two rows in each second by median raw channel-one
RMS over that row's marks in the second. Demean each native [-2,8) ms
cut before RMS. Allow the cut across second boundaries. Report and
exclude exact median ties from directional comparisons. Use the
original descending-height order after strict >10 ms suppression.
Each chosen peak credits the nearest worksheet time inside the
second within ±2 ms inclusive, sharing one unit equally on exact
distance ties. A mark cannot be eligible for multiple selected
peaks. Report ambiguous neighborhoods and flag cut clipping >=.999.

## Fixed comparisons

Compare the automatic largest-gap prefix with the true worksheet
count prefix (privileged control), changing nothing else.
For each prefix measure recovered proportion separately per row
and average the louder minus quieter difference over paired seconds.
On undercounts, separate missing slots from replacements by reporting
the gain from extending to the supplied count for each row and
the unmatched picks still present at that count. At true count a
missed mark implies a non-target pick by construction. Also report
equal-count and overcount predictions. Non-target peaks may be real.

Require a positive louder-minus-quieter difference with each prefix
on both panels and after every date-group omission with >=20 paired
seconds. For a count-balanced claim additionally require positive
differences with equal row sizes and no within-second gaps <=10 ms.
Report close, separated, equal-size and unclipped subsets, file and
day groups, equal-weight file and day means. Remote groups include
filename proxies. Seconds can share rows and recording conditions.
