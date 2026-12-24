# A shared winner can rank a member higher even when both names are wrong

The [planned split](id-audiofalsewinner-plan.md) reproduces audioabsent's
88.32% member-above-outsider score on 5,515 common-winner comparisons.
Both later queries choose the **same earlier clip** from the same
two alternatives. In 5,191 comparisons the member's winning label
matches the catalogue. In 324 both predictions are wrong. The latter
still give 80.61% member preference. This ranking can reflect membership
or recording differences without reliable identification.

| Member prediction | Comparisons | Profile | Level | Gap | Maximum disjoint | Profile hits across maximum sets |
|---|---:|---:|---:|---:|---:|---:|
| Correct |5,191|91.21%|38.84%|56.39%|13|6–13|
| Wrong |324|80.61%|38.11%|19.20%|6|1–5|
| Correct, unmixed |36|86.00%|20.00%|66.67%|2|1–2|
| Wrong, unmixed |0| | | |0| |

Rates weight exact reference pairs equally per query date, then
dates equally. The last column bounds **raw** hits among globally
PCM-disjoint maximum sets. These extremes deliberately use outcomes,
so they describe sensitivity. At most four, three and two query dates
respectively can contribute simultaneously without component reuse.
There were no tied winners. Different winners account for 1,825 of
7,340 comparisons, including 12 of 48 in the nested unmixed panel.

## Where the sign changes

| Query date, 2005 | Correct, count | Profile | Wrong, count | Profile |
|---|---:|---:|---:|---:|
| Feb 1 |1,511|100%|20|96.00%|
| Feb 2 |476|85.92%|282|62.15%|
| Feb 3 |3,187|78.93%|21|64.29%|
| Feb 7 |17|100%|1|100%|

For correct members the profile beats both alternatives and half
after every single date and label omission. The smallest profile
score is 64.54% without 5560, versus 62.41% for the gap. Winner
subgroups vary. For 5560 the profile gives 96.10%, for 5561 only
63.53% against a gap score of 67.54%. The other winning labels
5130 and 5727 each have only one query date.

For wrong members, dropping January 23 from every role reverses
the ranking to 36.68% versus 92.86% for level on two dates.
Removing 5561 empties this stratum. With winner 5560 alone,
235 comparisons give 51.07%. The unmixed correct stratum falls
to 47.50% without January 23 or without 5727, leaving just one
query day. Its first date contributes one member and one outsider.

The broad correct stratum thus survives single omissions, yet
a maximum disjoint selection can fall below half. Conditioning
on correct membership uses evaluation labels. The two strata
also have different reference and date support. No deployable
threshold, verified acoustic identity or independent validation
follows. New unmixed reference dates with both kinds of predictions
would distinguish a correct-match advantage from general membership.

## Replay

[Code](id_audiofalsewinner.py) · [Counts, rates, bounds and exclusions](id-audiofalsewinner-summary.csv)

Use the fixed audioabsent d9db9feeb comparisons, #2534 components
and #1754 profiles derived from the Dominica Sperm Whale Project
data via Paradise et al. [S07](../SOURCES.md#s07-wham-clips) and
Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues).
The script checks file digests, reproduces the cosine maxima and gaps,
and verifies shared winners using unit-vector Euclidean distances.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiofalsewinner.py ../inputs experiments/id-audioabsent-comparisons.csv
```
