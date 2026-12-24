# Does a shrinking delay predict matching vertical motion?

@loglapa with Codex · 23 December 2026 · exploratory freeze before scoring

On the same Norwegian sw19_241a/b encounter as [#1706](../theories/failed/train-braking.md) and [#1372](../theories/failed/sonar-clearance.md), a gain from following A's **signed velocity specifically when shared clicks arrive progressively sooner on B**, beyond following on every train and before-train controls, would distinguish conditional alignment from ordinary parallel diving. Closing range might precede coordinated movement. Shared prey, exposure or beam selection could still drive both.

Prior movement results including #1706's issue outcomes are public and seen. Reviewed methods, source metadata, tag inventory, open titles and #1062. No new scores. Keep 29–30 August 2019 together across midnight including S300T and all reannotations. No other or uncertain dates, fitting, holdout or replication. Verify [both hashes](pressure-time.sha256) for Wensveen et al. [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) and Marques et al. [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Local only. Planned replay with numpy and rdata from repository root using `python3 -I experiments/dive_coupling.py ROOT` with paths under ROOT as pinned.

## Decisions

Copy [#1706 issue rule](train-braking-plan.md) in both directions, all conditions. Use [reader](pressure_time.py) sorted finite mtab.depth_first metres positive down at datetime in UTC seconds from Aug 29 midnight, assuming wear across these series. Unique sorted finite sss with finite z, add 30765.4 s for a and 34995.4 for b. At each B pressure timestamp T use only five consecutive click windows completed on both lists by T−10 s. Match b starts in [a−3,a+3) seconds with all four a gaps >0.2 s and corresponding gaps differing by <0.002 s. Add all five pairs. Rebuild [chains](sonar_clearance.py) in unique lexicographic (a time, b minus a) order, appending to latest created chain with a step ≤60 s and absolute lag step <0.020 s, else start another.

Process chains reaching 12 pairs in creation order, once per first pair per B even if rejected. Use first 12 only, strictly increasing on both lists. At first pair on each list take absolute natural log of preceding gap divided by median next three consecutive gaps. Require defined, <0.1 on A and >0.2 on B, with A earlier at every pair. Require B depth >20 m at T and unbroken 60 s samples from three minutes before P (last B timestamp strictly before earlier first mark) through T. Keep first such chain per T without replacement. Dive is maximal uninterrupted >20 m minute run per B including partial runs.

For both X=T, X=P and X=P−60 take latest A pressure at or before X, age <60 s, with exact preceding minute, else abstain on issue. Record missing B at T+60 separately by class, never replace. Closing means median B−A delay on last three pairs strictly below first three, ties count as other. This difference cancels constant offset for fixed pairs. It measures apparent propagation change, with no inference of silence or true range.

## One forecast

At X=T predict B's signed next 60 s depth change. Let a,b be respective latest one-minute depth changes at X. Baseline b, forecast (a+b)/2 if closing, b otherwise. Compare equal-issue mean absolute error in metres on complete cases. Gain = baseline minus forecast error. Require ≥1 m gain, positive after deleting each B dive and strictly greater than gains from each of

- averaging on every issue
- rotating closing labels forward one complete issue cyclically within each B in time order
- applying original labels at X=P−60 to predict P−60 to P, entirely before the first mark. Also show X=P as a diagnostic only because its outcome can straddle the train start.

Require ≥3 complete issues per class and ≥3 distinct B dives overall, else inconclusive. Repeat entire selection shifting b clicks alone by ±1 s separately, requiring same support and positive gains for a candidate. Insufficient support is inconclusive, otherwise any missed criterion fails. Show both errors, ties, losses by issue, exclusions, changed decisions, direction and dive counts and deletion range. Independently recount errors and verify truncating future clicks preserves issues.

Report separately counts with all 12 delays exceeding absolute paired click-depth difference divided by 1600 m/s plus 1 s + 50 ppm of b elapsed time, and replay matching with b ±60 s for accidental chains. These are stresses without calibrated error bounds. No continuous waveforms here to check sampling, filtering, competing peaks, clipping, masking, echoes or wearer assignment against third sources. Abstain on verified callers, direct arrivals and action order throughout. Even a pass supports only a table association. Confirmation needs fresh multi-dive pairs with continuous audio, independent wearer cues, calibrated clocks and synchronized pressure.
