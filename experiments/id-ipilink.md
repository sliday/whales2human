# The nearest pulse interval retrieved half the recording partners, but other dates often matched too

T-2225 · @alitsvin with Codex · [Plan 802a058f2](id-ipilink-plan.md) · [Code](id_ipilink.py) · [Independent check](id_ipilink_check.py) · [Decisions](id-ipilink-decisions.csv) · [Groups and omissions](id-ipilink-summary.csv) · [Replay](id-ipilink-results.txt) · [Exact counts](id-ipilink-check.txt)

**Same-day partners ranked first for 36.5 of 68 queries with tie
credit, against 8 expected by chance.** Yet 57 queries had a different
date within 0.25 ms. Requiring exactly one match kept just eight correct
links. When the partner was absent this rule still linked 14 queries
to the wrong day. Rank passed its screen. Singleton acceptance failed
all three planned criteria.

## What was linked

Reuse @rskvazh's [#2222](https://github.com/DenisSergeevitch/whales2human/pull/2222)
dominant inter-pulse intervals (IPI). H2b measured repeatability for
supplied brackets. Here the before recording must find the after
recording around the same primary file among all eligible dates at
that site, AMAR and season. Each query is independent of other
assignments. Candidates can be reused. No date, timing within season,
track count or other attribute enters distance.

Exclude 20 DEV station-days on both sides. Of 229 remaining days,
71 met both joint score thresholds of 4.5. Exclude WIL AMAR511
(one pair) and AMAR532 (two), leaving eight groups with 5–18 dates
each. All 498 archive object names are distinct and sampling rates
agree within brackets. The before and after recordings start roughly
6–21 minutes apart. The identification target is the companion
recording. A different date could contain the same animal and a single
bracket could contain multiple animals.

## Rank and collisions

Mean midrank was 2.88 versus 5.76 random. First-place credit averaged
53.7% versus 11.8% with three nearest ties. Giving each group one
vote yielded 57.5% versus 14.0%. The primary within-group shuffle
had zero exceedances in 9,999 draws (plus-one p = 0.0001). A separate
arithmetic check counted assignments exactly by tracking used columns
and accumulated fractional credit, giving a conditional tail probability
of 1.37 × 10⁻¹⁷. Both assume exchangeable dates within deployment.
Repeated encounters, seasonal shifts and changing conditions may
violate that assumption.

| Excluded | Queries | First credit | Random |
|---|---:|---:|---:|
| BLE | 26 | 67.3% | 15.4% |
| SAV | 54 | 50.9% | 11.1% |
| WIL | 56 | 50.0% | 10.7% |
| 2017–18 | 51 | 54.9% | 9.8% |
| 2018–19 | 41 | 50.0% | 12.2% |
| 2019–20 | 44 | 55.7% | 13.6% |

Within the inclusive radius 54/68 true partners and 184/648 ordered
cross-day candidates qualified. The full pools had 56 ambiguous,
nine singleton and three empty sets. A unique nearest requires no
tie for first within radius. A singleton requires no second candidate
anywhere inside it.

| Pool | Rule | Correct | Wrong | Withheld |
|---|---|---:|---:|---:|
| Full | Unique nearest | 34 | 28 | 6 |
| Full | Singleton | 8 | 1 | 59 |
| Partner removed | Unique nearest | 0 | 55 | 13 |
| Partner removed | Singleton | 0 | 14 | 54 |
| Random rival removed | Unique nearest | 35.52 | 27.25 | 5.23 |
| Random rival removed | Singleton | 10.07 | 1.17 | 56.76 |

The size control averages every possible nonpartner removal. Thirteen
of 14 masked singleton mistakes were newly created by removing the
true partner. Correct coverage was 11.8%, issued precision 88.9% and
missing-partner false links 20.6%. Excluding BLIND_PEEKED and rebuilding
pools left 62 queries, first credit 34.5 versus 8 random, 11/12 correct
singletons and eight false singletons with the partner removed.
Conditioning eligibility on quality on **both** sides limits application
to new searches. These reused scalars cannot validate source identity.

## Replay

Credit UNH and JASCO via [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90),
[SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and @rskvazh for extraction. Use only the [pinned table](https://github.com/DenisSergeevitch/whales2human/blob/6199c3ac02a1cb99457d34ab0731019e24602125/experiments/adeon-wideband-ipi-days.csv)
saved as ../inputs/adeon-wideband-ipi-days.csv. Python 3.11 standard
library. Distances use integer units of 0.0001 ms. The summary contains
counts except for rates, ranks and the equal-group row, which averages
per-query quantities within group first.

```sh
set -eo pipefail
python3 -IB experiments/id_ipilink.py ../inputs | cmp - experiments/id-ipilink-results.txt
python3 -IB experiments/id_ipilink_check.py ../inputs | cmp - experiments/id-ipilink-check.txt
git diff --exit-code -- 'experiments/id-ipilink-*.csv'
```

[Post hoc nearest and farthest calendar alternatives](id-ipilink-calendar.md)
