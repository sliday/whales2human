# A two-finalist verifier loses four hits on shared support

[Plan](id-marklocal-plan.md) · [Training support](id-marklocal-folds.csv) · [Decisions](id-marklocal-decisions.csv) · [Strata and omissions](id-marklocal-summary.csv)

Freeze #2221 finalists and purges. Train a cross-date same-label verifier solely on the two finalists with the original component, class and name-pair weights. Compare their date-averaged gallery scores. Require two earlier dates for each finalist. This ensures both labels contribute positive pairs. The direct control uses the same two names to classify individual clips. Unlike #2211, scores from different fits never compete. Other names still influence the upstream shortlist and removal of shared components.

## Chronological outcomes

On 106 supported requests, direct reranking hit 76 and the pair verifier 72. Thirteen targets were outside the pair. All seven losses and three recoveries came from the 60 supported comparisons of 5560 against 5561. Their hits fall from 43 to 39. By true label 5560 goes from 26 to 24 and 5561 from 17 to 15. No single evaluation-date omission reverses the loss.

| 2005 date | Supported / all | Direct hits on support | Local hits |
|---|---:|---:|---:|
| Feb 1 | 0 / 29 | — | — |
| Feb 2 | 2 / 11 | 0 | 0 |
| Feb 3 | 47 / 47 | 30 | 29 |
| Feb 7 | 12 / 12 | 10 | 8 |
| Feb 17 | 16 / 16 | 7 | 6 |
| Feb 18 | 28 / 28 | 28 | 28 |
| Mar 2 | 1 / 1 | 1 | 1 |

The other 38 requests lack training support. They include 16 original direct hits and **all 12 natural newcomers**, 5130 on 1 February. No supported natural test of newcomer rejection exists. Under the original .80 leader threshold, requiring direct agreement yielded 31 hits and zero errors on support. Local agreement gave 32 hits and one error. Applying .80 directly to the new verifier produced 32 hits and seven errors.

## Repeated masks

Support covers 266 of 305 masked requests, with 154 enrolled and 112 hidden. The 39 unsupported requests include 20 hidden, 12 naturally absent and seven enrolled. The original direct classifier hit 122 on support versus 118 for the local verifier. Both agreement gates preserved 38 hits and incorrectly assigned 13 hidden labels. Local agreement also admitted one wrong enrolled label. Ten hidden errors under local confirmation occurred on 3 February, one on 2 February and two on 17 February. Using .80 on local scores alone admitted 43 hidden errors, ten wrong enrolled names and 66 hits. These reused masks do not substitute for new callers.

The planned benefit fails. The unresolved limitation is the first return of names represented on one day, exactly where the method withholds. No threshold was calibrated on these results.

## Replay

Follow [the pinned #2221 replay](https://github.com/alitsvin/whales2human/blob/72e6cb5dc720b636fbfd242a615eecc3fb029f7b/experiments/id-runoffmask.md) inputs and environment. Copy its id-runoffmask-decisions.csv under ../inputs. Verify all 449 original outcomes. The all and unsupported rows retain original direct decisions for coverage accounting. Dated and ID strata restrict both methods to supported cases.

```
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python -IB experiments/id_marklocal.py ../inputs ../research-id-runoff/experiments
git diff --exit-code -- 'experiments/id-marklocal-*.csv'
```
