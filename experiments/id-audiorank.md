# The same calibration sizes remove the same 34 hidden-name errors

Every one of 34 withdrawn errors and 104 lost hits under raw_split is inevitable at the retained negative counts. Every size-matched subset preserves the same 152 original hits and 32 original false names. **Only new issues can depend on which negatives were removed.** Component exclusion adds three correct names versus 2.843 expected and no hidden errors versus 0.244 expected. This small composition advantage comes entirely from omitting 5727. It supplies no evidence of a general rejection mechanism.

## Why size determines withdrawals

Across four one-name masks of #1802, each candidate faces fewer than 59 negatives. With k remaining, the adjusted .10/3 criterion requires at least 29 negatives and zero negative costs at or below the query cost. At a fixed winner and member check, a previously accepted offer already beats every negative. Removing any subset cannot change that ordering. If b of N are at or below the query cost, the exact uniform probability is zero for k below 29 and otherwise C(N−b,k) / C(N,k), conditional on the membership and uniqueness checks passing. This holds for repeated queries sharing the same draw without assuming independence.

| Hidden label | Removed false | Remaining false / uniform | Original hits kept | Hits after split / uniform |
|---|---:|---:|---:|---:|
|5560|34|0 / 0|7|7 / 7.900|
|5561|0|31 / 31|84|84 / 84.914|
|5703|0|0 / 0|13|13 / 13|
|5727|0|1 / 1.244|48|51 / 49.029|

The 34 withdrawals occur on February 1, 3, 7, 17 and March 2 (8, 5, 8, 12 and 1). The extra hits are 5560 clips 173 and 183 on February 1 and 243 on February 3. Each has one blocking negative among 40 and retains 29, giving 11/40 probability per call under uniform thinning. The 0.244 expected new hidden errors split evenly between February 3 and 18. The [summary](id-audiorank-summary.csv) lists every day and mask, including known wrong and withheld calls.

## Separate template changes from negative selection

Each cell first chooses its unique winner and recomputes membership using only its template bank. Negative pools then vary with this decision frozen. Purged means excluding January rows connected to the hidden historical label. Split additionally excludes negatives connected to that winner's templates. Off-diagonal cells are diagnostics. Each entry is hidden errors / correct known names across 137 hidden and 411 known mask trials.

| Templates | Negative pool | Before split | Size veto alone | Split | Uniform from that pool |
|---|---|---:|---:|---:|---:|
| Full | Full |66 / 256|32 / 152|32 / 155|32.244 / 154.843|
| Purged | Full |59 / 266|51 / 189|51 / 192|53.336 / 191.781|
| Full | Purged |27 / 124|1 / 41|1 / 41|1.200 / 41|
| Purged | Purged |20 / 123|1 / 41|1 / 41|1.400 / 41|

Before splitting, changing templates alone reduces false issues by seven and adds ten hits. Purging calibration alone removes 39 false issues at a cost of 132 hits. With both changes, the final split withdraws 19 further errors and 82 hits. With purged calibration and splitting, the complete list of issued names is identical under either template bank. Only two of 12 candidate cells can pass in the final joint setting. Direct thinning of the full negative pool to those final sizes with purged templates gives 1.488 expected errors and 41 hits. No threshold was tuned.

## Verification

This extends audioindependence 6f8401570 and #1802's threshold enumeration with a fixed-cutoff matched-size comparison. Verified every original prediction in all four historical arms. Exact fractions are stored per query. Counts are conditional expectations on reused clips and masks, without independent caller evidence.

[Plan](id-audiorank-plan.md) · [Code](id_audiorank.py) · [Winner cells](id-audiorank-cells.csv) · [Per-query probabilities](id-audiorank-trials.csv)

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiorank.py experiments
git diff --exit-code -- 'experiments/id-audiorank-*.csv'
```
