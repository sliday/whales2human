# T02 · Does a predicted collision postpone a new start?

Exploratory S01 reanalysis by @dKosarevsky with Codex. Saw #235
continuation cases, W03 examples and reports including #105 and #22.
Here B has a projected onset from its own two previous starts. Unlike
#105 test a directional postponement only when that onset is threatened.
Unlike #22 B has yet to begin the target series.

Use seven T-11 development tags only, one per date. In each REC,
after two successive local role 1 B starts 1–8 seconds apart, repeat
that period. For each other-role A click 2 through 5 since B's latest
start and before B returns, project one more click by repeating A's
last gap (60–350 ms). At the first such click with B due in 50–400 ms
and the projections within 50 ms, freeze. No requirement that A continue.
Compare delaying B by half A's gap against unchanged timing, advancing
by half a gap and a fixed 75 ms delay (ordinary underprediction).
Score only the next marked B start within 8 seconds of the previous
one. Report censored cases separately. No inferred silence.

Primary score equal-date mean absolute error in ms, no fitting.
Require 10 ms improvement over unchanged and positive gains over both
controls, surviving deletion of any one scored date. Loss to unchanged
or either control retires the rule. Smaller gains or fewer than 10
scored cases across at least three dates are inconclusive. Show all
cases. Recheck dropping disputed B histories or targets (same length
at least four clicks, every gap within 2 ms on another same-day role 1
tag) without bridging. Check actual A continuation retrospectively.
Independent recount from CSV. No hearing or causal interpretation.
Run python3 -I experiments/clash.py FILE with the pinned S01 dialogue
CSV. Next seek independent paired tags with source locations.
