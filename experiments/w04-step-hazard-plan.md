# W04 plan · Does the sharp opening concentrate continuation at click seven?

2026-12-23 · @SeiOkami with Codex · parent [W04](../discoveries/fourth-click.md)

## Question and closest work

W04 reports that a sharp third gap predicts whether a call reaches seven clicks. The proposed discriminator asks whether this is a local excess at the sixth-to-seventh transition or a general continuation advantage that accumulates across several transitions. A local concentration could arise from a seven-click annotation convention as readily as from a call pattern; this analysis cannot distinguish those explanations. Closest: [#1358](../theories/current/w04-recent-lengths.md) forecasts the same binary reach-seven outcome from the click-four risk set and recent length/pace; [#1342](../discoveries/fourth-click-fifth.md) conditions on the fifth click and gap four to forecast reach-seven; [#557](../theories/failed/fourth-budget.md) compares fixed-count alarms at click four. This is a post hoc exploratory reanalysis of the same S01 calls and already inspected outcomes, not confirmation or replication.

## Source and groups

Use Sharma et al., Project CETI and DSWP S01, `sperm-whale-dialogues.csv`, as mirrored in the pinned repository table (source credit and CC BY 4.0 in [SOURCES.md](../SOURCES.md#s01-dominica-dialogues)). SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`. No source rows will be redistributed. Use only the seven W04 development dates and one view each: 2014-04-16/sw106a, 2014-04-24/sw114b, 2014-04-29/sw119b, 2015-03-02/sw061b, 2015-03-19/sw078a, 2015-03-26/sw085a, 2015-03-31/sw090a. Dates are the minimum grouping and resampling unit; tags may share animals. Do not mix in May, birth, later/other tags, S02, WhAM reconstructions, or W04 transfer rows. Outcomes are previously examined. The unit is one annotated coda row; `REC` is used as the local sequence boundary, not as verified individual identity.

## Frozen eligibility, timing, and stage risk sets

Require positive finite ICI1–ICI3, both ICI1 and ICI2 ≥220 ms, and ICI3 ≥15 ms and <160 ms. Sharp is `6*ICI3 < ICI1+ICI2`; mild is the complement, including equality. Rows failing these conditions or missing `REC` or `nClicks` are excluded and counted by date. To avoid a nearby competing mark changing the prefix assignment, exclude a row if any other row has a click within strictly less than 2 ms of any of the four prefix click times (onset, onset+ICI1, onset+ICI1+ICI2, onset+ICI1+ICI2+ICI3) in the same REC; apply only information through click four. Ties exactly 2 ms are retained. No additional matching or post-prefix exclusion.

The forecast origin is receipt of click four. For transition stage j in {4,5,6,7}, a row enters that stage's risk set iff `nClicks >= j`; success is `nClicks >= j+1`, otherwise failure. A coda contributes at most one row per stage, and only to stages it reaches. Thus 6→7 is the sixth-to-seventh click transition, and 7→8 is conditional on already reaching seven. Counts/ICIs are annotations, not proof of complete acoustic coverage or a true biological end. Do not interpret transitions as independent whales or causal responses.

For each date and stage, report sharp and mild risk-set denominators, successes, failure counts and success proportions. Let RD(d,j)=p_sharp(d,j)-p_mild(d,j), defined only when both groups have a nonempty risk set. On the common dates where both groups have nonempty risk sets at all four stages, calculate equal-date stage contrasts `RD(j)=mean_d RD(d,j)` and the primary localization contrast `L=RD(6)-[RD(4)+RD(5)+RD(7)]/3`. No peer matching is used. Report pooled coda-weighted rates separately, never as the primary result. Also report each date's four RDs and the sign of L after dropping each date. If fewer than four common dates remain, mark the contrast unsupported and stop at an evidence-gap result. No replacement dates or thresholds.

## Interpretation and failure conditions

A localized seventh-click pattern requires L>0, RD(6)>0, and RD(6) greater than each of RD(4), RD(5), and RD(7); report whether this ordering survives every leave-one-date-out calculation. A broad continuation advantage is the rival pattern: sharp has higher RDs at multiple adjacent transitions and L≤0. No localized contrast (L≤0 with the minimum common-date support) is a negative result for this specific discriminator. If the common-date floor fails, a group has no stage risk set, or the leave-one-date-out ordering reverses, call it unresolved and list the exact missing denominators. These descriptive rules do not yield a population-level significance claim on previously used dates. A local 6→7 peak does not rule out annotation heaping at seven; independent, audio-verified boundaries are needed for that.

## Reproduction

Python 3 standard library, isolated mode, single thread. From the worktree root, with the copied S01 table at `$D/S01/sperm-whale-dialogues.csv`:

```sh
python -I experiments/w04_step_hazard.py "$D/S01/sperm-whale-dialogues.csv"
python -I experiments/w04_step_hazard_check.py "$D/S01/sperm-whale-dialogues.csv"
```

The first command prints all per-date/per-stage denominators, successes, RDs, L, and leave-one-date-out contrasts. The independent checker reconstructs prefix marks from source locators and must agree on eligibility, every stage numerator/denominator, common-date set and all printed RDs/L. Do not score until this plan is committed and the coordinator has created the Draft PR or authorized local mode.
