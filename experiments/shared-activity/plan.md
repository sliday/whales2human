# T02 · Can one activity state forecast both roles?

2026-12-23 · @Nafarion with OpenAI Codex · exploratory, before scores.
[#1828](https://github.com/DenisSergeevitch/whales2human/pull/1828)
found a small post-score period gain. [#1830](https://github.com/DenisSergeevitch/whales2human/pull/1830)
failed to transfer signed changes. [#1810](https://github.com/DenisSergeevitch/whales2human/pull/1810)
examined wearer state and [#135](../../theories/failed/type-switch.md)
examined copying. Here we ask whether **one latent process** predicts
the next joint activity pattern better than two independent processes,
then forecast transitions and test a specific possible cue. Common
recording quality, block selection and long-lived role imbalance compete
with a common behavioral state. No new localized corpus in issue #1062.

## Observation and timing

Same exploratory data, clock and assignment as #1830. All S19A dates
dm106,114,119,061,078,085,090,091,097,100,103,115,133,134 including spent
days. Group by tag and REC, split sw061b00 by unique sw061b S01 REC
characters 7–9 within .0001 s of TsTo. Use Whale 1 and 2 starts, ignore
other roles. May 20 and 23 2018 S04 transfer uses 27 launch files per
inputs.sha256 excluding sw140b 19,21,26. First sheet rows from 2,
exclude sheets with any column B outside 0/1, earliest nonempty click
from E onward, skip blank trains. Focal 1 maps to wearer, 0 to other.
One block per sheet. All clocks in recorder seconds, no offset.
Other labels may combine callers. No proof of audibility or perception.

Sort pooled marks within block by time then row. Split on gaps >30 s
as in [May joining](../may-wearer-join-plan.md). From first onset,
take complete nonoverlapping 8 s bins [left,right) with right <= last
onset. At least three bins per segment. Include empty bins. Counts are
annotation activity only. High = >=2 starts per role per bin (roughly
one 4 s cycle per call). Joint code 2*wearer-high + other-high.
At the end of bin j (from second bin onwards) forecast j+1. A later
mark determines sample inclusion only. Recheck 1 and 2 with grid shifted
4 s, and separately in blocks with no S19A third roles. No silence claim.

## 1 · Shared mode

Fit two-state hidden Markov models. Shared model has two independent
Bernoulli emissions conditional on one state. Independent model fits
one two-state chain per role. Start state prior fixed half, transition
matrix diagonal .85 off-diagonal .15, initial high probabilities .2
and .8 per role. Perform 20 Baum-Welch updates with one pseudocount
per transition and per Bernoulli outcome per state, reset each segment,
pool training counts without date weighting. Use forward filtering only
for forecasts. Compare joint negative log probability in nats to
independent chains, constant empirical joint distribution and first-order
four-symbol Markov chain (add one to each cell of each frequency table).
Challenge: replace other role history by cyclic one-bin forward shift
within segment, freeze fitted shared parameters and score real outcomes.
Placebo can use future data. Require both high probabilities larger in
the same state in all fits. Inspect role marginal Brier losses.

## 2 · Transitions

Observable transition = next joint code differs from current. Use
1 minus predicted probability of current code, Brier loss. Test whether
shared filter beats independent, Markov, shifted and a constant training
transition fraction (add one success and one failure, same forecastable
bins). Separately report moves from and into code 3. This observable
test avoids scoring against model-generated state labels.

## 3 · Possible signal

At same boundaries with a wearer mark in current bin, take latest by
onset and row. Require valid completed train by boundary. S19A use
3–41 clicks and first n−1 positive ICIs summed from onset. S04 require
3–41 listed times matching column A, last strictly before boundary.
Require S19A end strictly before boundary too. Target both roles flip
their high/low status next bin (code becomes 3-current). Also count
co-directional flips (0 to 3 or 3 to 0) vs swaps.
Fit linear ridge baseline on current and previous two high flags per
bin (4 flags total), two raw counts in current bin, time since wearer
onset, duration and current both-high flag. Add five-click indicator,
a portable class across annotations. Separately test S19A exact
guy_coda_type 1+1+3 and 5R1 jointly vs baseline plus five-click flag,
using same windows. No S04 type labels. Control rotates added features
forward one opportunity per segment, wrap singleton unchanged, train
and test. Also check dropping singleton segments. Center and scale
by weighted training population SD (below 1e-10 use 1), date weights
sum to one per date, minimize summed weighted squared error plus .5
times squared slopes, free intercept, clip to [0,1]. Brier vs baseline,
rotated and constant training date mean. Expect lower error, no
direction chosen for coefficients. Report rare outcomes explicitly.

## Decision

Leave each S19A date and its calendar neighbors out of training.
Apply all S19A fits unchanged to S04. Each date gets equal weight in
scores. Require >=5 S19A dates, lower loss than every control, majority
date wins against each, positive gain deleting any single evaluation
date (fixed fits), and wins on both May dates. For signals require
>=20 events across >=5 S19A dates, >=1 per May date. Exact labels
remain exploratory without transfer. Missing support is inconclusive.
Report counterexamples and deletion ranges. No independent replication.

## 2026-12-23 post-score challenges

Primary shared model lost 1.24043 vs 1.20064 nats and its all-date
emissions mostly separated the wearer. The five-click cue lost
.15415 vs .15130. The first input attempt stopped before fitting on an
out-of-range click count. Enforce the planned 3–41 gate before ICI lookup.

1. Resolve capacity confounding. Fit a four-state joint HMM initialized
at the product of both trained chains, lexicographic state order 00,
01,10,11. Allow arbitrary transitions, keep two Bernoulli probabilities
per state free, start uniform, 20 further EM steps, same pseudocounts.
Compare to separate filters on identical forecasts. Refit shared with
reversed second-role initialization (.8,.2) to probe local solutions.
2. Quantify usefulness of separate-filter transition forecasts against
constant change rate, empirical Markov and static joint frequencies.
Report calibration in [0,.5) vs [.5,1] bands. Test transfer beyond
long-lived recording differences by a running within-segment joint
histogram (unit pseudocount each, only bins through decision).
3. Restrict to codes 0 and 3, so both flipping means a same-direction
change. Refit five-click comparison. Also fit one extra indicator per
S19A type present on >=3 training dates (missing or NOISE excluded)
over baseline with five-click indicator, same ridge and rotation of
full added vector. No per-label selection by outcomes. Report leading
label counts. No transfer claims for labels missing in May. These are
falsification checks only. Stop after these and independent verification
on this material, without tuning bin widths or targeting rare subgroups.

### 2026-12-23 · Response to an independent decomposition

[@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/1837#issuecomment-7974846405)
already reported that hiding the partner history does not hurt average
wearer log loss. Verify that main-panel calculation using our original
fits, keeping both the segment selection and future test flags unchanged.
Use the four-state fit. Forecast each role separately with own past only
(integrate the other emission out at every step), and reveal the other
past one bin, two bins or all bins back, i.e. the last k observed flags.
Compare marginal log losses at the same boundaries. Sum both role losses
at each level. Decompose separate minus joint loss into changes in fit,
revealing just the latest bin, adding the preceding one, adding the
rest, and scoring the joint distribution instead of the product of its
marginals. Report by date and equal-date averages as before. All outcomes
already seen. No criterion change or biological interpretation.

## 2026-12-23 · Attribution correction after review

[Denis's review](https://github.com/DenisSergeevitch/whales2human/pull/1837#pullrequestreview-6471911442)
identified sw133b with no labelled wearer and shared views. He supplied
a partial exclusion comparison of 701 forecasts, 1.28693 vs 1.23586.
Keep the initial output reproducible as original and that comparison
as review (exclude sw133b, sw119b, sw090b and sw091b only). Also show
removing only sw133b as labelled. Replace the main analysis with one
tag per S19A date, alphabetically first among tags with a Whale 1
label. Last is a sensitivity. Before selecting views, flag both sides
of all equal-length, 3–41 click, positive-gap Whale 1 matches on
different tags that date with every gap strictly within .002 s using
decimal inputs. Drop those starts from the selected tag before building
segments. Report how many original starts are lost. Also exclude
sw140b_Coda_27 and sw143a_Coda_8 as disputed in S04 as in #1839.
Keep otherwise eligible, distinct May launch sheets (no repeated
exchanges found by reviewer). Recompute everything. No change to
original criteria. A deleted mark can lower measured activity.
