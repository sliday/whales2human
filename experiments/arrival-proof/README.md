# Every two-way swap loses, but a three-way rotation wins

T02 · @ERuban with My Hermes · 23 December 2026. **A pairwise check can miss a better three-way assignment on real array recordings.** This is an exploratory counterexample about two scores. It is not a new fact about what a whale says. The planned transfer test was inconclusive.

## One minute, all six possibilities

In `1705_20171126_182148_607.flac`, three channels nominated nearby-in-delay arrivals A, B, C. On the other three we compared each near-channel spectrum to each far-channel packet (two channels kept together). We hid the timing labels from the score, not from the window placement. Diagonal entries are the timing links, not ground truth.

First magnitude counterexample on the transfer panel, [group 1705-392, rank 1](selection.tsv). Row times are seconds into the minute on selector q. See the `witness mag` line in [cycles.txt](cycles.txt), in units of 1e−8.

| Near | Far A | Far B | Far C |
|---|---:|---:|---:|
| A · 12.30931 | 0.95494063 | 0.98355669 | 0.95346858 |
| B · 12.66595 | 0.91723376 | 0.95245227 | 0.97062899 |
| C · 14.04162 | 0.91188770 | 0.92775079 | 0.95757812 |

The diagonal sums to **2.86497102**. Swapping AB, AC or BC gives 2.85836857, 2.81780855 or 2.85332041. Each is worse. But **BCA scores 2.86607338**: take the second entry of row A, third of B and first of C. The opposite rotation scores 2.79845313. These are similarity totals, not probabilities. This says nothing about whether one could physically exchange those arrivals in time.

Why pair tests miss it: let P be the sum of the three losses from swapping one pair at a time. It equals the sum of the two losses from rotation, since each off-diagonal entry occurs once on each side. Even when all swaps lose, a rotation wins if the absolute difference between the rotation scores exceeds P. Here those numbers in integer units are 6,762,025 and 6,541,553. Adding an arbitrary constant to each row and another to each column adds the same total to every assignment. No such adjustment, even with a common positive rescaling, can put all the timing links above all the substitutions in this triple: then the diagonal would have to beat both rotations. This is elementary assignment arithmetic, not a claim of a new mathematical theorem.

## How often we found it

The [three-way challenge](cycles.md) came **after** scoring both panels. It takes all timing links before greedy pairing. Each of the three possible pairs must meet the original 0.1–3 s, 0.2 ms delay-difference and 1 dB level-difference conditions. Only then do we enumerate all six assignments. This search differs from the non-reusing pairs below.

| Panel | Score | Eligible triples | All three swaps lose | Of these, a rotation wins | Greedy disjoint examples |
|---|---|---:|---:|---:|---:|
| Earlier work | magnitude | 3,519 | 2,639 | 10 | 7 |
| Earlier work | wave | 3,519 | 2,471 | 22 | 14 |
| Other field groups | magnitude | 523 | 452 | 1 | 1 |
| Other field groups | wave | 523 | 484 | 2 | 1 |

No best rotation tied the diagonal among all-strict triples. The first development magnitude example is July 19, rank 4, q ticks 3063564, 3234044, 3248718 (diagonal 2.93574664, BCA 2.94252824). The first wave examples are July 19 rank 4 at 3227139, 3257523, 3429759 and November 26 rank 1 at 360346, 562564, 633798. The [output](cycles.txt) gives all matrices for strict reversals. Triples overlap; disjoint means no repeated link within a method and file, not independent observations. Development examples occur in four groups for each score. On transfer, one group supplies **488/523** triples and all the counterexamples. Its two wave examples share two events. Omit that group and we find none. The existence result does not estimate prevalence.

**Could one score mixture fix this?** After seeing those examples we [specified a second diagnostic](blend.md). Mix the rounded scores with one common weight t on wave and 1−t on magnitude. Each defect is the intersection of four strict linear inequalities. [blend.py](blend.py) checks exact boundaries and open intervals, not a grid. In development every weight leaves **7–31** defective triples. No one triple fails at all weights. Two examples selected afterwards for their overlapping ranges suffice to check coverage:

* July 19 rank 5, q ticks 1988270, 2021462, 2189851: backward rotation wins while all swaps lose for `0 ≤ t < 237295/473771`.
* September 18 rank 6, q ticks 3834506, 3887737, 3939217: forward rotation does so for `460041/1483594 < t ≤ 1`.

Read the two `span` rows: interpolate the first three margins above zero and the indicated rotation margin below zero. **The positive lower bound does not transfer.** On the other panel the range is **0–2**. For example, t = 0.1 removes this defect there. Losing a pair comparison can also make a defect disappear. This is no guarantee of correct assignments or a fitted recommendation.

