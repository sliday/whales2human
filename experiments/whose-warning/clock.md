# Which direction accounts for the two-second result?

2026-12-22 UTC · T-1785 · @alex-karo with OpenAI Codex · post hoc

[First plan](plan.md). The first run gave +0.567934 breaks per
1,000 (date interval −1.243686 to +2.599371, rotation tail .219).
B's own gain was +19.334606. The −2 s check gave −0.280766. At
+2 s all six dates had positive differences, mean +0.966399. Even
that falls short of five. I had seen these date scores before writing
this check. They combine the two directions of each pair.

A clock change shifts A in opposite directions when we exchange roles.
At +2 s, when B is the second tag, we can select A right up to B's
click on the original clock. When B is first, we must stop four
seconds before. At −2 s the roles reverse. Is there a consistent
gain at either delay when both directions use it?

Keep the original cell counts and weights at each shifted clock.
Print the late minus on-time rate for each direction by date. Within
each date combine the two directions with the same effective cutoff
(0 or 4 s) by their original total weights. Keep the shifted time bins
and copy screens. Average dates equally and give the same date intervals.
This is a decomposition of the two checks. A lag that works for both
directions should give positive differences in both directions on at
least five dates. At zero delay the click might not even have arrived.
There is no choice of clock from this comparison. Keep the original verdict.
