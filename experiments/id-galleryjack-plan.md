# Does one earlier gallery date determine a catalogue issue?

Local descriptive test. Historyveto (#2142) counted reference dates.
#2145 required two individual day scores above .80. #2143 changed
the latest date and refit, #2146 froze weights on update, #2179
revisited two-name assignments on seven peaks and #2195 removed
query marks. Here remove each earlier scoring date in turn, leaving
the common fitted pair model unchanged. Gallerysupport already
showed that only February 3 can separate matched-volume accuracy
on these .80 calls. No generalization claim.

Use #2144 component weights and #2198 chronological data, never
training on future dates. Score every 2005 query clip where the
past has at least two labels and a repeated label across days.
Keep the natural schedule separate. Also omit each returning name
in turn, excluding every past PCM component touching that name.
Reproduce all #2198 fixed decisions, including abstentions. Use
the same 40 features, cross-day absolute differences, equal class
and label-pair mass and equal component-pair weighting, training
standardization, C=1 lbfgs logistic fit. Average pair scores over
components per label-day and equally over days. Require a strict
leader scoring at least .80.

Recompute label means without one past day at a time. Never issue
a replacement. Require the same unique winner still at least .80
for every removal. A disappearing winner is a mechanical rejection.
Report separately if the winner survives but the remaining gallery
has fewer than two names (unsupported, veto), then a changed or tied
leader, then threshold loss. Show all deletion reasons and the first
applicable category in this priority order. Compare against keeping
only multi-date winners, and at each veto's own volume against
highest original score and largest original gap. For the incremental
test rank only multi-date winners to the final volume.
Match within each date and mask across all original calls, fractional
credit for equal boundary scores. Show correct, known wrong, hidden
and naturally missing, including per day and dropping each query day
from scoring without refitting. Success requires more hits than gap
without increased absent-name calls across all omissions. Reused
queries and the prior support bound preclude a robust advantage.