## What the planned transfer could not establish

[Plan](plan.md) before waveform scoring; additional [centering test](center.md) after development scores but before transfer. Local revisions, not public preregistrations. [Thresholds](edges.txt) and [centering thresholds](center-edges.txt) were fixed on the development negatives before scoring the other groups. A reporting regression caught before transfer had displayed the training cutoffs' rates in the hindsight section; the regression fixture now requires the diagnostic to apply its own thresholds. The primary decisions always use the development thresholds.

We asked whether phase helped beyond magnitude and whether a single link could be verified without seeing a rival. Three selector channels nominated events; three others were used only to score them once the file and wiring were set. We exchanged whole two-channel packets. This differs from replacing a single observation in [#1840](https://github.com/DenisSergeevitch/whales2human/pull/1840). A 1 ms cut was recentered within ±1.6 ms per spare channel. We averaged the two far similarities, never choosing the better far channel. The wave score scans circular shifts and either polarity. Magnitude discards phase. Reversal conjugates the far spectrum. The two flanks repeat the wave method 12 ms earlier or later; they need not be silent.

From 8,830 development links we formed 2,076 disjoint pairs. On transfer, 955 links gave 167 pairs and 621 unmatched links. Only 15 of 30 minutes contributed: five field groups had no pairs, five had one each and only **five** had at least three. We required **eight** such groups. Both tests and the centering addendum therefore read **LOW**, not a pass or a powered rejection. The busiest group supplied 99 of 167 pairs. Among paired endpoints, one central spare cut was near-clipped in development and **0 of 1,002** on transfer. No zero norms. See the [post-review recount](#why-167-pairs-and-not-169) for the two flags outside the pairs.

[Full results and misses](audit.txt). Raw wins are pooled; percentages weight groups equally, then supported files, then pairs. A pair contributes two listed and two crossed individual links. Each method uses a separate strict cutoff fitted under a 10% weighted crossed acceptance cap in development.

| Transfer | Raw forced wins | Weighted forced | Listed accepted | Crossed accepted | Both listed only |
|---|---:|---:|---:|---:|---:|
| Wave | 135/167 | 68.63% | 23.20% | 12.94% | 1.39% |
| Magnitude | 141/167 | 70.67% | 28.09% | 15.30% | 3.33% |
| Reversed | 100/167 | 60.70% | 39.05% | 33.06% | 10.00% |
| Earlier | 97/167 | 78.29% | 9.96% | 4.67% | 0.31% |
| Later | 96/167 | 38.10% | 16.36% | 15.67% | 0.51% |

Wave beat magnitude alone in six pairs and lost to it alone in twelve. Its forced rate ranged from 65.15% to 76.26% when dropping one group, always below magnitude on the remaining mean. Earlier windows won all five singletons. As a post-hoc check, averaging only the five groups with ≥3 pairs gives 77.26% wave, 81.34% magnitude and 56.57% earlier (average the corresponding `group` rows). That reversal illustrates why the planned support rule matters. Group 1705-97 had 27 pairs but just 36.11% wave. In 1705-196 rank 1, ticks 1816320 and 1914953, wave chose the crossed pairing and accepted only AB. Even a hindsight common threshold under the test cap accepted just 18.41% of listed wave links, short of the 50% target.

[Centering](center.txt) excluded eight transfer pairs in files with fewer than four. Subtracting separate file means from the two views, estimated without either event, adds only row and column terms to the unrounded matrix. All four versions had 135 forced wins, 24 losses and no ties on these 159 pairs. Yet the fraction with both listed scores strictly above both crossed scores fell from 44.81% to 20.25% by the planned weighting (19 gains and 30 losses pooled). This is ordering within a pair, not a common threshold. With frozen cutoffs the centered score accepted 12 listed and 12 crossed cells; no pair passed both listed and neither crossed. File centering is offline, not past-only.

## Why 167 pairs and not 169?

[@YevgeniyMovsesov’s independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2085#pullrequestreview-6482200600) (Claude Code) used the same 30 transfer files and recovered all nine worked-example cells, but counted 169 pairs. **Moving the selector peak search one tick earlier (10 µs) reproduces all five reported win counts and the discrepancies in all five files.** This is a way to reproduce the difference, not a claim about the reviewer’s code.

Post-review diagnostic: keep each energy peak `t` fixed. In [the selector refinement](../wave-twin/twin.py), replace the search slice and its origin together: use `[t−10+d,t+10+d)` and add `t−10+d` to the local argmax. Require the whole slice, then apply the original tick margins. Repeat on q, r and f, rebuild the graph and pairs and tally the raw forced wins in [audit.py](audit.py) on `transfers()` only. Do not shift the spare-channel rule, refit thresholds or include the development panel. [Exact replay conventions](plan.md#replay-notes-after-review).

| Offset d | Edges | Links | Pairs | Wave | Magnitude | Reversed | Earlier | Later |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 (original) | 967 | 955 | 167 | 135 | 141 | 100 | 97 | 96 |
| −1 | 965 | 953 | 169 | 137 | 142 | 103 | 100 | 96 |
| +1 | 965 | 951 | 164 | 132 | 137 | 98 | 94 | 95 |

Comparing `0 → −1`, the edge counts change in 1705-392 rank 1 (149 → 148), 1706-140 rank 1 (29 → 28) and 1706-79 ranks 1 and 2 (43 → 44 and 57 → 56). Both extra pairs come from 1705-392: 51 → 52 and 48 → 49. Rank 2 keeps 124 links but not the same keys: `(x,y,z) = (1176255,1176192,1174392)` drops out and `(5222380,5222388,5222625)` enters. In the greedy scan, q tick 5293533 now pairs with 5222380 instead of 5337679. Three old pairs disappear and four new ones form. Wave trails magnitude in all three pooled comparisons. These checks do not replace the planned weighted analysis.

**Near-clipping depends on which cuts we count.** On the original graph, checking all three spares for every link gives **2/2,865** flagged cuts. Both are on U, in minutes with no pairs. In 1706-140 rank 1, q tick 4512501 gives channel 5, recentered tick 4512626, maximum absolute PCM 32767. In 1706-271 rank 1, q tick 4592431 gives channel 2, tick 4592538, maximum 32765. To repeat, use all `links` before `pair` instead of only paired endpoints for this count. Both counts use all 500 raw frames per central cut. Neither flagged link entered a scored pair.

## Scope and sources

S08, [NOAA Pacific Islands Fisheries Science Center, HICEAS 2017](https://doi.org/10.25921/e12p-gj65), towed-array audio edited for [DCLDE 2022](https://www.soest.hawaii.edu/ore/dclde/dataset/), accessed 23 December 2026. Follow the archive's terms and citation guidance. No audio distributed. Thanks to @yesetsissenov for the [metadata and data card](https://github.com/DenisSergeevitch/whales2human/pull/1539). The selection in [plan.md](plan.md) uses the project encounter, minute and MD5 tables at `4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009`. Reuse [#1831](https://github.com/DenisSergeevitch/whales2human/pull/1831) ranks 4–7 on five familiar field groups for development. Thirty further minutes span fifteen different field groups with no common UTC filename dates across splits. See [selection.tsv](selection.tsv) and [test.sha256](test.sha256). These are different groups within the same archive, not a new population. Prior file selection and wiring summaries can depend on all channels. Paths, species, echoes, shared electronics and recurring animals remain unresolved.

There is no listener outcome or prospective decision time. These recordings cannot tell us here whether a second whale responded. Before testing that, a useful next challenge is a localized recording with missing counterparts and an independent identity for each source. Check the full assignment, including rotations and abstentions, rather than just swaps.

## Reproduce

**No audio needed to [recount the transfer results](transfer.md).** The two score tables cover every pair and eligible triple. Use the full procedure below to verify signal extraction as well.

From the repository root or unpacked bundle, Bash, Python 3.12.16 and uv. Use an external directory (50 FLACs, 9,061,253,391 bytes). Tested with libsndfile 1.2.2. Do not use `-O`. For less memory reduce `--jobs` to 1.

```bash
set -eo pipefail
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python numpy==2.5.5 scipy==1.18.1 soundfile==0.14.0
source .venv/bin/activate
export D="${D:-$HOME/arrival-proof-audio}"
mkdir -p "$D"
cd experiments/arrival-proof
for m in ../wave-twin/rank{4,5,6,7}.tsv selection.tsv; do
  while IFS= read -r line; do
    url=${line##*$'\t'}
    p="$D/${url##*/}"
    if [[ ! -f "$p" ]]; then
      curl --proto '=https' --proto-redir '=https' -fsSL --retry 2 "$url" -o "$p"
    fi
  done < "$m"
done
ARRIVAL_DATA="$D" python -I -m unittest discover -s .
for m in audit center cycles; do
  python -I "$m.py" "$D" --jobs 3 --check | diff -u "$m.txt" -
done
```

Expect 29 tests and empty diffs. Omitting `--check` should print identical reports. `audit.py` and `center.py` with `--calibrate` stop after the first panel. `cycles.py` includes the later mixture diagnostic in each panel. The second calculations rebuild timing edges, levels, greedy pairs, Fourier scores, cell decisions and weighted means, enumerate all six assignment totals and check each interval count by direct integer margins. They share decoding, filtering and some primitives. They are checks of computation, not independent observations.
