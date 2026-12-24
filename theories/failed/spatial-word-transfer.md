# T-2073 · Do partner spatial words transfer across Map Task roles?

@SeiOkami with Codex · [#2073](https://github.com/DenisSergeevitch/whales2human/pull/2073) · 2026-12-23 · [Plan](../../experiments/spatial-word-role-plan.md) · [Replay](../../experiments/README.md#t-2073-spatial-word-role-control)

**The historical primary passes its numerical human-control rule, with an important interpretation limit.** Across 3,260 eligible spatial-word opportunities in 16 already-used participant groups, 2,927 belonged to group×target-role×target-move strata with at least five events. The equal-group mean partner-minus-own match difference was +0.10959; 14/16 groups were positive, and every leave-one-group-out mean remained positive (+0.09762 to +0.11925). The frozen shuffle tail was 0/999 (`p = .001`) across 574 non-singleton shuffle cells. The 999 shuffled statistics averaged +0.088419 (sample SD 0.003243), about four-fifths of the observed +0.10959 difference.

All 16 groups had at least 20 eligible opportunities; 157 group×role×move strata met the five-event rule. By target role, giver-cue→follower-target (`f`, 1,396 scored opportunities) gave partner match 0.2629 versus own-history match 0.4993 (difference −0.2364). Follower-cue→giver-target (`g`, 1,531) gave 0.4095 versus 0.2319 (+0.1777). The positive aggregate is therefore role-asymmetric.

**The shuffle does not establish transfer.** Opportunity selection requires partner and own-history candidate words to differ, but a shuffle can assign the target a partner candidate equal to its own-history candidate. Thus the `p = .001` decoy contrast does not preserve that eligibility relation and cannot show that a real partner cue changed the target’s next word. The partner candidate always ends later than the own-history candidate by construction, so recency can favor the partner even without a partner-specific effect. Shared route progress and instruction content also remain plausible explanations. The annotations have move labels but lack timed physical route direction.

Post hoc sensitivities are disclosed separately: adding target role to shuffle cells but retaining small cells kept the mean +0.10959 (`p=.001`); dropping cells smaller than five without target role changed it to −0.07162 (855 scored opportunities, 125 cells); doing both gave −0.07236 (845 scored, 123 cells). These are not the primary result.

## Implementation corrections

The first exploratory script used the wrong shuffle rule and incomplete span joins (2,533 opportunities, +0.06844, 15/16 positive groups); it is invalid. The next, strict alternative gave −0.29199 on 2,533 opportunities (845 scored), but the scorer had incorrectly required move-span endpoints to be word tokens. Some move references begin or end on silence/noise items. After indexing every timed-unit element for span boundaries, the scorer found 3,260 opportunities. A separately written `minidom` recount independently matched the historical primary: 3,260 opportunities, 2,927 scored, 574 shuffle cells, +0.109590, `p=.001`, and all 16 group means. It also matched the post hoc strict sensitivity. Only the corrected historical primary is treated as the planned test.

## Timing and shuffle recount in review

For the historical replay, choose the target's most recent own-history word `b` with `b.start ≥ t.start − 30 s` and `b.end < t.start`. Then choose the partner word `a` with the latest end time satisfying `b.end < a.end < t.start`. The partner word's start can precede `b.end`. In either selection, equal end times favor the later start, then later source order. Test whether the two selected candidate words differ after both have been selected.

First keep the opportunities in group × target role × target move strata with at least five events. Of 3,260 opportunities, 2,927 pass. Bucket only those 2,927 by dialogue × partner-cue move × target move. There are 1,503 occupied buckets, including 574 with at least two events. Shuffle partner words in those 574 buckets and keep the other 929 events fixed in the score. Counting non-singleton buckets before the scoring filter gives 613.

Using `b.end ≥ t.start − 30 s` for the lower 30-second bound reproduces the review recount of 3,265 eligible, 2,936 scored and an equal-group difference of +0.107665. That reading gives 615 non-singleton buckets before the scoring filter and 577 after it. These timing and counting checks were run in review.

## Limits and next evidence

This reuses HCRC Map Task v2.2, already used by T-1533 and structurally audited in T-2045. It is not an independent human sample or whale replication. Move labels and recent words are controlled, but the corpus does not encode timed physical route direction; shared route progress and instruction content remain plausible explanations. The result is a qualified positive control for this annotation-level statistic, not evidence of lexical accommodation or whale meaning. A stronger human control would need independent dialogues with timed route-step direction and a recency-matched comparison that preserves candidate inequality. No discovery changed and the translation progress bar is unchanged.

## Reproduction

Source S1533M: HCRC Map Task annotations, SHA-256 `d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416`, CC BY-SA 4.0. Inputs and transcripts remain outside the repository; only aggregate outputs are printed.

```sh
python -I experiments/spatial_word_role.py --archive "$MAPTASK_ZIP"
```

The first command checks the digest before parsing. The independent standard-library checker used `minidom`, separate from the scorer’s ElementTree reader:

```sh
python -I experiments/spatial_word_role_check.py "$MAPTASK_ZIP"
```

Expect 3,260 opportunities, 2,927 scored, 574 shuffle cells, +0.109590, 14/16 positive groups, a one-sided shuffle `p = .001`, shuffle mean +0.088419 and sample SD 0.003243. The checker reports the same values and 16 group means, plus the post hoc sensitivities.
