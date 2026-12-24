# Agreement leaves most offers unresolved

[Plan](id-splitagreement-plan.md) · [Weights](id-splitagreement-weights.csv) · [Dates and omissions](id-splitagreement-summary.csv)

The planned advantage failed on every panel. Remote agreement
reduced confirmed errors versus lag, yet almost all of the reduction
reappeared as incomplete cases. Dropping July 9, 2022 or CETI23-222
reversed the small lead on exact splits. S04 log RMS alone kept one
more exact split and one fewer confirmed error. S07 had one confirmed
exact agreement among 16 offers.

| Panel | Rule | Offers | Exact 2+2 | Wrong 2+2 | 4+0 splits | Incomplete |
|---|---|---:|---:|---:|---:|---:|
| Remote | agreement | 130 | 11 | 0 | 4 | 115 |
| Remote | lag | 130 | 10.67 | 0 | 23.75 | 95.58 |
| Remote | log RMS | 130 | 6 | 1 | 5 | 118 |
| S04 | agreement | 109 | 7 | 0 | 3 | 99 |
| S04 | lag | 109 | 4.16 | 0 | 20.65 | 84.20 |
| S04 | log RMS | 109 | 8 | 0 | 2 | 99 |
| S07 | agreement | 16 | 1 | 0 | 0 | 15 |
| S07 | lag | 16 | 2 | 0 | 0 | 14 |
| S07 | log RMS | 16 | 1 | 0 | 0 | 15 |

No matched rule retained 3+1 or other clean non-balanced offers.
The full grids contained 45, 15 and 6 balanced cases respectively.
Both methods issued different partitions on 39, 41 and 5 seconds.
The additional 2 Remote cases without features were unavailable.
The summary includes unrestricted offers under all_lag and all_log_rms.

Compare each method's highest gains at agreement's volume in each
file, or date for S07. Fractions average all tied boundary choices.
The same input samples drive both features. Files, dates and panels
have been examined before. Incomplete cases lack four clean matches,
so their errors cannot be counted. Remote and S04 evaluate worksheet
rows and S07 evaluates catalogue labels. Neither verifies source count
or identity. Date groups include filename proxies on Remote.

## Reproduce

Use Python 3.11 standard library with the #2302 decision tables.
Both tables are included in this checkout.
Set A and B to the respective paths below. Both contents are SHA256
checked. The second script independently recomputes probabilities
of inclusion by counting strictly higher and tied stored scores in
all 69 blocks. All 7,671 seconds agreed.

```sh
A=experiments/id-namesupport-decisions.csv
B=experiments/id-rowquartets-decisions.csv
python -IB experiments/id_splitagreement.py "$A" "$B"
python -IB experiments/id_splitagreement_check.py "$A" "$B"
```
