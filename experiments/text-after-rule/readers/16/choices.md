# Choices for packet 16 (written before any count)

Seen so far: column names, click-count spread, caller numbers, file parts of `REC`, that no gap is missing or zero, and that rows are
in time order inside each `REC`. The plan prints 245 voices, 2,971 steps and 3,164 pairs. I have not computed any of them, no
double view, kind, step, pair or score.

**(!)** marks a point that I expect to move a count or a score.

1. **"the loader of T-1560"** is a program I do not have. Its rules come from `linked/experiments__agreement-scale-plan.md`:
   calls of 1 or 2 clicks left out, one view of a call seen twice kept, kinds, and the added section "Rules the plan left open".
2. **Double views.** "same click count, every gap agrees within 2 ms, and they are either on different tags or in the same episode
   with starts less than 0.5 s apart. The first row in the file stays." I drop a row if it matches an earlier **kept** row of the date. Other
   reading: drop it if it matches any earlier row, kept or not. For different tags there is no clock condition, as the text says. The
   caller number is not compared. Within 2 ms is inclusive (with 1e-9 s for binary rounding), less than 0.5 s is strict. **(!)**
3. **Date** = the three digits of the tag name (day of year). The 13 values are 13 dates. **Tag** = the letters and digits before the
   three-digit file number (`sw090a`), **episode** = the whole `REC`.
4. **Kind** = click count plus the pattern of long gaps. Long: strictly greater than sqrt(longest × shortest). If longest < 1.5 × shortest
   (strict) the pattern is empty (regular). So regular calls with different click counts are different kinds.
5. **Voice** = `REC` + `Whale`. "Voices need 4 calls or more": counted after removing 1–2 click calls and double views. **(!)**
   Episodes with a single voice still give steps to the model.
6. **Step length** = start to start (`TsTo` of the next call minus `TsTo` of this one). "from one call of a voice to its next call" does
   not name start or end. Other reading: end to start. **(!)** for pairs. A length of zero would get 1 ms so that the log exists.
7. **Pairs.** Steps of two different voices of the same `REC`, shared time strictly more than half of the shorter step. One step can be in
   many pairs. Pairs are unordered and counted once. Both voices need 4 calls or more, since only these have steps.
8. **Model.** One logistic regression on **all** steps (paired or not), all dates together, equal weights, with intercept, log length, a 0/1 mark
   for steps 1–3 of the voice, and log(r/(1−r)) with r = (changes + ½)/(steps + 1). Maximum likelihood without penalty. Other reading:
   only steps that are in a pair. **(!)** for the score.
9. **"The mean product of the two surprises over all pairs, scaled to a correlation."** The scale is not given. Readings:
   (a) divide by the mean square of the surprises of the steps in the pairs, each step counted as often as it is paired,
   Σ e_i e_j / (½ Σ (e_i² + e_j²)); (b) divide by the mean square over all steps; (c) divide each surprise by sqrt(p(1−p)) first.
   I take (a), because a correlation over pairs is scaled by the values in those pairs and because it does not depend on which voice comes first.
   I print (b) as well. No centering. **(!)** for the third digit of the score.
10. **Chance: "every voice but the first".** First = the voice (of those with 4 calls or more) whose first call is earliest in the episode, ties by file order.
    Other readings: lowest caller number, or first among all voices. It does not touch the counts, and p only through the draws.
11. **"started at another random place and wrapped around"**: rotation by 1..n−1 places, uniform, independent per voice. Other reading: 0..n−1.
12. **What is recomputed in each draw.** Changes from the rotated row of kinds, the voice's own rate, the model fit, the surprises and the scale. The
    text says only that times stay and kinds rotate. Other reading: keep the fitted chances of the real data. I take the full recomputation, because the score is defined to
    include the fit. **(!)** for p.
13. **p** = (1 + draws with score ≥ real score) / (1 + 2,000), one-sided upward. Own seed. All 2,000 draws.
14. **Verdict.** The plan states the prediction "changes do not come together" and "limit .05", without a table of verdicts. I read: p < .05
    means joint change is found and the prediction fails; otherwise the prediction stands.
15. **Second question.** Among pairs where both steps are changes, the share in which the kinds after the change are equal. No verdict.
16. **Checks.** Each date apart: the same fitted surprises, pairs of that date only, scale (a) on them. "Dates equal": the plain mean of the date
    scores over dates that have a pair. For the others without 2 March 2015 (`sw061b`): the same fit, pairs of the other dates. Other reading: refit
    without that date. The variants with kinds by click count and limit 1.3 repeat everything. The planted worlds are skipped (side analysis).

## After the first count

No reading and no code was changed after the first run. The counts printed in the plan (245 voices, 2,971 steps, 3,164 pairs) came out the same.
Matching double views against dropped rows too (point 2) keeps the same number of calls. No step has zero length.
The mean over dates has a chance level well above 0 (p .53 at a value of .073), because a few dates have only 10 to 14 pairs and I do not center.
