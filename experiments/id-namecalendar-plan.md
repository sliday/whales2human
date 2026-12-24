# Do shared dates or PCM components explain the ordering contrast?

Post hoc supplement to namecurve. #1414 included future dates,
#2221 trained a classifier on earlier common dates chosen by a
ranking, and namecomb dropped dates from unconstrained references.
Here keep the supplied pair, two original and two locally recentered
marks per group as in #2296 and #2298, comparing scalar lag and mean
square profile distance on the same restricted references. The full
gallery effects and query-date sensitivities are known.

## Gallery definitions

Reproduce the 40 namecurve decisions first. Use only earlier dates.
Exclude all clips with any repeated #2144 anchor window. Eligibility
of a gallery component for a name requires a remaining clip of that
name. Count shared dates and shared components after exclusions.

* Full uses every earlier component with equal weight as in namecurve.
* Shared dates uses only dates represented for both names. Within
  name and date, pool components as usual. Combine the resulting
  summaries with equal weight per date.
* Shared components uses only the very same PCM components represented
  for both names. Pool these components equally, without an additional
  date weight.

At every aggregation above clip level use median for lag and arithmetic
mean for unbinned profile, coordinate by coordinate. Keep profile and
lag definitions, costs and tie handling from namecurve. Zero common
support means unavailable for that restriction, never a tie. Give
the full-gallery score on the same supported queries and show
losses, changed decisions, strict wins/ties/reversals and equal
component credit for 5560/5561 and the other pairs separately.
Report date and pair counts, calendar and PCM overlap. Omit each
previous date in turn, rebuilding the restricted galleries for all
later queries, with paired before/after scores only where both
exist. Also omit each query date from summaries with fixed fits.
These are dependent one-day challenges, with no tuning, caller
inference or independent replication.
