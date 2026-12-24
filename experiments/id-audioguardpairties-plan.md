# Does ambiguity of historical marks change pair rejection?

Exploratory @alitsvin check after audioguardrejectpair c4e481c8b
issued six correct rosters under the range rule on full history
and seven on unmixed. Audioguardties varied marked triples at
fixed thresholds. Markambiguity b5058e110 enumerated optimal sets.
Here vary only history for a complete gallery and recompute its
medians, assignment and veto together.

Freeze the 13 blind L1 partitions, all ten chosen centers,
scoring targets and 115 screened historical clips. Keep original
cross-label and mixed-component flags. Use all, no-cross and
unmixed panels separately. Reproduce each baseline. For every
historical clip before the last evaluation date consider every
tied detection set in markambiguity. Verify x39 against raw PCM,
using earliest maximum over lags 89–220 of the mean absolute
demeaned autocorrelations divided by zero-lag power per [−88,353)
cut. Collapse equal lags. One choice per clip is reused across
every later query in that panel.

Enumerate attainable component medians per label, then joint
daily median/min/max triples, then all earlier-date histories per
label. Preserve full trajectories across evaluations. Use median
of daily medians as template and envelope of all earlier component
medians as inclusive gate. Require two distinct names minimizing
summed absolute lag deviations, unique ordered assignment and both
lags in range. Include the same 20 single-name removal slots as
a separate check. Use all joint trajectories up to one million
gallery combinations per panel. Above that bound report only
single-clip changes, explicitly identified.

Report date and pair outcomes, possible versus invariant ordered
names, refusals, correct sets, false substitutions and matched
#2144 marks within ±88 samples, full series and both complete.
Report jointly attainable totals without assuming independent
query decisions. No probabilities for alternative histories.
A changed accepted roster or new wrong issue defeats stability.
No inference about source attribution or learning.
