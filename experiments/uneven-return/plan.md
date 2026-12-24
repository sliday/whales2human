# After a different role starts, does its uneven rhythm forecast the returning role’s spacing?

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory

The magnitude of uneven spacing in the other role should improve a return forecast beyond local smoothing of the previous two openings.

[The count-repeat forecast](https://github.com/DenisSergeevitch/whales2human/pull/1464) lost with unequal opening spacing on reused recordings. On shared Dominica annotations, test **graded imitation of irregularity** even if click count changes and even if the faster gap trades places. A common repertoire and ordinary regression to a role's recent rhythm are the main rivals.

Use every row on the chosen tags. Sort by TsTo in seconds within exact REC, clocks unshifted. Consider every consecutive triple of starts B0, B1, A, with B0 and B1 carrying the same positive integer Whale code and A a different positive integer code. Allow overlapping triples. Require each of the three timestamps unique in that REC and both adjacent lags in (0,10] s. Require positive finite ICI1 and ICI2, nClicks ≥3, for all three. B0 click three must strictly precede B1's start and B1 click three must strictly precede A's start. At A click three (A start + both gaps), skip if **any** later row by start time in this REC has already started, including equality. Never use the end of a call to define overlap. Known marks can still belong to an ongoing coda.

At that instant forecast unevenness u = |gap1−gap2|/(gap1+gap2) for the next listed B opening within five seconds inclusive in this REC. Ignore other intervening roles after the decision. If there is no such B, a tie at its start with any row, or an invalid B prefix under the same three-click rule, censor without substitution. Allow the two target gaps to extend past five seconds. This is a conditional prediction of the annotation, with no claim about silence or onset risk.

History is (uB0+uB1)/2. Predict 0.75 history + 0.25 uA. Compare absolute errors against history and, on exactly those returns, the rival 0.75 history + 0.25 uB1 that gives extra weight to a recent opening without borrowing from A. Report misses of the update against each comparison. Average per date then equally across dates. At least 30 scored returns on four dates required. With support fail unless the update cuts mean absolute error by at least 5% relative to **each** positive comparator error. A candidate also needs a gain over each after dropping any one date. Otherwise unresolved. One tag, local role labels only, unknown echoes and arrival paths. No claim of hearing or movement.

## Source, overlap and verification

[S01](../../SOURCES.md#s01-dominica-dialogues) · Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas (2024), Project CETI and Dominica Sperm Whale Project, revision 7228c8eed2cc27ddd23b74c51aeccec9d762389e. Article CC BY 4.0, no separate table licence identified. Use `S01/sperm-whale-dialogues.csv`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`. Verify bytes before parsing. No source rows distributed.

From the [encounter register](../../tools/encounters.csv) take one view per date, 2014-04-16 sw106a, 2014-04-24 sw114b, 2014-04-29 sw119a, 2015-03-02 sw061b, 2015-03-19 sw078a, 2015-03-26 sw085a and 2015-03-31 sw090a. Match the first six characters of REC. Exclude all other views, including the other archive, from the score. No fitting or held-out dates. Local labels are retrospective. Missing annotations cannot establish silence. The headers, first source examples and related studies were seen before this plan. The recordings are reused. No new outcomes for this comparison were calculated. This is one of six exploratory questions on overlapping catalogues. Any candidate remains descriptive.

Both commands use an external data directory `D`. Recount the central paired comparison independently. Print losses and date results and give the range on deleting one date, without treating correlated calls as independent trials.

```sh
python3 -I experiments/uneven-return/run.py "$D/S01/sperm-whale-dialogues.csv"
python3 -I experiments/uneven-return/check.py "$D/S01/sperm-whale-dialogues.csv"
```
