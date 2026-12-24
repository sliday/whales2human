# Does normalizing peak height by preceding energy rescue seven-mark windows?

@alitsvin with Codex. The height-only search in #2247 lost 111/191
and 36/57 correct answers to incomplete sets. #2248 traced the misses.
#2180 used symmetric surrounding noise on S07 and #2183 penalized
nearby stronger peaks in a joint search. The local whale-id input
validator uses 15 to 5 ms before a mark for a raw threshold check.
Here transfer only this interval to relative ranking in the filtered
signal, without a threshold or refitting. Expect quiet targets after
quiet gaps to survive more often. Low background near unrelated peaks
could instead cause false picks.

## Change a single ordering

Freeze all [#2247 methods and windows](https://github.com/alitsvin/whales2human/blob/6374e5529c15d437a964fc56ef5e5f9cfcfab905/experiments/id-detecttransfer-plan.md).
Require original calls, masks and picks to replay. All 391 Remote
and 146 S04 unclipped reference windows, supplied count and coarse
endpoints, first channel. Round first down and last up to 50 ms
grid, ±25 ms inclusive plus another 20 ms filter context. Use the
absolute values at local maxima of fourth-order Butterworth
3–20 kHz SOS forward/backward output (SciPy find_peaks defaults).
Baseline orders by descending height. Primary orders by height
divided by RMS of that same filtered waveform in [-15,-5) ms at
the peak (no centering). Diagnostic uses its exact sample mirror
(5,15] ms. Assign zero score for zero RMS and count these cases.
Earlier peak wins ties. Greedily admit only peaks more than 10 ms
from all prior picks, stop at seven. Future contrast is diagnostic
only. All three are offline because the filter uses both directions.

Require unique matches to all seven supplied times within ±2 ms,
report 1 and 4 ms coverage only. Preserve #2247 raw cuts, 63-way
spectral grouping and frozen opposite-panel scores and thresholds
(.6386461593711293 on Remote, .7195215232941661 on S04). Flag
clipping and keep cases. Score exact only on complete two-row
sets with correct partition and a proposal. Report mark and set
coverage overall and on doubles, original exact retention, single-row
calls, proposals, errors, incomplete calls, complete misses by refusal
and wrong split. Count paired gains and losses versus height. Report
by file, day (including Remote proxy groups) and omissions of each.

Require more complete double-row sets, more exact proposals and no
higher error fraction among calls on each panel, with both count
gains positive after every file or date omission leaving >=20
double-row windows. Flag smaller strata. Compare to the mirror
descriptively without choosing the better direction. Reused data,
conditional worksheet recovery only, no source or identity labels.
