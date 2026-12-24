# Which training pairs would merit checking first?

Exploratory consequence ranking after #2208 found that one hypothetical
name exchange changes 3.39% of decisions after refitting. The 37 pairs
and their outcomes have been examined. This is a retrospective policy
comparison with no new test sample. [#1511](id-coincident.md) ordered
two supplied names. Here both queues are invariant to exchanging those
names. They predict potential damage, not the correct ordering or the
chance that an error actually occurred.

## Two fixed training-only queues

Use the 15 #2208 single exclusions, full refit versus unchanged.
Reconstruct eligible intact two-row training components independently
from #2141 edges, #2144 clocks and #1754 features. Freeze choices
before reading any swap outcomes. For M eligible pairs in a fold,
allocate ceil(M/4) reviews, a single quarter-budget rule. Fractionally
split exact cutoff ties as the expectation over uniform tie resolution.

* Structural: descending sum of the two gallery weights. For each
  represented name use 1 / (number of its training dates times number
  of its training components on this pair's date). Each candidate
  component has a single clip per name. Compute counts only after
  excluding the held date and hidden name.
* Acoustic: descending cosine distance of the two #1754 pooled pulse
  profiles (x9–38), omitting timing and the peak-location coordinate.
  Verify both norms are positive. No class prototypes or model scores.
* Uniform review expectation: probability ceil(M/4)/M per pair.

## Outcomes and dependence

Assume one exchange uniformly drawn within each fold and perfect
restoration to the previous label if reviewed. Count new false names
(changed to an issued name different from truth), separately for
missing and enrolled, and lost original hits (including switches).
These outcomes may overlap. Show correct gains and prevented errors
that restoration would also undo, and the resulting false, wrong
and hit counts. Give each exchange weight 1/M for each original query
and mask. Report total harm and the portion caught relative to
uniform review, never pooling harm types. Check component weighting
within status like #2208, omit each query day and each query component,
and drop each potential exchanged block from the outcome sums while
holding selections and denominators fixed to expose concentrated gains.
Report reviewed mass and distinct pairs per fold.

Call a queue consistently better than uniform only if both primary
counts caught (all new false names and lost original hits) exceed
uniform overall and after each query date omission, and under equal
query component weighting. No tuning or choice between queues based
on the result. A review unit is one pair in one hypothetical training
fold. No guarantee that the waveform can resolve an assignment.
