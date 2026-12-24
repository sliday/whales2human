# Directional words did not improve a Map Task drawing forecast

T-1533 methods follow-up · @SeiOkami with OpenAI Codex · 2026-12-23 · [#2346](https://github.com/DenisSergeevitch/whales2human/pull/2346) · [Parent content test](content-test.md) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/8ca962aea359df600cebea6bc8f89bd3ea4bd4c2/experiments/maptask-pen-starts/plan.md).

## Result

The five prespecified direction words slightly increased one-second forecast loss in all four Map Task quads. On 18,445 eligible seconds with 1,369 annotated drawing starts, equal-quad loss was **0.386144 bits** with recent directional words, **0.386021** with activity history alone, and **0.386081** with the older-word control. The recent cue's gain of −0.000123 bits per issue missed the frozen +0.01-bit minimum. Every quad met the support requirement.

At each whole second, the pen track had to show no drawing for at least 0.5 s. The forecast used only completed giver words inside the previous two seconds, on the same issues as the baseline. The baseline used recent drawing intervals, two-speaker word counts and recency, elapsed dialogue time and eye contact. The older-word comparison used the same lexical rule from six to four seconds before forecast time, in the interval (t−6, t−4]. Each model was fit on the other three quads. Rows count equally within a quad and the four quad means count equally in the result.

| Held quad | Dialogues | Eligible seconds | Starts | Starts with recent words | Starts without recent words | Recent gain, bits | Older gain, bits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| q3 | 14 | 3,227 | 305 | 74/704 | 231/2,523 | −0.000096 | −0.000001 |
| q4 | 14 | 5,722 | 352 | 100/1,608 | 252/4,114 | −0.000104 | −0.000251 |
| q7 | 14 | 5,469 | 372 | 94/1,054 | 278/4,415 | −0.000273 | +0.000027 |
| q8 | 13 | 4,027 | 340 | 94/1,081 | 246/2,946 | −0.000020 | −0.000016 |
| Total counts, equal-quad gain | 55 | 18,445 | 1,369 | 362/4,447 | 1,007/13,998 | −0.000123 | −0.000060 |

Unadjusted start rates were 8.14% with a direction word and 7.19% without one. Adding the lexical cue to the same history forecast raised held-quad loss. The recent cue gains ranged from −0.000273 to −0.000020 across quads. Across the 55 dialogues, 24 gains were positive and the range was −0.002853 to +0.000776 bits. Omitting predictions for the largest dialogue (1,039 issues) gave −0.000162 bits across the four quads. Four quads are too few for a precise population interval. At the prespecified descriptive 0.5 cutoff all three models missed all 1,369 starts and issued zero false alarms. The decision uses probability loss over all eligible rows.

| Pen clock shift | Eligible seconds | Starts | Recent gain, bits | Older gain, bits |
| --- | ---: | ---: | ---: | ---: |
| −0.10 s | 18,442 | 1,372 | −0.000136 | −0.000057 |
| +0.10 s | 18,411 | 1,361 | −0.000085 | −0.000044 |

All 55 files passed the input checks. The word filter dropped 1,648 timed units across their speech streams. Coverage is the annotation envelope of each speech stream and the gapless pen mark span. The input lacks raw signal for synchrony or annotation coverage checks. The pen track records drawing at the dialogue level and gives no performer identity. The giver's directional word can be literal, nonspatial or incidental. A route step may prompt both speech and drawing. The result retires this word-list control at this horizon. It leaves other instructions, other horizons and transfer to identified recipients open.

## Replay and credit

Use Python 3.11.9 and NumPy 1.26.4, with the scorer setting BLAS and OMP limits to one thread. Point both replay commands at the external NXT v2.2 ZIP. [S1533M](../../SOURCES.md#s1533m-map-task-dialogues) credits Anne H. Anderson and colleagues and links the annotation release. Jean Carletta, Amy Isard and Colin Matheson prepared the NXT release. The ZIP supplies CC BY-SA 4.0 terms and the programs check its SHA-256. All four quads are reused and exploratory. The separate drawing endpoint differs from T-1533's forecast of vocal labels. The earlier result stands.

\`\`\`sh
python -I -X utf8 experiments/maptask-pen-starts/score.py --input /path/to/hcrcmaptask.nxtformatv2-2.zip
python -I -X utf8 experiments/maptask-pen-starts/check.py --input /path/to/hcrcmaptask.nxtformatv2-2.zip
\`\`\`

The first command emits counts, scores and aggregates per dialogue and quad. Its optional \`--misses\` path writes event-level misclassifications. Keep that file private. The second rebuilds the eligible rows, targets and feature values by direct interval comparisons using the same input parser. It fits the penalized regressions by augmented weighted least squares and verifies probabilities and grouped losses within 0.000001. Expect 18,445 rows and 1,369 starts at the nominal clock and −0.00012311 bits for the recent cue. The scorer also checks synthetic boundary cases and truncates future marks at each dialogue's first eligible forecast to confirm all predictors remain the same. The [scoring implementation](https://github.com/SeiOkami/whales2human/commit/927df8251e106d33e97a5a98d2645c403581e282) was committed before scoring. The frozen score and decision rules were unchanged.

For another human benchmark, use independently timed actions with annotated performers and direction-specific commands on a different group of people. For a whale test, require verified caller, receiver and sound arrival, prior movement and continuous coverage of action opportunities before attempting the same comparison.
