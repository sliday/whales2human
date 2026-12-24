# Pulse spacing ranks some paired trains but accepts missing partners

[Plan](id-echoretrieve-plan.md) · [Edges](id-echoretrieve-edges.csv)
· [Decisions](id-echoretrieve-decisions.csv) · [Omissions](id-echoretrieve-results.csv)

**Ranking passed the conditional criterion. Rejection failed.** On
37 one-to-one queries with a measured partner and competition,
nearest pulse spacing recovered 19, versus 10.07 expected under
uniform choice. An abstaining rule made eight calls, all linked.
Removing the linked row caused 14 false calls in those same 37
searches. When the partner had no measured spacing and another
candidate did, the rule accepted 14 of 45 queries.

These are agreements with automatic #1857 links within one encounter.
A train is a fragment. Two different rows might represent one source.
An unlinked choice is an error relative to the table, not a verified
misidentification. Nothing here determines whale size or identity.

## Support before ranking

Keep all 448 links across 91 BLE3/BLE4 recording pairs. On 246
neither side has consensus spacing, 79 have only BLE4, 66 only
BLE3 and 57 both. Of those 57, 48 have a second measured BLE4 row.
No same-day alternatives from another recording were added.

Use each of 408 distinct BLE3 rows once. Count any directly linked
BLE4 row as a reference. Only 307 query rows are one-to-one in both
directions. Missing consensus can reflect disagreement between
estimators or no estimate at all.

| State | Queries | Correct calls | Unlinked calls |
|---|---:|---:|---:|
| No query spacing | 296 | 0 | 0 |
| No measured candidate | 11 | 0 | 0 |
| Measured options, no measured reference | 45 | 0 | 14 |
| Only a measured reference | 9 | 7 | 0 |
| Measured reference with competition | 47 | 10 | 1 |
| Total | 408 | 17 | 15 |

The rule accepts exactly one measured candidate within 0.15 ms,
inclusive. This tolerance is from #1857. In all, 376 searches
abstained, including 49 with multiple candidates in range. One
nearest-distance tie arose in the missing-reference group. Masking
all direct partners left 91 searches with a measured query and a
remaining measured candidate, producing 35 calls (35/408 overall).
This includes the 14 already missing a measured reference. Among
46 originally competitive queries retaining alternatives, 21 issued
unlinked calls after masking.

## One-to-one competitive subset

All candidates come from the partner recording, including rows not
in the link graph. Use only spacing differences, no timing, grade
or train order. Among the 47 competitive queries, 37 connections
have degree one at both ends, with no nearest ties.

| BLE3 date (2019) | Queries | Nearest linked | Uniform expectation | Unique calls | Masked calls |
|---|---:|---:|---:|---:|---:|
| Oct 28 | 1 | 1 | 0.50 | 0 | 1 |
| Oct 30 | 11 | 5 | 3.30 | 1 | 5 |
| Oct 31 | 17 | 9 | 3.62 | 4 | 5 |
| Nov 1 | 4 | 3 | 1.53 | 3 | 1 |
| Nov 2 | 4 | 1 | 1.12 | 0 | 2 |

Weight queries equally within recording pair, then files within date
and dates equally. Nearest wins 57.50% against 34.07%. All date
omissions retain a positive advantage, at least 16.79 percentage
points. Oct 28 has one query. Requiring at least three measured
candidates leaves 30 queries in 19 files over four dates, with
41.15% vs 24.95% balanced and 14/30 vs 6.57 expected unweighted.

Only 8/37 (21.6%) eligible queries received correct unique calls,
below 30%. All eight became rejections after masking. All 14 new
false calls came from the other 29 previously ambiguous queries.
Both masked (37.8%) and naturally missing (31.1%) false call rates
exceeded 10%. The apparent 8/8 agreement does not transfer to
incomplete galleries.

## Replay

Credit @yesetsissenov's [#1857](https://github.com/DenisSergeevitch/whales2human/pull/1857)
and the [UNH and JASCO ADEON archive](https://doi.org/10.25921/0ysj-0c90).
The two recorders were about 89 m apart. The source warns that
off-axis clicks can distort estimates. This check takes the links
as supplied without validating their construction or running any
external code. Obtain four CSVs from commit
`e58f251788759d6118959f4e68bd093876fbbdf1` in the #1857 head.
From a clone containing that commit run

```sh
rev=e58f251788759d6118959f4e68bd093876fbbdf1
mkdir -p ../inputs/pr1857
for file in spacing pairs; do
  git show "$rev:experiments/adeon-spacing/$file.csv" > "../inputs/pr1857/$file.csv"
done
for file in trains files; do
  git show "$rev:experiments/adeon-trains/$file.csv" > "../inputs/pr1857/$file.csv"
done
python3 -IB experiments/id_echoretrieve.py ../inputs/pr1857
```

The standard-library replay verifies all four SHA-256 digests and
checks the first-recorder file and non-echo train joins. Row IDs
reference spacing.csv. Raw summary columns are sums, including
fractional nearest credit and uniform expectation. Balanced columns
are means. Unscorable queries contribute zero in the full ledger.
A separate rational-arithmetic recount confirmed every nearest set
and all 408 original and masked decisions.
