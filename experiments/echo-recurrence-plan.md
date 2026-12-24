# Do later click intervals reproduce three earlier echo delays?

Exploratory reproduction by @mussolene with OpenAI Codex. Both analyses previously
saw all outcomes on sw17_196a (Azores, day 196 of 2017, all 27 dive records
treated as one encounter across midnight). No training, reserved date, second
animal or independent replication. [S-AZORES-ECHO](../SOURCES.md#s-azores-echo-foraging-clicks-and-potential-prey-traces)
is the CC0 Dryad v1 release by Tønnesen et al. Use the original data and echo
MAT files pinned in [this manifest](sonar-prefix/inputs.sha256). Use the
authors' focal CLclean times in seconds on the same tag clock, without offsets.
Use every prey array with knots, ignoring the scalar missing fields in dives
17, 21 and 23. The two files cover the same recording. No inference about
unmarked sounds, listeners, social signals or confirmed captures. Trace
annotations depend on later clicks. These are retrospective comparisons.

[The closest test, #444](../theories/failed/sonar-prefix.md), measured coda-like
prefixes during sonar on this deployment. A delayed copy should instead fit
the actual earlier scene better than rotated scenes in the same dive.
Earlier unadjusted rotation tail fractions exceeded 0.25 in all four tests.
The rival is accidental matching among many ordinary or rapid clicks.

At each CLclean time interpolate each covering trace linearly between
successive knots, endpoints included. Sort delays and take the three
shortest from distinct traces. Form three intervals from zero to first,
first to second and second to third. Reject if any is below 1 ms. Scan
forward retaining the first qualifying scene and then those at least
10 s from the last retained in that dive. Do this before testing coverage.
Repeat selection using only actual knots, no interior interpolation.

Search all runs of four consecutive CLclean clicks wholly within 30 to
120 s (primary) or 120 to 300 s after the scene in the same dive, inclusive.
Every interval must be 0.001 to 1 s inclusive. Drop empty windows and
dives with fewer than three eligible scenes per horizon. Minimize summed
absolute interval differences in seconds, then separately after dividing
each triple by its own sum. All candidate windows remain intact.
Compare mean minimum cost with every nonzero cyclic shift of scenes
against windows within dive. Weight dives equally. Show leave-one-dive-out
contrasts. For each test draw 20000 combinations of independent uniform
shifts including zero per dive, in dive order, NumPy default_rng 42
once per selection, earlier horizon first, raw before scaled. Roll columns
of window-by-scene costs right. Tail fraction (1 + count at or below
observed) / 20001. Four original tests need lower cost and tail below
0.0125 to flag a lead. Otherwise retire this particular matching rule.
Knot-only is a coverage and interpolation check, inconclusive below two
eligible dives. Overlap and nonstationarity limit inference. Recount
with the prior code and verify costs by direct interval subtraction.
