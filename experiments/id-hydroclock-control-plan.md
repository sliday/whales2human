# Does maximizing over lag itself make June look similar?

After seeing second-file median absolute correlation .399, .395 and
.750 at individual optimal lags and May 09/10 near the −144 search
boundary, keep all linked targets and filtered 10 ms A windows fixed.
For every linked query, search against every linked B neighborhood
from the same file and pair separately, under exactly the same lag
optimization centered at that neighborhood's original nominal offset.
No use of the event's detected B peak for centering. Report median
matched and median off-diagonal maximum |r| and row-wise first ranks
(ties split) for ±144 and ±288 samples. These are selected candidate
lists, separate from the #2151 retrieval experiment. No new links,
thresholds or claims about unlabeled marks. Require June matched
median above its distractor median in both files under both widths.
Check how often the wider search exits the original limits.

Describe Theil–Sen slope within each file on the original search.
Fit slope and median residual intercept on the first file only and
extrapolate that line to the second (+60 s). Report median absolute
lag error versus carrying forward the first file's median and versus
the fixed background fit. These diagnostics cannot distinguish
clock drift from variable propagation, selection or file boundaries.
