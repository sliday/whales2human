# Plan: Bandwise stability of stereo ending profiles

## Question

Is the #1968 ending-profile lag signal stable across frequency bands? A broadband arrival-time change predicts similar opening-to-ending lag shifts in both bands. Frequency-selective channel response, interference or weak endpoint clicks predict band sensitivity. Real multipath can also cause disagreement, so this cannot establish a hardware cause or caller identity.

Closest: [#1968](https://github.com/DenisSergeevitch/whales2human/pull/1968) tested 111 codas in five 30-second clusters from one sw061b day; equal-cluster profile error improved 1.21% with delay and 3.39% with level against the single-opening baseline. Delay missed its 5% gate, lost to level on both channels, and omitting one cluster reversed the delay gain. [#914](https://github.com/DenisSergeevitch/whales2human/pull/914) found a 0.59 µs 95th percentile for same-coda split-half delay differences, but did not test bandwise endpoint stability. [#1453](https://github.com/DenisSergeevitch/whales2human/pull/1453) compared whole-band lag with level/timing. [#1881](https://github.com/DenisSergeevitch/whales2human/pull/1881) found prior-delay energy changes under 0.30 dB on 128 transients, not coda lag stability. Click-bend checked crop/sample-address agreement, not TDOA.

## Data and unit

Use the 219 pinned S07 WAVs 1204–1422 and their SHA-256s in `experiments/stereo-caller-label.sha256` (manifest hash `1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383`). Clip 1390 has no S19A row and is not scored. Join 218 S19A rows to clips in first-appearance `REC`, numeric `Whale`, then row order, skipping 1390. S19A input hash: `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. S07 is WhAM/DSWP `a2e5d6dd02fc60343e1288c33314e14e8b7aa5be`, CC BY 4.0; retain S19A ledger credit. Inputs remain outside the repository.

Reuse exactly #1968's 111 eligible codas and five fixed clusters (38, 9, 19, 4, 41). Rebuild click times as `TsTo + cumulative ICI1..ICI(nClicks-1)` and preserve #1968's ending-quality/eligibility rule. No new group or holdout. Report omitted rows; no replacement, regrouping or replication claim.

## Fixed measurement and outcomes

For each annotated click, use #1968's 4th-order zero-phase 2–45 kHz local filter [−6,+12) ms and summed-absolute peak within ±2 ms. At that same centre, filter each WAV into fixed 4–12 and 16–32 kHz 4th-order Butterworth zero-phase bands. Estimate signed TDOA from the same 1 ms Hann windows with magnitude-normalized cross-correlation, 32-fold zero padding, ±40 µs lag search; tie by smaller absolute lag, then smaller signed lag. Accept only correlation magnitude ≥0.70, off-edge maximum, no raw sample ≥0.999 in the 10 ms window, and no other annotated click within 12 ms. No band-specific recentering.

Primary per-coda measure: each band's mean last-two-click lag minus mean first-two-click lag; then take the absolute difference between those band shifts. On the common set measurable in both bands at all four clicks, report this discrepancy's equal-cluster median, all five cluster medians, fraction ≤0.59 µs and sign agreement (same, opposite, or either shift within 0.59 µs). The 0.59 µs value is #914's same-coda split-half 95th percentile as a measurement-scale reference, not an identity cutoff. Also report clickwise band gaps at opening and ending. No independent-sample p-value. Fewer than 30 common codas across three clusters means inconclusive.

Secondary #1968 replay: for each band, reselect the nearest prior by absolute difference in mean first-two-click lag from the same common prior pool; candidates end 20 ms–10 s before query onset in the same `REC`, with at least two available. Ties: more recent ending, then lower S19A row. Compare channel-1 30-coordinate profile error with query-opening alone and nearest prior by mean natural-log peak level, on the same common target set. Average coordinate squared errors per target, within clusters, then equally across clusters. Report relative reduction vs single and level, delay/level disagreement cases, and all five leave-one-cluster-out scores. Preserve #1968's ≥30/≥3 coverage and 5% plus positive-all-omission gates as legacy criteria; do not retune.

## Controls and limits

Reverse channels: all lags must negate while band gaps and selected prior IDs remain identical, else stop for implementation error. Report channel RMS ratio (20 log10 left/right) at the same clicks and its descriptive association with band disagreement. Band-sensitive endpoint lags, especially when associated with imbalance, support a measurement-sensitivity explanation; stable bands weaken it. Source motion, echoes/multipath, tag motion, crop boundaries and shared history remain rivals. This is one tag/date, not biological replication or proof of hardware causation.

After Draft clearance, run and independently check:

```sh
python3 -I experiments/stereo-band-stability/run.py --s07 "$D/S07" --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
python3 -I experiments/stereo-band-stability/check.py --s07 "$D/S07" --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
```

Implement anew; do not execute or import another PR's code. Do not run these commands before Draft clearance.

## Replay notes after review, 23 December 2026

These notes address the [independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2000#pullrequestreview-6480127515).

The replay computes the RMS ratio on the original unfiltered 10 ms profile crop and uses the 1 ms Hann window for lag. The scorer records summed squared coordinate errors. Dividing by 30 gives the planned mean squared error. The band scorer logs the first failure encountered in click order, which affects how it classifies codas with multiple failures. The [finding](../../theories/failed/stereo-band-stability.md) gives both loss scales, the full RMS calculation and the lag-grid ties.
