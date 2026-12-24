# Does one second contain any worksheet entry?

@alitsvin with Codex. #1477 and #1480 searched for interleavings.
#2250 forced a seven-pick split on selected unmarked intervals.
[#2262](https://github.com/alitsvin/whales2human/blob/deebaa1c5602bc1de45a2c342d16fceb20acda03/experiments/id-gapcount-plan.md)
estimated counts conditional on 1–12 entries. Here include every
complete grid second on both panels, including the 4,728 unmarked
and 29 containing over 12 entries. Known support and conditional
results. At the end of filtering context predict at least one entry.
Unmarked does not imply silence, a negative call is not a missed
animal and an alert need not imply a coda. Site-specific marking
and sensor differences may defeat transfer.

## Unchanged search

All 33 Remote and 27 S04 file pairs. Half-open nonoverlapping seconds
from frame zero, drop only partial tails. First sheet numeric seconds
rounded to native samples. Use all Remote cells, skip header and first
four columns on S04, collapse duplicate timing rows and preserve
nonisolated marks. Keep clipped seconds. Channel one, ±20 ms context
with NumPy reflect padding for missing samples at recording boundaries.
Absolute fourth-order Butterworth 3–20 kHz SOS forward/backward output.
Default find_peaks over full excerpt, retain only interior second,
greedy descending amplitude, earlier ties, strict >10 ms separation.
Use first 13 surviving peaks. Verify coverage and #2262 eligible picks.

## Frozen models

Predict binary annotation presence with each of three models: maximum
natural log(hk/h{k+1}) over k=1..12 (zero for unavailable or nonpositive
pair), strongest peak contrast log(1 + h1 / median absolute filtered
amplitude over entire excerpt including margins), and both. Set contrast
zero if the median is zero or no peak survives and count these cases.
Train only on all seconds of the other panel. Unweighted logistic
regression, source population standardization (scale one for constants),
summed binary log loss plus half squared slope norm, free intercept.
Also predict source prevalence. No tuning or averaging.

Report Brier scores, sensitivity and fraction of unmarked seconds
alerted at probability >=0.5. Show per file, date group, equal file
and date weighting and omissions of each date group without refitting.
Split out >12, 1–12, empty and clipped seconds, retaining all for
the primary comparison. Require lower combination Brier than contrast,
gap alone and constant on both panels and after each group omission
with >=100 seconds. Require gap alone to beat the constant under
the same conditions to support stand-alone transfer. Remote groups
include filename proxies. S04 has two dates. Adjacent seconds share
context and these panels have been studied repeatedly.
