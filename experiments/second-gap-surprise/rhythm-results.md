# H03 · Does a surprising opening predict a rhythm switch?

**The forecast failed on development.** Adding conditional surprise
increased the mean squared probability error (Brier score) by 0.24%.
All 13 development switches occurred on 2 March 2015. The later panel
had only two switches, too few for the planned test. These data leave
open whether the whales respond to unexpected timing in other ways.

[Plan](rhythm-plan.md) signed at `1eb2007`, [validator](rhythm.py)
at `c71d488` before scoring, [independent check](check_rhythm.py)
at `a36e213`. Exploratory analysis on the same recordings as [H02](results.md).

## What counted as a switch

At the third marked click of a non-wearer (A), predict a change between
the tag wearer's (B) previous and next recorded openings. In each opening
divide the second gap by the first. A switch means the larger of those
two ratios is at least 1.25 times the smaller. Speeding up both gaps
uniformly leaves the ratio unchanged. The threshold was fixed in advance.

We kept H02's 186 selected returns in (0.1, 5] seconds and required
15–600 ms gaps in both B triples. Seven earlier triples finished too late
(five development, two later), and one later case had an invalid prior
opening. This left 140 and 38 cases across 30 and 17 recording segments.
No call was substituted. Only annotated returns are represented.

## Prediction results

Lower scores are better. Each date has equal weight. Each development
forecast excludes that date and any other date with the same identified
wearer. Later forecasts use only development data with the same wearer
exclusion. Ridge models use training-only scaling, penalty 10 and switch
probabilities clipped to [0, 1]. Return latency is never a predictor.

| Model | Development | Later |
|---|---:|---:|
| Training switch frequency | 0.029980 | **0.153324** |
| B pace and prior rhythm | 0.030432 | 0.165831 |
| Add A's raw timing and activity | **0.029109** | 0.167310 |
| Add marginal rarity and history support | 0.029805 | 0.166124 |
| Add conditional surprise | 0.029877 | 0.166019 |

Development met the planned minimum counts with 13 switches, 127 repeats,
seven dates and 125 cases eligible for shifts. The error increase fails
the predeclared rule. The later error fell 0.063%, below the 2% target.
Its two switches fall short of the five required, so that panel alone is
inconclusive. Only three of seven dates improved in each panel.

| Date tag | Switches / eligible | Marginal Brier minus full Brier |
|---|---:|---:|
| 106a | 0 / 5 | −0.0005412 |
| 114b | 0 / 4 | +0.0000152 |
| 119a | 0 / 3 | +0.0000277 |
| 061b | 13 / 90 | 0 |
| 078a | 0 / 11 | −0.0000431 |
| 085a | 0 / 20 | +0.0000576 |
| 090a | 0 / 7 | −0.0000173 |
| 091a | 0 / 17 | +0.0000040 |
| 097a | 1 / 4 | −0.0000727 |
| 100b | 0 / 7 | −0.0000235 |
| 103a | 0 / 3 | −0.0000038 |
| 115b | 0 / 3 | +0.0007460 |
| 133a | 1 / 1 | +0.0000933 |
| 134a | 0 / 3 | −0.0000104 |

The largest date, 061b, explains the difficulty. Holding it out left
50 training examples with zero switches. Every model predicted zero for
all 90 cases that day. Refitting without 061b gave zero gain in both
panels, with Brier scores of 0 and 0.178571. The fitted development slope
fell from +0.001196 probability per bit to zero. On the later panel, one
switch on 133a received a full date's weight despite being its only case.

## Checks specified in the plan

Relative gains below compare conditional surprise with marginal rarity.
Positive means lower error. The first four rows restrict the original
predictions. The final row reruns selection and fitting on the overlapping
S01 annotations, which lack 103a.

| Check | Development n, gain | Later n, gain |
|---|---:|---:|
| Return more than 300 ms later | 124, −0.192% | 33, +0.061% |
| Agreement with S01 on roles, starts and opening gaps | 138, −0.248% | 34, +0.135% |
| Other mark within 2 ms of either B triple | 20, −0.050% | 4, +0.181% |
| Excluding those collisions | 120, −0.231% | 34, +0.052% |
| S01 recount | 137, −0.499% | 36, −0.804% |

- Dropping one date from the mean at a time gave absolute gain ranges
  of −0.000093 to +0.000007 and −0.000002 to +0.000134.
- Comparing actual surprise with every nonzero circular shift within
  recording segment and A role gave Brier scores of 0.031770 vs 0.031568
  on 125 movable development cases and 0.095461 vs 0.095596 on 30 later cases.
- For the continuous absolute log-ratio change, unbounded ridge predictions
  gave MSEs of 0.009765 and 0.009796 on development, 0.049060 and 0.050597
  later, in marginal then conditional order. Both errors increased.

## Reproduce

Use the [pinned S19A and S01 inputs](results.md#replay) and
the [root replay commands](README.md#repeat-it). The seven H03 tests
include exact thresholds, time ordering, collisions and grouped splits.
A seeded synthetic control recovered a planted effect (49.92% error
reduction) and gave a 1.57% error increase with noise alone.

The separate checker starts with the H02 case list, rereads S19A, uses
exact fractions for labels and fits by coordinate descent. It recovered
the same 178 cases from 186, all switch and collision flags, and all
switch probabilities within 5 × 10⁻¹². It does not independently select
H02 cases from the full corpus. Both panels reuse previously studied dates.
A new test needs independent recordings with switches distributed across
dates and wearers so held-out folds retain positive examples.
