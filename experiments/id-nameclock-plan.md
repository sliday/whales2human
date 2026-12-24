# Does an onset shift preserving each row reproduce alternating quartets?

Exploratory after nameoverlap and interleavepool. Adjacent runs in the
13-peak pool yielded five alternating and no nested components with
both labels available earlier. #1480 filtered Remote peaks, #1519
classified supplied windows, #1382 shifted synthetic mixtures, and
interleavepool permuted slots without retaining within-row intervals.
Here keep the component length and timing of both observed rows.

## Support first

Use #2312 whole-component peaks, clean membership and strictly
earlier support. Restrict to exactly two clips with different labels,
at least two clean anchors each and both earlier references. Repeat
among components with at least two retained clean peaks per row.
Require four or more movable components on at least two dates per
view for descriptive contrasts. Otherwise report only coverage.
Keep even nonoverlapping pairs. Never select by ordering success.

## Conditional randomization

Draw each row start independently uniformly on integer positions
fitting the **entire original marked row** from first to last inside
the component. Keep offsets of its clean marks. For retained peaks
keep actual displacements and require them to fit too. No wrapping,
truncation, redetection or joining across clips. Reject shifts
violating the original strict >441-frame separation among tested
items. Report placement ranges and acceptance. Three views:

* Clean anchors only.
* Retained matched peaks only.
* The same matched peaks with all unmatched top-13 positions held
  fixed as blockers. This is the direct comparison with interleavepool.

Keep blockers in the separation check and in the adjacency scan.
Draw 10,000 accepted placements per component and view using PCG64,
seed 2312 + 10 times component number + view index 0,1,2. Stop
after one million draws per cell. Exclude cells not reaching the
target, enumerate support and report any failure. A movable cell
must show at least two distinct accepted relative starts.

Count components admitting at least one adjacent alternating (ABAB)
or nested (ABBA) quartet in either orientation, no span limit.
A component can contribute to both. Compare observed alternating
minus nested counts with the conditional mean and simulated fraction
at least observed, including ties. Report leave-date and pair summaries.
Also compare clean anchors on the matched subset. No tuning.
No inference of biological identity or interaction. Shifts of
selected crops and fixed blockers are descriptive counterfactuals,
not a generative model for acoustics, clipping or search.

## Before evaluating patterns

The [#2307 plan](https://github.com/maxim-k/whales2human/blob/7a3cff1d02d0a6a7676b1e37178a08625d9962fd/experiments/two-animals-tempo/plan.md)
by @maxim-k asks about between-coda tempo distance on 2014–2016
tags with additional evidence for distinct animals. Here no
between-coda tempo similarity or distinct-animal premise is used.
The outcome is adjacent quartet order on 2005 catalogue clips.
Support passes in all three views on four dates. Component 226
has five clips and is excluded before evaluation.
