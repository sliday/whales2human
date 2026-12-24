# All 20,160 re-pairings preserve the 12 shape hits

[Plan 32c89e67d](id-pairshuffle-plan.md) · [Code](id_pairshuffle.py) ·
[Linked calls](id-pairshuffle-linked.csv) · [Per-event sensitivity](id-pairshuffle-events.csv) ·
[Summary](id-pairshuffle-summary.csv) · [Exact distribution](id-pairshuffle-distribution.csv) ·
[Other S01 calls](id-pairshuffle-other.csv)

**The observed pairing contributes no measurable contrast.** Eleven
of 12 linked pairs have alternate partners on their date. None can
change its shape result. All 58 possible cross-name combinations
within the four selected sets keep the correct joint assignment.
This means the two sets separate along the earlier template
difference on each date. It cannot identify an effect of overlap.

| Partner constraint | Events | Movable | Assignments | Shape range | Duration observed / mean | Events varying in duration |
|---|---:|---:|---:|---:|---:|---:|
| Date and name pair | 12 | 11 | 20160 | 12–12 | 5 / 5.43 | 1 |
| Separate marked windows only | 6 | 5 | 12 | 6–6 | 3 / 3.67 | 1 |
| Also preserve earlier clip label | 12 | 9 | 480 | 12–12 | 5 / 5.60 | 1 |

The main enumeration is 2! × 7! × 2! × 1!. We orient by ascending
catalogue ID and permute the second label's calls without replacement.
The observed assignment is included. The candidate pair and earlier
daily mean templates stay fixed. For duration the full score ranges
from five to six. No conditional ranking favors the observed pairing.

## Exclude the 24 linked targets from the same-day pools

| February 2005 | Names | Remaining calls | Shape | Duration |
|---|---|---:|---:|---:|
| 2 | 5130 / 5561 | 3 × 5 | 8/15 | 15/15 |
| 3 | 5560 / 5561 | 6 × 10 | 54/60 | 28/60 |
| 7 | 5560 / 5727 | 0 × 1 | unavailable | unavailable |
| 17 | 5560 / 5561 | 5 × 1 | 5/5 | 5/5 |

Other calls give 67/80 shape hits and 48/80 duration hits. February
3 supplies 60 combinations. The combinations reuse calls and the
subset was selected differently. Only the original overlaps have
the pairday channel evidence. Neither replacement pairs nor other
[S01](../SOURCES.md#s01-dominica-dialogues) calls are assumed to
share a receiver. These reused Dominica Sperm Whale Project records
from Gero and colleagues do not verify physical caller labels.

The local pairday (f628fbd32) tables supply component membership
and the S07 line map. The replay verifies all original paired and
individual decisions and both conditional expectations.

```sh
python3 -IB experiments/id_pairshuffle.py ../inputs experiments
```
