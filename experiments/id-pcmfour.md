# Four February 2 removals reproduce both February 3 errors

[Plan 9eb7a053c](id-pcmfour-plan.md) · [Focal scores](id-pcmfour-focus.csv) · [Daily totals](id-pcmfour-summary.csv) · [All decisions](id-pcmfour-decisions.csv) · [Minimal subsets](id-pcmfour-minima.csv) · [Check](id-pcmfour-check.txt)

Removing clips 197, 200, 207 and 208 from all historical fits and
references suffices to assign both 5561 queries to 5560. Removing
the other 22 alone produces neither error. Only six of those 22
precede February 3. Across all 32 fits both queries always rank
5560 first and 5561 second. Agreement requires a leader score of at
least .80 and a direct probability for 5561 of at most .50 here.

| Excluded | Earlier clips | 213 score / direct P(5561) | 219 score / direct P(5561) | Hits / enrolled errors / newcomer errors / abstentions on 144 |
|---|---:|---:|---:|---:|
| None |127|.7663 / .0811|.8005 / .5668|31 / 0 / 3 / 110|
| Four |123|.8157 / .0618|.8555 / .3755|36 / 3 / 3 / 102|
| Other 22 |121|.7709 / .0846|.7985 / .4542|31 / 0 / 3 / 110|
| All 26 |117|.8239 / .0600|.8657 / .2517|35 / 2 / 3 / 104|

**213 crosses the score threshold.** On intact history 219 already
passes it, but the direct classifier disagrees. With only the other
22 excluded, 219 has agreement but falls below threshold. The four
alone also cause a reverse error on 228 (5560 to 5561) absent with
all 26 exclusions. Every fit retained all enrolled names.

With intact background three of 16 subsets produce both errors.
Both 5130 clips 207 and 208 plus either 5561 clip 197 or 200 suffice.
With the other 22 excluded, both errors occur in exactly the eight
subsets containing 207. That single 5130 deletion raises both scores
past .80 without changing either direct probability. A third name
can affect the verifier while the finalists stay fixed. These four
deletions were forced only by the component-matched control in
pcmplacebo. The audit cannot identify faulty labels, independent
emitters or a biological effect. A next test could isolate the
verifier weight and feature changes caused by 207 on earlier dates.

## Replay

S07 boat clips joined to S01 catalogue labels. Credit Paradise et al.,
DSWP and Sharma et al. [Sources](../SOURCES.md). Python 3.11.6,
NumPy 2.4.6, scikit-learn 1.7.2. Use #2221 72e6cb5dc, pcmexclusive
b7944d50e, pcmpurge 9255dd66e and #2141 edges, #2215 witnesses and
#2218 shortlist decisions under inputs. Both original and full
exclusion calls match pcmpurge. The separate check reconstructs focal
errors from scores and tests every strict subset for minimality.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -IB experiments/id_pcmfour.py ../inputs ../research-id-runoff/experiments experiments/id-pcmexclusive-clips.csv experiments/id-pcmpurge-decisions.csv
python3 -IB experiments/id_pcmfour_check.py | cmp - experiments/id-pcmfour-check.txt
git diff --exit-code -- 'experiments/id-pcmfour-*.csv'
```
