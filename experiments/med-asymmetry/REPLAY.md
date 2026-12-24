# Replay: does the one-way sharing of dialect codas survive when linked groups count once?

[Plan](plan.md) · [Expected output](output.txt) · [Hersh et al. S782M](../../SOURCES.md#s782m-mediterranean-dialects), OSF doi:10.17605/OSF.IO/W39RM, CC BY-SA 4.0

Needs one table, `data_MedSpermWhales_AnalysedCodas.csv` (909,815 bytes, 5,291 rows). Keep it outside the checkout. This folder holds counts and summaries only, no source rows and no coordinates.

Run with Python 3.12.10, numpy 2.5.3 and pandas 3.1.2. The second program (`second_*.py`) and `compare.py` need no packages. The controls need numpy only.

## Input

`D` is the folder with the table, `O` a scratch folder for results, also outside the checkout. Delete `O` to recount from nothing: finished steps are kept there and skipped.

```sh
D="$HOME/whales2human-inputs/S782M"
O="$HOME/whales2human-inputs/med-asymmetry-out"
mkdir -p "$D"
curl -fsSL https://osf.io/download/hvj6k/ -o "$D/data_MedSpermWhales_AnalysedCodas.csv"
```

## Commands

From the repository root. Every program that reads the table checks its SHA-256 first ([input.sha256](input.sha256)). The seconds are for one core of a desktop computer; the whole list takes about two and a half minutes.

```sh
export OPENBLAS_NUM_THREADS=1
E=experiments/med-asymmetry
T="$D/data_MedSpermWhales_AnalysedCodas.csv"

# Controls on made-up data (no table needed)
python -IB -X utf8 $E/controls_prove.py "$O"   # dynamic program against full listing, 23 s
python -IB -X utf8 $E/controls_run.py "$O" main A01 A02 A03 A04 A05 A06 A07 A08 A09 A10 A11   # control A, false alarms, 11 s
python -IB -X utf8 $E/controls_run.py "$O" main B01 B02 B03 B04 B05 B06 C01 C02 D01 D02   # controls B, C and D, 8 s
python -IB -X utf8 $E/controls_run.py "$O" extra A01 A02 A03 A04 A05 A06 A07 A08 A09 A10 A11 B01 B02 B03 B04 B05 B06   # the statistic of check 8, 33 s
python -IB -X utf8 $E/controls_recheck.py "$O"   # 36 saved data sets by full listing, 17 s
python -IB -X utf8 $E/controls_c02.py "$O"   # the same for world C02, 2 s
python -IB -X utf8 $E/controls_table.py "$O"   # writes controls.tsv, 1 s
# First program: numpy and pandas
python -IB -X utf8 $E/first_structure.py "$T" "$O"   # repertoires and clusters, 1 s
python -IB -X utf8 $E/first_gate.py "$T" "$O"   # entry gate, 1 s
python -IB -X utf8 $E/first_tests.py "$T" "$O"   # primary test, checks 1 to 8, tables, 2 s
python -IB -X utf8 $E/first_selftests.py "$T" "$O"   # plain listings of the same tests, 23 s
python -IB -X utf8 $E/first_listing.py "$T" "$O"   # the same for checks 5(a), 5(b), 6, 4 s
python -IB -X utf8 $E/first_detail.py "$T" "$O"   # types behind each positive repertoire, 1 s
# Second, independent program: standard library only
python -IB -X utf8 $E/second_structure.py "$T"   # what the table holds, 1 s
python -IB -X utf8 $E/second_run.py "$T" "$O" sanity   # three cases worked by hand, 1 s
python -IB -X utf8 $E/second_run.py "$T" "$O" gate   # entry gate, 1 s
python -IB -X utf8 $E/second_run.py "$T" "$O" primary   # primary test, 1 s
python -IB -X utf8 $E/second_run.py "$T" "$O" c1 1 11   # check 1, eastern clusters, 3 s
python -IB -X utf8 $E/second_run.py "$T" "$O" c1 12 25   # check 1, western clusters, 6 s
python -IB -X utf8 $E/second_run.py "$T" "$O" checks   # checks 2(a) and 4(b), 2 s
python -IB -X utf8 $E/second_run.py "$T" "$O" c5a   # check 5(a), 3 s
python -IB -X utf8 $E/second_run.py "$T" "$O" rule_a   # check 7, rule (a), 7 s
python -IB -X utf8 $E/second_run.py "$T" "$O" collect   # check 7, all alone; writes the table, 1 s
python -IB -X utf8 $E/second_fit.py "$T" "$O"   # table against the plan, 1 s
# Added after the score, not planned
python -IB -X utf8 $E/after.py "$T" "$O"   # writes after.tsv, 1 s
# First against second, and this run against the files kept here
python -IB -X utf8 $E/compare.py "$O"   # 1 s
```

`-I` keeps Python from reading your own settings and folders, `-B` from writing cache files, `-X utf8` fixes the text encoding on Windows.

## Expect

- Gate: `HEL 15 of 42`, `BAL 2 of 26`, as published.
- Primary test, both programs: `D = +0.155844`, `373,320 of 4,457,400`, `p = 0.083753`, `borderline`. They print it as `D=+0.155844 n=373320/4457400 p=0.083753 borderline` and `D=0.155844155844 count=373320 ... p=0.083752860412`, `LABEL: Borderline`.
- Linking by shared recordings only (rule (a), `c7.rule_a`): `D=+0.226190`, `p=0.034701`, also borderline.
- Rough interval for D: -0.0065 to +0.3030.
- Controls: largest share of p <= .02 in control A 0.0210, "holds" in C01 0.0010 and in C02 0.0350.
- `compare.py`: 291 shared keys, 0 differences, and seven files identical to those kept here.

The seconds printed inside the output vary from run to run. Nothing else should.

## Files

| File | What it holds |
| --- | --- |
| `first-compare.tsv`, `second-compare.tsv` | Every number of each program, one key per row |
| `clusters.tsv` | The 68 repertoires with their clusters under each rule, y and the number of foreign identity codas |
| `cluster_table.tsv` | The 25 clusters of the primary test |
| `checks.tsv` | The primary test and every check. `c1.drop.*` leaves a cluster out, `c1.dropyear.*` an eastern year; `c2a` to `c8` follow section 7 of the plan |
| `controls.tsv` | One row per made-up world, then interval coverage, then the repertoire-weighted statistic of check 8. Shares are fractions; `se_` columns are their standard errors |
| `after.tsv` | **Not planned.** Described after the result was known: the positive repertoires, types 43, 41 and 47 by region, the two halves of check 3, and the count without type 43 |
| `output.txt` | What the commands above print, in order |
