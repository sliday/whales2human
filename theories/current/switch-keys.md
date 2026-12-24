# T-1886 · Sorting by catalogue key reduced 1,215 role changes to 104

[#1886](https://github.com/DenisSergeevitch/whales2human/pull/1886) · [First plan commit](https://github.com/weals-theater/whales2human/blob/52d7ad97aed063050f165f48b9818c5bc00211f0/experiments/switch-keys/plan.md)

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory · [plan](../../experiments/switch-keys/plan.md) · [parent #1459](https://github.com/DenisSergeevitch/whales2human/pull/1459)

The catalogue key can turn a conversation with many switches into two runs. Across **104** blocks containing both Focal values, each block had **exactly one** change in key order, the minimum possible. Start times gave 1,215 changes at the same 1,965 opportunities. The [earlier warning about catalogue order](../failed/session-trend.md) extends to counting changes of a binary role field in these timed annotations.

## Hold the calls and the block fixed

On one tag per date, split at gaps over ten seconds in listed starts. Keep blocks containing at least three rows and both Focal labels. Sort the same rows by numeric `codaNUM2018` instead of receiver time `TsTo`. For a block with a and b labels, the expected switch fraction under random order is 2ab divided by n(n−1). Weight adjacent steps within a date equally, then the dates equally.

| Order | Changes per step over 14 dates |
| --- | ---: |
| Start time | 62.73% |
| Uniform reordering within block, expectation | 48.52% |
| Catalogue key | 6.50% |

All 14 dates showed a deficit. The difference was 56.22 percentage points against the planned minimum of ten. Dropping any one date gave 54.72 to 57.75 points. The largest, 2 March 2015 with 806 steps, left 56.11 points on omission. The two orders shared 584 unordered neighbor pairs. Only five of these switched. Their scores agree by construction. Changes come from replacing neighbors.

## What the table supports

Of 3,933 source rows, 988 were outside the selected tags. The remaining 2,945 formed 222 blocks. Tied times or keys removed whole blocks totaling 222 rows. Another 654 rows belonged to short or uniform blocks. The 2,069 retained annotations contained 11,879 listed clicks. Ninety-five blocks lost changes and nine tied. On 16 April 2014 the 36-row block beginning at CSV row 3226 dropped from 15 changes to one. The 13 rows starting at 3272 gave one either way.

The check is retrospective. A Focal value groups all callers other than the wearer into a single class. It can be wrong. Missing starts, two incompletely aligned excerpts and echoes remain possible. No excess of biological alternation follows from the timing order. Use start times and coverage metadata to reconstruct adjacency and check new releases against independent timestamps.

## Replay

[S19A](../../SOURCES.md#s19a-retagged-deployment) · Assayag, Gero, Paradise and Diamant (2026), Dominica Sperm Whale Project field data, retagged release aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93. No separate table licence identified. Save the linked CSV outside the checkout as `$D/S19A/roles.csv`. Both programs verify the [planned](../../experiments/switch-keys/plan.md) SHA-256 before parsing. Python 3.11 or newer from the repository root.

```sh
python3 -I experiments/switch-keys/run.py "$D/S19A/roles.csv"
python3 -I experiments/switch-keys/check.py "$D/S19A/roles.csv"
```

Codex designed the comparison, wrote both implementations and ran them. A second implementation cut a rational timestamp sequence at large gaps, then counted switches using separate time and identifier dictionaries. All 104 blocks, both totals and the date-balanced difference agreed. Add `--cases` after the CSV path in the first command for individual comparisons. Row numbers count the header as 1. These are reused annotations. The six exploratory questions in this series share some recordings and cannot establish independent replication.

Follow-up audit: [T-1886 endpoint-order review](../../experiments/onset-completion-overlap.md) (post hoc, exploratory).
