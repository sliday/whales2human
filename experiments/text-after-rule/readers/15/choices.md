# Choices · packet 15 (does the shared tempo survive when the two voices must be two whales)

Written before any count the plan asks for. Looked at so far: column names, rows, labels and `Bout` per tag,
number of pulse-interval values per row, rows with zero gaps. The plan itself prints some counts from its
control step (SIZE: 6 days, 236 codas, 532 near pairs, 0.1 % false pairs, joint power 13 %). I do not tune to them.
**(!)** = I expect it to move a count or a score.

## Rows

1. **"all nClicks - 1 gaps >= 15 ms"**: `ICI1`..`ICI(nClicks-1)` read literally by position. Rows with a zero among them fail, although their other gaps are complete. Row 394 (54 clicks, 40 columns) has absent gaps and fails.
2. **"Day = tag name without its last letter"**: `sw061b` gives `sw061`.
3. **Exchange** = (`Tag`, `Bout`). `Bout` is never empty in this file, so note 1 is not needed.
4. **Copies on two tags**: the plan is explicit. Limits included (<= 2 ms). Order = file order, which decides which tag keeps the copy.
5. **sw133b** has no `Focal` values but has `Whale` labels. It stays, because the arms use `Whale` only.
6. **Tempo z (!)**: "all kept rows" = rows after the copies are dropped. Mean gap = arithmetic mean of the nClicks-1 gaps. Kind = (count, tuple of gap > 1.5 x the coda's median gap). A kind with one row gives z = 0; such rows stay.

## Pairs

7. **Echoes**: equal count, every gap within 5 ms and |start difference| <= 3 s, limits included. Applied to pairs with different labels, near and far alike (a far pair can never be one). Counted as unordered pairs.
8. **Near / far**: 0 < t(i)-t(j) <= 15 s and |t(i)-t(j)| > 15 s, same exchange, same label w. Equal starts are neither.
9. **OVERLAP (!)**: "at the same time: at least two clicks of each lie between the first and last click of the other". Limits included. The certificate belongs to the label pair in one exchange and then admits all its codas, near and far, before and after. The certifying pair must not be a copy (equal count and all gaps within 5 ms). Taken from kept rows only: a coda dropped as a copy of another tag cannot certify.
10. **SIZE (!)**: a condition on each pair of codas, so the far and near sets of w shrink to the codas of w that pass with i. Pulse interval = median of all values above zero in `IPI1`..`IPI40` (note 2), also where a row has more values than clicks. Limits 0.3, 0.6 and 0.15 included as written.
11. **Decimal limits (!)**: the pulse intervals lie on a 1/120 ms grid, so differences of exactly 0.3 or 0.15 ms occur. I compare in units of 1e-6 ms with a slack of one unit, so that rounding in the sixth decimal does not decide.
12. **BOTH** = 9 and 10. **SUSPECT** = labels without a certifying overlap, both codas with range <= 0.15 ms, difference < 0.1 ms.

## Score

13. **Averaging**: over w within a coda, over scored codas within a day, over days equally. "Scored coda" = at least one w with near and far codas in that arm.
14. **Which days**: note 3 replaces the text ("at least one scored coda") by at least 10 scored codas. The value over all days is printed too. The bootstrap, p and "leave out each day" use the days that count.
15. **Bootstrap**: 1,999 draws, 2.5 and 97.5 percentile with linear interpolation. The random stream of the original program is unknown, so limits can differ in the third decimal. Seed 1866, NumPy default generator, new for each arm.
16. **Rotation (!)**: z values of each label in each exchange are shifted along its kept codas in start order by a uniform 0..n-1. Echo pairs, near, far and arm membership stay. The statistic is the same day-equal mean over the same counted days. p = (1 + draws >= observed)/2000.
17. **"codas counted equally"**: mean over all scored codas of the days that count.

## Decision

18. "interval above zero" = lower limit > 0.
19. **Control 1** decides whether an arm may count, so I recompute it: each label with >= 6 codas in an exchange, 200 random cuts (each coda by a fair coin), pairs of the two false halves, echoes left out, share of false near pairs that pass each certificate, pooled over cuts. Read on wearer labels (`Focal` = 1), note 5. W = the step in these pairs, day-equal with the same 10-coda rule, averaged over cuts.
20. **Control 3 (power)** is not repeated. I take from the plan that the joint rule passes in 13 % of made worlds. "If the joint rule passes in under 50 %, a miss will be called undecided" then replaces "Labels may explain it" by "Undecided". This matters only if the two conditions of "Labels may explain it" hold.
21. **"Undecided ... We then say which"**: I name the arm that passes.

## Not done

S01, power worlds, wrong-label worlds, the 1 s echo guard. `BOTH`, `SUSPECT` and 5 s are printed and do not decide.

## After the first count

No reading changed and no coding error found. The first run is the reported run.

- The plan prints 236 codas and 532 near pairs for SIZE. My reading 11 (exact decimal limits) gives 241 and 551, on the same 6 days.
- Comparing the pulse intervals as plain floating-point numbers instead gives exactly 236 and 532, with SIZE step .065675, interval [-.018, +.170], p = .024. So the plan's printed counts seem to come from plain float comparison, where a difference of exactly 0.3 or a range of exactly 0.15 can fall on the wrong side. I keep my reading, as the rules ask. The verdict is the same.
- "Near pairs" in that match counts all days, "codas" only the 6 days that count.
