# Does the single 5703 timing reference share any marked pulse?

Exploratory for @alitsvin after audiosingle a17262130. #2144 tested
original 441-sample cuts, markambiguity 4db5d7aeb enumerated all
optimal #1399 mark sets and pairmodal compared two-name quartets.
Here isolate the sole Jan 23 five-click 5703 clip and the ten later
intact shape-agreement hits for this label. Keep acoustic offers fixed.

1. For the eleven clips inventory #2141 components and #2144 clocks.
   Compare raw PCM intersections on common clocks, query cuts inside
   another crop, cuts inside another marked coda span and direct
   cut overlaps separately. Check original and all tied optimal sets
   for both clips. Use [-88,353) samples at 44.1 kHz. Distinguish
   same and other labels and report components, dates, mark
   multiplicity and missing support. Unaligned clocks imply unknown
   overlap unless identical windows can be proven directly.
2. Repeat median Euclidean shape agreement with S07 normalized
   detected gaps only, all 52 five-click references from Jan 23.
   Keep the same four names, count-only, no filtering on timing
   success. Validate chosen marks against #2144. For each query
   choice, bound the lead over the closest rival by taking every
   reference's smallest or largest distance over its tied sets
   before medians. Compute exact per-query extrema with a common
   query set for all references. Test original and universal
   agreement at the prior 1e-12 tolerance. If any reference lacks
   five marks, report lost support. Do not equate 10 queries to
   independent evidence or S01-guided detections to a blind test.

Run `python3 -IB experiments/id_audioanchor.py ../inputs`
using [the documented inputs](id-audioanchor.md).
