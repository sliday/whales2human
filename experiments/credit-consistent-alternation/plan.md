# T02 · Bound four-call alternation under ambiguous caller credits

**Question.** Does an excess of ABAB/BABA over AABB/BBAA survive every admissible assignment of marked codas to the two tagged wearers? The two motifs exchange the middle positions and preserve the endpoints and two-to-two caller counts. We expect a positive lower bound. The rival is that a single consistent reassignment of ambiguous calls erases the excess. This is an exploratory audit of retrospective annotations. A and B stand for wearers, not intended recipients. There is no prospective forecast or behavioral outcome.

## Inputs and prior exposure

- [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant / Dominica Sperm Whale Project, aab40e2bac, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Separate data terms unclear. Link only.
- [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues), Sharma et al. / Project CETI / Dominica Sperm Whale Project, 7228c8eed2, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`. The matching Zenodo deposit lists CC BY 4.0. Both digests must match. Publish code and small aggregates only.

All dates were previously studied. Keep same-date views and reannotations together. No holdout. [#714](https://github.com/DenisSergeevitch/whales2human/pull/714) tested role renaming on these views. [#872](https://github.com/DenisSergeevitch/whales2human/pull/872) used fixed local roles to test fast alternation. [#1852](https://github.com/DenisSergeevitch/whales2human/pull/1852) decomposed click-count returns by supplied roles. [#1456](https://github.com/DenisSergeevitch/whales2human/pull/1456) checked agreement of labels across editions. Here one admissible source decision must fit all overlapping windows. Before registration a timing-only screen found 25 windows on 2014-04-29 (119a/b), 35 on 2015-03-31 (090a/b) and 7 on 2015-04-01 (091a/b). The screen did not read source credits. The same wearers may recur across dates.

## Eligibility and the clock

Use S19A rows except sw133b. Group by the year in the final four characters of Date and the ordinal day at Tag[2:5], with tags alphabetically ordered A then B. Sort each complete tag list by TsTo, breaking ordering ties with physical CSV line number (header = 1). Convert decimal seconds to nearest nanosecond, ties to even. A link needs equal click counts from 4 through 41 and complete positive gaps with each corresponding gap within 2 ms. Among same-date tag pairs retain links unique in each direction before applying time or credit rules. Require a distinct such link strictly earlier and at most 60 s earlier on both tags, with the difference between the two inter-tag onset offsets at most 100 ms. No absolute synchronization needed for within-tag order.

A window has four consecutive linked rows in the same order on each complete tag list, with one invariant nonblank REC per tag. The three onset gaps on each tag must be strictly positive and at most 8 s. The timing reference is the fourth onset on each local clock. A row that cannot link can still break consecutiveness. Omit windows that contain an onset tied to any other row on either tag. For each date retain the pair with most eligible windows, breaking ties by lexical tag pair, before reading credits. Adjacency is among marks. Echoes, masking, split marks, inferred silence and direct arrivals cannot be resolved by these tables.

## Assignment and scoring

From S19A parse Focal as an exact numeric 0 or 1, otherwise unknown. For linked credits (1,0) allow A only, (0,1) B only, (1,1) A or B, and all other combinations A, B or U. U means an unresolved other source, with no assumption that different U events share a caller. Single credits are conditional anchors and can be wrong. Every linked coda has one assignment shared by all windows containing it. Score ABAB and BABA +1, AABB and BBAA −1 and every other pattern 0. The two middle orders yield zero average for each informative window under an even swap. This is a within-window comparator, not a probabilistic null for overlapping windows.

Calculate each date's exact minimum and maximum signed sum divided by all its eligible windows. Use the last three ordered assignments as dynamic-programming state. Average date bounds equally and recompute after each date omission. Also report the looser bounds from choosing each window independently. Robustness requires a positive lower bound both pooled by date and after every omission. An admissible completion with nonpositive gain defeats the pooled claim. A negative upper bound rules out a positive gain under these credits. Fewer than 30 eligible windows, fewer than three dates, or no window whose score can vary over its admissible assignments means inconclusive. Report window denominators, ambiguity counts and a minimizing assignment for review. With a positive primary lower bound, also report the minimum number of formerly fixed events that must be changed to another allowed identity from A/B/U to reach a nonpositive equal-date mean, with a cost of one per changed event.

Timing sensitivity: keep only primary windows whose events link mutually uniquely within each tag to S01 (same count and first three gaps and onset within 1 ms, tag = first six characters of S01 REC). Require those four S01 rows to be consecutive in the same order and REC on both tags with strictly positive onset gaps at most 8 s and no tied onsets. Keep original S19A credits. Report any loss of dates and omit the robustness verdict if the sensitivity falls below the same support floor. This is an annotation-coverage comparison only. Separately recompute the primary bounds with independently implemented optimization and validate both implementations against small brute-force cases.

Run from repository root using Python 3.10 or later, standard library only. Replace the example paths with the two pinned local files.

```sh
python -I -X utf8 experiments/credit-consistent-alternation/score.py retag.csv sperm-whale-dialogues.csv
python -I -X utf8 experiments/credit-consistent-alternation/check.py retag.csv sperm-whale-dialogues.csv
```
