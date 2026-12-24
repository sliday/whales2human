# The 1+1+3 advantage fails the unit omission check outside J

[Plan 8c09fa2ff](id-pairreplicate-plan.md) · [Code](id_pairreplicate.py) ·
[Name blocks](id-pairreplicate-blocks.csv) · [Support and refusals](id-pairreplicate-support.csv) · [Scores, permutations and omissions](id-pairreplicate-summary.csv)

Shape exceeds duration on five shared test dates. **Removing F
leaves one U date below its permutation expectation under both
weights.** J is excluded before duplicate screening and throughout
the test. Of 320 eligible 1+1+3 calls, 171 have no matching name
in the preceding 365 days and 69 lack another returning test name.
The remaining 80 calls represent six names. A has no returns.

| Unit | Dates | Calls | Shape by day | Expected | Duration by day | Shape by call | Expected | Duration by call |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| F | 4 | 57 | 28.76% | 23.46% | 14.70% | 33.33% | 24.27% | 7.02% |
| U | 1 | 23 | 34.52% | 36.90% | 0% | 21.74% | 26.09% | 0% |
| Combined | 5 | 80 | 29.91% | 26.15% | 11.76% | 30.00% | 24.79% | 5.00% |

Day scores balance names within date. Uniform chance is 26.67%
by day and 27.40% by call. Reassigning whole returning name blocks
within each date reaches the observed shape score in 10/96 cases
by day and 22/96 by call. For shape minus duration the inclusive
tails are 38/96 and 24/96. The duration expectation itself is low
(9.21% by day). Removing February 3, 2005 drops shape by call to
20.83% against 23.96% expected. All date omissions retain a shape
lead over duration. These exact conditional ranks keep later
forecasts fixed even when they use earlier test data as history.

The #2333 gate keeps four correct and five incorrect shape offers,
withholding 71/80. Duration keeps four correct and 20 incorrect.
On the separate 171 missing-name calls, shape still issues seven
wrong names and duration 17. Missing-name counts include empty
and singleton rosters.

## Other rhythms

Only 4D, 5R1, 6I, 7I and 9I also have eligible cells. Each occurs
in just one supported unit. U 5R1 scores 65.08% by day versus
32.79% duration on two familiar dates, with conditional ranks
1/36 for shape and 3/36 for the gap. This exploratory comparison
reuses #2510 material. It cannot extend the primary finding to
another unit. The [S01](../SOURCES.md#s01-dominica-dialogues) catalogue
from Gero and colleagues supplies the unit, type and labels.
No independent physical identity or listener claim follows.

Run `python3 -IB experiments/id_pairreplicate.py ../inputs`.
