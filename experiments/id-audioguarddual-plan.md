# Can two disjoint five-window series cover ten marks?

Exploratory @alitsvin follow-up to audioguardduplicate f278ebda7.
Freeze all wide-batch pairs among 66 clips sharing five windows
under height and all five under guard. #2183, #2186 and #2194
studied seven-peak selection and partitioning. This is an oracle
feasibility question on ten simultaneous targets, without ranking,
attribution or behavioral prediction. Expect losses from mark
geometry even before candidate suppression.

For each pair align the two #2144 clocks and verify raw equality
of the full common interval. Each of the two supplied series has
five marked centers. Match own-series windows one-to-one within
±88 samples inclusive. Windows [−88,353) at 44100 Hz must fit
their own crop and every two centers must differ by ≥441 samples.

First bound geometric feasibility at the marks themselves and
allowing arbitrary integer shifts within tolerance. Count maximum
marks placeable among all ten by enumerating every subset and
earliest permissible scheduling in sorted target order (verify
full tolerance bands fit crops and cross-check by an independent
subset recursion allowing every order). No signal requirement
at artificial centers.

Then use the original 15 candidates separately from each crop.
Whole-file fourth-order 3–20 kHz Butterworth SOS forward/backward,
absolute local maxima, descending amplitude then earliest, greedy
>441 samples from admitted peaks. Enumerate every chronological
five-subset with valid nonconstant cuts. Test unguarded and
audioguardreject interval guard separately, using inclusive
strictly earlier screened S01 1+1+3 minima and maxima for duration
and four gaps. Require positive inputs. Exclude both endpoints
of all same-day equal-count ≥2 pairs within <2 ms in every gap
among all 8719 rows. No history means unavailable.

Count feasible disjoint assignments, maximum total and balanced
per-series matches, exact 5+5, individual full support and day
breakdowns. Verify full feasibility directly against the unique
nearest candidates when present. Distinguish no disjoint sets
from sets missing marks. If full coverage is impossible, ranking
alone cannot fix it. Even successful coverage would establish
only an upper limit given the annotations and the crop boundaries.
