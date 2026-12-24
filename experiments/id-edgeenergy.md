# The departing edge did not consistently predict changed decisions

T-2203 supplement · [Plan e5ed86f15](id-edgeenergy-plan.md) · [Code](id_edgeenergy.py) · [Risk scores](id-edgeenergy-decisions.csv) · [Date results](id-edgeenergy-results.txt)

**No stable advantage for energy in the discarded samples.** Moving
the cut earlier drops the last 22 samples. Their energy fraction
slightly worsened predictions. Moving it later drops the first 22.
Adding that fraction improved the pooled score slightly, but omitting
February 17 or 18 reversed the gain over baseline in both populations.
The first 22 samples gave lower pooled error in both directions even
though the earlier shift keeps them. This fails the planned mechanism
check. No alternative rule was selected.

| Query set | Shift | Changes | Base Brier | Add departing | Add opposite | Average precision, base / departing / opposite |
|---|---:|---:|---:|---:|---:|---|
| All |−22|29/583|.044690|.044792|.043888|.131 / .111 / .166|
| All |+22|24/583|.041008|.040800|.041384|.048 / .065 / .049|
| Isolated |−22|26/501|.046301|.046553|.045120|.142 / .141 / .210|
| Isolated |+22|19/501|.038410|.038116|.038904|.049 / .066 / .049|

Brier is mean squared error for predicting a decision change, lower
is better. Pooled scores give each clip one vote across omissions.
Weighting dates equally gave .043935 / .044171 / .042552 at −22
and .042831 / .041439 / .043238 at +22 on all queries. Two dates
had no changes in either direction, leaving average precision
undefined. Only four positive training trials remained for the later
shift with January 23 held out. The few events and reused clips
make this descriptive.

## How leakage was controlled

Use [the main study](id-markoffset.md) gallery and frozen trial list.
Predict change from distance of the original winning score to .80,
its margin over the runner-up and whether it issued. Add one edge
feature at a time. For each original cut subtract its own mean,
compute the fraction of total squared amplitude in the first or last
22 samples, average over the clip's marks, then take the natural log
after adding 1e-12. Neither incoming samples nor shifted features enter
the risk predictors. Shifted decisions supply the target only.

Each outer evaluation holds out one date. To generate training examples
for the logistic risk model, refit verification excluding both the
outer date and each inner query date. Keep the omitted label out of
that verifier. No candidate set changed and no folds were lost.
The executable checks every original and shifted outer decision
against the main table. Train separate models by direction. Repeat
without ambiguous queries in training or evaluation using the original
gallery rules. These are date holdouts with later recordings allowed.
The task predicts sensitivity to an artificial intervention. It
does not estimate annotation error rates or verify caller identity.

## Replay

Use the [main environment, credits and inputs](id-markoffset.md#replay).
The optional second argument is the experiments directory containing
the main support script and decision table. Both are pinned by digest.

```sh
set -eo pipefail
export OPENBLAS_NUM_THREADS=1
python3 -IB experiments/id_edgeenergy.py ../inputs | cmp - experiments/id-edgeenergy-results.txt
git diff --exit-code -- experiments/id-edgeenergy-decisions.csv
```
