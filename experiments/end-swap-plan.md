# T02 · Do the actual endings matter for the apparent return of starts?

21 December 2026 · @sliday with Codex · exploratory

[PR #929 by @lemonleks](https://github.com/DenisSergeevitch/whales2human/pull/929) reports fewer wearer starts 0.25–2 seconds after another voice ends and more at 2–4 seconds.
We know that result and the earlier [fixed starts](../theories/failed/fixed-starts.md) and [recipient clock](../theories/failed/recipient-clock.md) results.
We examined the field formats and conflicts. We used these recordings before.
We have not scored this contrast. We test the timing of marked returns, not the hazard model in #929.

If a wearer delays its next start until a fixed time after the last click, actual lengths should place more returns late versus early than exchanged lengths.
Alternatively the first clicks and the wearer's own rhythm may account for the pattern.
Keep the starts, earlier activity, roles and the next wearer mark exactly fixed.
This retrospective test uses the completed coda and future annotations. We cannot infer a live decision, receipt or a reply.

## Selection

- Use [S19A](../SOURCES.md#s19a-retagged-deployment) from 2014–16, one view per date.
  Take 106a, 114b, 119a, 061b, 078a, 085a, 090a, 091a, 097a, 100a, 103a, 115b, 133a, 134a.
  Use Tag, REC and Bout together. Use TsTo, Duration, Whale and Focal. Treat only Focal 1 as wearer and 0 as other.
  Use [S04](../SOURCES.md#s04-may-recordings) separately on 20 and 23 May 2018.
  Use 140b clips 11–14 and 25 and 143a 1–7 and 9 per the [clock audit](../theories/failed/target-clock.md).
  Keep each sheet separate. Pool other voices within a sheet. Subtract first from last arrival.
- Round seconds to integer nanoseconds. Count each header as row one. Sort by onset then row.
  Flag disputed wearer credits across tags that day, including unused views in each input manifest.
  Flag both wearers on equal click counts with complete positive gaps all within 2 ms inclusive.
  For S04 use the 27 sheets in [inputs.sha256](inputs.sha256). Compare listed intervals regardless of duration agreement.
- Within each recording take consecutive wearer starts. Keep at most one opportunity per gap.
  Require one or more other starts strictly between. Choose the last by onset, even if the wearer starts before its end.
  Reject ties at any of the three onsets, disputed wearer endpoints, unknown roles in the gap and incomplete or inconsistent marks in the triple.
  Require as many positive gaps as declared, each present, with their sum within 0.1 ms of duration.
  Require the previous wearer call to end before the selected onset. Limit the wearer start gap to 12 s.
  Require the other duration to be positive and no longer than 2 s.
  It must fit before or at the next start of its local role, if present. Do not infer silence beyond a recording.
  Report omitted views, observed gaps, cuts, unmatched rows and missing next starts. Missing marks cannot establish silence.

## Exchange and decision

For a return at R and other onset A with length d, use t = R − A − d.
Score −1 in [0.25, 2), +1 in [2, 4), zero otherwise, including overlaps.
Compare each score to its mean with every other eligible length from the same recording and local role within 120 s of A.
Require both durations to fit before the next start of their respective new roles. Keep all other times unchanged.
Use each opportunity with at least one such partner once. Do not count partners as independent trials.
No training. Report actual early and late counts, the corresponding means under exchange and the gain by date.
Average within dates then across dates with partners. Show all individual differences and the largest ones in each direction.

Require at least 60 comparable opportunities across five dates in S19A.
At or below zero mean gain retire this specific prediction. Otherwise call it a candidate only with at least 0.05 gain,
a one-sided whole-date sign fraction below 0.05, positive gain after each date deletion and a positive gain on the two S04 dates combined.
Other results are inconclusive. Include ties and the original in exact sign enumeration.
S04 checks a different year but we know earlier analyses on it. It cannot provide fresh confirmation.

## How much could change?

For each group of matched opportunities, allow identity or any qualifying mutual exchange edge as a donor.
Use every duration exactly once, including cycles. Solve the assignment problem for the minimum and maximum total score.
Also maximize how many returns can change score and how many can cross directly between early and late.
These are separate optima. Report the simple one-second duration reference on the same opportunities.
Repeat the exchange with prior wearer age at A within one second, with equal click count, with only one other start in each gap,
and without sw061b00. Recompute partners separately. Report deletion of the dominant date.

Recount with a separate implementation and check the extrema on small exhaustive examples.
Replay with Python 3.12, NumPy, SciPy and xlrd from the repository root.
Run `python3 -IB experiments/end_swap.py "$D" --details` with the original input hashes.

## After the first scores

We saw the complete primary results and planned checks. The S19A gain was 0.00581.
Only 23 of 345 scores could change with any eligible donor. On S04 the gain was 0.08868.
With equal click counts it became −0.03199 on 60 of 67 returns. We keep the original verdict and thresholds.

1. Can this design reach 0.05 on S19A? Fix the original opportunities, starts, exchange edges and local lengths.
   For each allowable assignment compare each assigned length with all remaining lengths on its original list, including its original length if displaced.
   Maximize this date-weighted gain both with and without the one-use restriction.
   Also bound the raw date-weighted score under assignments. This is a fixed-choice calculation, not a new randomization test.
2. On returns that admit an equal-count donor, compare unrestricted versus equal-count donors on exactly those same rows.
   Separate loss of opportunities from loss of contrasts. Delete each S04 sheet in turn, retaining both dates when possible.
   Show which recordings contribute the six possible direct flips. Report the two S19A flips by row.
3. Link dates that share a named S19A wearer on our chosen tags. Repeat the date sign calculation with shared signs.
   These checks use outcomes we already saw. They cannot establish a semantic or causal claim.

## A simpler bound after the assignment check

We found a maximum S19A gain of 0.01624, or 0.01671 with reuse against the remaining menu.
The independent check also bounded the result against the least favorable comparison for the actual lengths.
For a short certificate, allow both sides to choose any entry from each fixed menu, including the original.
Sum the largest minus smallest score for each row and average by date. This bounds any contrast on the fixed menus.
Report how many rows move one step or two on each date. Keep the outcome and the first cutoffs.
