# A three-date requirement removes every correct 5703 call

[T-2142](https://github.com/DenisSergeevitch/whales2human/pull/2142) · [Plan 09e079760 and support clarification a747637d8](id-historyveto-plan.md) · [Counts and omissions](id-historyveto-results.txt) · [Decisions](id-historyveto-decisions.csv)

**Reject the veto.** It helped when removing both 5560 and 5561, even
at equal output volume. With a single name missing, simply keeping the
highest scores at that same volume gave five fewer false issues and
five more correct identifications. Both tasks lost every hit on 5703.

| Rule | Single false /190 | Hits /393 | Wrong known | Double false /111 | Hits /79 | Wrong known |
|---|---:|---:|---:|---:|---:|---:|
| Original |20|143|2|43|67|0|
| Veto winner |15|62|2|5|24|0|
| Rank eligible only |16|62|2|5|24|0|
| Retrain eligible only |58|88|21|unavailable|unavailable|unavailable|
| Original at veto volume |10|67|2|17|12|0|

Reuse [#1538](id-verifier.md) and [#2138](https://github.com/DenisSergeevitch/whales2human/pull/2138)
at .80. A winner with fewer than three enrolled dates after deletion
and date holdout triggers abstention. Compare with suppressing these
names before ranking or before training. Keep every originally known
query in the denominator. The volume control takes top original issues
within the same date and deletion, mixing known and missing trials.
It requires a full batch. Single deletion controls repeat clips.

With one deletion, the veto kept 5/133 hits on 5560, 18/105 on 5561,
39/64 on 5727 and lost all 81/91 on 5703. It retained only 15.78% of
known trials as exact hits. Its false count beat the volume control
only after omitting Jan 23 (7 versus 8). With two deletions it kept
24/30 on 5727 and lost all 43/49 on 5703. False counts beat the volume
control by 2–12 after every date omission. Four of the five remaining
errors came from Feb 17.

On Jan 23, Jan 26 and Feb 18 double deletion leaves only one eligible
label, so training a binary verifier is impossible. On the other three
dates original, veto, restricted ranking and retraining gave 16, 5, 5
and 20 false issues respectively on 70 missing queries. All four got
the same five known queries right. The volume control had 7 false
issues and 3 hits. Missing fits never count as rejections.

## Is 5130 ever a useful answer?

Yes, on these reused labels. Outside the original folds we held out
Feb 1 and Feb 2 separately, keeping all other dates and labels. For 5130
the original fit got 12/12 on Feb 1 using four Feb 2 references, but
withheld all four in the forward direction. Veto withheld all 16.
Restricting ranking gave 11 wrong names and retraining gave 12, all
on Feb 1. Across the other 24 clips all methods withheld every 5560
query (17) and correctly answered one of seven 5561 queries.

These retrospective galleries can include later recordings. The two
extra dates alone cannot establish generalization. The partly acoustic
labels provide no independent source localization.

## Replay

Follow [#1399](id-pulse.md) for S01 and S07 inputs (Sharma et al.,
Paradise et al. and DSWP, CC BY 4.0). Tested on Python 3.11, NumPy
2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2. Parent logs go to stderr.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_historyveto.py ../inputs | cmp - experiments/id-historyveto-results.txt
git diff --exit-code -- experiments/id-historyveto-decisions.csv
```
