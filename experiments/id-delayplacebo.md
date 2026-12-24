# Fractional corrections outperform shuffling, with sensitivity to individual dates

[Plan 87015486f](id-delayplacebo-plan.md) · [Coverage 41ea76033](id-delayplacebo-coverage.txt) · [Results and omissions](id-delayplacebo-results.txt) · [Stream check plan](id-delayplacebo-stream-plan.md) · [Stream check](id-delayplacebo-stream.txt)

**Both panels exceed the planned 95th percentile** for the improvement
in pair order over integer delays. Only the original ties ever change.
This result supports a dependence between the fractional correction
and group ordering on the selected peaks. The [reverse control](id-delayties.md)
still matches the original mean. The physical sign of the correction
and the stability across dates remain unresolved.

| Panel | Observed gain, pp | Shuffle mean, pp | 95th, pp | Upper tail | Distinct gains | Distinct pair score vectors |
|---|---:|---:|---:|---:|---:|---:|
| Original | +12.50 | −0.96 | +9.17 | 0.0104 | 90 | 9,394 |
| Pilot | +13.03 | +0.53 | +10.40 | 0.0169 | 208 | 9,999 |

On April 15, 2019, interpolation wins all five ties in the original
panel. Removing this date leaves **zero gain** (tail 0.4605).
Omitting any other original date gives +16.67 points. The pilot gains
8.83–15.98 points across omissions but without April 10 the gain
equals its 95th percentile (+14.29 points, tail 0.0622).

## What could actually move?

Within each file, integer lag and early or late half, redistribute
the fractional offsets among all marked peaks. Include unmatched
donors and recompute early group medians every time. Keep group labels,
matched pairs and the integer term fixed. This tests a narrower
question than assigning an independent random coin to each tie.
The [support table](id-delayplacebo-coverage.txt) gives the product
of distinct per-stratum multinomial assignments including all early
and matched-containing late strata. Many assignments leave a median
or pair decision unchanged.

- Original panel, 36/38 matched late peaks could move. All 11 ties
  changed credit at least once. None of eight wins changed. July 4
  has only wins and no effective decision variation.
- Pilot panel, 66/66 matched peaks could move. All 18 ties changed
  credit and all 15 prior wins remained wins.
- Observed win/loss/tie counts on integer ties are 7/2/2 and 11/3/4.
  Mean shuffle counts are 3.30/3.69/4.02 and 6.24/5.71/6.05.

Use 9,999 shuffles, half credit for ties, equal date weights and exact
integer sums for comparisons. Upper tails include equality and one
additional observed draw. Restarting PCG64 at seed 2326 in every file
can couple draws across dates. The post hoc date-specific stream check
gives upper tails 0.0082 and 0.0163 and the same two fragile omissions.

The data, matching and observed gains were already known. The exchange
assumption can fail if sub-sample timing, level, pulse trains, noise
or propagation paths co-vary within a stratum. These are descriptive
references on short BLE excerpts. They do not establish independent
sources, animal identity or physical accuracy.

## Replay

Follow [delayties](id-delayties.md) for software, [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
recording credits, frozen prefix directories and pinned #2187 input
tables. Keep the pilot, delayties and placebo files together. The
delayties code and scores are checked by SHA-256 before use.

```bash
set -eo pipefail
set -- ../research-id-channelcheck/experiments experiments ../inputs/channelcheck ../inputs/holdchannel experiments
python3 -IB experiments/id_delayplacebo.py "$@" | cmp - experiments/id-delayplacebo-coverage.txt
python3 -IB experiments/id_delayplacebo_score.py "$@" | cmp - experiments/id-delayplacebo-results.txt
python3 -IB experiments/id_delayplacebo_score.py "$@" --separate | cmp - experiments/id-delayplacebo-stream.txt
```
