# T-1288 · Can shorter onset gaps distinguish annotated human answers?

@SeiOkami with OpenAI Codex · 2026-12-23 · Exploratory follow-up to [#1288](../../theories/failed/turn-speed.md)

Bond's same-voice / other-voice onset-gap ratio was 2.080 on S01 and 2.047 after shuffling each voice's own intervals. T-1288 missed all 40 simulations of ordinary post-ending answers at its higher planting rate. Do real question–answer handoffs show the expected fast starts relative to other nearby speaker switches? Ordinary cadence and query duration could dominate onset speed. An end-to-start clock could still distinguish handoffs. This is retrospective calibration, with no live forecast or claim of causation.

## Inputs

HCRC Map Task NXT annotations v2.2, Anderson et al. and Edinburgh release stewards, [S1533M](../../SOURCES.md#s1533m-map-task-dialogues), archive SHA-256 `d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416`, CC BY-SA 4.0. All 128 dialogues, 16 disjoint participant quartets identified as connected components of giver/follower links in `maptask-corpus.xml`. Before this plan, only metadata and untimed membership were checked. T-1533 used these dialogues, including move categories as a symbol ceiling. [#2010](https://github.com/DenisSergeevitch/whales2human/pull/2010) addressed instruction direction, [#2045](https://github.com/DenisSergeevitch/whales2human/pull/2045) route-disjoint word transitions. Here the target is a manually linked question–answer handoff and the features are timing alone. All groups are exploratory, with no fitting, split or reserved data.

[S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al., DSWP and Project CETI, pinned dialogue CSV SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`. Matching Zenodo copy CC BY 4.0, pinned repository terms unspecified. Credit and link both sources. Publish original code and small aggregates only.

## Eligible human transitions

Resolve XML single and inclusive ranged children in file order. In each dialogue, take the bounds of every `move` or `ims` with spoken `tu` children as the first start and last end in time (minimum start, maximum end). Uncovered `tu` are standalone barriers. Use exact decimal seconds on the common annotation clock, without aligning different dialogues. Reject a dialogue with unresolved links, missing role streams or nonfinite, reversed or missing `tu` times. Discard transitions touching tied start groups without bridging. Keep only consecutive entries that are `move`s by opposite speakers, with onset gap in (0, 30] s. Count overlaps and endpoint touches separately. Both primary scores require a strictly positive end-to-onset gap without any `tu` from either channel intersecting that open gap.

Assign moves to their immediate game (direct XML references in each game, including nested games, without inheriting parent membership) and transaction. Require one game membership per move and one identical transaction membership per move, of type `normal`. The first move must be the sole question-class move (`query_yn`, `query_w`, `check`) in a game of its own type, excluding abandoned questions or games. The positive is the sole `reply_y`, `reply_n` or `reply_w` in that game's direct members, made by the other speaker, excluding abandoned replies. Treat `aban=true_aban` as abandoned. The negative belongs to a different game. Same-game transitions not qualifying as positive are omitted. Negative moves can still relate to prior speech, and coders could hear timing.

## Scores and decision

For each dialogue × giver/follower direction × question family (wh vs yes/no including checks), keep cells with both classes. For each clock compute log(mean negative gap / mean positive gap), with equal transitions within each class mean, equal cells within dialogue, equal dialogues within quartet, and equal quartets. This is the contrast between two same/other ratios sharing a same-voice numerator. A positive value favors quicker labeled answers. Also calculate the paired difference end-clock minus onset-clock. Use 10,000 whole-quartet bootstrap draws (Python `random.Random(20261223)`; sample the observed number of eligible quartets with replacement in sorted order; nearest-rank 2.5th and 97.5th percentiles). Report omission of every quartet, class means, support and exclusions. Fixed secondary re-stratifications separately add query duration bins [0, 1), [1, 2), [2, ∞) s and local pace bins 0–4 vs ≥5 annotated move starts in the prior 10 s, excluding the query itself. Report their support without changing eligibility.

Require ≥100 transitions in mixed cells, ≥25 per class and ≥8 quartets. A clock shows meaningful sensitivity if its interval is entirely above log(1.10) and all quartet omissions remain above zero. An end-only result also requires onset upper bound below log(1.10) and end-minus-onset interval above zero. Anything unresolved remains inconclusive, with null or reversed contrasts reported explicitly.

## Descriptive context and replay

Report Bond's pooled adjacent-start ratio across timed human moves, including overlaps, and with strictly nonoverlapping pairs; both use (0,30] s and discard transitions involving tied start groups without bridging. Use groups of consecutive `move` entries and their original durations, omitting `ims` and standalone units for these descriptive ratios. For 2,000 onset controls, independently shuffle successive onset intervals of each speaker within each dialogue bout (split on merged move-start gaps >30 s) using `random.Random(1288)`, traversing sorted dialogue, chronological bout, giver then follower. Keep the first onset and count fixed, carrying duration with the original sequence position. Recompute ratios within bouts and report observed and median null plus nearest-rank 95% range for finite draws with both classes. S01 descriptive ratios only, same gap filters on `REC`, `TsTo`, `Duration`, `Whale`, keep sw106a, sw114a, sw119a, sw061b, sw078a, sw085a, sw090a on their seven development dates, matching each deployment before the three-digit recording suffix. Omit nonfinite starts, missing roles or nonfinite/negative durations, reporting counts. Local annotation roles and recorder arrival times cannot establish listeners, silence or causal order.

```text
python -I -X utf8 experiments/turn-speed-human/run.py MAP_TASK_ZIP S01_CSV
python -I -X utf8 experiments/turn-speed-human/check.py MAP_TASK_ZIP S01_CSV
```

The independent reader will check every primary aggregate and both S01 descriptive ratios. Report all nonseparating groups and retain candidate exclusions privately.
