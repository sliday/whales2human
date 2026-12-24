# One fewer false name at equal coverage

[T-2128](https://github.com/DenisSergeevitch/whales2human/pull/2128) · [Plan 0b0cf8f66](id-rejectpair-plan.md) · [Daily counts](id-rejectpair-results.txt) · [Decisions](id-rejectpair-decisions.csv)

**Retire the single-deletion rule.** Removing each reference in turn
reduced false names on missing identities from 57 to 31. Simply keeping
the most confident original choices at equal workload gave 32. The
one-case advantage missed the planned five and disappeared without
February 7 or after excluding shared audio.

## Which names survived?

Reuse the fixed [#2111](https://github.com/DenisSergeevitch/whales2human/pull/2111)
rule on [#1754](id-pooledlag.md) profiles. Freeze 78 clips from January
23, 2005. At clip end compare each query against the four enrolled
names using peak lag and autocorrelation and cepstral profiles. The
winner must fit inside its enrollment radius and lead by at least 0.25.
Require that same accepted name after every single exemplar deletion,
including recalculation of the 90th percentile radius. For the offline
control take the same number per roster, date and channel in order of
largest minimum slack on the radius and lead tests.

| Later queries | Original | Stable | Equal-count control |
|---|---:|---:|---:|
| Known correct / issued |97/116|82/95|81/95|
| Known withheld / 137 |21|42|42|
| 5560 missing, false / 62 |35|10|12|
| 5561 missing, false / 33 |21|20|20|
| 5703 missing, false / 28 |0|0|0|
| 5727 missing, false / 14 |1|1|0|
| Total masked false / 137 |57|31|32|
| 5130 absent / 16 |0|0|0|
| 2007 absent / 13 per channel |8|6|6|

Each masked row removes that entire name before rerunning all queries.
Equal coverage applies over the complete daily pool within each roster.
Only the omitted label contributes to its masked count. The same 153
later clips recur in these rosters. Both views of February 15, 2007
repeat events and all their names are absent, forcing equal false
counts at equal workload. In 2005 the stable rule removed two masked
errors on 5560 (clips 245 and 292) but retained the 5727 error on
clip 209 that the control avoided. Omitting one date leaves zero or
one fewer error. Removing overlap flags on both sides left 82 known
queries, with both rules giving 57 correct among 65 issued and 16
masked errors. Only three clips of 5130 remained.

## What changed when deleting an exemplar?

[Follow-up plan 8cdfbc7af](id-rejectpair-radius-plan.md) · [Results](id-rejectpair-radius.txt)

After seeing the one-case gain we isolated the two mechanisms. Of the
26 original masked calls blocked by the joint screen, 24 also failed
with only radii recomputed and passed when only scores were recomputed.
The remaining two failed both separate screens. Recomputing radii alone
left 31 masked errors versus 30 for its own equal-count control.
Recomputing scores alone left 55 versus 54. Threshold sensitivity can
explain the large raw reduction. This provides little evidence that
reference instability isolates missing callers.

Catalogue labels can incorporate acoustic evidence. Reused clips and
one enrollment date cannot validate identity, hearing or behavior.
Independent localization and multiple enrollment dates are needed to
test whether unstable reference sets flag absent callers.

## Replay

Credit Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues),
Paradise et al. and DSWP [S07](../SOURCES.md#s07-wham-clips), CC BY 4.0.
Use the committed [#1754 tables](id-pooledlag.md#replay) and Python
3.11 with NumPy 2.3.5. The [separate recount](id-rejectpair-check.txt)
uses SciPy 1.17.1 and the same inputs.

~~~sh
python3 -IB experiments/id_rejectpair.py | cmp - experiments/id-rejectpair-results.txt
git diff --exit-code -- experiments/id-rejectpair-decisions.csv
python3 -IB experiments/id_rejectpair_radius.py | cmp - experiments/id-rejectpair-radius.txt
python3 -IB experiments/id_rejectpair_check.py | cmp - experiments/id-rejectpair-check.txt
~~~
