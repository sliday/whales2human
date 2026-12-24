# T02 · Can the order of three earlier calls predict how another ends?

2026-12-23 · @Nafarion with OpenAI Codex · plan before new scores.

[#314](../../theories/failed/sequence-heldout.md) found history hurt
first-gap prediction. [#1837](https://github.com/DenisSergeevitch/whales2human/pull/1837)
found no reliable five-click activity switch. On their reused Dominica
recordings ask a different question at the wearer's **onset**. Does
the ordered shape of three earlier non-wearer trains improve the forecast
of how far the wearer's final gap stretches relative to its own earlier
gaps? [#1388](../../theories/current/last-gap.md) motivates using internal
pace as reference. Only a win over the same three summaries without
order and a wrong-order control could support order. Repeated types,
the wearer's own persistence and shared activity are strong rivals.

## Data, roles and clocks

Exploratory. No reservation or confirmation. Use all S19A registered
development and spent dates dm106,114,119,061,078,085,090,091,097,100,
103,115,133,134. Same clock and block as #1837. In each tag and REC
use raw Whale 2 as A and Whale 1 as B. Ignore other roles. Split
sw061b00 by the unique S01 sw061b REC characters 7–9 within .0001 s of
TsTo. Those labels reuse the same Gero and DSWP recordings. Use TsTo as
onset and first nClicks−1 ICI fields without rounding. In S04 use
the 27 launch sheets in inputs.sha256 (omit sw140b 19,21,26) grouped
May 20 and 23 2018 by tag day. One file per block. Sheet 1, rows from
2. Omit entire sheets with any column B outside numeric 0,1. Focal 0
as A, 1 as B. Use sorted nonblank click times from E onward, earliest
as onset. Omit blank trains. Require count equal to column A. In either
source order each stream by onset then original row including header.
Valid train = 3–41 clicks, all used gaps positive. Invalid timed marks
break histories. Single recorder seconds as written, no offset.
Neither A nor B is verified as one source. No acoustic arrival,
audibility, individual response or intention inferred.

## Sampling and features

At every B onset t use the latest two strictly earlier B marks and
latest three strictly earlier A marks in the block. Require all five
valid and ended strictly before t and the oldest of each within 30 s
of t, the activity scale from [May joining](../may-wearer-join-plan.md).
Require latest A end at least 0.1 s before t to reduce near-boundary
assignment errors. Within-history overlap allowed. No exclusion based
on intervening or later events. Record history eligibility before
requiring a valid B target. Predict y = natural log(last gap / mean of
the other gaps) of the target without knowing its count or any gap.
This conditions on another marked start and an analyzable ending.

Each history summary h = (log click count, log mean gap in seconds,
y). Call A histories a,b,c oldest first. Baseline X concatenates
both B summaries oldest first, h(c), five raw onset ages (B then A in
that order), number of each stream's onsets in [t−10,t), and time
since c ended. Unordered U adds componentwise mean of h(a),h(b) and
absolute component differences to X. Ordered O adds signed h(b)−h(a)
to U. Interaction I adds componentwise products (h(b)−h(a)) times
(h(c)−(h(a)+h(b))/2) to O. Also score B-only persistence y of last B,
training date-balanced mean and X with h(c) omitted. Timing covariates
remain fixed throughout. At test time reverse only the signed vector
for O (same fit). As a second control independently swap a,b summaries
with probability half per opportunity, refit O and evaluate after the
same randomized rule. Use 199 draws via numpy default_rng(2301),
one random vector per draw for all scored rows sorted by date, block
(tag, REC, restored part or sheet stem), t and row, swap if uniform <.5.
Randomization is a diagnostic benchmark, not an exchangeability claim.

## Scoring and falsification

Leave out a date plus calendar neighbors (absolute day distance <=1)
from training. All views stay together. Apply S19A models to both
previously used May dates with no tuning or fitting there. Each training
date has total weight 1 divided equally over rows. Weighted center and
population SD per training feature (SD below 1e−10 becomes 1). Ridge
with free intercept, minimize weighted sum squared error plus .5 times
squared slope norm. No clipping. Primary score mean absolute log error,
first by date then equal dates. Also show squared error. Compare U vs X
for accumulation, O vs X and U for order, I vs O and U for interaction.
Require at least five S19A dates and ten cases on each May date, strict
mean and majority-date gains over each specified comparator, last-B
and constant, positive gains after any single S19A date deletion (fixed
fits) and lower error on both May dates. O must also beat its reversed
forecast and at least 190/199 randomized date-mean scores on S19A.
For I also reverse signed and product terms together at fixed fit and
require a win. Require I to beat X as well. Failure retires this
forecast only. Insufficient support is inconclusive.

Report counterexamples, sensitivity to omitting each B IDN from
evaluation, treating missing IDs as unknown. Repeat S19A fits excluding
all training rows with test-date B IDNs, also separately requiring a
one-second margin from A end to B start. Check prefix invariance by
removing all marks at or after t from the history constructor.
Repeat on disjoint histories, greedily accept earliest eligible windows
within block sharing none of the six marks with an earlier accepted one,
fixed original forecasts. Verify primary inputs, cases and fits by a
second implementation. Do not optimize settings on these dates.

2026-12-23 before scoring. The wrong-order vector for I reverses both
added groups in the original feature space before train scaling. The
randomized control uses the same fold masks and re-standardizes within
each fit. Evaluate the reversed, randomized and disjoint diagnostics
separately from real forecasts. Use header-inclusive B source row for
identity (IDN as written, blank, 0000 or 9999 unknown). In deletion
checks keep equal weight per remaining date. [#1111](../../theories/failed/coda-context.md)
used type prediction. Repeated contexts and unknown assignments can
also explain a shape forecast. All clocks are annotation times, no
raw signal calibration. No biological inference from recorder order.

## 2026-12-23 · Challenge after seeing the role result

O beat U and 195/199 swaps on S19A, yet lost to X, last B and most
swaps in May. Does order help a **single stream** without role assignment?
This is a different estimand. We have already examined the type and
timing data in S19A/S04, and know worksheet support in S62R. No use
of remote outcomes before this amendment. Same primary rule remains.

1. Is the reversal effect carried by repeated use of an input pair?
   On the fixed primary predictions retain first appearance of each
   (block, a, b) row pair in onset order. Compare O vs U, X and reversed O.
   Also report the number of predictions changing by >1e-8 vs reversal.
   Split original predictions by whether a and b have equal click counts.
   No retraining or new success rule.
2. Merge the two retained roles, keeping the same data and screens
   for each mark, still ignoring third roles. At *every* marked onset
   forecast that train's y. Require three latest strictly earlier
   marks, a,b,c within 30 s, valid, all finished strictly before t,
   c finished >=.1 s before t. Exclude invalid targets only after
   history selection. X now contains h(c), three onset ages, number
   of earlier onsets in [t−10,t), t minus c end. U,O,I and reversal
   add the same terms as above. Compare last observed y(c) too.
   Precompute S19A-only date-balanced models with the same penalty,
   no tuning. Report leave-date-and-neighbors-out S19A and unchanged
   transfer to both S04 and S62R. These are annotation streams, not
   known dialogues. The role-specific result stands regardless.
3. S62R: use all 33 Remote/*.xls pinned by paired-opening.sha256,
   worksheet one all rows, nonblank times in column order, at least
   two as in [remote shortage](../remote_shortage.py). Use first as
   onset. Train-validity rule 3–41 clicks and positive gaps applies.
   Never bridge files. Dates from the [date audit](../remote-shortage-checks.md#L860):
   CETI22-027 July 9 2022, CETI23-070,086,104,109,116,157,184,192,205,
   221,225,232 on March 1,2,3,4,4,7,10,10,13,13,13,15 2023 respectively.
   All other files together are one undated sensitivity group outside
   training and excluded from date scores. No identity or independence
   inference. Verify all remote checksums before scoring. Require
   gains over X,U,wrong order and persistence on average in S19A,
   both May dates and >=5 documented remote dates with majority and
   leave-one-date-out gains there. Otherwise retire order transfer or
   mark inadequate data. No model selection on remote cases.

### After pooled scores · weighting audit

The independent check already saw a change of sign on the documented
remote sample for O vs U under row weighting. Explain this sensitivity
by reporting each date and removing one file at a time with fixed
predictions. Also compare plain mean and median of the last three y,
with no reference to order, against U and O across each pooled panel.
These are explanations only. Do not change the decision.

## 2026-12-23 · Post-score attribution correction

[Denis's review](https://github.com/DenisSergeevitch/whales2human/pull/1839#pullrequestreview-6471746785)
already supplied the expected counts, errors and swap ranks. Follow
[Which recordings count](../README.md#which-recordings-count). Mark both
S19A Whale 1 credits disputed for same date, different tags, equal count,
3–41 clicks, positive used gaps and absolute difference strictly below
.002 seconds on every gap (Decimal readings). No onset condition.
Repeat with inclusive tolerance. Drop any existing six-mark case touching
a disputed row. No bridging or replacement. Omit the entire S04 sheets
sw140b_Coda_27 and sw143a_Coda_8 as in [#1418](../../theories/failed/wearer-physics.md).
Rebuild disjoint selection on survivors. Refit and regenerate swaps
in original surviving order. Additionally exclude cases whose earlier
B counts within ten seconds include any disputed start. On the latter
repeat keeping only the lexicographically first tag per S19A date,
chosen before case selection, then the last. These restrictions check
the role-specific comparison. Pooled rows have no wearer attribution.
