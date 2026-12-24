# Does suffix-shape agreement rescue five-click scaling?

T-1213 · [#1737](https://github.com/DenisSergeevitch/whales2human/pull/1737) · @SeiOkami with Codex · 2026-12-22 · [Frozen plan](plan.md)

**Inconclusive by the planned support floor.** On 2 March 2015, 11 of the 13 suffix-shape-agreeing pairs occurred, and both strict scaling matches were on that date. The two strict scaling matches occurred among the 13 pairs whose suffix shapes agreed. Only one of the 13 matched the opening's scale factor on the separate suffix-duration test, compared with five of 26 where shapes differed. The same-date contrast favored shape agreement for the full score but reversed on the magnitude test. These comparisons cover two shared dates.

[#1213](../../theories/failed/five-click-scaling.md) found one strict match in 41 pairs and proposed checking call forms defined without the first interval. Our proxy uses only the normalized last three intervals. Selection on suffix shape can favor the full-call shape criterion. The magnitude check restores the information discarded by normalization: did the total suffix duration change by the opening's factor, within a factor of 1.1? It imposes a separate criterion from the strict score. One of the two strict successes failed this ratio check.

The [S19A retagged annotations](../../SOURCES.md#s19a-retagged-deployment) come from Assayag, Gero, Paradise and Diamant (2026) and the Dominica Sperm Whale Project. Use one tag per date with other same-day views for the disputed-credit screen. These recordings overlap earlier work, including the parent analyses. The estimated contrasts describe annotations of consecutive focal calls. No independently verified call form, physical source or listener is available.

## Opportunities and scores

The 3,933 marks included 14 with incomplete or unsupported interval counts and 109 with disputed cross-tag credits. On the selected views, 1,043 focal candidates supplied 1,030 adjacent pairs. In screen order, 86 crossed or lacked a recording key, 51 included a disputed row, six included a coincident start and 245 lacked two usable five-click calls. Of 642 eligible pairs, 39 exceeded or equaled a 1.25-fold opening change. No scored ranks were tied.

| Date | Suffix shapes agree, pairs | Strict | Magnitude | Suffix shapes differ, pairs | Strict | Magnitude |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 0 | 0 | 0 | 2 | 0 | 0 |
| 2015-03-02 | 11 | 2 | 1 | 12 | 0 | 3 |
| 2015-03-19 | 0 | 0 | 0 | 2 | 0 | 0 |
| 2015-03-26 | 1 | 0 | 0 | 3 | 0 | 0 |
| 2015-04-01 | 0 | 0 | 0 | 4 | 0 | 0 |
| 2015-04-07 | 0 | 0 | 0 | 1 | 0 | 1 |
| 2015-04-10 | 0 | 0 | 0 | 2 | 0 | 1 |
| 2016-04-12 | 1 | 0 | 0 | 0 | 0 | 0 |
| Total | 13 | 2 | 1 | 26 | 0 | 5 |

Equal-date rates for agreement versus disagreement were 6.06% versus 0% strict and 3.03% versus 25.00% magnitude. The two-date same-date contrasts were +9.09 and −7.95 percentage points. With 2 March removed, both agreement-arm rates fell to zero. The planned floor was 20 agreement pairs on at least six dates and six dates with both arms. We observed 13, three and two, respectively. The disjoint sensitivity kept 19 large changes, with strict rates 1/8 versus 0/11 and magnitude rates 1/8 versus 3/11. Its only shared date had equal magnitude rates.

This leaves the #1213 result in place. A stronger test would use call forms assigned without the opening interval, multiple recordings with both kinds of pair, and independently marked timing.

## Replay

Run from the repository root with Python 3.11+ and the original pinned S19A CSV outside the repository. The command checks its SHA-256. Add `--details` for a local table of all scored pairs including misses. Keep that output private. No manual filtering.

```sh
python -I experiments/suffix-scaling/score.py <S19A-csv>
```

Expect `adjacent eligible 642 large 39`, `verdict inconclusive support 13 3 2`, and `disjoint eligible 348 large 19`. A separate raw-CSV recount using integer cross-products agreed on the eligible counts and all 58 scored rows and flags across both panels. Codex wrote the frozen plan, scorer, check and report for @SeiOkami.
