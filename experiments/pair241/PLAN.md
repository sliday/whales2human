# Two different questions about SilverTop and Bruno — local protocol v1

Exploratory follow-up to #1787, not an independent replication. Selected because the two
mapped tags in 241 look interesting on the known profile and crossing results. Previously
examined date; four other long/short endpoint and depth analyses do not give a blind test.
No other encounter, verified reception, measured prey field or continuous horizontal range.
Record this before calculating the conditional profiles or chronological scores.

## First, why do apparent hunting depths agree?

Reproduce the #1787 241 diagonal and off-diagonal on Wensveen et al. S160W baseline mask,
including post-exposure periods. Use `depth_first` at one-minute boundaries; positive
`BUZZ_pres` indicates one or more starts, not a capture. Nominal UTC ticks of 0.1 s.
For each 241a interval use the nearest 241b start (earlier on ties, max 30 s). Split on
any missing flag, masked or <100 m endpoint on either tag. Keep runs with >=2 minutes
of each flag on each tag. Never call runs independent dives. Report all excluded lengths.

Within each run form all cross-tag minute combinations (not just concurrent ones), hit
if the two endpoint averages differ by <=100 m. P11 = hit fraction among marked x marked;
S = P11 - P10 - P01 + P00. Compare the mean diagonal with every ordered different-run
pair equally weighted. Also show paired-position rather than all-combination hit rate
among both marked where available. Describe first half (floor), remainder and stretches
wholly before vs after first CEE01 exposure (29 Aug 2019 16:43 UTC, FFI 20/01749 Table 3.4).
Remove all minutes touching the 18:58:00–19:02:41 UTC test signals and rebuild as a check.

Rival: depth trajectories already look alike, and buzzes occur in predictable parts
of these tracks. Hold depth tracks fixed and exchange marks independently within each
tag x run x vertical phase (change < -10, > +10, else level, metres) x progress third
(floor(3*i/n), zero-based). Evaluate EXACT mean P11 and S by replacing each flag with
its cell average q and each complement with 1-q: fixed denominators, independent across
tags. Also phase-only and unrestricted within-run. No statistical exchangeability or
p-value claim. Report fraction of marks' positions free to vary (all minutes in mixed
cells / all eligible minutes), individual runs and best/worst residual. Contrast both
diagonal and off-diagonal against this control, recomputing after omitting each run.
Call the extra P11 match repeatable here only if actual minus full control > 0.02,
positive on a strict majority of all eligible runs, both halves, every one-run omission
and both clock shifts (move b by -20 and +20 s). Also require positive diagonal-minus-off
residual. Require >=10 runs and both tags movable in >=half, else inconclusive. S is a
diagnostic, not a second chance. Negative residual does not refute shared prey: these
controls may remove a genuine shared response.

## Second, can a buzz help forecast the other tag's next minute?

New opportunities, NOT limited to eligible profile runs. Both directions separately,
receiver B at each row boundary t. Source A at last u <= t-60s with t-u <120s. Require
three completed consecutive minutes for each ending at t or u, with baseline marks and
four valid depths >=100 m. No follow-up depth requirement. Freeze predictors before
checking B's flag in [t,t+60); count losses by cue. No nearest-time or lookahead cue.
Audit accepted and rejected prefixes. A's cue is its last flag [u-60,u). For context
also tabulate B's flag [t-300,t-240) strictly before the cue on available common rows.

H: B's last three flags oldest first, current depth /1000, last signed and absolute
minute change /100, signed three-minute change /300 and consecutive deep minutes up
to 30 /30. C adds A's same features excluding last flag, plus absolute current (t,u)
gap /500. F adds only A's last flag. Separate ridge logits per direction, summed binary
log loss (natural log) + 0.5 * sum(non-intercept coefficients squared), unpenalized
intercept. Train on all eligible known labels of the same direction ending >=60 min
before the start of each UTC hour. At least 40 training rows, >=5 of each outcome.
Freeze through that hour. No training on the same hour. Historical replay, not a blind
forecast or independent encounters. Score mean log loss in bits within each nonempty
hour, then equal hours within direction, then equal directions; compare the identical
rows. Show training exclusions, raw rates, scores, wins/losses and worst miss. Omit
each scored UTC hour across roles from averaging without refitting. Negative control:
substitute only the first A bin starting strictly AFTER t+60s into fitted F. Compare
on identical common rows. Rerun at both clock shifts, rebuild training, report retained
source-target keys. Show results before and after the first exposure where available.

Need >=100 scored and >=20 marked and >=20 unmarked cues per direction, >=4 hours each,
>=80% decoy coverage each; else inconclusive. Require at least .001 bits improvement
on C AND H overall, positive vs C in both directions, all hour deletions and clock
shifts, and beat future substitution on common rows. Otherwise fail this rule. Report
what changed and what did not. Verify nominal UTC join and probabilities within 1e-6
with a separate enumerator and optimizer. No tuning, no independent-trial inference.
