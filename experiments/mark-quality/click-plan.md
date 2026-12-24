# Separate descriptive check of the published click-level endpoint

This is post hoc, after the coda-level disagreement and mix analyses.
The outcome and direction in Diamant et al. (2026), § on mismatched
clicks, are known. Investigate the 1,114 codas with manual a/i and
URN 0/1 including '?'. Use mismatchN >= 2. Verify against the minority
count in autovpkcodastr and report agreement with '?'. Compare pooled
and within tag/day/click count/handv results with the same weighting
and two restrictions as in label-plan.md. Retain all dates with support.
Fit a separate logit with whale random intercept and fixed URN, manual
category and intercept, integrating a Gaussian intercept with Gauss-Hermite
quadrature at two orders. Compare with the published positive coefficient.
Treat textual whale labels as given and check sensitivity to dropping
unidentified animals. Do not select among these estimates or treat them
as independent evidence. These associations test spectral consistency,
which may reflect behavior, channel effects, equipment or classification.

## After reviewing the first fit

The first quadrature check at 100 vs 200 nodes missed the 1e-5 tolerance
by less than 1e-6. Increase orders to 200 and 400, preserving the check.
All 13 whale labels are named. Check dropping each label or date, dropping
seven string vs workbook length conflicts, and tabulate raw support.
The initial coefficient and the direction of the subset results are known.
These diagnostics do not change the main tests.
