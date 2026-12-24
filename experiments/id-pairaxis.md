# Two related pairs share a direction test on one date pair

[Plan f8a68745a](id-pairaxis-plan.md) · [Code](id_pairaxis.py) · [Projections](id-pairaxis-transfer.csv) · [Day differences](id-pairaxis-directions.csv) · [Costs](id-pairaxis-costs.csv) · [Cells](id-pairaxis-cells.csv) · [Summary](id-pairaxis-summary.csv)

**No transfer test has disjoint IDs.** Only 5562/6058 has earlier shared dates to supply a direction. The two recipients share one donor ID each and the same reference and target dates, 1 and 11 February 2010. Both also reuse 6035. This is limited evidence of alignment, with no independent replication.

| Recipient | Donor projection | Full shape | Duration | Cosine to donor, early / late |
|---|---:|---:|---:|---:|
|5562/6035|88.04%|84.78%|25.36%|0.962 / 0.947|
|6035/6058|76.56%|74.48%|31.25%|0.013 / 0.643|

Average the donor's daily differences of mean interval shares on 24 February 2008 and 24 January 2010, then normalize. The four coefficients are −0.213, +0.718, +0.143 and −0.647. Project both recipient reference means and all pairs of single later calls onto this fixed direction. The smaller total squared distance wins. The second recipient's reference contrast is nearly perpendicular to the donor, making its assignment sensitive to a small sign change. Direction reversal leaves both decisions unchanged.

## Four prespecified interval checks

The full eight cells score 94.02% with equal later dates. Six cells reuse 5562/6058. Scores below use each gap divided by total duration from the gaps. Removal renormalizes the three remaining intervals per call before averaging.

| Interval | Alone | Removed | Alone without 5562/6058 pair | Removed without pair |
|---|---:|---:|---:|---:|
|1|45.51%|93.10%|70.11%|66.50%|
|2|93.20%|73.02%|76.61%|76.28%|
|3|67.54%|93.86%|57.29%|78.91%|
|4|82.01%|92.06%|69.96%|76.66%|

For each interval, mean swapped cost minus matched cost equals twice the product of the two dates' signed mean differences. In ascending ID order interval 2 has a positive difference every time and contributes most in seven cells. Interval 1 contributes most for 6035/6058, where removing it leaves 45.31%. The mean-difference cosines across dates span 0.609–0.983. Shares sum to one, so contributions depend on the other intervals. These checks do not select a classifier.

The [published DFA summary](../discoveries/published.md) reports 73–83% individual assignment within unit for 5R1. [#1360](../theories/failed/duration-shape.md) obtains 65.45% shape accuracy using both directions of the same two dates for 6035 and 6058 on S01, classifying each call separately. Here the joint assignment supplies one call per known name and uses only forward dates on [S24G](../SOURCES.md#s24g-identity-cues). These rates cannot be directly compared. The selected unit and type were known from contextpairs and contextperm. Shared calls and catalogue labels preclude claims of independent identification.

Run with the included contextpairs a697c1e91 from repository root.

```sh
python3 -IB experiments/id_pairaxis.py ../inputs experiments/id_contextpairs.py
git diff --exit-code -- 'experiments/id-pairaxis-*.csv'
```
