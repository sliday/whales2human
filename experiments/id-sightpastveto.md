# Prior photos preserve more hits than uniform veto but fail on open names by date

Across 2,676 named S01 calls on 56 dates, checking an existing #2333 offer against the previous unit photo list beats size-matched uniform veto on both planned measures. This is a narrow comparison. Against unrestricted #2333 it costs 48 hits to prevent 132 wrong offers. Against requiring two survivors it recovers 29 hits at the cost of 48 errors, including 43 open errors.

| Rule | Hits | Wrong | Mean daily hits / calls | Mean daily wrong / calls | Open errors | Mean daily open errors / open calls |
|---|---:|---:|---:|---:|---:|---:|
| Full |164|247|7.46%|6.04%|180|9.00%|
| Prior veto |116|115|4.61%|3.40%|74|7.29%|
| Uniform veto |100.02|148.22|4.15%|3.92%|103.13|6.64%|
| Prior, ≥2 survivors |87|67|3.53%|2.23%|31|5.38%|
| Uniform, ≥2 survivors |78.77|64.30|3.38%|2.17%|29.80|4.91%|

Dropping each evaluation date with history fixed leaves 10.15–21.98 extra hits and 0.22–34.88 fewer errors versus uniform veto. Equal-date differences are +0.32 to +0.68 percentage points for hits and −0.71 to −0.07 for errors. Unit F supplies 12.90 of 15.98 excess hits.

For 1,066 open calls on 39 dates the historical gallery lacks the recorded name. Every offer is wrong. On March 2, 2015, unit A contributes 138 full errors, 36 veto errors and 69 expected uniform errors. Without that date the veto makes 38 open errors versus 34.13 expected and only 0.22 fewer errors overall than uniform veto. The excess daily open error rate remains positive after any single date omission (+0.23 to +1.11 points). No reliable protection for new names follows from the aggregate advantage.

## Where the losses arise

* On 295 calls without a prior unit photo date even full issued nothing. Overall, 733 calls had fewer than two historical candidates. Among the remaining 1,943 calls, 64 empty intersections remove 25 hits and four errors. On 740 singleton intersections the veto takes 50 hits and 172 errors to 29 and 48. With multiple survivors the two photo rules coincide, taking 89 and 71 to 87 and 67.
* The prior list misses 340 of 1,610 available true templates. These calls account for all 48 lost hits and still receive 11 wrong offers. The other 1,270 known calls keep all 116 hits and lose 22 of 52 errors.
* At one day (1,028 calls) hits/errors move from 82/195 to 57/82. At 2–7 days (767) they move from 69/31 to 46/19, at 8–30 days (456) from 11/17 to 11/12. Beyond 30 days (130 calls on four dates, all crossing calendar years), two hits remain and errors fall from four to two versus 2.5 expected. Lag and composition vary together.

## Scope and verification

Follow the [frozen plan](id-sightpastveto-plan.md). Select dates using only prior unambiguous unit membership and earlier Pix records. No current identity enters prediction. Apply the photo check only to an existing offer. By triangle inequality a point inside a strict half-rival ball is closer to its center than to every competitor. Filtering with unchanged radii and at least two survivors therefore equals this veto. The script checks this identity on observed and all size-matched subsets, and checks uniform survival k/m. It reproduced all 274 daily panel/method rows of sightprior 4c432dcbf for full and prior fixed counts (queries, hits and errors).

This replay assumes prompt historical ID release, supplied unit and type and a complete day for duplicate screening. The records lack ID release times. Photo and catalogue labels may share evidence. Repeated calls and shared encounters preclude independent trial claims. This tests historical selection only, without confirming source or live availability.

Run from the worktree with existing inputs

```sh
python3 -IB experiments/id_sightpastveto.py ../inputs | diff - experiments/id-sightpastveto.txt
git diff --exit-code -- experiments/id-sightpastveto-*.csv
```

[Code](id_sightpastveto.py) · [Prior date audit including unresolved queries](id-sightpastveto-dates.csv) · [Named counts and daily means](id-sightpastveto-summary.csv) · [Omission ranges](id-sightpastveto.txt). The lost column always refers to the observed previous-photo intersection.
