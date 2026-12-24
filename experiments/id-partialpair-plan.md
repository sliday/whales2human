# Can an overlapping track veto an incorrect name on its partner?

Exploratory follow-up to [#1511](id-coincident.md), which ordered
two supplied IDs and tried naming both together when one was missing.
[#1519](id-joint.md) required a joint assignment. Here issue either,
both or neither independently, with a same-reference comparison
as a veto. The supplied tracks, timing and selection already use
catalog information. At crop completion predict catalog agreement,
no listener, behavior or independent source attribution.

Reuse the 24 #1511 S01/S07 same-type pairs (six dates, different names,
positive overlap of matched spans). Use [its selection](id_coincident.py)
including unique shifts, exact full intersection at least 2205 samples,
deletion from both tracks of matched anchors within 441 samples
inclusive of an opposite anchor, at least four survivors per track,
ascending clip IDs without reuse. Recompute each track's lag using
[#1399](id-pulse.md) mean normalized absolute AC on 441 samples
starting 88 before each retained mark, earliest maximum at integer
lags 89–220. Verify disjoint feature windows and no repeated target
clips. Use full-clip lag medians (retain half samples) per name
on all other dates. For dependence sensitivity retain only the first
pair in each [#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144)
clock component and use the median of component medians within each
reference name. Check surviving marks against all other windows and
report any cross-pair or cross-day duplication.

## Fixed decision and controls

For each date enumerate all ten three-name subsets of the five
reference labels. Predict without supplying true identities or how
many tracks are known. Classify availability only after prediction.
Each pair appears six times with exactly one known, three times
with two and once with neither. Count these as repeated masks.
Each track proposes the unique nearest name within 4.41 samples
inclusive. No runner-up. Issue it only when the other track is
strictly farther from that same name. Tied distances veto. Compare
with keeping exactly the same number of original proposals within
each date and roster based solely on smallest absolute distance.
Randomize uniformly over boundary ties without replacement, using
exact expected counts. Show a second comparator prioritizing larger
runner-up margin, then smaller distance. Quotas are retrospective.

Primary success on one-known trials requires exactly one issue,
correctly naming the enrolled track with no issue on the absent track.
Compare the fraction per date then average dates equally. Require
at least 12 distinct pairs across four dates, at least five percentage
points gain over distance, positive after each date deletion and
positive against margin and on the component sensitivity. Report
correct, wrong, withheld, absent names issued, exact outcomes for
all three availability counts, including both absent withheld.
Require <=10% of absent tracks named in the one-known and neither
strata. Report all-date and per-date counts. Repeat chronologically
on earlier dates only with all available names, no artificial masks,
skipping days without two training names. Treat small or single-day
support descriptively. No tuned thresholds or extrapolation.

## Collision control before scoring

Also resolve a same-name conflict between two original proposals by
keeping only the closer track (discard both if tied), then take the
same date-roster count as the veto by absolute distance. This removes
an automatic advantage over an independent rule that can name both
tracks identically. Use uniform boundary tie subsets as above. Treat
any gain erased here as consistent with simple conflict resolution.
