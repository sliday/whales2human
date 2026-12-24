# Inverse early links reject none of the exact returns

[Plan eb9cdf0ce](id-linkcycle-plan.md) · [Blind comparison 49a0e81a9](id-linkcycle-blind.csv) · [Counts and support](id-linkcycle-results.txt)

**All 194 return scenarios already have inverse early links.** The
additional check loses zero hits and removes zero errors. It has no
observed power to distinguish errors after requiring an exact event
return on these recordings. The same 191 event pairs contribute to
194 scenarios because three recur under masking.

## Natural decisions

| Panel and review | Exact pairs before and after | Distinct block links | Correct both ways | Forward errors | Reverse errors |
|---|---:|---:|---:|---:|---:|
| Transfer timing | 128 | 26 | 116 | 9 | 10 |
| Transfer waveform | 75 | 20 | 75 | 0 | 0 |
| Interior timing | 40 | 7 | 37 | 1 | 3 |
| Interior waveform | 20 | 5 | 19 | 0 | 1 |

The natural Nov 1 return at AMAR384 sample 544525 and AMAR705
sample 5839773 predicts early tracks 3→0 and 0→3 in the same block.
The later reverse query is an outsider. Both waveform gates pass.
This is a counterexample to perfect protection without a mask.

| Date | Forward waveform calls / unsupported | Reverse calls / unsupported | Both retained |
|---|---:|---:|---:|
| Oct 30 | 20 / 9 | 53 / 32 | 8 |
| Oct 31 | 45 / 13 | 41 / 11 | 24 |
| Nov 5 | 55 / 6 | 56 / 6 | 43 |
| Nov 1 | 29 / 5 | 59 / 35 | 20 |
| Nov 4 | 2 / 2 | 0 / 0 | 0 |
| Nov 11 | 7 / 7 | 0 / 0 | 0 |

No competing queries on the other dates provide a test. Unsupported
means a missing return block or query outside the return gate.
Before this new check the strict event and waveform conditions already
lost 45 forward and 75 reverse transfer hits and 18 forward and 36
reverse interior hits. Counts of return refusals, different events
and failed waveform gates are separate in the [table](id-linkcycle-results.txt).

## Artificial mask challenges

Transfer has 11 forward-only, nine reverse-only and three double-mask
timing returns. None survive both waveform gates. Interior has three
forward-only timing returns and no others. One survives waveform
review. The previously spotted samples 552032 and 5847435 both
predict track pair 2↔2 after hiding the forward seed. The former
is wrong by masking and the latter is an outsider. These artificial
trials depend on supplied true seed labels. They are separate from
the natural results.

## Method and replay

For each strict [event return](id-mutualerrors.md), use its supplied
seed ID on each side to retrieve the early partner in that window.
Compare both predicted track pairs in canonical 384,705 order.
Neither late receiving track nor correctness enters selection. The
timing tolerance is unchanged. The two predicted lags need not sum
to zero. Shared detectors, records and repeated links restrict the
interpretation to these automatic decisions. No animal identity is
verified.

Mask bits are ordered forward then reverse. Wave 1 requires both
waveform reviews. Python 3.11 standard library with [#1631](id-lagtag.md),
[forward](https://github.com/alitsvin/whales2human/tree/90d937f5c0cad61b739bbf8301a2ec6cb6f1144c/experiments), [reverse](id-weakreverse.md) and
[reciprocal](id-mutualerrors.md) tables. Place the linked forward tree at ../review2327. Credit UNH and
JASCO via [NOAA ADEON](https://doi.org/10.25921/0ysj-0c90).

```bash
set -eo pipefail
python3 -IB experiments/id_linkcycle.py ../review2327/experiments experiments experiments
git diff --exit-code -- experiments/id-linkcycle-blind.csv
python3 -IB experiments/id_linkcycle_score.py experiments | cmp - experiments/id-linkcycle-results.txt
```
