# Removing 161 changes confidence even when all first choices stay correct

[Plan](id-mark161-plan.md) · [Factorial summary](id-mark161-summary.csv) · [Decisions](id-mark161-decisions.csv) · [Replay totals](id-mark161-results.txt)

For the 28 natural Feb 18 queries the original #2221 gate made 27
correct calls, all on 5703. Removing component 161 from verifier
training alone leaves two of these 27 and newly issues the only
5727 (clip 329). **All 28 first choices remain correct.** The
collapse is in confidence. None of the .80 or agreement variants
issues an incorrect name.

## Fixed stage interventions

Digits show which stages exclude the component, in order of
verifier fitting, gallery scoring and direct pair fitting. Every
other stage uses the intact historical pool. All clips and queries
retain their original features.

| Excluded stages | Top pair changes | Correct direct / 28 | .80 hits | Agreement hits | Agreement withheld |
|---|---:|---:|---:|---:|---:|
| 000 |0|28|27|27|1|
| 001 |0|27|27|26|2|
| 010 |0|28|25|25|3|
| 011 |0|27|25|24|4|
| 100 |8|28|3|3|25|
| 101 |8|27|3|3|25|
| 110 |8|28|3|3|25|
| 111 |8|27|3|3|25|

In 111 the forced rerank mislabels 327 as 5560 but the score is
0.549, below threshold. Only 329, 350 and 351 are issued. The
[unanimity check](id-markvote.md)
cannot retain 329 because it was originally withheld. Across 15
other historical components carrying 5703 and seven nonempty
interventions each, agreement gives 27–28 correct calls and no
errors. All 28 forced first and direct choices remain correct.

## What changes in training?

161 is the only Jan 26 example for 5703. Its deletion removes all
21 same-label cross-date pairs for that label. With original
verifier scaling and total fit mass held fixed, deleting 161 gives
five agreement hits. Deleting only those positive pairs gives four.
Removing only its negative pairs gives 27. Class mass remains
balanced. All three checks retain the full scoring gallery and
direct fit. The original scaling deliberately contains information
from excluded examples. Reweighting the remaining pairs and
changing coefficients are coupled. The score loss persists under
fixed scaling and mass.

Exchange 161's entire feature vector with each Jan 23 vector of
the same label. The date, component and label design stays fixed.
All 21 fit-only swaps retain 26–28 agreement hits (median 28,
equal-component mean 27.8). Exchanging features at all stages
gives 15–28 (median 28, component mean 27.03). The exchange with
77 in component 66 gives 15. Gallery and direct scoring can still
depend on the specific features assigned to the rare date.

This follows the earlier [#1729](id-coloration.md) finding on
a different verifier and [#2207](https://github.com/DenisSergeevitch/whales2human/pull/2207)
under held-date masks. [#2320](https://github.com/DenisSergeevitch/whales2human/pull/2320)
changed historical scoring days while keeping the fitted model.
Only one evaluation date and one previous singleton date support
the present diagnosis. The 27 queries share a catalogue label.
Neither these synthetic exchanges nor the original assignments
provide independent source confirmation.

## Replay

As in [#2221](https://github.com/alitsvin/whales2human/blob/72e6cb5dc720b636fbfd242a615eecc3fb029f7b/experiments/id-runoff.md)
at 72e6cb5dc, keep its experiments directory in ../research-id-runoff and place id-pcmfolds-edges.csv, id-shortlist-decisions.csv
and id-frontier-witnesses.csv in ../inputs. Use Python 3.11,
NumPy 2.4.6, SciPy 1.17.1 and scikit-learn 1.7.2. The script
checks the original 28 predictions and probabilities. For swap
rows the variant column gives the clip exchanged with 161.

```sh
PYTHON=python3 sh experiments/id-mark161-run.sh | cmp - experiments/id-mark161-results.txt
git diff --exit-code -- 'experiments/id-mark161-*.csv'
```
