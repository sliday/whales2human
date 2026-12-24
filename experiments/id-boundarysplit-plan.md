# Does moving one mark disturb an issued seven-mark grouping?

Exploratory stress test of the fixed #2167 and #2172 decisions on
familiar recordings. #2169 moved all eight times on stereo data.
#2175 substituted detected peaks on S07, #2203 stressed naming and
local mark_jitter.py checked exact PCM overlaps. #2243 checked agreement
between bands. Here quantify individual mark leverage at a common
physical offset, with all seven mark identities held fixed.

Metadata and sample bounds support all original unclipped windows
(Remote 391, S04 146, S07 mono 67). Shift each time separately by
-0.5 and +0.5 ms, rounding to 48, 30 and 22 samples respectively.
Use the same 10 ms cuts relative to the shifted centers. Never
reselect, replace or realign. Flag new clipping at .999, adjacent
cut overlap and any ties. Keep all cases in the primary analysis.
Repeat on the subset without clipping or mutual overlap in any variant.

Replay the four original confidence features, standardization and
frozen coefficients and thresholds, first requiring original scores,
calls and row credit to agree. Use each opposite-corpus model on
Remote and S04, and both separately on S07. Apply the same 63-way
search, tie convention and exact row target. Compare membership up
to group permutation, including the optimizer set on ties.
No ranking, retraining or threshold changes.

Primary unit is a window, never 14 independent trials. Among original
exact proposals report how many remain exact and issued under every
shift. Among original single-row refusals count those becoming false
splits at least once. Call the procedure locally stable only with
>=95% retention and <=5% new single-row vulnerability in every panel
and model. Also report raw partition changes with and without gate
changes, new calls, lost calls, one-row false splits, exact and wrong
two-row calls and 3+ issues per perturbation and averaged evenly over
the 14 variants. Break out losses into refusals and wrong proposals.
Include file and date-group counts and drop-one sensitivities, with
S07 components instead of files and Remote proxy dates labeled.
No inference about real timing errors, independent sources or names.
