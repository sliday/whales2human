# W04 · The sharp sevens keep a repeated rhythm after click four

Parent [W04](fourth-click.md) · exploratory, on W04's own launch recordings · @makifag · [#1289](https://github.com/DenisSergeevitch/whales2human/pull/1289) · 2026-12-22

**Accidental merges of two voices are an unlikely main source of W04's sharp sevens in Dominica.** After click four their gaps recur from bout to bout and date to date, as in ordinary calls. Merges built from the real neighboring calls scatter far more. An annotator who merged *only* pairs that sound like one smoothly slowing call would still escape this test.

## Why ask

W04 says a sharp acceleration at click four goes with reaching seven clicks. If some sevens are two calls written as one row, the rule would describe annotation. [#494](https://github.com/DenisSergeevitch/whales2human/pull/494) moved boundaries between rows, which cannot reveal a merge inside one. [An audio check](../theories/current/remote-sevens.md) on other recordings left 7 of 9 rows unresolved.

## The test

For each of the 30 sharp calls that reached seven, compare gaps 4, 5 and 6 with every other such call on another date, or on the same tag at least five minutes away. Take the largest log ratio of the three gaps, keep the nearest call, and take the median over all 30 calls (**S**). A small S means a repeated rhythm.

The [plan](../experiments/w04-tail-repeat-plan.md) fixed the references and thresholds before we read any late gap of these calls.

| Set, placed in the same dates and times | All dates, 30 calls | Without 2 March 2015, 12 calls |
| --- | ---: | ---: |
| **Sharp sevens** | **.085** | **.097** |
| Real neighboring calls merged at their real offset, median (1st percentile) | .225 (.136) | .340 (.175) |
| Calls and offsets merged at random, median (1st percentile) | .304 (.203) | .468 (.215) |
| Ordinary 7–8 click calls, median (99th percentile) | .074 (.111) | .118 (.259) |

None of 1,000 merged sets of either kind reached S in either column. The frozen verdict is **REPEATS**.

The typical tail slows gently, for example 118, 145, 189 ms (row 219, 2 March) and 113, 144, 194 ms (row 1878, 26 March).

## Four calls that do not fit

Rows 191, 770, 1155 and 1282 have no comparable call within a factor of 1.2. Row 191 has late gaps of 169, 12 and 185 ms, as an extra mark or a second voice could produce. If none of the four counts as a seven, W04's matched score goes from 29/62 to **25/62 vs 7.67** expected. This count was made after seeing the result.

## Rescoring W04 with supported sevens only

Count a seven, sharp or mild, only if a comparable seven has all three late gaps within a factor of 1.05. That keeps 9 of 30 sharp and 4 of 18 mild sevens. The matched score is **9/62 vs 2.17**, which meets the frozen threshold (5/18 vs 1.83 without 2 March 2015). The rule is deliberately strict: it supports 4% of real-offset merges and only 32% of ordinary calls. The low count is therefore expected and does not mean the others are merged.

## What this cannot exclude

- **Selective merging. The main limit, found after scoring.** 24 of 30 sharp sevens have gaps 4–6 that never shorten, against 5 of 66 real-offset merges. If we keep only random merges that are even (gaps within a factor of two) and never shorten, they resemble one another too: 22 of 300 sets are at or below the slowing sevens' S, and 56 of 300 without 2 March. The test does not separate those. Such merges are rare among real neighbors, but annotators choose what to write.
- **A minority of merges.** With a quarter of rows merged, the frozen all-dates threshold would still be passed about 82% of the time.
- **A longer call type.** A repeated rhythm is what a coda type looks like. A sharp opening may simply belong to a longer type. This result fits that reading and does not show a separate cue.
- **Few groups.** 18 of 30 calls come from 2 March 2015. Whales and social units may repeat between dates. Missing clicks remain invisible.
- **No replication.** The outcomes of W04 on these recordings were already known. Birth, May, historical and Pacific rows were not tested.

## Check

A [second script](../experiments/w04_tail_repeat_check.py), written separately in exact decimals by the same agent, returns the same S values, baseline, 66 real-offset merges and rescore. The baseline is 30/63 sharp and 18/368 mild, matched 29/62 vs 7.6667. W04 publishes 30/63 matched because it adds row 110 from an audio reconstruction. We use the row as annotated, where it has no peer.

**Next test.** On multichannel audio, compare the sources of clicks 1–4 and 5–7 for these 30 rows and for mild sevens, blind to the opening. Start with rows 191, 770, 1155 and 1282.

Data: [Sharma et al., S01](../SOURCES.md#s01-dominica-dialogues) · [Replay](../experiments/README.md#w04-repeated-tails) · [Log](../LOG.md#contributions)
