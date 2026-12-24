# The runner-up recovered 44 misses, unchanged by any error-only shuffle

T-2218 · @alitsvin with Codex · [Plan abd454e0e](id-shortlist-plan.md) · [Code](id_shortlist.py) · [Checks](id_shortlist_check.py) · [Lists and scores](id-shortlist-decisions.csv) · [Subgroups](id-shortlist-summary.csv) · [Replay](id-shortlist-results.txt)

**The second name often included the recorded label, but the advantage
over simple controls disappeared without February 1.** Only that date
contained new names. The data cannot establish that the specific ordering
of alternatives is helpful on individual errors.

## Natural chronological review

The past-only #2198 verifier reproduced every #2215 first choice,
score, gap and .80 decision. Ignore the threshold for review. Rank all
earlier catalogue labels by score. No score ties occurred. February 1
has four candidates and all later dates have five. Neither list length
exhausts any gallery. Of 132 enrolled examples, 73 ranked first, 44
second, five third, seven fourth and three fifth.

| Names | Enrolled included | Still missing | Included by past frequency | Extra after actual first | Extra by frequency given first | Expected shuffled extra |
|---|---:|---:|---:|---:|---:|---:|
| 2 | 117 | 15 | 88 | 44 | 31 | 40.54 |
| 3 | 122 | 10 | 94 | 49 | 49 | 47.21 |

Frequency counts all earlier labelled clips with ascending ID tie
breaks. The fixed-first control skips the winner in that order. On
the 43 original calls two names covered all 35 enrolled, including
three wrong calls. On 101 abstentions two names covered 82/97 enrolled.
All 12 new-name trials (5130) lack any possible match, including eight
original calls. Keep an unrestricted unknown option. Even after 5130
entered the gallery, none of four later queries for it made either list.

Reviewing two names requires 288 candidate comparisons including 24 on
new arrivals, versus 691 for full lists. Three names require 432,
including 36 on new arrivals. This counts candidates only. It measures
neither review time nor attribution success.

## Does the particular second choice matter?

Exchange whole tails among queries with identical dates and winners.
The gallery is fixed within a date. Averaging over all donors including
self gives the exact permutation expectation. Only four dates have strata mixing true
labels. For 30 enrolled misses a swap can change second-place inclusion.
As an arithmetic check, minimum and maximum assignment on the same
strata bound all possible recovery counts at 38–45.

| Date | First misses among enrolled | Runner-up recoveries | Frequency given first | Shuffle expectation |
|---|---:|---:|---:|---:|
| Feb 1 | 17 | 17 | 0 | 12.92 |
| Feb 2 | 10 | 6 | 0 | 6 |
| Feb 3 | 18 | 16 | 18 | 16.62 |
| Feb 7 | 5 | 4 | 5 | 4 |
| Feb 17 | 8 | 0 | 7 | 0 |
| Feb 18 | 0 | 0 | 0 | 0 |
| Mar 2 | 1 | 1 | 1 | 1 |

Without February 1, the second name recovered 27/42 versus 31 by
frequency and 27.62 expected by shuffling. This fails the planned
criterion. On February 1 all 17 enrolled errors have label 5560,
winner 5561 and second choice 5560. Only exchanging with new arrivals
can reduce that count. Giving each query PCM component one total unit
leaves 31.43 recovery units versus 22.93 by frequency and 28.67 by
shuffle. Donors remain equally weighted clips.

Among errors alone, two strata contain multiple recorded names
(15 misses), both with constant second choices. The two other strata
where second-place membership varies (13 misses) each have only one
recorded label. Thus **every** within-error permutation recovers
exactly 44. For three names the corresponding range is 48–49.
This control has no power at length two. Shared audio, recurring labels
and nested training histories also prevent independent-trial claims.
These are exploratory catalogue comparisons on reused data. A match
cannot identify the sound source.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Python 3.11, NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2.
Use committed [features](id-pooledlag-features.csv) and save
[pinned edges](https://github.com/alitsvin/whales2human/blob/cfe16459a3ecb736d6f6f8a968b207cd2ed27646/experiments/id-pcmfolds-edges.csv)
and [#2215 witnesses](https://github.com/alitsvin/whales2human/blob/a3c25f5d521f5e34dd14b06fddde851e611c240d/experiments/id-frontier-witnesses.csv)
under ../inputs with original filenames.

```sh
set -eo pipefail
export OPENBLAS_NUM_THREADS=1
python3 -IB experiments/id_shortlist.py ../inputs | cmp - experiments/id-shortlist-results.txt
python3 -IB experiments/id_shortlist_check.py
git diff --exit-code -- 'experiments/id-shortlist-*.csv'
```
