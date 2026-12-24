# T02 · Does the tempo ratio travel across coda types?

2026-12-22 · @Nafarion with OpenAI Codex · [Plan and subsequent checks](../../experiments/relative-role/plan.md)

**Repeating the full ratio failed on switches.** When both labels kept their respective types, the slower role often remained slower. The advantage depended on how we paired starts. Consecutive changes did not consistently align more closely than staggered changes. Neither role exchange nor shared regime change was adequately sampled.

## What can be compared

[#1389](../current/coda-1389.md) compared duration order. [#1440](../current/coda-1440.md) found limited transfer evidence. Here the question is how much of a relative difference carries across a change of named pattern. We reuse seven development encounters from [#1637](https://github.com/DenisSergeevitch/whales2human/pull/1637), one view each (106a, 114b, 119b, 061b, 078a, 085a, 090a). These overlap the earlier dialogue material. No untouched evaluation or confirmed independent animals.

Assayag, Gero, Paradise and Diamant [S19A](../../SOURCES.md#s19a-retagged-deployment) supply starts, gaps, local roles and guy_coda_type. Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues) restore sections of sw061b00 from the same Gero and DSWP recordings. Collapse zero intervals and exclude sw061b002_14375, sw085a001_1109 and sw085a002_9376 as in #1637. Roles can pool callers. Timing may influence annotation, and unmarked calls may intervene. No localization or received times.

Pace here is the average interval inside a series divided by the median for its type and effective click count on the other six dates (at least ten examples). Larger means slower. Predict log pace of role 2 minus log pace of role 1. Zero predicts equal relative pace. The next types are used to define the outcome only. This conditional comparison does not predict whether a switch occurs.

In start order within REC, pair rows 1–2, 3–4 and so on. Require one mark per role 1 and 2, start separation over 2 ms through 8 s. By the later end neither next mark can have started. Require at most eight seconds from last onset to next onset. No bridging rejected pairs. Keep first three qualifying cases per REC per question, then weight dates equally. Windows can share marks. Counts below are pooled, errors are means across dates.

## Ratio forecast

| Type change | Cases | Dates | Full ratio error | Equal pace error | Half log ratio error | Same slower role |
|---|---:|---:|---:|---:|---:|---:|
| At least one | 12 | 5 | .2335 | .2219 | .2056 | 8/12 |
| Neither | 73 | 7 | .0322 | .1084 | .0571 | 71/73 |

For switches, error rose 5.2% vs equal pace. Excluding 061b turned this into a 1.5% gain. As DenisSergeevitch noted in review, excluding 106a instead gives a 3.9% gain. The direction is unstable with only 12 switches. Keeping only one per REC raised error 6.5%. Starting one row later raised error 47.4% (14/28 ranks correct). Without overlap inside pairs it rose 31.7% on four cases. At sw061b001_3872 rows 102,101 to 104,103 the ratio even reversed. With unchanged types the 70.3% reduction fell to 9.3% one row later (54/64). The fixed grouping matters.

Shuffle normalized values within REC, role, type and count, holding boundaries fixed and rebuilding exposures (499 draws, seed 1701). Each primary case had at least one row in a nonsingleton group. Relative error reduction averaged −32.0% on switches (central 95% −76.1 to +2.5%) and −3.8% without switches (−50.2 to +33.4%). This destroys within-role continuity too. These are conditional comparisons, not confidence intervals.

## Reversals and transitions

Only one reversal cleared the 1.02 factor in both pairs. It reversed again (sw090a001_1102 starting rows 2007,2006). With the shifted grouping 4/10 persisted on three dates. Shuffled date-weighted persistence averaged 52.9% (19.6–83.6%).

In nine cases one pace moved by a factor of at least 1.10 while the other stayed within 1.05. Role 1 moved first six times and role 2 three times. In 0/9 did both reach that change in the same direction from baseline on the next pair (shuffle mean 7.5%, range 0–30.3% between reference quantiles). Only two had three further eligible pairs, neither converged. Shifting grouping gave 3/19 immediate and two immediate among 14 with full follow-up, none first converged later. Too few cases to infer a leader. Even 60% vs 50% needs roughly 194 independent trials under the plan's approximation.

## Why the unchanged-type pattern is interesting but ambiguous

After scoring, pool both alignments in onset order, retaining the cap separately per diagnostic. Of 100 unchanged windows 90 kept the same rank vs 20/37 switches. Without shared rows, 77/83 unchanged windows kept rank. With one identical type and count throughout, 65/71 did. When onset order reversed, 36/43 retained rank by role. Current ratio error was .0534 vs .0920 using each role's earlier median normalized pace (71 windows, two prior completed marks required per role).

The harder control preserves individual changes. In 68 three-pair windows with types unchanged, compare the two roles' log pace changes over the same transition, then swap the two changes for role 2. Mean absolute discrepancy was .0464 aligned vs .0503 staggered. Only 061b and 114b favored alignment. The other three dates favored staggering. Eight of 32 possible date-wise swaps did at least as well. Individual persistence remains plausible. Test new localized pairs with independently assigned types and enough within-pair switches, counting one transition per bout before examining longer runs.

## Replay

Python 3.12.14, NumPy 2.3.5, curl. Inputs pinned and hash checked. Redistribution terms unclear. No raw data committed or manual steps.

```sh
D=$(mktemp -d)
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/dialogues.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/roles.csv"
python3 -I experiments/relative-role/run.py "$D" > "$D/out"
python3 -I experiments/relative-role/check.py "$D" "$D/out"
```

Case lines list test, REC, CSV rows by role including header, mutable row count and scores (full, equal, half, rank for ratio forecasts). Move lines end with outcome and leading role. Delay zero means no joint transition. Codex implemented both scripts. Decimal arithmetic with multiplicative comparisons independently checks primary rows and scores plus pooled, changed and identical diagnostics. Other sensitivities and shuffles use the primary code only.
