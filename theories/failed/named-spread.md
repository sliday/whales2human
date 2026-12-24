# T-1883 · Within a coda type, named calls did not show the predicted narrowing

[#1883](https://github.com/DenisSergeevitch/whales2human/pull/1883) · [First plan commit](https://github.com/weals-theater/whales2human/blob/91b250bd3587a96556eda6fb84974bdd164652d6/experiments/named-spread/plan.md)

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory · [plan](../../experiments/named-spread/plan.md) · [parent #1458](https://github.com/DenisSergeevitch/whales2human/pull/1458)

**The prediction failed.** Anonymous pairs differed by 0.05039 of a call span and named pairs by 0.04759. The difference was below the planned 0.005. On cells supporting pairs of two different known callers, the contrast went the other way. The [previous loss of slow-ending examples](../current/slow-ending-caller.md) after requiring caller labels cannot by itself show that accepted shapes become more homogeneous.

## Compare like with like

Group by date, social unit, annotated type and click count. Divide a coda's gaps by their sum. Measure pair distance as half the sum of absolute differences at corresponding positions. Zero means the same relative rhythm. Each eligible cell gets equal weight within its date, each date equal weight overall.

| Named comparison | Dates | Cells | Anonymous pairs | Named pairs | Anonymous mean | Named mean | Difference after dropping one date |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Any named pair | 14 | 28 | 10,561 | 9,097 | 0.05039 | 0.04759 | −0.00195 to +0.00674 |
| Different codes only | 8 | 10 | 2,800 | 4,505 | 0.04770 | 0.08090 | −0.03877 to −0.02564 |

Only 6 of 14 dates favored narrower named calls, and 1 of 8 in the control. The largest main date by cells was 4 March 2010 with nine of 28. On that date, comparing only different codes in unit F, the anonymous excess was +0.01826 for 1+1+3 but −0.16286 for 7D1, where there were only three named pairs. The control changes both which pairs and which cells are represented. It cannot separate those two effects. Pair counts are highly dependent.

## Which calls entered

Of 8,719 rows, 4,930 fell in 2005–2012. We dropped 46 outside four to ten clicks, four repeated vectors including their originals, 334 invalid unit or type labels and two ambiguous identity codes. There were 3,036 anonymous and 1,508 named codas. Of 470 cells, 442 lacked two of each status. The main sample has 888 codas with 4,573 clicks. The control has 489 codas with 2,521 clicks.

This comparison is conditional on having a recognized type. It leaves [the earlier rejection-rate question](../current/anonymous-rhythm.md) separate. File order and recording circumstances can cluster code assignments. Anonymous pairs may include repeated calls by one individual. Blindly identify a random subset with recording and quality information before interpreting the difference.

## Replay

[S01](../../SOURCES.md#s01-dominica-dialogues) · Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas (2024), Project CETI and Dominica Sperm Whale Project, revision 7228c8eed2cc27ddd23b74c51aeccec9d762389e. Article CC BY 4.0, no separate table licence identified. Save the linked CSV outside the checkout as `$D/S01/DominicaCodas.csv`. Both programs verify the [planned](../../experiments/named-spread/plan.md) SHA-256 before parsing. Python 3.11 or newer from the repository root.

```sh
python3 -I experiments/named-spread/run.py "$D/S01/DominicaCodas.csv"
python3 -I experiments/named-spread/check.py "$D/S01/DominicaCodas.csv"
```

Codex designed the comparison, wrote both implementations and ran them. An exact rational recount summed absolute differences by coordinate ranks and subtracted within-code pairs. It reproduced the pair counts and both date-balanced contrasts. Add `--cases` after the CSV path in the first command for individual comparisons. Row numbers count the header as 1. These are reused annotations. The six exploratory questions in this series share some recordings and cannot establish independent replication.
