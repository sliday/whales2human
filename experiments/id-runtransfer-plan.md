# Does disjoint review transfer to the March S07 recording?

Exploratory application of [#2199](https://github.com/DenisSergeevitch/whales2human/pull/2199)
after seeing its Remote gain (52 versus 36 episodes for both controls).
[The March suppression check](id-transfer-suppression.md) already reports
all search counts. No S07 recordings entered either learned model,
but search settings and aggregate hit counts were examined before this
test. One recording day cannot provide independent multi-day evidence.

## Available support and scope

Reuse [#1508](id-transfer.md)'s 218 S07 stereo cuts joined into 148
disjoint search segments of sw061b, 2 March 2015. The S19A table supplies
row IDs and clocks. PCM verifies relative overlap. Crops select around
calls, and segment quotas inherit that selection. Never use overlapping
raw files as independent review bins. Use each merged segment in place
of a Remote file, with segment number as the deterministic sort key.

Build target episodes before detector alignment. Connect positive
four-mark windows of the same unordered row pair in a segment at
successive start gaps of at most three marks. Timing and label counts
alone yield 116 positive windows and 45 episodes across 44 segments.
Clusters 0–5 supply 16, 4, 11, 3, 0, 11 episodes. As in #2199 report
gap one (80), gap two (47) and whole pair (45). Nearly all segments
with targets have only one episode, leaving little room to improve
within-segment coverage. Check how often the selected sets differ.

## Frozen tests

Primary is the previously published forward 10 ms #1508 pass (56 hits
in 235 alerts). Its 62 reachable positives permit an episode comparison.
Also report unthinned and reverse 10 ms, each with only ten reachable
positives and nine hits, as explicitly underpowered diagnostics.
Use all Remote groups for peak training and S04 TLS at .80. Verify
the earlier arm totals. Keep the original one-to-one 2 ms alignment.

Rank within each pass by descending winning score, then segment and
earlier peak index. Suppress any alert sharing a peak with an accepted
alert in that segment. Compare to unsuppressed ranking retaining the
same alert count per segment and globally, and show all original alerts.
Count distinct recovered episodes, window hits and nonmatches, gains
and losses against segment quotas. Report each cluster separately and
exclude each in turn, reranking the surviving global list at the surviving
budget. Require strictly more primary episodes than both equal-volume
rankings overall and under every deletion. A tie fails. No threshold
change or assertion of source identity.

## Before scoring, descriptive random review

Also compute the expected number of recovered episodes under uniform
sampling without replacement at the fixed per-segment quotas and the
global cap. Sum one minus the hypergeometric probability of zero hits
for each episode. This is a review baseline, not a significance test.
