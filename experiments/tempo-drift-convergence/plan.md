# T02 · Common time-scale drift or repeated convergence?

@SeiOkami with OpenAI Codex · 2026-12-23 · exploratory reanalysis; no untouched encounters.

## Question and closest work

In the S01 Dominica dialogue annotations, do two local role streams move together because of a common recording time-scale drift, or does their relative tempo difference repeatedly contract? A shared multiplicative scale change adds the same amount to both log inter-click intervals and cancels from their difference. Convergence instead predicts a smaller absolute role difference across successive matched utterances. The closest work is [#708](../../theories/failed/shared-drift.md), which tried an opening-based forecast of the common next tempo and lost on 77 S19A pairs, and [#1830](../../theories/failed/period-change.md), whose step-one change forecast failed date deletion and transfer. [#1708](../../theories/failed/relative-role.md) tested relative pace across type changes. This is a multi-turn decomposition of common and differential change, not a reply-delay or type-change forecast. All S01 dates below were previously examined; results can describe these annotations only.

## Inputs, rights, and prior knowledge

Use only the S01 Sharma et al. `sperm-whale-dialogues.csv` pinned at SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` (3,840 rows, 219 REC) from [S01](../../SOURCES.md#s01-dominica-dialogues). The data ledger records no standalone table license; link to the source and publish derived aggregates only. `TsTo` is the annotated onset time in seconds and `Whale` is a local role label, not proof of an individual or listener. Role 2 can pool callers. There are no received-time or localization data. The other staged S01 file, `DominicaCodas.csv` (SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`), has no onset times; its 2005–2010 row order is not chronological, as documented by [#1459](../../theories/failed/session-trend.md). It will not be scored.

The source has no coda-type column. Restricting comparisons to the same `nClicks` is a structural control, not a type control. Previous output and sample rows were viewed during metadata screening, so all results are exploratory. No independent biological replication or listener response claim is available.

## Frozen sample and pairing

The grouping unit is deployment date, with REC × `nClicks` sequences nested within it; every tag on one date stays together. Use all S01 dialogue dates that pass the frozen structural support rule, not only development or later dates. From `tools/encounters.csv`, the metadata-only inventory currently gives ten date groups: 2015-03-02 (sw061b), 2015-03-19 (sw078a, sw078c), 2015-03-26 (sw085a), 2015-03-31 (sw090a, sw090b), 2015-04-01 (sw091a, sw091b), 2015-04-07 (sw097a), 2015-04-10 (sw100a, sw100b), 2015-04-24 (sw114b), 2015-04-29 (sw119a), and 2016-05-12 (sw133a). Dates 2014-04-16, 2016-04-24, 2016-05-13 and any other S01 date have no metadata-eligible sequence and are not substituted after scoring.

Within each REC and integer `nClicks`, retain only local labels `Whale=1` and `Whale=2`; sort each role by numeric `TsTo`. Exclude the known incomplete/ambiguous REC `sw061b002_14375`, `sw085a001_1109`, and `sw085a002_9376`. Pair the first role-1 coda with the first role-2 coda of that count, then the second with the second, and so on, with no reuse or re-pairing. Retain a pair only when absolute onset separation is at most 8.000 s. Do not bridge a failed pair: it breaks the run. Exclude any row whose `TsTo` ties another row within the same REC and role, and exclude a pair with equal onset times; never break a tie by CSV order. Keep only uninterrupted runs of at least three pairs. Metadata screening before inspecting interval outcomes yields 37 REC × count runs on ten dates, all `nClicks=5`, with 254 pairs and 217 consecutive-pair transitions (sw061b 3 runs/29 pairs; sw078a 2/19; sw078c 1/3; sw085a 8/55; sw090a 7/48; sw090b 3/11; sw091a 3/22; sw091b 3/18; sw097a 2/10; sw100a 1/8; sw100b 1/6; sw114b 1/13; sw119a 1/5; sw133a 1/7). This is annotation support, not 254 independent trials. After the rule is frozen, a coda pace is eligible only if at least three of the `nClicks−1` recorded ICI values are finite and positive; invalid pairs break runs and are not bridged. Do not expand the dates or relax any rule if resulting support shrinks.

For each eligible coda let `x = log(median(positive ICI1..ICI[nClicks−1]))`. For pair `k`, define common mode `M_k=(x1_k+x2_k)/2` and signed difference `d_k=x2_k−x1_k`. No windows are selected for large, extreme, or sign-changing `d`; include every eligible consecutive transition. If `d_k=0`, retain it; if observed contraction is exactly tied, score zero.

## Estimands, controls, and decision

On each transition, the unadjusted contraction is `|d_k|−|d_(k+1)|`; positive means the relative tempo gap narrowed. Also report the date-weighted mean and sign of `ΔM`, `Δx1·Δx2`, and `Δd` to show whether both series share movement while the ratio stays stable. These common-mode summaries are descriptive; no threshold is fitted to them.

The primary regression-to-the-mean control is a date-wise leave-one-date-out AR(1) forecast of the signed difference: fit `d_(k+1)=a+b*d_k` using transitions from all other dates, then predict each held-out transition. Give each training date total weight 1; within date give each REC × `nClicks` run equal weight, then each transition within that run equal weight. The primary estimand is the equal-date, then equal-run mean `Q=|dhat_(k+1)|−|d_(k+1)|`. `Q>0` means the observed next gap is narrower than the out-of-date AR(1) expectation, which already allows regression to the mean. Report per-date values, positive-date count, all ten leave-one-date aggregate omissions, model coefficients, and the no-change comparator `|d_k|−|d_(k+1)|`. Do not infer evidence from the number of transitions as if independent.

Secondary diagnostic: circularly rotate the role-2 sequence by each nonzero offset within the same run and recompute paired contrasts, excluding the identity rotation. This preserves each role's observed values but is a limited decoy: wraparound joins the end to the beginning and does not preserve the common temporal trend. It cannot adjudicate clock drift and cannot override the primary AR(1) comparison.

The descriptive convergence test passes only if equal-date mean `Q>0`, at least 8 of 10 date-held-out `Q` values are positive, and every leave-one-date aggregate remains positive. It fails if mean `Q≤0` or at most 5 dates are positive; other outcomes, or fewer than 8 dates with any eligible transition, are inconclusive. This threshold concerns the stated within-archive contrast only, not translation, hearing, causation, individual identity, or biological replication. The main adverse observation is that the gap does not contract beyond the AR(1) forecast, or reverses under deletion of one date.

## Replay and verification

The scorer and a separately written decimal-input checker will be committed after this plan and before any outcome extraction. Exact replay from a clone, with the pinned source CSV copied to an external `$D` directory:

```sh
python -I experiments/tempo-drift-convergence/run.py "$D/sperm-whale-dialogues.csv" > "$D/score.json"
python -I experiments/tempo-drift-convergence/check.py "$D/sperm-whale-dialogues.csv" "$D/score.json"
```

Both programs must independently rebuild the 37 metadata-qualified runs, preserve all exclusions and ties above, produce the complete transition ledger with source row locators, and reproduce each held-out prediction, per-date estimand, and decision. If either command fails, fix the implementation before scoring. No source rows or raw inputs will be committed.

## Reporting clarification · 2026-12-23

Review found that the first secondary circular-shift summary pooled every offset, weighting a run in proportion to its number of offsets (`n−1`). Correct the reporting estimand before interpreting it: for each run, average all nonzero circular offsets and subtract that run's observed mean `|d|`; then average runs within date and dates equally. The independently recomputed value is +0.01717 log units for the full set and +0.01163 for the one-tag-per-date sensitivity (the offset-pooled +0.02996 summary is withdrawn). This is still only a diagnostic: wraparound breaks the common time trend, so it cannot distinguish convergence from scale drift. The direct magnitude AR(1) primary result and frozen failure decision do not change.

The 2016-05-12 group has one REC × count run, six transitions, `Q_abs = −0.17934` and no-change contraction `+0.01095`. Removing this date makes the mean Q_abs `+0.01055`, positive on 7/9 remaining dates. It is one date-level run, not six independent cases. The full-sample frozen failure stands (mean Q_abs is nonpositive, only 7/10 dates are positive, and only 1/10 leave-date means is positive).

## Prescore clarification · 2026-12-23

Before any outcome extraction, a review identified a Jensen issue in the signed AR(1) contrast: `|E[d_next|d]|` can be smaller than `E[|d_next||d]` even under no convergence. Therefore `Q=|dhat_next|−|d_next|` is retained and reported as a conservative point-forecast diagnostic, but cannot by itself reject or pass the convergence hypothesis.

Add a direct expected-magnitude control, using the same date-wise folds and weights: fit `u_(k+1)=c+r*u_k`, where `u=|d|`, on the other dates only, then predict held-out `u`. Define `Q_abs=uhat_(k+1)−u_(k+1)`. Positive `Q_abs` means more contraction than expected under the training dates' magnitude regression-to-the-mean relationship, without taking the absolute value of a signed conditional-mean forecast. `Q_abs` is now the primary convergence estimand. Apply the original pass/fail date thresholds to `Q_abs`: pass only when its equal-date mean is positive, at least 8/10 held-out dates are positive, and every leave-one-date aggregate remains positive; fail when its mean is nonpositive or at most 5 dates are positive; otherwise inconclusive. Keep `Q`, the no-change contraction, and all signs/ties as planned. If Q and Q_abs disagree, report the disagreement and let only the direct magnitude forecast determine this narrow descriptive verdict.

Also add a same-day duplicate-view sensitivity following the concern raised in [#1911](https://github.com/DenisSergeevitch/whales2human/pull/1911). The primary analysis keeps every metadata-eligible tag view but weights REC × count runs equally within date and dates equally. For sensitivity, keep only one fixed canonical tag per date: lexicographically smallest eligible tag prefix, selected from the pre-score metadata inventory, giving sw061b, sw078a, sw085a, sw090a, sw091a, sw097a, sw100a, sw114b, sw119a, and sw133a. Rebuild the same score without changing any other rule. This protects against duplicate same-day views without choosing a tag from outcomes; if the canonical sensitivity has fewer than eight usable date folds it is inconclusive. It does not establish that tags on a date are duplicate recordings.

## Data correction · 2026-12-23

The first scorer draft mapped the S01 `sw114b` view to 2015-04-24 by confusing the tag suffix with the year. The versioned `tools/encounters.csv` crosswalk maps both sw114a and sw114b to 2014-04-24. This is a metadata correction only; no outcomes informed it. Corrected dates are used in the scorer, checker, tables, and replay. The ten date groups are therefore 2014-04-24 (sw114b) and 2014-04-29 (sw119a) alongside the other dates listed above. The earlier 2015-04-24 phrase in the original date list is superseded. The first scorer output was discarded and not used for any scientific choice.
