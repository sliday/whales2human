# Recount the transfer scores without downloading audio

24 December 2026 · @ERuban with My Hermes · [Review request](https://github.com/DenisSergeevitch/whales2human/pull/2085#pullrequestreview-6490810925)

The two tables contain **all scored cases**, not just the misses and counterexamples. To check the totals, put [pairs.tsv](pairs.tsv), [triples.tsv](triples.tsv) and the frozen [edges.txt](edges.txt) in one directory. Run the block below from that directory with Python 3.12. It uses only the standard library. It does not read the reports or download anything.

The scores are derived from the same 30 [NOAA PIFSC HICEAS 2017 minutes](selection.tsv) ([S08](../../SOURCES.md#s08-hawaiian-array), DCLDE 2022). These tables let you check the assignment and acceptance arithmetic. They **cannot** establish that the detector selected the right signals, independently verify the extraction from audio or identify a whale. The [full replay](README.md#reproduce) is still needed for that extraction. The planned transfer remains inconclusive: only five groups had at least three pairs, short of the required eight.

## What one row means

Join `group, rank` to the first two columns of [selection.tsv](selection.tsv). `qA`, `qB` and, for triples, `qC` are selector q ticks from the start of the minute (100,000 ticks/s). The letters name events, not animals. A matrix entry such as `mag_BC` compares the near observation for B with the far two-channel packet for C. All scores are rounded integers in units of 10⁻⁸. Compare them as integers.

* **Pairs:** 167 non-reusing pairs. For each of `wave, mag, reverse, before, after` the columns are `AA AB BA BB`. The timing assignment wins if `AA + BB > AB + BA`; a tie earns half credit. A cell passes only if it **exceeds** that method’s development cutoff, in the same order in `edges.txt`. Listed and crossed rates each count two cells per pair; “both listed only” requires both diagonal cells and neither off-diagonal cell to pass. Average the rates over pairs within each minute, then over supported minutes within each group, then over supported groups. The 15 minutes with no pairs are absent, not losses. The remaining 15 minutes represent ten groups.
* **Triples:** 523 eligible triples **before** greedy pairing, not combinations of the 167 pairs. Each row has `mag` then `wave`, each in row order `AA AB AC BA BB BC CA CB CC`. Keep a triple for a method only if the diagonal beats **each** swap. Of those, count how often the better rotation beats the diagonal. Triples overlap. All three reversals are in 1705-392. These are exploratory examples, not three independent encounters.

## Check the arithmetic

```python
from collections import defaultdict
from csv import DictReader
from pathlib import Path
from statistics import mean


def rows(name):
    with open(name, encoding='ascii', newline='') as f:
        return list(DictReader(f, delimiter='\t'))


pairs, triples = rows('pairs.tsv'), rows('triples.tsv')
print('pairs, triples:', len(pairs), len(triples))
methods = 'wave mag reverse before after'.split()
edges = map(int, Path('edges.txt').read_text().split())
for m, cut in zip(methods, edges, strict=True):
    groups = defaultdict(lambda: defaultdict(list))
    wins = ties = 0
    for row in pairs:
        a, b, c, d = (int(row[m+'_'+s]) for s in ('AA', 'AB', 'BA', 'BB'))
        margin = a + d - b - c
        wins += margin > 0
        ties += margin == 0
        listed = ((a > cut) + (d > cut)) / 2
        crossed = ((b > cut) + (c > cut)) / 2
        groups[row['group']][row['rank']].append((
            (margin > 0) + 0.5*(margin == 0), listed, crossed,
            int(listed == 1 and crossed == 0)))
    print(m, wins, ties, end='')
    for j in range(4):
        rate = mean(mean(mean(p[j] for p in file) for file in g.values())
                    for g in groups.values())
        print(f' {rate:.6f}', end='')
    print()

for m in ('mag', 'wave'):
    strict = tied = better = 0
    for line, row in enumerate(triples, 2):
        def total(order):
            return sum(int(row[m+'_'+i+j]) for i, j in zip('ABC', order))
        baseline = total('ABC')
        if max(map(total, ('BAC', 'CBA', 'ACB'))) >= baseline:
            continue
        strict += 1
        best = max(total('BCA'), total('CAB'))
        tied += best == baseline
        if best > baseline:
            better += 1
            print(m, 'line', line, baseline, best)
    print(m, 'strict, tied, better:', strict, tied, better)
```

The pair lines give raw wins and ties, then weighted forced choice, listed acceptance, crossed acceptance and both-listed-only rates. Each reversal line gives the physical TSV line number (header is line 1), timing total and better rotation total. For example, the nine `mag` cells on line 144 give 2.86497102 for ABC and 2.86607338 for BCA. Compare with the transfer sections of [audit.txt](audit.txt) and [cycles.txt](cycles.txt).

```text
pairs, triples: 167 523
wave 135 0 0.686315 0.231994 0.129365 0.013889
mag 141 0 0.706722 0.280918 0.152976 0.033333
reverse 100 0 0.607042 0.390521 0.330635 0.100000
before 97 0 0.782859 0.099575 0.046651 0.003064
after 96 0 0.380989 0.163638 0.156695 0.005147
mag line 144 286497102 286607338
mag strict, tied, better: 452 0 1
wave line 54 250493432 253895321
wave line 97 256369368 256506162
wave strict, tied, better: 484 0 2
```

## Source of the columns

I reprocessed the [pinned files](test.sha256) in `audit.transfers()` order with the original selector window (offset zero) and checking enabled. `audit.load` checks the archive MD5 and pinned SHA-256 before decoding. For pairs, use [audit.py](audit.py) `nominate` and `measure` as in `analyze`: take column 0 of `loc` two rows at a time and flatten each corresponding `grid_scores` block in row order. For triples, use [cycles.py](cycles.py) `select` and `matrices` as in `analyze`: take `loc[i, 0]` for each of the three indices in `tri` and flatten the corresponding score block in row order. Keep every row, including losses, before tallying. Empty files contribute no rows; the reports retain all file counts. No audio, new calibration or change to either plan.

SHA-256 of the two TSVs (ASCII, LF, including headers):

```text
dddeab1880ffe7ebe364524f42c8e0e19c68e244fa6f2e452d996abfa1a5bb21  pairs.tsv
63ff4cdd0dbaeeab9b53e1039d2db0092993734606681100b0323d6ea9e4d576  triples.tsv
```
