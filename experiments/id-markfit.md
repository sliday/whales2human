# Removing ambiguous historical detections costs 19 reranked matches

[Plan](id-markfit-plan.md) · [Decisions](id-markfit-decisions.csv) · [History](id-markfit-history.csv) · [Date, ID and omission checks](id-markfit-summary.csv)

Using the same S07 mono catalogue queries as #2221, remove 64/231 clips with several distinct optimal detection sets from all earlier training and reference pools after applying the original PCM component exclusions. Freeze the original features for every query. This tests history selection, unlike changes to test windows or bilateral PCM isolation. A unique detection set can still be wrong.

| Natural schedule | Queries | Correct top one | Correct reranked | .80 correct / errors | .80 plus agreement correct / errors |
|---|---:|---:|---:|---:|---:|
| Original | 144 | 73 | 92 | 32 / 11 | 31 / 3 |
| Filtered history | 144 | 76 | 73 | 33 / 8 | 30 / 4 |
| Original, unique queries | 111 | 57 | 71 | 31 / 11 | 30 / 3 |
| Filtered, unique queries | 111 | 60 | 60 | 32 / 8 | 29 / 4 |

There are 132 originally enrolled queries, 99 in the unique subset. No fold lost support or an enrolled query label. All 12 natural newcomers are 5130 on 1 February 2005 and survive the unique-query screen. Both unrestricted methods must assign them a wrong name. All natural agreement errors involve those newcomers. The agreement gate withheld 110/144 both times.

The reranker lost 23 hits and gained four. On 5560 it went from 40/62 to 20/62. Without that ID the net change reverses from −19 to +1. On 1 February the 5560 reference count drops from 22 to four on the same single prior date. That day's total reranked hits drop from 14 to one. Omitting that evaluation date still leaves a net loss of six. In contrast 5703 keeps 21/22 references across two dates before 18 February and all 27 hits. Filtering changes gallery composition, sample count and fitted coefficients together. This cannot tell whether the retained centers are more accurate.

Across 305 dependent masked decisions (161 enrolled, 132 hidden and 12 naturally absent), agreement hits went from 38 to 37, errors from 16 to 23 and abstentions from 251 to 245. The filtered errors comprise two enrolled, 15 hidden and six naturally absent. In 5560 omissions alone, hidden false offers increase from two to seven among 62. In 5703 omissions all 28 requests still receive no offer. These masks reuse observations and do not simulate independent encounters. A useful next comparison holds the top two labels fixed when changing only the direct classifier.

## Replay

Use this checkout with [#2221](https://github.com/alitsvin/whales2human/tree/72e6cb5dc720b636fbfd242a615eecc3fb029f7b) at ../research-id-runoff and its input directory D at ../inputs.

Use [#2221 at 72e6cb5dc](https://github.com/alitsvin/whales2human/tree/72e6cb5dc720b636fbfd242a615eecc3fb029f7b) with its id-runoffmask.md inputs and environment. Copy its id-runoffmask-decisions.csv to D alongside the other hash-checked inputs. Use markambiguity at b5058e110ffde82155a208275bdce4dc98db8bb9. The original 449 decisions are verified before filtering. Paths below assume separate checkouts.

```
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python -IB experiments/id_markfit.py ../inputs ../research-id-runoff/experiments experiments/id-markambiguity-sets.csv
git diff --exit-code -- 'experiments/id-markfit-*.csv'
```
