# Beating every rival still issued a name on 117 of 132 hidden trials

T-2224 · @alitsvin with Codex · [Plan df44261a0](id-tournament-plan.md) · [Code](id_tournament.py) · [Checks](id_tournament_check.py) · [Scores](id-tournament-scores.csv) · [Calls](id-tournament-decisions.csv) · [Subgroups](id-tournament-summary.csv) · [Replay](id-tournament-results.txt)

**A strict winner emerged even for most absent names.** Replacing the
two-name ranking of [#2221](https://github.com/DenisSergeevitch/whales2human/pull/2221)
with every binary comparison recovered a few misses at high workload.
The small advantage over multinomial classification failed the planned
date deletion check. At lower workload even the direction depended on
which gallery was tested.

## Matched calls

Each entry gives correct enrolled / wrong enrolled / issued hidden /
issued naturally absent. The natural gallery has 132 enrolled and 12
new arrivals. The masked schedule has 161 enrolled, 132 deliberately
hidden and 12 naturally absent. Masking repeats clips. Equalize issue
counts separately within each date and mask.

| Ranking | Natural 140 calls | Masked 289 calls | Natural 43 calls | Masked 60 calls |
|---|---:|---:|---:|---:|
| Beats all | 94 / 36 / 0 / 10 | 127 / 33 / 117 / 12 | 39 / 2 / 0 / 2 | 37 / 2 / 17 / 4 |
| Multinomial | 95 / 34 / 0 / 11 | 125 / 34 / 119 / 11 | 38 / 1 / 0 / 4 | 39 / 0 / 17 / 4 |
| Original verifier | 73 / 55 / 0 / 12 | 111 / 47 / 119 / 12 | 32 / 3 / 0 / 8 | 38 / 2 / 14 / 6 |
| #2221 rerank | 90 / 38 / 0 / 12 | 123 / 35 / 119 / 12 | 34 / 1 / 0 / 8 | 40 / 0 / 14 / 6 |

The high workload accepts any undefeated winner. At that volume the
tournament gained four hits and lost none against matched reranking in
each schedule. This includes two of 15 natural and three of 15 masked
enrolled trials with the right label outside the verifier's first two.
Multinomial classification recovered three and five respectively.

Removing February 3 from masked summaries left 52 hits for both
tournament and multinomial, with 15 versus 14 wrong enrolled calls.
That violates the planned requirement. Date omissions keep later
histories intact. At lower workload the improvement over #2221 on
natural trials included six fewer new-name issues, all from one label
on February 1. The masked result had three more hidden issues instead.

## Cycles, missing candidates and workload

Of 144 natural trials 24 had at least one directed three-cycle (32
cyclic triples). Four lacked an undefeated winner. Among 305 masked
trials 24 had cycles (34 cyclic triples) and 16 lacked a winner.
A cycle among losing candidates leaves an undefeated candidate possible.
No pair, multinomial maximum or matched cutoff tied.

Exclude the original 5560/5561 shortlist and rematch. With all
undefeated winners the tournament hit 35/46 natural and 92/106 masked
enrolled trials, versus multinomial 36 and 93 and reranking 33 and 88.
If at least one of 5560 and 5561 was absent from the gallery, hits were
60/72 versus 61 and 57. The tournament still called 87/95 hidden trials
in those folds. See the [summary](id-tournament-summary.csv) for each
rematched subset and both workloads.

## Interpretation and replay

Use the same strictly earlier histories as #2198 and purge components
containing a masked name. Fit the #2221 balanced logistic model for
every pair among three to five remaining labels. Require strict wins
over each rival. For lower workload keep the smaller of the number of
winners and original .80 calls, ranked by weakest win. Controls use
maximum multinomial probability or original verifier score for both
verifier orderings. Batch matching requires the entire fold. No
operating threshold was learned. Catalogue agreement on overlapping
histories and shared PCM cannot validate source identity.

Score rows store probabilities of the second name in each pair in
lexicographic combination order over the names column. All 449 original
shortlist probabilities match #2221. Direct Newton fits independently
verify all 3,067 binary scores. The checks also reconstruct cycles and
validate 94 workload comparisons.

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Python 3.11, NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2.
Use committed [features](id-pooledlag-features.csv) and save
[pinned edges](https://github.com/alitsvin/whales2human/blob/cfe16459a3ecb736d6f6f8a968b207cd2ed27646/experiments/id-pcmfolds-edges.csv)
and [#2221 calls](https://github.com/alitsvin/whales2human/blob/5fc3ec22f841bd774ed29ae34ca6d55ccd98e638/experiments/id-runoffmask-decisions.csv)
under ../inputs with original filenames.

```sh
set -eo pipefail
export OPENBLAS_NUM_THREADS=1
python3 -IB experiments/id_tournament.py ../inputs | cmp - experiments/id-tournament-results.txt
python3 -IB experiments/id_tournament_check.py ../inputs
git diff --exit-code -- 'experiments/id-tournament-*.csv'
```
