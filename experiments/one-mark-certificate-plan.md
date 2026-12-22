# Can a five-millisecond mark error change a catalogue decision?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory before scoring

[#847](https://github.com/DenisSergeevitch/whales2human/pull/847)
tried to locate an injected timing error. Ask a separate question about
when to trust a classification after recording the whole coda. Does
keeping predictions that cannot change under any one internal click
shift up to 5 ms give better agreement with the supplied label than
keeping the same number by the ordinary distance gap to the runner-up?
The closest rival might be impossible to reach by moving one click.
A stable decision can also be wrong. Five milliseconds is a stress
test, with no claim about actual error, hearing or behavior.

Reuse [S02 v2](../SOURCES.md#s02-pacific-codas) and [S782M](../SOURCES.md#s782m-mediterranean-dialects)
from Hersh et al. and the Pacific, Hellenic and Balearic teams,
separately. The rows, raw classification performance and supported
lengths are familiar from [#1221](https://github.com/DenisSergeevitch/whales2human/pull/1221).
There is no independent new sample. Check SHA-256. As there, use four
to six clicks, positive gaps, complete dates agreeing with year, known
area and supplied form, known clan in S02 and all units and both flags
in S782M. Within each date and length drop later file rows strictly
within 2 ms on every interval of an earlier retained row. Repeat
keeping copies. Use entire dates through 1999 in S02 and through
2009 in S782M for training. Print dates. Test all later years.

Use the training mean gap vector of each form with five calls on two
or more training dates. Require three admitted forms per length.
Restrict scoring to later calls with an admitted label, all intervals
strictly above 5 ms and a unique nearest mean in squared Euclidean
distance. Exclude unsupported labels only for retrospective scoring.
Keep a decision only if the same mean remains uniquely closest for
every shift in the closed range −5 to +5 ms of any one internal mark.
Moving one mark lengthens one gap and shortens its neighbor. Each
distance difference is affine in that shift. Check the threshold
analytically against every rival and independently by reclassifying
at both endpoints for every interior mark.

Within test date and length give each control as many selections as
the stable rule. Keep the largest runner-up minus winner **squared**
distance gaps, with expected credit on boundary ties. Compare also
to the exact expected accuracy of random selection at that volume.
As a stress check evaluate one randomly chosen interior mark and
random sign at 5 ms, averaging all choices, to see what a single
trial would miss. Report the false reassurance rate among decisions
surviving that trial. Repeat the control matching within supplied
type as a retrospective diagnostic of type composition.

Pool correct counts over selected calls within a date, then average
dates equally. Show full coverage and disagreements. Require at least
ten test dates with selections and twenty stable calls displaced by
the margin control in each archive. Below that, mark the comparison
inconclusive. Predict at least one percentage point gain over both
controls in each archive and a positive difference after removing
each test year and when matching the supplied type. Any adequately
supported failure retires this filter as a way to improve label
recovery. Give examples and an independent calculation. Catalogue
labels may use timing themselves. No caller or recipient is inferred.
