# The 207 autocorrelation profile withdraws errors and correct calls together

[Plan fb9c243f0](id-pcm207signal-plan.md) · [Scores](id-pcm207signal-decisions.csv) · [Date totals](id-pcm207signal-summary.csv) · [Detections](id-pcm207signal-results.txt) · [Changed clips](id-pcm207signal-check.txt)

**Transferring 207's 30 autocorrelation bins alone withdrew both
wrong 5560 calls on 213 and 219 in all five original comparisons.**
Transferring the peak lag alone left both errors. Three of the five
lag exchanges are identical by construction. Clips 204, 207 and 208
all have lag 139 samples. Only 206 differs at 143. For 206 with
22 other exclusions, lag alone changed leader scores from .806/.857
to .803/.853 and bins alone to .752/.742. The .80 agreement rule
was fixed. These checks localize a model change, with little leverage
to assess peak lag more generally.

## Cost across all 47 February 3 queries

Entries count correct / wrong / abstained. Drop removes 207 from
verifier fitting only. Each exchange places 207's indicated features
in the donor's training slot after dropping 207. All query features,
gallery and direct fits retain their background values.

| Other exclusions | Donor | Keep 207 | Drop or lag only | Bins or bins plus lag |
|---|---:|---:|---:|---:|
|22|204|2 / 0 / 45|4 / 2 / 41|3 / 0 / 44|
|22|206|2 / 0 / 45|4 / 2 / 41|2 / 0 / 45|
|22|208|2 / 0 / 45|4 / 2 / 41|3 / 0 / 44|
|25|204|4 / 0 / 43|6 / 2 / 39|5 / 0 / 42|
|25|206|4 / 0 / 43|6 / 2 / 39|3 / 0 / 44|

All five bin transfers also withdrew a correct call on 220.
For 206 they withdrew 216 and, with 25 exclusions, 217 too.
These 47 queries span 28 original components. Removing the only
co-recorded clip 200 from verifier fitting as well in the 22
background reproduced the same changed calls in all three contrasts.
The 25 background already excludes 200. This cannot separate
acoustic source from shared channel or duplicate measurements.

Across the subsequent 57 queries in 53 components on February 7,
17, 18 and March 2, no arm made an agreement error. Drop gave
29 hits and 28 abstentions. Bins gave 29–30 hits. Changes involved
only 307, 315 and 329. Every fold retained support. These dates share
training data and the five exchanges reuse the same queries. There
was no later error available to reproduce the February 3 contrast.

## Limits and replay

Markambiguity has one optimal detection set for 207. No alternative
tied alignment was available. The #2221 model has no spectral inputs.
The split follows markfactor's existing coordinates, extending #2336's
whole-vector diagnostics. Autocorrelation bins and peak lag derive from
the same measurements, and hybrids need not be physically realizable.
An independent recording of the same pulse would help distinguish
channel effects. Catalogue labels on S07 boat crops joined to S01
do not confirm the emitter. Credit Paradise et al., DSWP and Sharma
et al. [Sources](../SOURCES.md).

Python 3.11.6, NumPy 2.4.6 and scikit-learn 1.7.2. Use #2221
72e6cb5dc, pcmexclusive b7944d50e, pcm207 29ab82089 and markambiguity
4db5d7aeb with #2141 edges, #2215 witnesses and #2218 shortlist
decisions in inputs. The script rechecks earlier focal scores to
1e-12. The second script reconstructs decisions from numerical
scores, listing withdrawals (minus) and additions (plus) against drop.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -IB experiments/id_pcm207signal.py ../inputs ../research-id-runoff/experiments experiments/id-pcmexclusive-clips.csv experiments ../research-id-markambiguity/experiments/id-markambiguity-sets.csv | cmp - experiments/id-pcm207signal-results.txt
python3 -IB experiments/id_pcm207signal_check.py | cmp - experiments/id-pcm207signal-check.txt
git diff --exit-code -- 'experiments/id-pcm207signal-*.csv'
```
