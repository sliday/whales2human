# T-1804 · Social-brake scores and replay

**Primary verdict: failed on these eight reused groups.** Coverage passed; all four support gates failed.

## Commands

Python 3.13, NumPy and SciPy. The 398 MiB S429C `clall.txt` stays outside Git. The scorer verifies SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.

```sh
python3.13 -I experiments/social_brake.py "$D/clall.txt" --gate
python3.13 -I experiments/social_brake.py "$D/clall.txt"
```

Plan commit `4e4372b2b8` preceded any state-specific outcome. Scorer commit `3dcd4a46a5` followed the coverage-only gate and preceded full scoring. `social_brake_lc02.py` is [LC-02](https://github.com/abarsegov/whales2human/blob/1bf35fc932099b68f6dd89e7f495bce0b42f2b47/experiments/late-companion.md) by @abarsegov, from abarsegov/whales2human commit `1bf35fc932099b68f6dd89e7f495bce0b42f2b47`, byte-for-byte unchanged, SHA-256 `b820336fd0e87a33fdc2010fd1b795f62c5f41b38b558ad7da9ef92c18a777ab`.

Known outcomes before scoring included LC-02's overall counts and losses **and** its published split by B's lateness: with B not late, 240/49,347 opportunities after A's warning were pauses versus 803/151,540 without a warning, and all eight A slopes were negative. That split already pointed in the observed direction; the new question was whether an abrupt-specific interaction nevertheless passed the frozen gates.

## Plan-correct coverage and primary scores

| State | Groups | Opportunities | Pause-tag rows | Distinct pauses by B | Groups with ≥5 pauses under either count |
|---|---:|---:|---:|---:|---:|
| Abrupt | 8 | 80,316 | 337 | 315 | 8 |
| Announced | 8 | 48,985 | 1,100 | 1,008 | 8 |

Each pause-tag row pairs B's pause with one partner tag; distinct pauses deduplicate those rows by B. Coverage therefore passes without treating multiple partner tags as independent pauses.

| Metric | Abrupt | Announced |
|---|---:|---:|
| Mean S→N gain per 1,000 | **−0.004672517** | **−0.020303078** |
| Positive current-A slopes | **0/8** | 6/8 |
| Gain omission range | −0.011626730 to −0.000304609 | −0.023305465 to −0.014442014 |

Abrupt-minus-announced = **+0.015630561**, omission range +0.005813196 to +0.023000855. Required: at least +1.0. Shifted-A abrupt gains at lags 23/33/43/53/63 seconds were −0.015426373, −0.015864659, −0.008824131, **+0.010448154**, −0.012171012. Actual abrupt gain did not beat every shift.

The complete per-group scores and all four sensitivity panels are in the result page. No variants were used to alter the plan or verdict. In the planted sensitivity check, doubling the odds gained only about **0.15–0.43 per 1,000**, while reaching +1.0 took roughly **fourfold odds**. The +1.0 gate could therefore miss moderate effects.

## Independent check and implementation correction

A second implementation independently parsed `clall.txt`, reconstructed LC-02's clocks/features, selected states and fitted ridge logistic models without importing either scorer. It caught an initial mask mismatch: the first scorer used `abs(log r) ≤ log 1.02`, whose lower bound is 1/1.02 = .980392, not the frozen .98. That version excluded **736 plan-eligible abrupt opportunities and one abrupt pause**.

The first, off-plan scores remain visible here:

- 79,580 abrupt opportunities, 336 pause-tag rows; gain −0.002750425, contrast +0.017552652;
- shifted gains −0.014853337, −0.016421771, −0.008769159, +0.011906749, −0.012037456;
- all gates failed, verdict failed on these groups.

After correcting only the mask to `.98 ≤ r ≤ 1.02`, the independent implementation and scorer agree on every primary count and score reported above. Independent long-history gains were −0.010142093 abrupt and −0.045517430 announced, also failing support. This verifies arithmetic on the same recordings, not biological replication.
