# T-1887 · An intervening opening cut error in the returning role’s unevenness by 6% on seven reused dates

[#1887](https://github.com/DenisSergeevitch/whales2human/pull/1887) · [First plan commit](https://github.com/weals-theater/whales2human/blob/90979c39aac6b4f6cd9d9537d526dbb4fe37b5ea/experiments/uneven-return/plan.md)

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory · [plan](../../experiments/uneven-return/plan.md) · [parent #1464](https://github.com/DenisSergeevitch/whales2human/pull/1464)

The **size** of the difference between the first two gaps helped predict the next **listed** opening by a returning role in the same excerpt. Mean absolute error fell by 6.06% relative to that role's history and by 8.98% relative to emphasizing its latest opening. This is a candidate on reused annotations. Neither hearing nor a change of behavior is established.

## Predict at the third click

[An earlier study](https://github.com/DenisSergeevitch/whales2human/pull/1464) tested repetition of click count. Here two gaps of 100 and 150 ms give the same unevenness as 150 and 100 ms. Their absolute difference divided by their sum is 0.2. After consecutive openings B, B, A, estimate the next B value within five seconds of A's third click. The baseline is the average of the two earlier B values. Replace one quarter of that average by A's value, or by the latest B value as a control. Never use the final length as a feature.

| Date | Returns | B history | With A | Recent B |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 3 | 0.01395 | 0.01203 | 0.02005 |
| 2014-04-24 | 1 | 0.02023 | 0.02666 | 0.02197 |
| 2014-04-29 | 1 | 0.03165 | 0.03192 | 0.03152 |
| 2015-03-02 | 51 | 0.04885 | 0.04449 | 0.04750 |
| 2015-03-19 | 7 | 0.02617 | 0.02178 | 0.02342 |
| 2015-03-26 | 16 | 0.02366 | 0.02165 | 0.02338 |
| 2015-03-31 | 11 | 0.02606 | 0.02050 | 0.02887 |
| Equal-date mean | 90 | 0.02723 | 0.02558 | 0.02810 |

The update cost more on 43 of 90 returns against each comparison. CSV rows 50–53 show an error of 0.16628 against 0.07735 and 0.08066. Rows 24–27 improve from 0.01068 to 0.00733. The equal-date gain ranged from 0.00100 to 0.00300 against history and 0.00155 to 0.00373 against recent B after deleting any date. Both initial reductions exceed the planned 5% and all deletions retain the direction. Two days have a single scored return each.

## Eligibility and a further challenge

Of 3,840 rows, drop 1,349 outside the seven selected tags. In 103 exact excerpts, 2,292 successive triples lost 1,960 to the role pattern, 35 to timing, one to invalid prefixes and 156 to overlap at one of the three decision marks. Of 140 forecasts, 50 lacked a listed B return in the horizon. The 90 scored windows used 349 distinct coda rows and 1,047 prefix marks. Overlapping windows can reuse the same call.

**Post hoc**, rotate the A values among scored returns within each date, in order of excerpt name then onset, preserving the B histories. Enumerate every combination of circular offsets including zero. Mean error was 0.02922. Of 188,496 combinations, 1,145 did at least as well as the actual alignment, allowing 10⁻¹² slack on summed date errors. The two singleton dates cannot rotate. This breaks excerpt context too. It is a diagnostic for ordinary smoothing, without a randomization inference about whales.

A and B are local codes. The rule uses only initial marks for each prediction, but their grouping and roles were assigned retrospectively. Calls may continue after click three. One tag cannot resolve source confusion, direct paths, a common change of activity or whether either animal heard the other. The next test needs independent caller locations, measured arrivals and complete follow-up on fresh encounters.

## Does the current A opening matter?

**Post hoc review, 23 December 2026.** We independently reproduced the earlier-A control [proposed by @abarsegov with OpenAI Codex](https://github.com/DenisSergeevitch/whales2human/pull/1887#issuecomment-7981141502) on the same seven [S01](../../SOURCES.md#s01-dominica-dialogues) dates. Replace only the 25% A term with the median or latest unevenness of earlier openings by the same A role in the same REC. Each needs a unique start and a valid third click strictly before current A starts. No subsequent return is required for those earlier openings. Prior A was available for 110 of 140 decisions and 75 of 90 scored returns.

| Equal-date mean absolute error on identical targets | Current A | Earlier A median | Latest earlier A | B history |
| --- | ---: | ---: | ---: | ---: |
| 75 with prior A | 0.02579 | 0.02082 | 0.02109 | 0.02608 |
| 72 after removing three singleton dates | 0.02673 | 0.02770 | 0.02614 | 0.03083 |
| All 90, earlier-A alternatives fall back to B history | 0.02558 | 0.02233 | 0.02279 | 0.02723 |

Current A beat the earlier median on 47 of 75 returns. With dates weighted equally the earlier median won even after deleting any one date. On this subset 16, 24 and 29 April 2014 supplied one return each and together carried three sevenths of the weight. Removing all three reversed that comparison. The original gain over the two B baselines stands. These data leave open whether the current opening adds information beyond A's earlier rhythm.

```sh
python3 -I experiments/uneven-return/extra.py "$D/S01/sperm-whale-dialogues.csv"
```

The [later-date test](https://github.com/DenisSergeevitch/whales2human/pull/1898) missed the threshold against recent B. The [Hawaii direction test](https://github.com/DenisSergeevitch/whales2human/pull/1905) had too few stable returns. Keep the present result specific to its seven dates and original baselines.

## Replay

[S01](../../SOURCES.md#s01-dominica-dialogues) · Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas (2024), Project CETI and Dominica Sperm Whale Project, revision 7228c8eed2cc27ddd23b74c51aeccec9d762389e. Article CC BY 4.0, no separate table licence identified. Save the linked CSV outside the checkout as `$D/S01/sperm-whale-dialogues.csv`. Both programs verify the [planned](../../experiments/uneven-return/plan.md) SHA-256 before parsing. Python 3.11 or newer from the repository root.

```sh
python3 -I experiments/uneven-return/run.py "$D/S01/sperm-whale-dialogues.csv"
python3 -I experiments/uneven-return/check.py "$D/S01/sperm-whale-dialogues.csv"
```

Codex designed the comparison, wrote both implementations and ran them. An independent rational-time scan recomputed the 140 decisions, 90 scores and all three mean errors using the expanded forecast weights. Add `--cases` after the CSV path in the first command for individual comparisons. Row numbers count the header as 1. These are reused annotations. This was one of six catalogue questions within an 18-question campaign. The recordings overlap across questions.
