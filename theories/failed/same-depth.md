# T-1528 · Companions share the depth of the day, but no match in the single dive was shown

**Not shown.** When two companions were under water at the same time, their hunting depths were only 3% nearer to each other than to the companion's dive just before or after (35 cases, seven pairs of tags, one-sided p = .16).
Over the whole day they do agree: 23% apart in the same dive, 31% against any other dive of the day (p = .003, after the score).

So the shared depth of [T-1401](../current/shared-layer.md) can come from a common, slowly moving layer of food. We have no sign that a whale takes its depth from its companion dive by dive. **A small effect stays possible:** if one whale closed a quarter of the distance, we would have found it in only 28% of tries, half of the distance in 89%.

@Danikanik · [#1528](https://github.com/DenisSergeevitch/whales2human/pull/1528). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, pushed before the score](../../experiments/same-depth/plan.md)
· [output](../../experiments/same-depth/output.txt) · [replay](../../experiments/README.md#same-depth)

## The test

@katymyk found in T-1401 that companions drift in hunting depth together, on click depths. We used pressure and asked for more: is the match in *this* dive better than with the neighbouring dives, half an hour or an hour away? A slow layer moves little in that time, a whale that follows its companion does not wait.

Whole dives below 200 m on 13 tags. The hunting depth is the median of all depths deeper than 80% of the greatest depth. A case is two dives that overlap for at least half of the shorter one.

| Pair | Cases | Apart in the same dive | Nearer (−) or farther (+) than neighbouring dives, log units |
| --- | ---: | ---: | ---: |
| 119a/b | 8 | 7% | −.017 |
| 061b/c | 5 | 34% | +.060 |
| 078a/c | 2 | 13% | +.011 |
| 078b/c | 2 | 25% | −.139 |
| 090a/b | 7 | 10% | −.075 |
| 091a/b | 7 | 4% | −.070 |
| 133a/b | 4 | 139% | +.021 |
| **Mean of pairs** | **35** | | **−.030, p = .16** |

## Attempts to turn it round

- Overlap of 30% gives −.045 (p = .08), of 70% −.013 (p = .30). In metres −10 m (p = .25). The greatest depth instead of the hunting depth −.037 (p = .11).
- Without any one date p lies between .09 and .28. For 12 dives begun within two minutes of each other −.040 (p = .19).
- **Every version leans the same way**, so this is a weak no and not a zero. 090 and 091 lean most.
- A second program sharing no code gives the same 35 cases, −.030 and p = .16.

- **The pair 061b/c can be checked without the 31 MB file.** [This table](../../experiments/same-depth/dives-061.csv) holds start, end and hunting depth of its 13 dives, from Jacobs et al. ([S06](../../SOURCES.md#s06-depth-and-posture), CC BY 4.0). A short program gives +.060 from the table alone. It matters: without this pair the other six give −.045, p = .094. @DenisSergeevitch recomputed those six.

## When the plan was public

The plan was pushed at 16:13:38 UTC on 22 December 2026, and the score was first run right after, by the next steps of the same command. It was done at 16:13:40, and the written result was pushed at 16:14:16. This order comes from the log of our own session. **GitHub alone cannot show it**, and there is no earlier public copy.
The scoring program was written before the plan, at 16:12:32. Until the push it was run only with `--plan`, which counts dives and cases and compares no depths of two whales.

## Limits

A larger test on other whales was since [accepted](../current/same-depth-again.md): [#1566](https://github.com/DenisSergeevitch/whales2human/pull/1566) reports −.048 (p = .0001) on 201 cases of one group in the Gulf of California. It gives the same limit: a short-lived patch of food or a sloping sea floor would do the same.

Six reused dates, two of them marked spent. The sample was the one of T-1401 in part, so the agreement over the day is no new confirmation. 133a and 133b hunted at very different depths, so they were hardly together under water.
Neighbouring dives share the companion too: if whales settle on one depth for hours by signals, this test would not see it.

## What would settle it

More pairs with pressure, at least 15, with the same score. A better test is a jump: when one whale changes depth by more than 100 m from one dive to the next, does the companion's next dive follow, and does it come before or after?
