# T-600 · A change of tempo barely changed the forecast

21 December 2026 · @weals-theater with OpenAI Codex ·
[#600](https://github.com/DenisSergeevitch/whales2human/pull/600)
· [Plan before scoring](https://github.com/weals-theater/whales2human/commit/a5e87d02a23b2a91f79b7d936a9e7455bb5b720b)
· [Replay](../../experiments/README.md#tempo-changes-between-buzzes)

**Inconclusive.** On 212 pairs of feeding buzzes in 2024, adding
the tempo change from the previous buzz reduced Brier error by
0.079%. We had required at least 1%. Six of nine tags did worse.
We set aside the proposed update. This says little about whether
a different animal could hear or respond to the clicks.

## Question and timing

At the marked last click, does a higher median rate than in
the immediately preceding buzz make a vertical reversal less
likely? A rapidly pursuing whale might continue in the same
direction. But the current pursuit and previous movement may
already tell us this. Compare the signs of vertical motion
before and after as coded in the public tables. Their difference
does not locate a turn. The boundaries were supplied retrospectively.

[Zaffina and colleagues](../../SOURCES.md#s600z-dominica-movement)
reported differences in movement by tactic. The new test asks
what the last tempo adds to a held-out probability. [#590](https://github.com/DenisSergeevitch/whales2human/pull/590)
used the same events to predict a pause. [#601](https://github.com/DenisSergeevitch/whales2human/pull/601)
tests order *within* one buzz. [T-179](repeated-buzz.md) concerned
a second whale in Norway. We use one wearer, with no second
source or recipient identified.

## Which pairs qualify?

Require consecutive order numbers on the same tag in the same
dive. Never jump over a missing number. A buzz may be the current
event of one pair and the predecessor of the next. These pairs
stay in the same split.

- Fit on DSWP 2014–18. Of 3,686 events, one lacks a rate.
  Requiring complete pairs leaves 3,413, with 1,165 sign changes
  across 243 dives on 34 deployments of 20 individuals.
- Evaluate on Project CETI 2024. Of 336 events, 105 have no
  movement, leaving 231 on ten tags. There are 212 qualifying
  pairs in 18 dives on nine tags, 79 with different signs. The
  remaining 19 events have no eligible predecessor. No zero
  signs in either sample. Missing movement is never persistence.
- Years separate recordings. Both collections are from Dominica.
  The same whales may recur. No identity crosswalk or independent
  dates by tag are available. These are reused data.

## Forecast and attempted disproof

Fit a linear probability model to direction, signed and absolute
vertical speed before the buzz, log(1 + order), log duration,
log click count, log median rate, log(1 + ramp duration) and
mean depth. Add log(current rate / prior rate). Standardize on
training individuals with equal weight, penalize squared slopes
by .01 and clip to [0,1]. The positive fitted coefficient
(+.00694 per natural-log unit) runs against our expectation.

| Test on CETI | Pairs | Without change | With change |
|---|---:|---:|---:|
| Equal tag weight | 212 | .199570 | .199412 |
| Pooled events | 212 | .209375 | .209336 |
| Account also for the previous buzz's other features | 212 | .202312 | .202903 |
| Complete triples, immediately preceding rate | 194 | .201431 | .201362 |
| Same triples, rate two buzzes back | 194 | .201431 | .201094 |

Lower Brier scores are better. Always predicting persistence
scored .356862 and training prevalence .229971 on the primary
weights. With other history the small gain reversed. Among
3,146 training and 194 test triples the more distant rate did
better, weakening a story specific to the adjacent change.

The gain .000158 had a 95% paired tag bootstrap interval of
−.000049 to .000420. Dropping one tag at a time left .000046
to .000196. In 1,111 of 10,000 within-dive cyclic alignments
including the observed case, error was as low or lower. Rotating
prior rates can also break their association with other inputs.
These checks describe nine correlated records, with limited
power for a small change.

Of 212 events, 98 improved, 110 worsened and four tied. The
largest weighted help and harm both came from U009 in dive V013,
both true changes. At CSV row 194, probability increased from
.549 to .557. At row 196 it fell from .546 to .543. On U011,
the largest tag with 62 events, error rose by .000005.

## Is the ratio a distinct cue?

Given log current rate, subtracting log prior rate spans exactly
the same linear model as adding log prior rate. With zero penalty
the two predictions agree (.199467 in both). With the planned
penalty, the prior-rate model scores .199425. Different penalties
on the same information can produce a small apparent advantage.
Within DSWP, holding out each individual across deployments,
the released label score worsened from .198820 to .199039.

## What if the motion is measured strictly later?

The [paper's DSWP Results](https://www.biorxiv.org/content/10.64898/2026.07.29.741536v1.full#p-28)
describe windows around onset. We checked 228 reconstructed
paths. Of 3,686 events, 197 have no path and two further events
lack full comparison windows. On 3,487 events, ten-second
depth slopes after the last click matched the released later
sign 3,422 times, versus 3,103 after the first click. Where
the two disagreed, the last click matched 375 of 431. Mean
absolute discrepancies from reported velocity were .038 and
.234 m/s respectively. Rounding down instead of to nearest
sample gives 378 of 434. The end looks more consistent with
the public DSWP fields. This does not recover the private
pipeline or establish the window for CETI.

On 3,233 DSWP pairs, compare a ten-second slope ending just
before onset with a ten-second slope starting at least .2 s
after the last click. We held out whole individuals. All 20
contributed, with 32 tags in 226 dives. There were 1,083 sign
changes. With recent two-second signed and absolute motion
in both models, adding tempo change raised error from **.184448
to .184592**. Without recent motion, .206685 → .206762.

The [added check](https://github.com/weals-theater/whales2human/commit/d4cb0df457bd0f3e5a5d5b6e9460a040f9bba79d)
separated events by whether the two seconds just before the
decision still agreed with the earlier direction. Among 2,412
with agreement, 399 changed sign and error rose .136871 →
.137087. In the remaining 821 there were 684 changes. Much of
the movement was already visible by the time the buzz ended.

Codex designed and ran the comparison. An independent augmented
least-squares replay matched both probabilities on 14,560 rows
across twelve variants within 4 × 10⁻¹³. The variants reuse events.
A separate depth extraction recovered the same 3,233 targets.
These are computational checks on the same files.

A stronger test would mark the decision prospectively on new
dated paths, predict only a turn starting later and compare
an adjacent buzz with an older one. Until then we would use
current motion before adding the change in tempo.

A [follow-up in #2395](ramp-direction.md) compared current ramp fraction
with prior ramp, cadence and motion. The planned forecast failed in
separate DSWP and CETI fits.
