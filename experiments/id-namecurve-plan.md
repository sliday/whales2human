# Does an unbinned autocorrelation profile resolve two-mark order ties?

Local exploratory extension. #1399 and #1511 combined binned profiles
and timing in classifiers. #1430 interpolated a single peak, pooledlag
used multiple cross-date features, and the robustcurve checks changed
the aggregation of verifier profiles. #2173 and rolecontrol used
peak lags. Here test direct distance between full normalized curves
with two marks per supplied group, past-only gallery components and
both names given. The 14 strict lag successes and six ties in #2296,
and one new reversal with #2298 local shifts, are already known.

## Frozen comparison

Keep all 20 nameref queries and the same two centers per group.
Repeat at the 80 local namecenter positions in the same contributing
clips. Require complete cuts and reproduce the scalar lags and
outcomes for both versions. Use demeaned 441-frame [-88,353) cuts.
Take absolute autocorrelation divided by zero lag at every integer
lag 89..220 inclusive. Arithmetic mean across marks within query
group and within each earlier gallery clip. Exclude all clips with
any repeated #2144 anchor window from the gallery. Use only earlier
calendar dates. Keep the original scalar first maximum with median
within name and component then median across components. For the
curve average each coordinate within name and component, then across
components giving each component equal weight. No query-dependent
selection, smoothing, alignment, refitting or profile rescaling.

Use one distance, mean squared difference over the 132 coordinates.
Sum the two distances in each possible order, prefer smaller with
absolute cost ties <=1e-12 and half credit on ties. Compare with
the original absolute scalar distance rule. Count correct and
incorrect tie resolutions and changes of every strict lag decision.
Report credit per second and per component, each date and omission,
5560/5561 and the other pairs separately. Require more correct than
incorrect tie resolutions and no replacement of a strict success
by a strict reversal at both center choices to motivate further
work. Both center choices reuse the same dependent clips. No caller
validation or unrestricted naming claim.
