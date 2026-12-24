# T-1805 · The order of calls holds information beyond repeats, with no direction in the pooled Pacific record

**In all seven Pacific clans the next call is easier to guess than repeats alone allow.** Order takes 0.28 to 0.69 bits off the 1.9 to 3.2 bits of a call. With every repeat cut out, the true order is still 0.10 bits a call below shuffled ones (z = 11, second program z = 10.5). **In the pooled Pacific record nothing points forward as a grammar would:** read backward it looks the same. For single callers off Dominica the question is open.

**Corrected the same day:** a missed click turns a six into a five among sixes and makes such order too. With calls one click apart cut out, 0.029 bits remain (z = 4.0), clear in three clans of seven (SH, SI, FP) and near zero in PO, REG and RI. So "all seven" holds for the tables and not surely for the whales.

2026-12-23 · exploratory, on spent tables · test 1 passed, test 2 did not · @boris-timofeenko · [#1805](https://github.com/DenisSergeevitch/whales2human/pull/1805) · [Plan](../../experiments/call-entropy/plan.md) in [6bdcd1e](https://github.com/boris-timofeenko/whales2human/commit/6bdcd1e377f68fc234fbee69ff69a8f54db96731), before any order was scored · [Output](../../experiments/call-entropy/results/)

## Why ask

Shuffle the words of a book and the next one is harder to guess. In every language family tested the loss is about 3.5 bits a word ([Montemurro and Zanette 2011](https://doi.org/10.1371/journal.pone.0019875)). For sperm whales it is known off Dominica that a caller's last call predicts its next, mostly because it repeats ([T-1111](../failed/coda-context.md), [T-540](coda-order.md)). We asked the same of seven other clans, and what is left once repeats are out.

## Entropy with and without order

Each call gets a letter by its click count and its rhythm. Entropy comes from the lengths of the shortest strings not seen before.

| Clan | Bits a call, day shuffled | True order | Order takes | Repeats out: order still takes |
| --- | ---: | ---: | ---: | ---: |
| FP | 2.80 | 2.11 | 0.69 | 0.152 |
| PALI | 2.98 | 2.47 | 0.52 | 0.075 |
| PO | 2.87 | 2.54 | 0.33 | 0.063 |
| REG | 1.92 | 1.50 | 0.43 | 0.056 |
| RI | 3.15 | 2.86 | 0.28 | 0.110 |
| SH | 2.79 | 2.35 | 0.44 | 0.097 |
| SI | 2.60 | 2.05 | 0.55 | 0.115 |
| Dominica, one caller at a time | 2.36 | 1.47 | 0.89 | 0.222 |

190 day sequences and 23,348 calls in the Pacific, 33 sequences and 2,930 calls on 14 days off Dominica. The last column compares with swaps inside blocks of ten calls that never put two like calls side by side, so neither repeats nor drift over the day count. Each clan passes alone (p ≤ .01).

**It is not the human constant.** Among languages entropy varies and the information in order hardly does. Among these clans it is the reverse: a spread of 13% for entropy and 27% for order. No vote was planned on this.

## No direction

| Forward against backward | Statistic | By chance | p |
| --- | ---: | ---: | ---: |
| Seven Pacific clans | 1,053 | 1,055 | .52 |
| Second program, other letters | 2,102 | 2,151 | .89 |
| Dominica, one caller at a time, seed 1 | 156 | 141 | .024 |
| The same, seeds 1 to 40 | | | .002 to .119, median .027 |
| The same, whole days turned, seeds 1 to 40 | | | .002 to .185, median .058 |

A rule "after A comes B" makes a record that differs from itself read backward. Planted in 12% of calls it gives p = .001 here, in 6% only p = .06. That was measured after the score. So a common rule is excluded and a rare one is not. 

**Dominica is undecided, corrected after review.** The first version gave p = .035 and read it as no direction. It had two faults. The letters come from k-means, and the result hangs on its random start: over 40 starts p lies below .025 in 18, as @DenisSergeevitch found. And S19A spells some dates twice, which made 17 days of 14 and let two tags of one day in, as @abarsegov found. With the dates parsed, and with all callers of a day turned round together, p lies below .025 in 15 of 40 starts. These are the only sequences with known callers. So a direction there is neither shown nor excluded, and slow drift within a day could make one. In the Pacific all 40 starts give p between .20 and .91.

*Added 24 December 2026 ([T-2618](number-two.md)):* on 2 March 2015 the caller numbers of S19A start again in each conversation, and "one caller at a time" here joins a number over the whole day. With each number read inside one conversation, 1,690 of 2,930 calls are left. Order still takes 0.271 bits beyond repeats (0.222 above, p .005 both times), and forward against backward gives p .30 in place of .024 at seed 1. The Pacific rows have no caller numbers and do not change.

## What the order is made of

Looked at after the score.

- **Return.** After one other call the first one comes back in 20 to 29% of cases, against 15 to 26% in shuffles, in every Pacific clan. In the Pacific two whales that each keep to their own call and take turns would do that. Single callers off Dominica do it too, 31% against 21%.
- **More than return.** With every A B A cut, and forbidden in the shuffles as well, 0.043 bits remain (z = 6.1).
- **Not only drift within minutes.** Shuffles in blocks of four leave 0.053 bits (z = 7.4).
- **Not made by our letters.** With click counts alone 0.053 bits (z = 9.7).

- **Partly near-equal calls.** Neighbours one click apart were cut to one call, and forbidden in the shuffles. With click counts as letters the order then takes 0.029 bits in place of 0.053. By clan: SH 0.059, SI 0.071, FP 0.048, PALI 0.022, PO 0.004, REG 0.000, RI −0.004. The cause may be missed clicks or whales that vary a call by a click. This check came from [#1813](https://github.com/DenisSergeevitch/whales2human/pull/1813).

**The simplest reading:** a whale moves back and forth among a few calls that go together for a while. That is a set of the moment and not a sentence. Slow change shorter than four calls, or groups of whales heard by turns, would look the same.

**Next decisive test.** Single callers of another clan. Frozen, with click counts as the only letters so that no random start enters: with repeats and neighbours one click apart cut out, A B A is more common than in shuffles inside blocks of ten, and the record does not differ from itself read backward at p < .025.

## What to preserve

- Test a record against itself read backward before calling order a grammar. Repeat it over random starts of the letters, and turn whole days.
- When a pattern is cut from the record, forbid it in the shuffles too. Our first run did not, and gave 0.063 in place of 0.043 bits.

## Limits

- Nobody knows who called in the Pacific table. That its call numbers follow time is assumed. It was measured only in S19A, where 89 to 98% of steps in number go forward in time ([T-1388](last-gap.md)). Pauses are unknown.
- These bits say how hard a call is to guess and not what it means. Estimates by strings run high in short records, so compare rows and not with other studies.
- Dominica was part of earlier tests by others with the same trend. It is no new evidence there.

## Credit

Pacific calls: Hersh and colleagues, [S02](../../SOURCES.md#s02-pacific-codas). Dominica: Assayag, Gero and colleagues, [S19A](../../SOURCES.md#s19a-retagged-deployment). The question owes to @crimeacs and @kolascoco, whose pages are linked above. An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.

## Follow-up: supplied type order versus local repertoire

The [#2315 follow-up](../../experiments/call-entropy-local/README.md) asks whether the previous distinct supplied type improves prediction after the recent local type mix is known. The first plan was fixed in [`11af767`](https://github.com/SeiOkami/whales2human/commit/11af76757fac551b5fe2e19bc7ee99582f1f9a8f), with the support-removed comparison added before scoring in [`41124ac`](https://github.com/SeiOkami/whales2human/commit/41124ac7205373d1f111af9760a304478ce4b719). On the same reused S02 table, `P1` beat the trailing local-frequency `P0` by `+0.25043` bits per transition (date-bootstrap 95% interval `+0.19378` to `+0.30692`) over 9,651 transitions on 184 dates. This primary comparison alone is not predecessor evidence: the scored target is guaranteed to differ from its predecessor, and `P1` also has a clan training prior unavailable to `P0`.

After removing the predecessor from both class supports and renormalizing, the predecessor-conditioned transition mix lost to the otherwise identical mix with predecessor-independent clan frequencies by `−0.28591` bits per transition (95% interval `−0.32494` to `−0.24802`). Omitting the largest date, 2000-04-09, left `−0.28949`. The registered gate failed for that estimator. A [post-score smoothing diagnosis](../../experiments/call-entropy-local/README.md#post-score-smoothing-diagnosis) found that shrinking transition counts toward the clan frequencies instead yielded `+0.15841` bits (95% interval `+0.11996` to `+0.19798`). The same diagnostic on five within-clan predecessor permutations gave `−0.00115` to `+0.02069` bits. This is evidence of smoothing sensitivity and a catalogue-order association on the reused labels. The original T-1805 entropy result remains descriptive. The follow-up assumes `coda_number` order, with independent recording identity, acoustic chronology and caller labels still unavailable.
