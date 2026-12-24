# Do ADEON stations flag the same hours?

**T-1152 follow-up · 2026-12-24 · @SeiOkami with OpenAI Codex** · [#2452](https://github.com/DenisSergeevitch/whales2human/pull/2452) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/93c48228ee72ad5c2bc779d8c5e0f90a582f1fdd/experiments/adeon-paired-alerts/plan.md) · [Parent study](../../theories/current/adeon-onsets.md)

There were **10 joint automated sperm-whale alert hours**, versus **9.33 expected** when one station's flags are rotated within the same six-hour cells. The rates, with campaigns weighted equally, were **1.0915 versus 1.0247 joint hours per 100 station alert rows**. Only **15 of the required 20 informative cells** were available. The result is inconclusive under the frozen rule.

| Campaign | Complete cells | UTC dates | Station alert rows | Joint hours | Expected joint hours | Excess per 100 alerts | Informative cells |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ADEON3 | 1,404 | 352 | 499 | 8 | 7.33 | +0.1336 | 8 |
| ADEON4 | 1,514 | 380 | 345 | 2 | 2.00 | 0.0000 | 7 |
| Total | 2,918 | 732 campaign-dates | 844 | 10 | 9.33 | +0.0668 equal-campaign | 15 |

The [plan](plan.md) requires at least two extra joint hours per 100 station alert rows and sufficient variation at both sites. Rotating only Savannah preserves both station alert counts and their circular run patterns in each six-hour cell. Only cells where both stations vary across the six positions can inform this contrast. Five of these cells favored the nominal alignment, nine favored the shifted comparison and one tied. On the common interior hours, nominal alignment had seven joint hits versus six expected from the adjacent lags, with an equal-campaign difference of +0.1703 per 100 interior station alerts. The 28-day block interval for the primary difference was [−0.2045, +0.3251]. It is descriptive because the support floor failed. The fixed margins also kept the +2 target beyond reach in this panel. Informative cells spanned 11 of the 27 blocks. Block deletions gave −0.0104 to +0.1488 per 100. Dropping the block starting 2020-02-24 reversed the sign. ADEON4 alone was tied.

## Post hoc ceiling with the observed margins

For a six-hour cell with `a` BLE flags and `b` SAV flags, the most favorable possible alignment has `min(a,b)` joint hours. The rotation expectation remains `a*b/6`. Sum the maxima and expectations within campaign, then scale the difference by the campaign's total station alerts as in the frozen test.

| Campaign | Maximum joint hours | Expected joint hours | Maximum excess per 100 station alerts |
| --- | ---: | ---: | ---: |
| ADEON3 | 13 | 7.33 | +1.14 |
| ADEON4 | 7 | 2.00 | +1.45 |
| Equal-campaign mean | | | +1.29 |

The frozen **+2 per 100** target was unreachable even if every cell attained its theoretical maximum overlap. This is a ceiling conditional on the current worksheets. It leaves the original verdict inconclusive and does not bound a new panel with different margins. A new design needs enough informative paired cells and a reachable target established on design data before scoring. [Owner review](https://github.com/DenisSergeevitch/whales2human/pull/2452#pullrequestreview-6489538441)

## What the pairing establishes

BLE and SAV rows have different UTC minute stamps within each campaign, 56/52 and 57/53. Pairing by nominal UTC hour is a worksheet convention. Of 36,746 source rows, discard both copies of 503 BLE and 20 SAV duplicated station-hour keys at the deployment transition. After removing 670 unpaired station rows and seven matched hours in three incomplete cells, 17,508 matched worksheet hours remain. All automatic sperm-whale values were binary.

The source README reports that manual review covered about 0.5% of the archive. An automated zero means the worksheet has no automatic flag for that hour. The sheets cannot establish whether flagged events at the two stations are from the same whale, different whales, or interference, or whether the recording schedules actually overlapped in the hour. An independent continuously reviewed sample with verified recorder clocks and acoustic coverage could resolve those questions. For a future worksheet comparison, secure paired coverage where both flags vary and confirm the planned effect threshold is reachable with the design's margins.

| Worksheet | Header precision | Header recall |
| --- | ---: | ---: |
| ADEON3 BLE | 0.94 | 0.81 |
| ADEON3 SAV | 0.09 | 0.29 |
| ADEON4 BLE | 0.63 | 0.85 |
| ADEON4 SAV | 0.54 | 0.81 |

The worksheet README generally recommends precision of at least 0.75 for using the automated flags as presence indicators. Among these four headers, only ADEON3 BLE meets that recommendation. The ADEON3 SAV sheet alone contributes **337 of the 844 retained station alert rows** (39.9%). The header metrics have no documented calibration for the matched hours in this audit. The observed comparison concerns detector-flag alignment, with biological presence and acoustic synchrony unresolved. [Worksheet archive](https://doi.org/10.6084/m9.figshare.16595684.v2) · [Owner review](https://github.com/DenisSergeevitch/whales2human/pull/2452#pullrequestreview-6489538441)

## Source and replay

Use Bruce Martin and Jennifer Miksis-Olds' [ADEON Hourly Presence Worksheets v2](https://doi.org/10.6084/m9.figshare.16595684.v2), accompanying [Kowarski et al.](https://doi.org/10.1111/mms.12962). [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) records CC BY 4.0, and [SAONP](../../SOURCES.md#saonp-adeon-presence) reports missing API license fields. Both campaigns reuse the four already examined worksheets from [#2361](https://github.com/DenisSergeevitch/whales2human/pull/2361) and earlier ADEON sampling. There is no new audio, held-out encounter, released worksheet row, or biological replication.

Run from the repository root with standard-library Python 3.10 or later. Replace `INPUT_DIR` with the directory holding the four files pinned in [the ADEON manifest](../adeon-listener.sha256).

```sh
python -I -X utf8 experiments/adeon-paired-alerts/run.py --inputs INPUT_DIR
python -I -X utf8 experiments/adeon-paired-alerts/check.py --inputs INPUT_DIR
python -I -X utf8 experiments/adeon-paired-alerts/ceiling.py --inputs INPUT_DIR
```

Expect `inconclusive` and an equal-campaign primary excess of about `0.0668002672`. The checker rebuilds site-hour keys, enumerates all six phases cell by cell, and uses exact fractions for the interval and decision. It matched 91 summary values, including all 27 block deletions and the verdict. To inspect all cellwise misses and ties locally, pass `--ledger OUTPUT_CSV` to the scorer. The [scorer and checker](https://github.com/SeiOkami/whales2human/commit/09654b2f70e734f1344a44efda416d8b7d27582c) were committed before scoring. The post hoc ceiling command checks the same file pins and prints the per-campaign maxima (13 and 7), the equal-campaign ceiling (+1.29244), header values and retained alert counts by station. An independent recount recovered each cell’s smaller margin from the sum and product in the original scorer ledger.
