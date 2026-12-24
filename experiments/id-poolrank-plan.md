# Does spectral energy distribution identify which surviving peaks to retain?

@alitsvin with Codex. Reuse #2247 and #2248 on familiar recordings.
The preceding RMS rule of #2249 lost Remote answers. #2180 ranked raw
peaks from local level contrasts before suppression on S07. #1480
learned level, time-domain shape and neighbor context on full Remote
files for four-mark runs. Here add physical band fractions after
suppression in a two-way corpus transfer with a fixed seven-pick quota.
The target is proximity to a supplied worksheet mark, not a physical
click label or animal identity. A strong alternative is device or
ambient spectral dependence. All inference is offline.

## Fixed candidates

All 391 Remote and 146 S04 trials of [#2247](https://github.com/alitsvin/whales2human/blob/6374e5529c15d437a964fc56ef5e5f9cfcfab905/experiments/id-detecttransfer-plan.md).
Repeat channel one, first and last times rounded out to 50 ms grid,
25 ms search margins inclusive plus 20 ms of context. Fourth-order
Butterworth 3–20 kHz SOS forward and backward. Greedily take absolute
local maxima (SciPy find_peaks defaults) by descending height, earlier
ties, >10 ms apart, until exhausted as in #2248. Require original
top seven replay. The known surviving pools contain 2,605 and 978
matched candidates. Of incomplete sets, 176 and 38 respectively could
be recovered by ranking alone. A positive is within 2 ms inclusive
of any of the seven references. Other candidates may include real
impulses. No input feature uses a mark coordinate, relative time,
group size, label, file name or recording date. Supplied search
bounds and count remain privileged information.

## Train on all windows of the other panel only

Use natural log of filtered absolute peak height divided by median
surviving height in that window (floor ratio at 1e-12, constant zero
if median is zero). The augmented model adds four fractions of total
3–20 kHz energy in [3,7), [7,11), [11,15), [15,20] kHz. Use native
raw channel one [-2,8) ms, demean and Hann taper, squared rFFT magnitude,
all-zero fractions if total zero. No absolute amplitude. Fit a separate
logistic regression for each feature set with training-candidate
population standardization (scale one for constants), unweighted
summed negative log likelihood plus half squared slope norm,
free intercept. No validation search, calibration or threshold.
Select top seven by linear score within each surviving pool,
earlier ties. Height alone as a monotone score should reproduce
the baseline if its slope is positive. Report coefficients.

## Paired evaluation

Compare both fits and height at identical counts on both panels.
Apply the unchanged [#2247 program rules](https://github.com/alitsvin/whales2human/blob/6374e5529c15d437a964fc56ef5e5f9cfcfab905/experiments/id_detecttransfer.py)
for frozen 63-way grouping and confidence gates (inclusive .6386461593711293
on Remote and .7195215232941661 on S04). Flag clipping and keep cases.
Require seven matches within 2 ms, two original worksheet rows and
an issued exact grouping. Report matched marks, full sets overall
and on doubles, exact calls, errors, incomplete calls, single-row
calls, complete double refusals and wrong splits. Count paired
gains and losses versus height. Require more complete doubles and
more exact calls than both baselines, with no higher error fraction
per proposal in either panel. Both count advantages must survive
each file and date-group omission leaving >=20 double windows. Show
sparser cases. No refit on test omissions. Remote groups include
filename proxies. S04 has two days. Overlapping audio and repeated
use preclude independent sample claims.
