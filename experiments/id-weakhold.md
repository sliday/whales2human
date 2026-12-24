# The earlier minutes retained four time agreements, none reciprocal

Local [plan](id-weakhold-plan.md) · [Code](id_weakhold.py) · [New B peaks](id-weakhold-pools.csv) · [Proposals](id-weakhold-proposals.csv) · [Decisions](id-weakhold-decisions.csv) · [Summary](id-weakhold-summary.csv)

**Transfer failed on the June pair.** Each May pair had two
agreements, exceeding both uniform choice and shifted references.
The June pair offered one timing opportunity and no agreement.
Reciprocity lost all four May agreements. The #2155 waveform
gap cutoff again refused every query. The largest relative gap
was 0.26356 versus the frozen cutoff 0.27690.

Use only the three earlier #2151 files of the same deployments.
Keep [hydroblindweak](id-hydroblindweak.md) and [weakveto](id-weakveto.md)
unchanged, with no recalibration. Rank before applying timing labels.
A hit means a winning B peak within 3 ms of the fixed expected
time. These are repeated sessions and clock references, without
an independent source label.

| Pair and UTC time | A queries | B pool | Available | Top hits | Distinct winners | Reciprocal offers / refusals | Hits by gap at that volume |
|---|---:|---:|---:|---:|---:|---:|---:|
| 09/10 May 09:27 |173|137|35|2|33|19 / 154|0|
| 11/12 May 09:56 |49|122|13|2|13|7 / 42|1|
| 15/16 June 12:57 |89|115|1|0|26|16 / 73|0|

## Timing controls

No shifted reference agreed with any top pick. Shifting every
query by ±250 and ±500 ms gave mean available counts 4.50,
0.75 and 1.75 respectively. All observed opportunities were
in the original below-threshold stratum. Every such query had
at least one below-threshold shift. The paired column sums the
within-query fraction with a shifted candidate over this stratum.

| Pair | Below queries | Available | Paired shifted availability | Uniform expected hits | Actual hits |
|---|---:|---:|---:|---:|---:|
| 09/10 |125|35|4.08|0.255|2|
| 11/12 |27|13|0.25|0.107|2|
| 15/16 |53|1|1.25|0.009|0|

Earlier May had 4 agreements in 152 below-threshold queries
versus 29 in 334 later queries. Even among available candidates
the ratio was 4/48 versus 29/115. Neither the repeated-target
counts nor the file comparisons justify extrapolation to new
sessions or animals.

## Replay

Jankauskaite et al., [HydroMoth data](https://doi.org/10.5281/zenodo.17282717),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Use the six original WAV members of the #2151 manifest, Python
3.11, NumPy 2.3.5 and SciPy 1.17.1.

```bash
set -eo pipefail
tmp=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/alitsvin/whales2human/a32f07df579fe7fe44603336532a3ae067b3dcb4/experiments/id-hydroblind-hashes.txt -o "$tmp/hashes.txt"
python3 -IB experiments/id_weakhold.py ../inputs/externalpanel/wav "$tmp/hashes.txt"
git diff --exit-code -- experiments/id-weakhold-*.csv
```

All 311 query IDs and strong-link flags agreed with hydrocontext.
Each winning correlation was checked against rolling moments.
The second run reproduced all tables byte for byte.
