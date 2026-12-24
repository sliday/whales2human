# Does a rise in click count precede a bend in the other depth trace?

Frozen 2026-12-23 by @loglapa with Codex. Exploratory identification test. [#1393](../theories/failed/coda-1393.md) left 27 August 2002 unscored for lack of paired starts, [#1196](../theories/current/coda-1196.md) flags simultaneous tags and [#1601](../theories/failed/coda-1601.md) examined precision on these same lists. Unlike [search braking](../theories/failed/search-braking.md), ask about **unsigned change between two successive vertical displacements**, even if net progress is unchanged. If increasing search activity marks local prey pursuit, the second trace may bend more. Ordinary within-dive changes and arbitrary clock alignment may create the same pattern. A sign reversal even on identical opportunities would distinguish clock dependence from changing coverage.

One group including every excerpt, reannotation and possible continuation across midnight. No training, reserved data or replication. Reviewed prior results, open titles and #1062, row counts, edges, long gaps, field durations and [failed E2 alignment](thirty/scores/e2.txt) before planning. No bend comparisons inspected. No other date enters. Use [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) Marques supplement f35af43 clall.txt, verify ledger SHA-256. SWSS teams' sw02_239a supplies putative cue A, shorter sw02_239b supplies target B so movement opportunities stay fixed. Use float seconds and metres, first row per equal time, sort, require finite. [S174G](../SOURCES.md#s174g-gulf-trio) Table 3.2.2 gives 12 and one complete deep dives respectively, no paired starts there. No continuous pressure or waveform here, no assignment of sources, attachment throughout, arrivals, echo rejection, hearing or biological order. No listener scores.

## Rules

* Map B time t to A time t+d. Enumerate every integer d with closed first-to-last mark spans intersecting, including negative values. Constant clocks, zero drift and delay are scenarios only. Also tabulate nonnegative d putting the entire B mark span inside A's. One second resolves shifts small relative to 5 s bins, no interpolation between scenarios. Never choose a best clock.
* B decisions at multiples of 20 s between first and last B marks inclusive. At t−10, −5 and 0 relative to t use last B mark at or before each boundary, age ≤2 s. Require all three and at least three distinct B marks in (t−10,t]. Record current depth, signed 10 s displacement, count and prior bend = absolute second difference of the three depths. Pair before looking forward. Walk eligible times in order, skipping used ones. Choose unused later eligible time within 240 s, depth difference ≤75 m, displacement difference ≤5 m and count difference ≤10. Minimize sum of these absolute differences divided by their limits, break ties earlier. Remove both. These are comparison strata, not online matching.
* A at t+d needs ≥3 distinct marks in each of the preceding two 5 s bins (open left, closed right). Higher final than initial count predicts greater B bend over t,t+5,t+10 than a flat or falling count. Use only discordant pairs with both cues available. Future depths follow same last-mark rule. Drop whole pair if either outcome missing, report by class. No repair of gaps or inference of silence.
* Score each retained pair as rising minus other in **future bend less prior bend** (baseline persistence of own bend, metres). Also report raw future and prior contrasts. Equal pair mean per clock. Support requires ≥10 pairs spanning ≥600 s from earliest to latest member, and ≥20 supported clocks overall. Prediction requires strictly positive adjusted and raw means at EVERY supported clock. Otherwise retire that robustness claim, insufficient support is inconclusive. Report ranges, signs, examples and sensitivity dropping each pair in turn without requalification. Scenarios break alignment while preserving list structure, not random trials or a p-value.
* Challenge changing coverage by grouping supported clocks by identical retained pair IDs (ignore cue orientation). Count groups with both adjusted signs. Report first such group by ascending first clock, first opposite sign witnesses, and first pair with reversed orientation there. Also repeat primary sign counts on the nested span subset above. Check a witness by independent direct enumeration and check cue/history invariance to later marks. One encounter, deleting it leaves none.

## Published clock check added before scoring

[Ward et al., Table 1, p. E451](../SOURCES.md#s180c-gulf-clocks)
list 10:40 and 17:38 for sw02_239a and b. The GM table note conflicts
with the methods on geography. The SWSS date and codes support a
provisional match. Report d = 25,080 s separately and summarize
all integer d from 25,020 through 25,140 inclusive for minute
rounding, with the same support screen, counts and signs. These are
tag-on times, with unknown delays to file origins. This diagnostic
does not replace the full robustness test. [#1712](https://github.com/DenisSergeevitch/whales2human/pull/1712)
forecast departure from prior course on other dates. Here both
displacements in the target follow the cue. A change to a steady
new speed alone gives zero future bend.

2026-12-23 before any score, the finite check stopped parsing on the last A mark (NA depth). Exclude that row under the finite rule. Check keeping its time separately since A uses counts only.
