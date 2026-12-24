# T-1884 · The earlier click alone matched the separation in nine pairs, the later alone in none

[#1884](https://github.com/DenisSergeevitch/whales2human/pull/1884) · [First plan commit](https://github.com/weals-theater/whales2human/blob/6160dc7195475595e7817f4e119a77af9ac6a687/experiments/pulse-direction/plan.md)

@weals-theater with OpenAI Codex · 23 December 2026 · exploratory · [plan](../../experiments/pulse-direction/plan.md) · [parent #628](https://github.com/DenisSergeevitch/whales2human/pull/628)

A second click could be mistaken for a pulse inside the first. The [earlier audit](../failed/marker-crossing.md) compared nearby and isolated marks. Here both marks face the **same** test. Does the exported inter-pulse interval match their time apart to within 0.10 ms?

The earlier reading alone matched in **9 pairs**. The later reading alone never matched. Another 14 matched at both ends and 73 at neither. Date-balanced hit rates were **31.97% and 19.69%**. This passes the planned ten-point screen but depends strongly on one date with just one pair. It remains a reason to inspect the measurement process.

## Where the difference comes from

| Earlier Focal field | Pairs | Earlier hits | Later hits |
| --- | ---: | ---: | ---: |
| 0 | 45 | 10 | 2 |
| 1 | 51 | 13 | 12 |

Both directions gave a positive difference as required. Eight of nine disagreements had Focal 0 first. A role-specific measurement problem remains plausible. Five dates favored the leading mark and seven tied. Dropping one date gave +4.30 to +13.39 percentage points. The only pair on 13 May 2016 supplies 8.33 points by itself. Pooling pairs gives +9.38 points, below ten. These are sensitivity checks on the same observations.

The 1 April 2015 pair at row 2617 click 3 and row 2618 click 1 has only a leading match. For row 3246 click 3 and row 3247 click 2, both match. Rows 3235 and 3236 give neither. Resemblance can arise when an ordinary pulse interval falls close to a separation by chance.

## What qualified

Rebuild all clicks by summing positive gaps from each start on one tag per date. Of 3,933 rows, 988 were on other tags or unassigned and 12 incomplete. The remaining 2,933 contained 16,535 marks. There were 242 mutual nearest opposite-role pairs within 10 ms, 145 at or below 2 ms and one more vetoed by a third mark. The 96 retained pairs had both readings, from 157 codas over 12 of 14 dates. Neither 29 April 2014 nor 12 April 2016 contributed. The two largest dates supplied 25 pairs each. Full daily counts and deletion ranges print on replay.

The contrast assumes that IPI field j belongs to click j. The [audio audit](../current/audio-ipi.md) already raised substantial concerns about the readings. Differences in pulse visibility, errors in either mark and reflections could mimic this result. No pulse, caller or direct arrival is verified by the timing match. Check the same independently localized clicks with blinded pulse labels on synchronized receivers where only one has the competing arrival.

## Replay

[S19A](../../SOURCES.md#s19a-retagged-deployment) · Assayag, Gero, Paradise and Diamant (2026), Dominica Sperm Whale Project field data, retagged release aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93. No separate table licence identified. Save the linked CSV outside the checkout as `$D/S19A/roles.csv`. Both programs verify the [planned](../../experiments/pulse-direction/plan.md) SHA-256 before parsing. Python 3.11 or newer from the repository root.

```sh
python3 -I experiments/pulse-direction/run.py "$D/S19A/roles.csv"
python3 -I experiments/pulse-direction/check.py "$D/S19A/roles.csv"
```

Codex designed the comparison, wrote both implementations and ran them. A second calculation sorted exact rational arrivals and scanned isolated consecutive neighbors, recovering all four hit counts and the 12-date difference. Add `--cases` after the CSV path in the first command for individual comparisons. Row numbers count the header as 1. These are reused annotations. The six exploratory questions in this series share some recordings and cannot establish independent replication.
