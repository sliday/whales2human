# A weaker rival peak trades one file-link error for another

[Plan 7e90d15b9](id-lagrival-plan.md). On the last ADEON season a
weaker longer-lag peak kept five correct links, the same as smaller IPI
distance or higher main peak. Relative to distance it exchanged half
a missing-partner error for half an error with the partner present.
The planned improvement failed.

## What qualifies as a rival?

After each later recording, replay [#2227](https://github.com/DenisSergeevitch/whales2human/pull/2227)
with independently eligible earlier files and the original
unique nearest joint IPI within 0.25 ms. All 107 non-DEV queries
reproduce the old pools and nominations. Of 71 with an eligible partner,
42 link correctly and 22 link elsewhere. Of 36 without one, 26 link.
There are 17 holds. The target is the designated companion recording.
Nothing here establishes who clicked or whether two animals were present.

The [#2222 extraction](https://github.com/DenisSergeevitch/whales2human/blob/6199c3ac02a1cb99457d34ab0731019e24602125/experiments/adeon_wideband_ipi_extract.py#L385-L404)
can return the winner as the strongest non-harmonic large-lag peak.
That happens in 35 queries, including 27 issued links with 16 hits,
two wrong when present and nine missing-partner errors. All other
72 queries have a distinct longer lag. Among those, 63 issue a link.
The cost of these exclusions must be considered before applying any ranking.

Both maxima use the same joint curve. The [peak spacing rule](https://github.com/DenisSergeevitch/whales2human/blob/6199c3ac02a1cb99457d34ab0731019e24602125/experiments/adeon_wideband_ipi_extract.py#L59)
requires 25 samples at 64 kHz, so distinct entries cannot be adjacent
grid points. The smallest recorded separation is 0.4219 ms on
wil20190519 and 0.5625 ms in the last season on ble20200528. The
summary lacks curve widths and intervening troughs. Two maxima could
reflect structure within a single broad response. As in
[#2237](https://github.com/DenisSergeevitch/whales2human/pull/2237),
these features share measurements.

## Later season, 2019–2020

Of 39 queries, 26 had a partner and 13 lacked one. The original search
made 32 links. Eleven had identical peaks, leaving 21 for ranking, six
without a partner. Keep half the weight within each site and instrument,
sharing ties at the boundary. Counts are expected totals for this batch
budget. Half a link means fractional retention. A hold here includes all
exclusions from the 39 queries.

| Selection | Issued | Hit | Wrong with partner | Issued missing | Held |
|---|---:|---:|---:|---:|---:|
| Original | 32 | 15 | 7 | 10 | 7 |
| Distinct peaks | 21 | 8 | 7 | 6 | 18 |
| Weaker rival | 10.5 | 5 | 3 | 2.5 | 28.5 |
| Smaller distance | 10.5 | 5 | 2.5 | 3 | 28.5 |
| Higher main peak | 10.5 | 5 | 4 | 1.5 | 28.5 |
| Uniform | 10.5 | 4 | 3.5 | 3 | 28.5 |

Dropping sav reverses the comparison with distance, leaving 2.5 vs
2 missing-partner errors and 3 vs 4 hits. Removing BLIND_PEEKED and
rebuilding pools leaves 31 queries and 13 rankable links, only two
without partners. Rival and main height then both give 3.5 hits, three
errors with partner present and zero missing errors at 6.5 issues.
Distance gives 3.5 hits, two present errors and one missing error.

In 2017–2018 and 2018–2019 the rival kept one and four missing errors
respectively against zero and three for distance at budgets six and
15. Across all seasons rival and distance both keep 14.5 hits among
31.5 issues, with 7.5 vs six missing errors. Main height keeps 16.5
hits and five missing errors. Existing outcomes were known, candidate
sets overlap and deployment counts are small. This is exploratory
batch ranking on reused dates. A stronger test needs full peak curves
and fresh deployments with independent file pairing.

## Replay

Credit UNH and JASCO via [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90),
[SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and @rskvazh for extraction. Place the [#2222 table](https://github.com/DenisSergeevitch/whales2human/blob/6199c3ac02a1cb99457d34ab0731019e24602125/experiments/adeon-wideband-ipi-days.csv)
and [#2227 decisions](https://github.com/alitsvin/whales2human/blob/1ae506a006f3afb83bb4cf0dd59c9ee6c02830f1/experiments/id-ipiprospect-decisions.csv)
in ../inputs with original filenames. Python 3.11 standard library.
[Decisions](id-lagrival-decisions.csv) use 0.0001 ms distance and
separation units and thousandths for heights. [Summaries](id-lagrival-summary.csv)
include site omissions. The check uses original nominations and direct
rank counts to verify allocations and all error totals.

```sh
set -eo pipefail
python3 -IB experiments/id_lagrival.py ../inputs | cmp - experiments/id-lagrival-results.txt
python3 -IB experiments/id_lagrival_check.py ../inputs
git diff --exit-code -- 'experiments/id-lagrival-*.csv'
```
