# The latest unit photos trail photo frequency with equal day weights

[Plan 834d85827](id-sightcalendar-plan.md) · [Code](id_sightcalendar.py) · [Candidate lists](id-sightcalendar-lists.csv) · [Calls by cell](id-sightcalendar-cells.csv) · [Counts and day rates](id-sightcalendar-summary.csv) · [Date omissions](id-sightcalendar-omissions.csv)

**The planned advantage fails.** On 2,676 named S01 queries over
56 dates, the latest prior unit photo list trails ranking by earlier
photo days by 1.64 percentage points. The difference stays negative
after each test-date omission (−2.58 to −0.22 points). It leads
same-type recency by 3.23 points (+1.47 to +4.80 on omission).
These rates count hits per query including empty rosters.

| Selection at identical size | Equal-day hits | Forced hits | Known template lost | #2333 right / wrong |
|---|---:|---:|---:|---:|
| Last earlier unit photo date | 39.37% | 856 | 340 | 87 / 67 |
| Most prior photo days | 41.01% | 843 | 418 | 86 / 65 |
| Latest eligible call of same type | 36.14% | 860.50 | 381.67 | 78.33 / 62.33 |
| Latest eligible call of any type | 37.81% | 911.42 | 332.92 | 78.67 / 63 |

The ranking reverses under call weights. For 1,008 singleton queries
the four rules give 365, 379, 491 and 511.5 forced hits. For 1,139
competitive queries they give 491, 464, 369.5 and 399.92. All
529 empty lists withhold. The original full-gallery radius requires
two survivors. On 1,066 open queries lacking a template the gate
makes 31, 31, 30.67 and 30 wrong offers respectively.

## How often could the ranking matter?

Only 1,360 calls have a nonempty strict subset of the full roster.
Here the latest photos yield 50.97% by date vs 56.94% by frequency.
Across the whole panel frequency selects the identical roster on
1,881 calls, with a different set on 795 calls over 13 dates.
Same-type recency necessarily agrees on 1,644, can agree on 412
and cannot agree on 620. Uniform tie averaging gives 1,837.67
expected identical lists. The any-type equivalents are 1,605,
749 and 322 with 1,904.58 expected matches.

Every method inherits list size from the previous unit photo day.
This comparison isolates composition conditional on that size.
The recency baselines still require photo information for size.
Count distinct earlier positive non-M [S1663B](../SOURCES.md#s1663b-dominica-photographs)
dates per candidate, regardless of earlier acoustic enrollment.
Average over exact cutoff ties. All acoustic templates use strictly
earlier days of [S01](../SOURCES.md#s01-dominica-dialogues) in the
supplied unit/type/count. Prior identifications may have been
informed by photos. Earlier labels are assumed available promptly.
These reused Gero and Konrad catalogue data cannot certify a
prospective identification method.

Run `python3 -IB experiments/id_sightcalendar.py ../inputs`.
