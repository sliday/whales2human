# The high band recovered 26 of 29 May links, with no June transfer

[Plan](id-weakbands-plan.md) · [Frozen choices](id-weakbands-proposals.csv) · [Timing checks](id-weakbands-decisions.csv) · [Omissions](id-weakbands-summary.csv)

The planned low-band search recovered 11 May links, including
five of the previous 29. The reverse control found 32, including
26 of 29. All timing agreements came from 334 below-cutoff queries.
Neither direction found any June agreement among 218 queries,
including 143 below cutoff. **The cross-date criterion failed.**

| Date and search | Timing links / queries | Held score | Wrong minute | Difference | Equal-size difference |
|---|---:|---:|---:|---:|---:|
| May low | 11/420 | .07358 | .06439 | +.00919 | +.00880 |
| May high | 32/420 | .06294 | .06129 | +.00165 | +.00014 |
| June low | 0/218 | .08775 | .09616 | −.00841 | −.02093 |
| June high | 0/218 | .05854 | .06060 | −.00206 | +.00025 |

The held score uses exactly the displacement chosen in the other
band. Differences average within each file, then equally across files.
In May low-band search retained a positive full-pool difference
after every omission, but 9/11 links came from 10:05. High-band
search lost its small advantage after dropping 10:05 (−.00323).
Truncating both B lists to the earlier common count left 11 and
27 May links respectively. Timing agreement with wrong-minute
centers was zero. Among the four reference shifts only −250 ms
in June yielded a link, one for low-band search.

Among linked May winners, held correlation exceeded the four
shifted B-cut controls by .03753 for low-band search and .01195
for high-band search. Across all queries the same contrasts were
+.01146 and −.00040. June low-band search exceeded those cut
controls by .02647 despite zero timing links and a higher score
in the wrong minute. Cross-band correlation can reflect common
selection or recorder characteristics without matching timing.

## Scope and replay

Use the [#2323 weak pools](https://github.com/alitsvin/whales2human/blob/4892515dedab290a13ac065e969af61b1a21d01a/experiments/id-hydroblindweak.md).
Project the filtered 35 s block onto 3–11.5 kHz and 11.5–20 kHz,
putting the midpoint in the higher band only. Search every candidate
and all 289 alignments in one band. Verify the resulting best score
with direct paired cuts. Measure the held band at that displacement
without another search. The timing criterion is ±144 samples around
the fixed expected B center before displacement. Full-band detection
and shared data prevent an independent replication. Results apply
to repeated recorder pairs, without physical source verification.

Jankauskaite et al. [HydroMoth data](https://doi.org/10.5281/zenodo.17282717),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use the twelve
#2154 WAV files with Python 3.11, NumPy 2.3.5 and SciPy 1.17.1.
Hashes checked. The pre-evaluation choices replayed identically.

```bash
set -eo pipefail
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
tmp=$(mktemp -d)
base=https://raw.githubusercontent.com/alitsvin/whales2human
curl -fsSL "$base/62e4d7da35025cb3c269661dae8e297282b1cfe9/experiments/id-hydrohold-hashes.txt" -o "$tmp/hashes.txt"
curl -fsSL "$base/3607f401ea9f53b741fc44c4936f704b5b22ab96/experiments/id-hydropool-trace.csv" -o "$tmp/trace.csv"
for table in pools proposals
do
  curl -fsSL "$base/4892515dedab290a13ac065e969af61b1a21d01a/experiments/id-hydroblindweak-$table.csv" -o "$tmp/id-hydroblindweak-$table.csv"
done
python3 -IB experiments/id_weakbands.py ../inputs/externalpanel/wav "$tmp/hashes.txt" "$tmp/trace.csv" "$tmp"
git diff --exit-code -- experiments/id-weakbands-*.csv
```
