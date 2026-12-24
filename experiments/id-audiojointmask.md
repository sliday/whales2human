# Two simultaneously observed omissions leave one test date

**No across-date transfer check is possible.** Of seven masks
with both names observed across five chronological dates, only
three have an enrolled comparison clip. All three are on February
3, 2005. January 26 and February 7, 17 and 18 each have only
two labels. Removing both leaves zero known calls even though
at least two historical candidate names remain.

## Within February 3

AUC ranks an enrolled call above a hidden one within the same
mask. Ties count half. Both scores use the same predicted name.
The three masks receive equal weight.

| History and input | Probability | Nearest | Correct vs errors, probability | Correct vs errors, nearest |
|---|---:|---:|---:|---:|
| Original full |.700|.695|.727|.723|
| Original profile |.634|.669|.683|.707|
| Purged full |.631|.687|.641|.715|
| Purged profile |.491|.687|.533|.725|

The 1,192 comparisons reuse 47 clips. In the original full model
the [#2140](https://github.com/DenisSergeevitch/whales2human/blob/3c95d32a1cd19770620b0fa71f4299122e16a9b0/experiments/id-datecells.md) mask 5560/5561 gives 1.000 nearest
versus .978 probability, but every comparison uses one of just
two known 5727 clips against 45 hidden. Removing 5560/5727 yields
.485 versus .536 on 22 × 25 comparisons. Removing 5561/5727 gives
.600 versus .585 on 23 × 24. The fixed 5560/5561 mask on February
17 has no known comparator.

Omitting February 3 or any one of 5560, 5561 and 5727 removes every
strict comparison, whether dropping test calls or refitting after
excluding a name. The other four dates have no effect when omitted
from evaluation. Excluding 5130 or 5703 from training leaves two
candidates and changes the full original advantage from −0.005
to +0.265 or +0.113. Neither supplies a new test day. A separate
28 masks spanning five days actually test only one hidden name.
Their date-balanced full original AUC is .616 nearest versus
.546 probability. These masks cannot establish joint transfer.

## Method and replay

[Plan 765ca385d](id-audiojointmask-plan.md) · [Code](id_audiojointmask.py)
· [Predictions](id-audiojointmask-predictions.csv) · [Folds](id-audiojointmask-folds.csv)
· [Dates and omissions](id-audiojointmask-summary.csv)

Unlike #2140's verifier with other dates including future recordings,
fit [#2130](id-blockreject.md) on earlier dates only after removing
both names and optionally their prior PCM components. Use all prior
dates even outside the five scheduled test dates. Standardize from
training only. Compare maximum probability with negative Euclidean
distance to the closest training example of the predicted label.
Profile uses 30 autocorrelation bins. Full adds count and nine
padded intervals. Each date weights supported masks equally.
Empty results have blank scores. A single-mask replay matched
all 1,084 audiosupport 373c99240 winners and both scores within
1e−10. These repeated S01/S07 clips (Sharma et al., Paradise et
al. and DSWP, CC BY 4.0) cannot independently confirm source IDs.

Run `OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_audiojointmask.py ../inputs`
with S01 and the included [component table](id-audioindependence-components.csv).
