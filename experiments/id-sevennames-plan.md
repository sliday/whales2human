# Can an unordered seven-mark partition receive both catalogue names?

[#1519](id-joint.md) used ordered four-mark windows with ABAB or ABBA
targets. [Its review](id-joint-levels.md) found excessive false naming
conditional on grouping. #2172 transfers two frozen #2167 partition
rules without naming. Here test the full sequence with no candidate
pair supplied, on all seven-mark components including negatives.
The labels, equipment and prior results are familiar. Only #2172's
support and plan were consulted before freezing this test.

## Support before scoring

Use exactly #2172's first valid seven marks per component after its
collision checks and exclusions, with 67 unclipped components on seven
dates. Positive means two crop rows with distinct names (34 on six
dates). The other 33 are negatives, including the three-row mixture
and a pair sharing a label. In forward time 11 positives occur on
Jan 23 without any gallery and six on Feb 1 introduce 5130.
Only 17 have both names in the past, 12 on Feb 3. Report all dates,
including automatic refusals, but treat the forward test as descriptive.

Primary diagnostic holds out each entire day as in #1519, allowing
later dates in the gallery. All 34 positives have both labels elsewhere.
Count 5130's eight cases with just one other reference date separately.
Days and components are reused. Neither broad chronological testing
nor independent validation of physical identity is available.

## Rules and falsification

Keep both frozen #2172 spectral partitions and full gates separately.
Abstain on nonunique best splits. For each accepted group use all its
available marks including a possible singleton. Use #1519's per-mark
441-sample absolute normalized autocorrelation at lags 89–220, first
maximum of the group's mean curve. Gallery per label is the median
#1399 peak of all eligible clips. Minimize summed absolute distances
over all ordered distinct names. Require unique minimum and each
distance <=4.41 samples. Do not retry. No metadata or timing features
enter scoring apart from pulse lag and anchor extraction.

Compare with oracle crop grouping on positives and, as a #1519-style
control, the earliest two marks per predicted group with abstention
if either has fewer than two. Original #1519 aggregate results are
context only, since mark selection and trial units differ. Correct
requires exact partition and both names on their respective groups.
Report attempts, false proposals on negatives, precision across all
issues and recall on positives, by date and on date deletion.

For each positive remove each true name separately and both together
from gallery construction. Count any assignment as false acceptance.
Report single and double masks separately, both per attempt and among
positives reaching naming, separating naturally missing names. Forward
reports also isolate cases with both names in the original gallery.
Use #1519 review gates of >=80% precision, >=20% recall, <=10% false
acceptance conditional on reaching naming under single masks. Also
require <=10% under joint masks, at least ten positive groups reaching
naming and successes on >=3 days for each model in the held-day test.
No pooling across models, cutoff changes or selection of a winner.
