# Changing the final classifier accounts for most lost label matches

[Plan](id-markhybrid-plan.md) · [Decisions](id-markhybrid-decisions.csv) · [Strata and exclusions](id-markhybrid-summary.csv)

Markfit removed 64 S07 clips with several optimal peak alignments from earlier history. This crossed replay independently switches the verifier and gallery (first letter) and the direct two-label classifier (second letter). O uses original history, U uses only unique earlier alignments. The same 449 query features and chronological masks enter every cell. Each original agreement gate requires a first-stage score of at least .80 and a matching direct choice.

| Natural schedule | Enrolled outside pair | Enrolled wrong inside | Direct hits | Gate hits | Gate errors | Gate refusals |
|---|---:|---:|---:|---:|---:|---:|
| OO | 15 | 25 | 92 | 31 | 3 | 110 |
| OU | 15 | 47 | 70 | 30 | 6 | 108 |
| UO | 20 | 21 | 91 | 30 | 2 | 112 |
| UU | 20 | 39 | 73 | 30 | 4 | 110 |

Of 144 natural requests, 132 were enrolled and 12 were new 5130 on 1 February. Every direct model answered all requests, so all 12 newcomers received false assignments. Changing only direct training lost 22 net hits at the original shortlist and 18 at the filtered shortlist. Changing the shortlist lost one at original direct training and gained three at filtered training. Among 122 unchanged pairs, hits fell from 80 to 62. The 22 changed pairs went from 12 to 11. The stricter gate never made a correct 5560 call in any cell.

| Natural hits | OO | OU | UO | UU |
|---|---:|---:|---:|---:|
| 5560 | 40 | 19 | 38 | 20 |
| 5561 | 19 | 18 | 20 | 20 |
| 5703 | 27 | 27 | 27 | 27 |
| 5727 | 6 | 6 | 6 | 6 |
| 5130 | 0 | 0 | 0 | 0 |
| Feb 1 | 14 | 1 | 12 | 1 |
| Feb 2 | 2 | 1 | 2 | 1 |
| Feb 3 | 30 | 24 | 30 | 26 |
| Feb 7 | 10 | 8 | 10 | 8 |
| Feb 17 | 7 | 7 | 8 | 8 |
| Feb 18 | 28 | 28 | 28 | 28 |
| Mar 2 | 1 | 1 | 1 | 1 |

Dropping 5560 yields 52, 51, 53 and 53. Omitting Feb 1 leaves 78, 69, 79 and 72. These exclusions remove evaluation rows only. A single ID drives the apparent stage dependence.

| Masked schedule | Direct hits | Gate hits | Wrong enrolled | False newcomer | False hidden | Refusals |
|---|---:|---:|---:|---:|---:|---:|
| OO | 124 | 38 | 0 | 3 | 13 | 251 |
| OU | 116 | 38 | 0 | 1 | 13 | 253 |
| UO | 125 | 37 | 2 | 4 | 14 | 248 |
| UU | 118 | 37 | 2 | 6 | 15 | 245 |

Error and refusal columns refer to the gate. Of 305 repeated mask requests, 161 are enrolled, 132 hidden and 12 naturally absent. Each shortlist misses 15 enrolled. This retrospective decomposition localizes sensitivity in direct training. It cannot separate training volume from composition, resolve the correct detection sets or verify caller identity. A matched random removal control could test volume sensitivity.

## Replay

Use this checkout with [#2221](https://github.com/alitsvin/whales2human/tree/72e6cb5dc720b636fbfd242a615eecc3fb029f7b) at ../research-id-runoff and its input directory D at ../inputs.

Follow [markfit](id-markfit.md) for environment and inputs. Use runoff 72e6cb5dc, markambiguity b5058e110 and markfit's frozen decisions. Both diagonal cells are checked against the previous fit.

```
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python -IB experiments/id_markhybrid.py ../inputs ../research-id-runoff/experiments experiments/id-markambiguity-sets.csv experiments/id-markfit-decisions.csv
git diff --exit-code -- 'experiments/id-markhybrid-*.csv'
```
