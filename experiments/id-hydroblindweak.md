# Blind search recovered 29 weak timing links in May and none in June

Post hoc [plan](id-hydroblindweak-plan.md) · [Code](id_hydroblindweak.py) · [New peaks](id-hydroblindweak-pools.csv) · [Frozen proposals](id-hydroblindweak-proposals.csv) · [Evaluation](id-hydroblindweak-decisions.csv) · [Files and omissions](id-hydroblindweak-summary.csv)

**Cross-date transfer failed.** [Hydroweak](id-hydroweak.md)
found elevated correlations at supplied times on both dates.
Without that hint, 29 of 334 May requests agreed with the
fixed timing reference. None of 143 June requests did.
June's first bottleneck was detection. Only seven queries had
any candidate at the reference time.

## Separate detection from ranking

Keep all 638 first-device queries before looking at timing or
threshold status. Lower the second detector from eight to four
MAD-based sigmas, excluding peaks within 50 ms of any original
detection. Search every remaining candidate in seconds 22–53
of the corresponding file. Rank by the largest absolute Pearson
correlation over 289 short alignments per peak. For scoring use
the detected peak center, without applying the maximizing shift.
The table reports only the original below-threshold queries.

| Date and UTC time | Queries | New B peaks | Available within 3 ms | Top one | Distinct winners | Most uses of one peak |
|---|---:|---:|---:|---:|---:|---:|
| May 12 09:28 |106|166|33|7|35|31|
| May 12 09:32 |111|145|25|1|28|24|
| May 12 09:57 |36|142|19|6|17|6|
| May 12 10:05 |81|165|38|15|38|8|
| June 13 12:58 |41|106|2|0|24|5|
| June 13 13:04 |102|118|5|0|38|34|

When a candidate was available, the method found it on 29/115
May queries and 0/7 June queries. The 29 agreements involved
29 distinct winning peaks. With no refusal gate the other
305 May and 143 June choices lacked timing support. These are
automatic acoustic comparisons, without source labels.

## Shifted references and pool size

Require the shifted position also to be below the old threshold.
Every query had at least two eligible shifts among ±250 and
±500 ms. Average eligible controls per query, then queries per
file and files per date. Uniform expectation is the chance of
choosing the linked peak from the observed pool, zero if absent.

| Date | Available | Shifted availability | Top one | Shifted top one | Uniform |
|---|---:|---:|---:|---:|---:|
| May |38.34%|2.21%|10.67%|0%|0.25%|
| June |4.89%|2.06%|0%|0%|0.044%|

Using all four shifts also gave zero top-one agreements.
Weighting by query instead gives 8.68% for May versus a uniform
expectation of 0.735 total hits. June's uniform expectation
was 0.061 hits. Dropping one file at a time kept May's equal-file
rate between 8.06% and 13.93% and June's at zero. Shared gear,
same-session files and repeated target selections limit inference.
A timing match alone cannot establish what generated a peak.

## Replay

Use [hydroweak](id-hydroweak.md) inputs, versions and temporary
directory. Jankauskaite et al., [HydroMoth data](https://doi.org/10.5281/zenodo.17282717),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

```bash
python3 -IB experiments/id_hydroblindweak.py ../inputs/externalpanel/wav \
  "$tmp/hashes.txt" "$tmp/trace.csv"
git diff --exit-code -- experiments/id-hydroblindweak-*.csv
```

All proposals are saved before the timing trace is opened.
Rolling moments independently checked the winning correlation
in each query. A recount from the candidate lists and fixed
offsets reproduced all availability and agreement flags, and a
second run produced byte-identical tables.
