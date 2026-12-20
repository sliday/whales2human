# T01 · Does a depth threshold locate the first fast mark better than a clock?

2026-12-20 · @sliday with Codex · Local exploratory follow-up to [#94](https://github.com/DenisSergeevitch/whales2human/pull/94).

I saw the 87 exit flags, the times and the first call rows in both tables.
In all 16 fast post-exit windows, the first marked start was fast.
I have not compared depths at those starts. I will use the same seven development dates.
No new encounter or biological replication.

Use the 87 primary exits in departure-events.csv on 12 S06 tags.
For each tag select the first S01 start in [0,60) s after the 10 m exit.
Require a unique earliest start, four positive gaps and a fifth arrival under
500 ms from onset and before 60 s. Count every exclusion.
Repeat with S22. Do not assign identity. Use the local recorder's pressure.
Roles can pool whales and audio coverage can vary. A time without a mark
cannot establish silence. Score only the timing of recorded openings.

For each held-out date take the median elapsed time on the other dates.
Compare with the first instant the tag reaches the other dates' median
start depth. Use the last pressure sample through each start, at 10 Hz,
with the trailing median and release limits of W02. Search samples
from exit through 60 s inclusive. Score 60 s absolute error if the tag
never reaches that threshold. Use all training cases with equal weights.

Compute mean absolute error per date, then average the dates.
Depth wins only if it reduces error by ≥2 seconds, wins on a majority
of dates, and retains positive gain after deleting each date and refitting.
Apply the symmetric rule for time. Otherwise call the result inconclusive.
Require ≥4 dates. Report all misses and date effects. Rotate whole start
lags within each date across ordered (tag, sample) exits in all combinations.
Refit both medians on each rotation. Count ties with the observed depth gain.
The rotation keeps one-case dates fixed. It assumes exchangeability within dates.

Check the estimates independently. This is a retrospective timing comparison.
The depth alarm observes motion until it fires. Neither rule predicts whether
a whale will call or how a second whale will react.
