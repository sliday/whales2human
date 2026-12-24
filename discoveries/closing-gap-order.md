# W01 sensitivity check: keep the gap order, move the endpoint

This is a descriptive reanalysis of archived annotations, not a new receiver prediction or biological replication. It does not change [W01](closing.md).

## Question and comparison

W01 forecasts at most two further clicks at the first qualifying 100 ms gap. On calls that had not triggered by click nine, does the first later long gap tend to fall near the annotated end even after accounting for the placement and clustering of long gaps relative to one another?

We retained the [W01 eligibility, rounding, date splits and duplicate handling](../experiments/closing.py). For each coda, we fixed the prefix through click nine and kept the later gaps in their original circular order. We moved the endpoint through every position in that suffix and counted the fraction that would meet the same two-click criterion. This preserves the circular spacing of every gap and only changes the seam. It is an offline contrast conditional on the actual suffix; it cannot be used as a live predictor. The original annotation remains the scoring reference.

The primary subset has no trigger at click nine, at least one later trigger, and a non-forced outcome under the uniform shuffle comparator. That last filter defines the same sample as our initial full-shuffle exploration and is not fitted to the rotation result. If the observed rate did not exceed the rotation expectation, this comparison would provide no evidence for additional concentration at the annotated endpoint. The [plan](../experiments/w01-gap-order/PLAN.md) was saved before the rotation/reversal outcomes were calculated, after seeing the earlier full-shuffle results. No threshold was changed.

## Evidence

| Collection | W01 eligible | Trigger at nine | No later trigger | Forced | Scored | Observed | Rotation expected | Full shuffle expected | Reversed hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Dominica | 115 | 2 | 41 | 2 | 70 | 68 | 11.96 | 4.50 | 0 |
| Pacific | 354 | 159 | 69 | 95 | 31 | 31 | 13.85 | 12.96 | 0 |
| Separate Galápagos sample | 18 | 9 | 5 | 4 | 0 | — | — | — | — |

The positive contrast appears on each of five scored Dominica dates and 18 scored Pacific dates; sixteen of the Pacific dates have just one or two observations. Equal-date observed versus rotation rates: 97.28% vs 16.72% in Dominica and 100.00% vs 45.61% in Pacific. Without the biggest Dominica date, 29 of 30 succeeded versus 4.64 expected. The two misses left four clicks in a 17-click call on 2015-03-02 and three clicks in a 21-click call on 2015-03-26. Reversing the suffix is a directional diagnostic on the same calls, not independent evidence. The first and last three slots cannot overlap in a sufficiently long suffix. Galápagos supplies no scorable case under this design; it is neither positive nor negative replication evidence.

See the exact date breakdowns for [Dominica](../experiments/w01-gap-order/dominica.txt), [Pacific](../experiments/w01-gap-order/pacific.txt) and [Galápagos](../experiments/w01-gap-order/galapagos.txt). There is no p-value; we cannot treat calls or recording dates as independent animals. Unlike [#184](https://github.com/DenisSergeevitch/whales2human/pull/184), which splits the matched W01 rows by final length and by trigger click, or [#107](https://github.com/DenisSergeevitch/whales2human/pull/107) and [#167](https://github.com/DenisSergeevitch/whales2human/pull/167), which rejoin existing annotation rows, this comparison conditions on a fixed annotated call and preserves circular gap order. It does not adjudicate early cuts, human segmentation, echoes, caller identity or missing clicks.

## Reproduce

Python 3.11+; standard library only. Obtain original files separately using the [source ledger](../SOURCES.md) under [S01](../SOURCES.md#s01-dominica-dialogues) (Sharma et al.; Project CETI and Dominica Sperm Whale Project), [S02](../SOURCES.md#s02-pacific-codas) (Hersh et al.; Pacific recording teams, archive v2), and [S03](../SOURCES.md#s03-galapagos-codas) (Beguš). Use the pinned inputs and original terms in those entries. No original files are included or relicensed. The unchanged helper verifies the hashes.

```sh
python3 -I experiments/w01_gap_order.py --repo . dominica /path/to/sperm-whale-dialogues.csv
python3 -I experiments/w01_gap_order.py --repo . pacific /path/to/pacific_coda_data.csv
python3 -I experiments/w01_gap_order.py --repo . galapagos /path/to/codasp.galapagos.20260423.csv
```

The Python entry point runs an exhaustive synthetic comparison with literal rotations and reversal on all nonempty binary patterns through suffix length eight. The existing public annotations are the only observations analyzed. A blind review of unused continuous audio with adequate follow-up is still needed to distinguish biological timing from how a call was cut.
