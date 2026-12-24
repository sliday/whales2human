# Does adding another coda improve naming?

After [#1802](https://github.com/DenisSergeevitch/whales2human/pull/1802)
reuse its four frozen Jan 23 names, later S01/S07 clips, costs and
membership ranks. #1204 used labelled bundles. Here the primary link
uses identical PCM alone. Coverage was inspected before this plan.
No new independent recordings or verified sources.

Use lead-runs/chain.py on S07 1–362 and 777–816 separately. At crop end
pair a query with the latest strictly earlier start in its component
whose last click precedes the query's first (0.5 s padding per side).
Require a unique latest start. Also show full disjoint crops and
a permissive earlier start and strictly earlier end allowing overlap.
Compare unique minimum mean per-name cost with current clip alone.
For selective naming retain #1802 adjusted gate on current clip and
require agreement with pooled winner. Mask true name throughout both
decisions. Tabulate hits, errors, abstentions, masked and natural false
calls, label switches and coverage by day and component. No ordering
from filenames. Require ≥30 known pairs on ≥3 dates, ≥10 natural
absences, ≥5 points more known forced accuracy with positive gain
omitting each date, no selective hit loss and fewer masked errors.
Otherwise insufficient support. A repeated channel or different
caller can defeat pooling.

As a diagnostic with privileged grouping, use each later query with
one or two uniformly chosen other clips of same label, day and channel
from distinct PCM components including the target's. Enumerate choices,
average within query then date. Compare same targets, show both 2007
channels separately. No temporal interpretation. This checks whether
even correct grouping would help these scores. Verify against an
independent count of PCM links and reproduce #1802 baseline totals.
