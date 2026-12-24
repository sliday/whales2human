# Does removing only the repeated pulse measurements help verification?

Exploratory follow-up to [#2144](https://github.com/DenisSergeevitch/whales2human/pull/2144),
where removing 30 whole clips raised false assignments. [#1511](id-coincident.md)
deleted close anchors only during selected two-name ordering. Here
preserve every clip and all nine normalized timing inputs. Compare
pulse-only removal against deleting an equal number of unrelated
marks inside each feasible clip. No independent truth about caller,
listener or behavior. All nine 2005 dates have been seen.

## Mask and controls

Use the 231 labelled S01/S07 clips, [#1399](id-pulse.md) matched marks,
[#1754](id-pooledlag.md) features x0 to x39. By the end of each recording
day identify nonconstant identical 441-sample PCM windows in multiple
clips that day, by bytes only, ignoring names. Use [−88,353) around
each anchor at 44100 Hz. Drop every such occurrence from pulse features.
Average the remaining mean-centered absolute autocorrelation curves
normalized by zero-lag energy (silence zero) at integer lags 89–220.
Use earliest maximum lag in samples and maximum per bin
floor(lag × 10000 / 44100). Stop on empty retained set or if unmasked
features differ from #1754 by >1e-12. Preserve supplied timing and
matched anchors. This offline test conditions on the full day's crops.

We already know 19 repeated windows. Clips 117 and 147 each lose three
of five anchors. Removing three other marks there is impossible.
Hold the exact removal fixed in these two clips across random controls
and explicitly compare masking just these two versus just the other
28. On the other 28 clips remove the same count from unique marks
uniformly without replacement. Use 99 draws of default_rng(2144),
in ascending clip order choosing from chronological marks, one mask
per draw reused across folds. No tuning to test labels.

## Scores

Use [#2141](https://github.com/DenisSergeevitch/whales2human/pull/2141)
component-weighted 0.80 verifier unchanged on six held days after
removing one eligible name (15 folds) and separately 5560+5561
(six folds). Apply masks to training and query pulse measurements.
Show unmodified, exact, two alone, 28 alone and random controls.
Keep fixed connected blocks. Average within block separately for
missing and known trials, then equally over blocks. Compare false
issue rate, correct coverage and retained precision. Require exact
removal to reduce one-name false rate versus unmodified overall and
after each held-day deletion, <=10% false, >=25% coverage, >=90%
precision and fewer than 5% of random controls at least as good in
both false and coverage. Two-name masks are a diagnostic.

Also replay [#1538 chronological](id-verifier-transfer.md) with its
original equal-clip fit and .80 threshold. Train strictly before the
test day and score every clip at day end from February 1 onwards.
Earlier unsupported dates lack both classes of cross-date pairs.
Report raw false, hits and errors per date, totals and controls.
The only naturally missing name here is 5130 on February 1, so a
chronological pass cannot establish generality. No cross-day pooling
of future marks to construct features.
