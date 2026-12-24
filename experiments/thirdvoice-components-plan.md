# T-51 · Do repeated opportunities drive the raw third-role contrast?

**Plan frozen before this component audit.** Reuses the already examined S01 development dates from T-51; this is an exploratory dependence audit, not an independent replication. Closest work is [T-51 / PR #51](../theories/failed/thirdvoice.md): it reports a raw 29/56 close versus 48/132 farther contrast, but the frozen 250 ms forecast loses to the history model (Brier 0.164423 vs 0.166424). T-51 deleted the largest date and largest segment, and checked overlap within same-label rows. Here the separating observation is whether that raw association remains when opportunities sharing physical call marks/history or overlapping outcome windows count as one component.

## Question and rival

Does the pooled positive raw rate difference reflect an association repeated across distinct local opportunity contexts, or can shared calls/history and overlapping risk windows make a small number of actions count repeatedly? This can only qualify the descriptive rate contrast. It cannot revive the failed forecast or establish that a whale heard or responded to a call.

## Data, records, and scope

Use only the pinned Sharma et al. S01 `sperm-whale-dialogues.csv`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` (version/source entry [S01](../SOURCES.md#s01-dominica-dialogues)); no other file or dataset. Use exactly T-51's seven development RECs in this order: `sw106a`, `sw114a`, `sw119a`, `sw061b`, `sw078a`, `sw085a`, `sw090a`, with the frozen T-51 date mapping. These observations have prior uses in T-51 and related S01 work; all outcomes are exploratory. Publish derived counts only, no source rows, call times, audio, or local paths.

## Frozen unit and construction

First reproduce eligible scored nodes with the unchanged `experiments/thirdvoice.py` logic at the plan's parent commit. A node is one scored `(REC, A-row, B-row, C-row)` opportunity. A and B are consecutive uniquely timed starts by different local labels, with start lag `≤1.5 s`; close means `lag ≤250 ms`, farther means `250 ms < lag ≤1.5 s`. Require another role's start in `[A−30 s,A)`. Decision is `B+1 s`; C is the first marked start after decision and no later than `B+5 s`. Preserve T-51's tie, contest, copy, already-started, occupied, and missing-follow-up exclusions exactly. Use the script's integer-nanosecond `Decimal(TsTo)` plus positive ICI clock; sort by `(start time, CSV line)`. Do not impute or replace excluded/missing outcomes.

Build an undirected graph over scored nodes. For each node, its physical-row set is `{A,B,C}` plus every S01 call row in its T-51 feature history `[A−30 s,A)` in the same REC. Connect two nodes if their physical-row sets intersect, or their closed potential-outcome intervals `[B+1 s,B+5 s]` intersect. Edges are permitted only within one exact REC. Take transitive connected components. A component is mixed only if it contains at least one close and one farther node. Do not split large components or change this rule after seeing outcomes.

## Primary comparison and verdict

Report the unchanged pooled rates and their risk difference (close rate minus farther rate; T-51 reports `29/56` vs `48/132`, a `+15.4` percentage-point difference). For each mixed component calculate its close rate minus farther rate. The primary statistic is the unweighted arithmetic mean of those component differences, so each mixed component contributes once. Recompute this mean after deleting each mixed component in turn. Report every component's close/far denominators and outcomes, sizes, all deletion values, and the number of components containing multiple outcomes. No p-value or biological-population uncertainty is inferred from these seven reused RECs.

Support floor: at least four mixed components and at least 30 close and 30 farther scored nodes among mixed components. Below either floor the verdict is **inconclusive: insufficient component-level support**. With the floor met, call the raw positive contrast **component-sensitive** if the equal-component mean is `≤0` or any leave-one-component-out mean is `≤0`; otherwise call it **directionally retained under this component audit**. This is a narrow sign-stability rule, not a test of significance. Missing/malformed required fields, nonpositive ICI, or a hash mismatch abort the replay; no partial result is scored.

## Independent replay

From this worktree, after implementation, run both independent standard-library implementations on the staged pinned input:

```powershell
python -I experiments/thirdvoice_component_audit.py ..\private\sperm-whale-dialogues.csv
python -I experiments/thirdvoice_component_check.py ..\private\sperm-whale-dialogues.csv
```

The first implementation will reconstruct the T-51 nodes and graph from source. The checker will independently reconstruct row locators and graph edges, without importing the primary audit; it must agree on every component membership, support denominator and reported statistic. Preserve all component assignments and adverse/deletion results. The staged source remains private. The plan and later methods are UTF-8 without BOM, LF line endings.
