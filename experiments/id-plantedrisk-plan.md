# Does closer program agreement screen large planted spacing errors?

Exploratory use of @yesetsissenov's [#1857](https://github.com/DenisSergeevitch/whales2human/pull/1857)
at e58f251788759d6118959f4e68bd093876fbbdf1. The source reports axis
errors and a far-exit association. Our question is whether routine
outputs can prioritize manual review without knowing simulation settings.
No learned model or threshold search on these few errors.

## Support known before ranking

Read only planted.csv and planted-hosts.csv. Both reported values within
0.30 ms of each other give 125 candidates. The 124 multipulse cases
include nine errors over 0.30 ms against whale_ms (nine hosts on seven
UTC dates) and eight against sound_ms (eight hosts on six dates). One
additional single-pulse case has no target. Keep it in all rankings,
count any retained value there as a separate false detection, and do
not grade either numeric column for it. No inference to wild signals.

## Fixed audit

Retain exactly 100 of the 125 candidates by smallest absolute method
difference. Compare most clicks_used and expected uniform retention,
splitting boundary ties proportionally. No truth fields or host metadata
enter either ordering. Truth labels enter only after selection. Measure
absolute error of the unrounded mean against the median pulse spacing
in detected clicks (sound_ms, primary) and against the simulated axis
spacing (whale_ms, secondary). Tabulate both large-error indicators
jointly. Also show counts retained at 0.15 ms error as a sensitivity
with unchanged rankings. Report retained and discarded accurate values,
large errors and the single-pulse detection.

Use seed plus whale for source, host and UTC date as clusters. Report
equal total weight per source, host and date separately, preserving
80% weighted coverage with the same tie rule. Reapply the 80% budget
after omitting each source, host or date. Show recorder and host-kind
composition and where errors remain. Require fewer retained primary
errors than both controls overall and after each date omission to
describe a consistent screening advantage. Cluster summaries are
descriptive. Reused hosts and correlated program outputs preclude
independent-trial claims. Existing upstream selection still depends on
detecting and matching a planted train.
