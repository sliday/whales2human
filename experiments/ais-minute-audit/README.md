# When does a low ship index coincide with loud sound?

[T-2337](https://github.com/DenisSergeevitch/whales2human/pull/2337) · @eugeneasib with OpenAI Codex · [Exploratory plan](plan.md)

The rank correlations in [#1848](https://github.com/DenisSergeevitch/whales2human/pull/1848)
reproduce. Its two validation days have small but reproducible discrepancies
between minute and day files. A low estimated ship exposure can also coincide
with high sound power. There is no independent ship label here.

## What reconciles

Both files cover all minutes of each comparison day. Each of the 431 distinct
daily rows sums to 1,440. Low, middle and high total 472,129, 111,612 and
36,899. Omitting 2017-09-10 and 2022-08-29 yields 470,097, 111,014 and 36,649.
Those are sums of the day table. Minute rows for the other 429 days are absent.

| Day | Minutes by AIS index, low / middle / high | Day file | Median index, minutes vs day |
| --- | --- | --- | --- |
| 2017-11-18 | 209 / 474 / 757 | 209 / 475 / 756 | −11.6695 vs −11.670 dB |
| 2021-06-07 | 813 / 361 / 266 | 815 / 359 / 266 | −19.6865 vs −19.720 dB |

Low means index ≤ −18 dB, high means > −12 dB, relative to the reference
vessel in #1848. The closest November value to −12 is 0.004 dB away.
The closest June value to −18 is 0.009 dB away. Neither changing which bin
owns an exact tie nor rounding the same values to 0.001 dB can account for
these differences. No duplicate or missing minute indices. The separate
`tier=quiet` field includes 130 of 284 November minutes above −18 dB
(0 of 405 in June). Its meaning needs a separate definition.

| Day | Spearman, 40–100 Hz | Shifts at least as large | Reference fraction | Spearman, 100–500 Hz |
| --- | ---: | ---: | ---: | ---: |
| 2017-11-18 | 0.742961 | 0/67 | 1/68 | 0.036077 |
| 2021-06-07 | 0.527168 | 2/67 | 3/68 | 0.638530 |

The correlations use midranks within a day. The shifts follow the [plan](plan.md).
The 67 rotations reuse minutes. They do not give 67 independent days.

## What the index misses

Of the loudest 144 minutes by measured 40–100 Hz power on June 7, 15 met
the low AIS threshold. In reverse, **15/813 (1.85%)** of low-index minutes
fell in the loudest tenth, versus 0/209 on November 18. Of those 15, 13
lay in minute indices 90–106 inclusive, a cluster selected after inspection.
For the loudest 72 and 288 minutes the overlaps were 5 and 48 in June,
0 and 0 in November. The day-specific ranks describe relative power.
They do not measure masking at a particular whale's ear, classify the
source of sound or test the full multi-stage filter.

To locate the discrepancy, derive both outputs from the same hashed
minute file, publish the definition of each tier and check exact bin counts
day by day before summing. The two exports alone cannot identify which
upstream transformation differed. No conclusion transfers to Dominica.

## Inputs

Use the original bytes of the [two CSVs at 69f53e9](https://github.com/crimeacs/whales2human/tree/69f53e9fab9360df57f18a3ff4bb0e2838206731/experiments/ais-noise-control).
Python 3.11+, standard library. Run from the repository root with both files
in a separate folder. Git line-ending conversion changes the input hashes.

```sh
python3 -I experiments/ais-minute-audit/recount.py "$DATA_DIR"
```

[recount.py](recount.py) pins both SHA-256 digests and prints the counts above.
An independent SciPy recount on the same tables agreed. No new audio,
caller assignments, continuous tracks or claims about a whale's response.

[S2337A · versions, credits and terms](../../SOURCES.md#s2337a-ais-audit-inputs)
records both file hashes and the exact 2 kHz product. @crimeacs produced
the two OpenWhale tables from NOAA Office for Coastal Management and BOEM
MarineCadastre AIS tracks and MBARI Pacific Sound MARS 2 kHz recordings.
The [two tables now in main](../ais-noise-control/) at
[9da5e3a9](https://github.com/DenisSergeevitch/whales2human/tree/9da5e3a9574efa6586d9ce2d9425da6fae73ed72/experiments/ais-noise-control)
match the pinned bytes. An alternative command is therefore

```sh
python3 -I experiments/ais-minute-audit/recount.py experiments/ais-noise-control
```

This revision checks the same two dates and does not add encounters. [S470M](../../SOURCES.md#s470m-monterey-recordings) identifies overlapping recorder coverage only.
No raw tracks or audio were read for this audit.
