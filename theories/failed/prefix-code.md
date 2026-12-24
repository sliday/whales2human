# T-1815 · Coda types are not prefix-free; ordered templates lean toward prefix nesting

**The frozen hypothesis fails.** Shorter coda-type templates are not kept apart from the openings of longer types in the same clan. In the Pacific primary panel, ordered real rhythms produce **more** prefix collisions than repertoires with the same interval multisets randomly reordered. Filtered Dominica templates also exceed their decoy median, with some overlap in the decoy distribution and no 5% reversal after unclassified calls are removed. This opposite pattern is a post hoc structural lead, not confirmation of a new prefix-nesting hypothesis and not evidence that whales use nested prefixes.

2026-12-23 · exploratory · @siriusfreak with Kimi · [#1815](https://github.com/DenisSergeevitch/whales2human/pull/1815) · [plan](../../experiments/prefix-code-plan.md) · [scores and replay](../../experiments/prefix-code-results.md)

## Why ask

A prefix-free repertoire would make boundaries less ambiguous: a complete short coda would not also look like the beginning of a longer one. The idea resembles a comma-free code, but this test covers only type prefixes, not decoding concatenated calls.

The strongest alternative is that click count, duration and the multiset of gaps already determine the collisions; ordering should add nothing. The decoys therefore preserve each type's gap multiset, total duration and clan/type membership while permuting its order.

## Frozen method

For every clan × type, take the elementwise median rhythm, requiring at least five calls on two recording dates. Groups with mixed click counts are excluded explicitly. For each shorter A and longer B in one clan, fit one scale equal to the **upper median** of `B_i/A_i` over A's gaps. A collision requires `0.5 ≤ s ≤ 2` and every scaled gap of B's opening within 10% of A.

Generate 200 repertoires that independently permute every template's gaps, seed 20261224. The rule, coverage and thresholds preceded collision scoring.

## Corrected primary result

| Archive | Clans | Templates | Ordered pairs | Real collisions | Real rate | Decoy median | Decoy 5th percentile | Decoys lower / tied / higher |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S02 Pacific | 7 | 326 | 6,983 | **561** | **8.034%** | **6.172%** | 5.757% | **200 / 0 / 0** |
| S01 Dominica | 2 | **33** | **265** | **27** | **10.189%** | **7.547%** | 5.660% | **193 / 2 / 5** |

Real rates exceed, rather than fall below, the decoy medians by 30.2% and 35.0% relatively. Every S02 clan omission leaves the real rate above the decoy 5th percentile, the opposite of G3. S02's clan rates range from 1.998% (PALI) to 24.051% (REG), so the overall excess is not one clan alone. In S01, EC1 has 13/224 collisions and EC2 14/41; both omissions retain real above p5.

Examples include S02 REG type 512 against the openings of longer REG types 62, 71 and 86. The [committed collision list](../../experiments/prefix-collisions.csv) gives all 561 S02, 27 S01 and 10 S782M collisions with group, both types, gap counts and scale.

Sensitivities:

| Panel | Real | Decoy median | Decoys lower / tied / higher |
|---|---:|---:|---:|
| S02, 5% tolerance | 3.909% | 2.678% | 200 / 0 / 0 |
| S02, 15% tolerance | 12.230% | 9.552% | 200 / 0 / 0 |
| S02, type templates with ≥10 calls | 9.569% | 7.139% | 200 / 0 / 0 |
| S01, 5% tolerance | **1.887%** | **1.887%** | 56 / 46 / 98 |
| S01, 15% tolerance | 18.113% | 13.396% | 200 / 0 / 0 |
| S01, type templates with ≥10 calls | 9.796% | 7.347% | 192 / 3 / 5 |

S01's stricter 5% comparison now has five real collisions and a five-collision decoy median; 46 decoys tie real. The previously reported reversal was produced with unclassified `-NOISE` templates and is superseded.

## Interpretation

The data reject the frozen prefix-free prediction. The Pacific primary panel instead suggests **prefix nesting** in annotated type templates: longer calls retain ordered openings that resemble shorter types more than interval-permuted controls do. Dominica is smaller and has decoy overlap. Shared rhythm construction, slow endings, tempo drift, catalogue clustering and annotator boundaries can all contribute. This test cannot distinguish them.

No individual coda, caller or recipient was identified. No whale is shown to recognise a prefix, predict an ending or use a code. The opposite direction was found only after scoring, so confirming prefix nesting requires a new frozen test on independently segmented repertoires, not a relabelling of this result.

## Frozen Mediterranean transfer of prefix richness

After the opposite direction was seen, a [second plan](../../experiments/prefix-rich-transfer-plan.md) froze prefix-rich and applied the same rule to S782M dialect/type templates not used to choose the lead. Corrected coverage is **48 assigned-dialect templates on two dialects and 466 ordered pairs**.

**The lead failed transfer.** Only 10 collisions occurred: real **2.1459%**, decoy median **2.3605%**, decoy 95th percentile **3.6481%**. Real was 9.1% below the median and 140/200 decoys scored at least as high. All three support gates failed. Both assigned-dialect omissions failed.

At 5% tolerance real was 0.4292% against 0.8584% for decoys. At 15%, real was 4.9356% against 4.0773%, but 46/200 decoys scored at least as high, so this sensitivity does not rescue the transfer. The ≥10-call type-template panel gave real and decoy median both 3.5433%.

Prefix richness is therefore **not a general cross-catalogue property**. It remains a Pacific template lead with weaker Dominica support; Mediterranean gives no confirmation. Shared annotation and type-construction methods remain plausible reasons for differences among catalogues.

## Verification and corrections

Implementation issues were corrected openly and old outputs retained as superseded history:

1. The first decoy routine accidentally reused original pair gaps, making every null replicate identical to real. Correcting template lookup changed only the decoy distribution.
2. Independent review found that the scorer averaged the two middle scale ratios instead of using the frozen upper median, silently truncated mixed-click-count groups, omitted an eligible two-click type and reused full-repertoire permutations for clan omissions. These were corrected to the plan; mixed groups are named and omitted decoys are regenerated from retained templates only.
3. **Post-scoring filter correction:** maintainer review found 12 unclassified `-NOISE` S01 templates, involved in 43 of the old 70 collisions, and 371 S782M rows whose `NA` label had been treated as a third dialect. All `-NOISE` types and the parent `UNKNOWN` labels are now excluded. Corrected S01 is 27/265 against median 7.547%; its old 70/482 panel and 5% reversal are superseded. Corrected S782M is 10/466 against 2.361%; its old 10/479, three-label panel is superseded. Frozen plans were not edited.

The original sensitivity phrase “individual call templates” was imprecise. The implemented sensitivity uses **clan-type median templates from groups with at least ten calls**, not every call as a template. This wording correction is post hoc and does not enter any gate.

A second implementation independently rebuilt the earlier templates, collisions and permutation distribution and found the plan mismatches above. The corrected filtered panels and all 598 collision rows have a separate independent audit recorded in the [experiment results](../../experiments/prefix-code-results.md#independent-check).

## Next decisive test

Use independently segmented, unseen coda repertoires with unclassified calls removed before scoring. Freeze the prefix-rich direction and test whether a recipient is more likely to delay or change its response after an ambiguous nested opening than after a matched non-nested opening. This structural result alone shows neither listener behaviour nor meaning.
