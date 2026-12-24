# Does an early and late vote protect against false names?

Exploratory S01/S07 stress test of [#1802](id-tailgate.md) with the
fixed [#2111](https://github.com/DenisSergeevitch/whales2human/pull/2111)
gate. [#1446](id-margin.md) measures competing peak heights,
[#2115](https://github.com/DenisSergeevitch/whales2human/pull/2115)
uses individual click peaks, #1399 checks odd/even lags and #2114
combines timing and pulse classifiers. Here each *part* of a test
coda votes independently against the same whole-coda reference bank.
The votes share channel, recording, and anchors and can agree in error.

Use [#1754](id-pooledlag.md) 2005 only. Enroll 5560, 5561, 5703 and
5727 on Jan 23, test all 153 later clips including 5130. Repeat
dropping each name entirely, counting a masked trial once where the
dropped name equals the query label. Refit and retest after excluding
both sides of exact shared PCM as flagged by #1754. Catalog labels
are proxies. No tuning or extrapolation to new deployments.

At crop end recompute AC lag, AC and cepstral profiles as in #1754
from the first and last floor(n/2) clicks separately, dropping any
middle click. Check disjoint 441-sample windows. As an order control
alternate between the same retained clicks, starting with the first.
For each view and whole clip minimize median #1802 cost per name
(log1p absolute sample lag gap plus two centered cosine distances).
Require a unique minimum in both views matching the whole clip winner.
Apply this veto only to whole-clip decisions within their training
radius (nearest-rank 90th percentile of each member's median cost to
its peers) and ahead by at least .25. No extra cut on view scores.

Compare each veto with keeping exactly as many whole-clip answers
per date and roster, ranked by minimum slack to the two thresholds,
sharing boundary ties equally. This retrospective comparator uses
no labels for selection. Report full roster correct and wrong,
5130 and masked false names by date, masked by omitted name, and
drop each test date. Require at least five fewer masked assignments
than matched slack, positive savings after every date deletion,
at least half the original full roster hits retained, no fewer hits
than matched slack, and positive masked savings on shared-PCM exclusion.
Alternation is diagnostic only. Count clips descriptively, never
infer independent replicates from related masks or shared recordings.

## Extraction detail, 2026-12-23 before scoring

Use the [#1399](id_pulse.py) matched anchors at 44100 Hz. For each,
mean-center 441 samples starting 88 samples before the mark. Use
absolute autocorrelation divided by zero-lag energy and the real
cepstrum ([implementation](id_cepstrum.py), log Fourier magnitude
floored at 1e-6 times maximum, 1024-point transform, inverse real
transform). Silence gives zeros. Average curves over selected clicks
at integer lags 89 through 220. Take earliest maximum AC lag in samples,
and maximum per bin floor(lag × 10000 / 44100) for both curves. Center
each 30-vector before cosine, use zero similarity for flat vectors.
See [#1754](id-pooledlag.md) for inherited join and exclusions. This
tests catalog retrieval only. No listener or future action is scored.
