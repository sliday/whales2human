# T-532 · Does the tag wearer prolong a coda that another whale starts calling into?

**Verdict: inconclusive (exploratory, reused recordings).** When another voice started a
coda while the tag wearer's coda was still running, the wearer's chance of stopping at each
further click hardly changed once its own click count so far, its current gaps and the
length of its own previous coda were taken into account. The fitted odds ratio on stopping
was **0.93** (date jackknife **0.71–1.23**); this near-null depends mainly on the current-gap
covariate (1.32 without it, see below). Rotated cues gave values as low as this 41% of
the time (p 0.41), and adding the cue did not improve held-out forecasts (−0.00010 nats per
click). The interval does not quite exclude a 25% prolongation (frozen bound 0.75), so the
test neither supports nor refutes the idea. With this precision "inconclusive" was the
expected outcome even with no effect at all (see [Power](#power-post-hoc)). This is a
reanalysis of [#42](https://github.com/DenisSergeevitch/whales2human/pull/42)'s recordings
with a different method, not an independent check.

Owner @Takexito · [#532](https://github.com/DenisSergeevitch/whales2human/pull/532) ·
[frozen plan](../../experiments/prolong-plan.md) · [scorer](../../experiments/prolong.py) ·
[independent checker](../../experiments/prolong_check.py)

**Later, 2026-12-24.** [T-2506](../failed/called-over.md) ([#2506](https://github.com/DenisSergeevitch/whales2human/pull/2506)) asked this again on partly the same tags, with codas matched on their whole rhythm and all callers. Of 485 codas in which the whale clicked on after the entry, 6 ran on (9.2 expected) and 4 stopped early (6.8 expected). That narrows the question for such codas. A stop at once and a change of rhythm stay untested, and nothing on this page changes.

## What was asked

Many animals lengthen a signal when another signal overlaps it. A sperm whale coda is a
short pattern of clicks. Its click count is mostly fixed by the coda type, but some types
vary in length, and [W04](../../discoveries/fourth-click.md) shows that the length can be
partly forecast from the coda's own opening. The question here: once another whale's coda
has begun during the wearer's coda, does the wearer keep clicking longer than it otherwise
would?

- **Prediction time:** each click k of a running wearer coda.
- **Caller:** any annotated non-wearer voice on the wearer's tag
  ([S19A](../../SOURCES.md#s19a-retagged-deployment)).
- **Recipient:** the tag wearer (`Focal` = 1).
- **Cue:** another voice's first click arrived after the wearer's first click and at or
  before click k.
- **Outcome:** click k was the last one (stop) or another click followed.
- **Baseline:** click index, the gap just completed and its ratio to the first gap, whether
  k equals or exceeds the length of the wearer's own previous coda (within 120 s), whether
  the wearer started into others' calling, and the others' activity in the minute before.
- **Predicted direction:** a lower stop chance after entry (negative β_z). An earlier stop
  would be the reverse direction, not support.

## Result

All numbers come from `python3 -I experiments/prolong.py "$D" --rotations 199 --jobs 3`.

| Quantity | Value |
| --- | ---: |
| Wearer codas (candidates) | 1,423 |
| Excluded: cross-tag duplicate (target) | 281 |
| Excluded: cross-tag duplicate in the last 60 s (history) | 82 |
| Excluded: missing gaps / wearer self-overlap / shared onset click | 1 / 0 / 24 |
| Retained codas | 1,035 (5 lose every step to the overlap screen, so 1,030 contribute) |
| Steps (coda × click) | 5,022; 129 abstain (ambiguous overlap), 0 abstain (flag after onset), **4,893 retained** |
| Stops | 983 |
| Cue steps / codas with a cue step | **908 / 260** |
| Raw stop rate, cue vs no cue | 229/908 (25.2%) vs 754/3,985 (18.9%) |
| β_z (full fit), odds ratio on stopping | −0.068, **0.934** |
| Date jackknife 95% interval of the odds ratio | 0.711–1.228 |
| Held-out gain (leave one date out) | −0.00010450 nats per step |
| Scored dates (≥ 20 cue steps) with positive gain | 3 of 8 |
| Rotation null (199 within-cluster rotations of the other voices) | mean β −0.024; p_pred 0.41, p_rev 0.60 |
| Dominant date 2015-03-02 (sw061b, 426 of 908 cue steps) removed from training | β_z +0.018 (odds ratio 1.02), gain on the rest −0.00039 |

The raw stop rate is **higher** after an entry. Part of that is expected without any
response: entries need time to happen, so cue steps sit at later clicks (most at clicks 3 to
5), where codas end anyway. Click index and own previous length explain only part of the
difference. Most of it goes once the **current gaps** enter the model (post hoc ladder after
review by @siriusfreak, [`prolong_review.py`](../../experiments/prolong_review.py) `--part ladder`;
date jackknife intervals):

| Covariates | Stop odds ratio for the cue |
| --- | ---: |
| Click index only | 1.39 (1.18–1.65) |
| + own previous length (`eq`, `gt`, `mm`) | 1.14 (0.89–1.47) |
| + current gaps (`lg`, `lr`) | 0.91 (0.67–1.25) |
| Full frozen model (+ `a`, `act`) | **0.93** (0.71–1.23) |
| Full model without `lg` | 1.32 (1.06–1.64) |
| Full model without `lg`, `lr` | 1.28 (1.03–1.58) |
| Full model + tag fixed effects | 0.96 |
| Full model + click × previous-length (`eq`, `gt` × k = 2…8) | 0.93 |

The near-null therefore rests on the gap just completed (`lg`): entered codas are slower at
the cue steps, and slow gaps go with stopping. Tag and own-length proxies for coda type barely
move it. Whether a slower gap is part of the wearer's response or part of its coda type cannot
be told from timing. (Earlier version: "With click index and the wearer's own previous length
held fixed, the difference almost vanishes." That was wrong: with those two held fixed the odds
ratio is still 1.14.) The reviewer reports 0.98 at the "+ gaps" step and 0.95 for click ×
previous length; our step order and interaction coding give 0.91 and 0.93.

### Breakdown by date

| Date | Retained codas | Steps | Cue steps | Codas with a cue | Stops at cue | Stops without cue | Held-out gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 84 | 354 | 52 | 20 | 19/52 | 63/302 | −0.00105 |
| 2014-04-24 | 29 | 114 | 28 | 10 | 9/28 | 19/86 | +0.00019 |
| 2014-04-29 | 4 | 16 | 0 | 0 | 0/0 | 4/16 | −0.00014 |
| 2015-03-02 | 394 | 2,114 | 426 | 103 | 92/426 | 285/1,688 | −0.00005 |
| 2015-03-19 | 66 | 293 | 31 | 10 | 10/31 | 55/262 | +0.00011 |
| 2015-03-26 | 196 | 853 | 200 | 64 | 52/200 | 131/653 | +0.00005 |
| 2015-03-31 | 61 | 258 | 23 | 8 | 8/23 | 52/235 | −0.00003 |
| 2015-04-01 | 21 | 141 | 7 | 2 | 2/7 | 19/134 | +0.00008 |
| 2015-04-07 | 15 | 63 | 1 | 1 | 1/1 | 13/62 | +0.00014 |
| 2015-04-10 | 69 | 311 | 57 | 18 | 14/57 | 49/254 | −0.00016 |
| 2016-04-12 | 47 | 205 | 54 | 13 | 13/54 | 32/151 | −0.00014 |
| 2016-04-24 | 7 | 14 | 2 | 1 | 1/2 | 6/12 | +0.00199 |
| 2016-05-12 | 21 | 86 | 19 | 6 | 6/19 | 14/67 | −0.00075 |
| 2016-05-13 | 16 | 71 | 8 | 4 | 2/8 | 12/63 | −0.00050 |

The script also prints the same table by tag. Counts are cases (codas and clicks), not
animals. sw061b alone holds 426 of the 908 cue steps and 103 of the 260 entered codas.

### Sensitivity (frozen in the plan, not used for the verdict)

| Variant | Cue steps | Odds ratio on stopping | Held-out gain |
| --- | ---: | ---: | ---: |
| Without sw061b (training and test) | 482 | 1.018 | −0.00039 |
| Entry counted only once 2 of its clicks have arrived | 549 | 1.400 (post hoc date jackknife 1.054–1.859; rotation p_rev 0.115) | −0.00009 |
| Entry within the last 1 s only | 866 | 0.835 | +0.000003 |
| Codas with any entering click within 5 ms of a wearer click dropped (absorption check; 48 codas) | 766 | 0.985 | −0.00027 |

The variants point in both directions. An entry heard for at least two clicks goes with
**earlier** stopping (1.40), and a very recent entry goes with later stopping (0.84). Choosing one
of them now would be selecting a rule from the same examples.

**Post hoc, after review by @siriusfreak.** The plan fitted no uncertainty for the variants.
We have now computed one for the 2-click cue with the frozen date jackknife and the frozen
199 rotations (same seed and draw order), using
[`prolong_review.py`](../../experiments/prolong_review.py). Its date jackknife interval is
**1.054–1.859**, which excludes 1 in the reverse direction (earlier stopping). The rotation
null does not support it: mean rotated β +0.041, p_rev 0.115 (p_pred 0.89). Under the frozen
rule a reverse result needs p_rev ≤ 0.05, so even as a primary cue this variant would not
count as a reverse-direction refutation. It is a sensitivity variant, not the verdict. The
two uncertainty measures disagree here; the rotation null, which keeps each tag's timing
structure, is the frozen test of direction.
(Earlier version of this paragraph: "We did not fit uncertainty for these variants and draw
no conclusion from them.")

## Post hoc: most "entries" are near-simultaneous starts

**Exploratory, added after review by @siriusfreak, same recordings.** These descriptions
and fits were chosen after the frozen result was known. They do not change the verdict.
Related: the onset-centred overlap starts in
[#457](https://github.com/DenisSergeevitch/whales2human/pull/457) and the near codas of
[T-124 (#124)](https://github.com/DenisSergeevitch/whales2human/pull/124).

**When the other voice enters.** For the 260 entered codas, the first other-voice onset
comes a median **0.32 s** after the wearer's first click (quartiles 0.17–0.53 s, range
0.003–2.26 s). Of these, 81 (31%) come within 0.2 s, 187 (72%) within 0.5 s and 245 (94%)
within 1 s. Of the 908 cue steps, 700 belong to a first entry less than 0.5 s after the
onset. The 199 frozen rotations give a mean of 333 such early cue steps (range 228–475) and
522 cue steps in all. Most of the observed cue is therefore the excess of near-coincident
starts already reported in #457 and T-124, not a voice joining a coda well under way.
Most "entries" are near-simultaneous starts.

**Whose voice.** With the [#71](https://github.com/DenisSergeevitch/whales2human/pull/71)
pulse-interval rule (coda IPI = median nonzero `IPI1`–`IPI40`; wearer signature = median
over ≥ 10 wearer rows on the tag; same voice if within 2δ, δ = 0.05 ms here),
**115 of 259** scorable first entries (44%) have the wearer's own pulse interval. They may be
echoes, double annotations or a whale of similar size. Timing does not tell which.

**Later, 2026-12-24.** [T-2524](second-voice.md) ([#2524](https://github.com/DenisSergeevitch/whales2human/pull/2524)) looked at the direction of the sound in two stereo hours of 2 March 2015, after its own planned test was undecided. Of 28 overlapping pairs in which the other voice has the wearer's interval, 24 come from two directions. There most of them are another whale. The 115 entries were not checked one by one.

**Early and late entries fitted separately** (post hoc split at 0.5 s after c_1; cue
replaced by two indicators; same model, jackknife and rotations):

| Fit | Early entry (< 0.5 s), 700 cue steps | Late entry (≥ 0.5 s), 208 cue steps |
| --- | --- | --- |
| Frozen covariates | OR 1.39 (1.06–1.82); rotation p 0.19 two-sided | OR 0.43 (0.25–0.73); rotation p_pred 0.005 (no rotation as low) |
| Without the gap covariates `lg`, `lr` | 1.61 (1.25–2.08) | 0.80 (0.57–1.14) |
| Plus own coda type × click (6 commonest `guy_coda_type` labels × k = 2…8) | 1.28 (0.91–1.81) | 0.55 (0.29–1.06) |
| Only `1+1+3` codas (626 codas, 2,437 steps) | 0.95 | 0.96 |

We do not read this as two opposite effects:

- The late association depends on the gap covariates. Without `lg` and `lr` it is 0.80 and
  its interval includes 1.
- Late-entered codas were already slow before the entry. The last wearer gap before the
  entry sits at a median percentile of **0.81** among all retained steps at the same click
  index, against **0.31** for early entries (73 and 64 codas; 123 early entries come before
  the second click and have no gap yet).
- A coda-type diagnostic weakens it, and within the commonest type, `1+1+3`, neither early
  nor late entries change the stop odds. The coda-type label is assigned from the whole coda,
  so it uses later clicks and serves only as a diagnostic.
- Rotation keeps the wearer's timing fixed. It does not keep any link between when another
  voice enters and which coda type the wearer is producing. The late-entry rotation p
  therefore does not exclude coda-type mix. The pooled rotation null of the frozen test
  shifts the whole cue and remains a fair comparison for the pooled β_z.

Our numbers differ slightly from the reviewer's for two diagnostics whose definitions were
not fixed. For the type × click fit the reviewer reports late 0.78 (0.51–1.19); we use the
six commonest types × k = 2…8 and get 0.55 (0.29–1.06). For the pre-entry percentile the
reviewer reports 0.59 vs 0.25; we rank the last completed gap before the entry against all
steps at the same click index and get 0.81 vs 0.31. The direction is the same in both.

## Cross-view duplicates

The same coda can appear on two tags recorded on the same day. We flagged both copies when a
wearer row and a row on another tag of that date had equal click count and every gap
within 2 ms. That flagged 457 rows (281 of them wearer rows). The rule removed **363 of
1,423** candidate codas: 281 as flagged targets and 82 because a flagged row lay in the
preceding 60 s. No step was cut by a flagged row starting after the onset. Flagged rows never
count as a cue.

## Independent check

A separate agent wrote [`prolong_check.py`](../../experiments/prolong_check.py) from the
frozen plan alone, without reading the scorer. It has its own CSV reader, exact `Fraction`
times, its own selection loop and its own Newton solver for the same penalized
objective (same features, penalty λ = 1, loss, rotation seed and draw order). It
reproduced all 1,423 case dispositions, the 5,022 steps and abstentions, and the
4,893-row step table (tag, line, click, outcome, cue) **exactly**. It matched β_z, the
held-out gain, every per-date gain, the jackknife interval, the dominant-date refit and
both rotation p values to 8 decimals, and gave the same verdict. The only disagreement
was in the absorption diagnostic. The first scorer version also counted other rows that
entered only during abstained steps, and dropped 63 codas instead of 48. The plan defines an
entering row as a cue at a retained step, so we corrected the scorer to match the checker
(odds ratio 0.970 → 0.985). That diagnostic is not part of the verdict. The checker
lists 18 places where it had to interpret the plan in its docstring. None changes a frozen
number.

## Power (post hoc)

Added after review by @siriusfreak ([`prolong_review.py`](../../experiments/prolong_review.py)
`--part power`, normal approximation on the frozen jackknife SE).

- The date jackknife SE of β_z is 0.139. With 80% power at two-sided 5% the test detects
  stop odds ratios of about **0.68** or **1.48**. Smaller effects, such as the 25% change of
  the frozen bound, are below its resolution.
- If the true odds ratio is 1, the refutation rule (β_z ≥ 0 and lower bound > 0.75) fires
  about **50%** of the time, because its bound is met whenever β_z ≥ 0. Under a true 0.9 it
  fires about 22% of the time, and under 0.8 about 5%. "Inconclusive" was therefore an
  expected outcome under no effect, and it says little either way.
- Units: 908 cue steps from 260 codas on 14 dates; sw061b holds 426 cue steps and sw085a 200.
  The interval rests mainly on these two tags.

## What this does and does not show

- It is a **reanalysis** of [#42](https://github.com/DenisSergeevitch/whales2human/pull/42)'s
  recordings with a different method, not an independent check. S19A re-annotates the S01
  dialogue tags, and only sw103a is new. (Earlier version: "It is an independent check of
  #42, using a different method on largely the same recordings." Corrected after review by
  @siriusfreak; the frozen plan keeps its original wording.) #42 found that an entry did not forecast an early
  ending. Here, with the wearer's own previous length and current gaps in the baseline, an
  entry also did not forecast a later ending. Both results are consistent with the wearer
  finishing its coda as planned. Neither excludes small effects. Here the interval still
  allows a 29% drop or a 23% rise in the stop odds.
- **Strongest rival: annotation.** When two click trains overlap, an annotator may assign
  some of the other whale's clicks to the wearer's coda, or cut a long coda in two. Timing
  alone cannot separate this from behavior. The absorption check bounds only the first case.
- Other voices are local annotated roles, not identified whales. A click on the wearer's tag
  does not show that the wearer attended to it.
- The recordings have been used by many earlier tests. This is not a replication.

## Next decisive test

The test needs new tags, with the same frozen model and both directions reported. It also
needs codas whose overlapping clicks were checked from audio, so that click assignment
during the overlap does not depend on timing. More than one dominant tag is needed. Today
sw061b holds 426 of the 908 cue steps and sw085a another 200, so two tags carry 69% of
them. The design should also be powered for its refutation bound: with the present
precision the rule refutes in only about half of the runs when there is no effect.
