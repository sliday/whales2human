# Can received level explain two-mark ordering with both labels supplied?

Local exploratory control after nameref. Its 14 strict lag successes
and six ties are known. #1453 compared level for stereo endings,
#1519 and its level check used level for grouping, and rolecontrol
tested chronology on six openings. Here use the fixed 20 nameref
seconds as supplied groups to test label orientation by level alone.
This reuses the same 18 components from 2005. No identity validation.

## Fixed level predictions

Verify original nameref clip IDs, marks, lag scores and gallery
component counts. Reuse its first two isolated [-88,353) windows
per query group. Level per mark is the root mean square of demeaned
native PCM16 divided by 32768. Use the median of mark RMS within
a query group or gallery clip. Build a gallery on strictly earlier
dates excluding clips with any globally repeated #2144 window.
Take the median of clip values per component then the median of
component values per supplied name, just as for lag. Compare the
two summed absolute linear RMS distances. Credit half on ties.
Use the same comparison for the replayed lag metric. Also test
assigning the louder query group to the label with higher earlier
median regardless of distances. No fitted cutoff or lag input to
these level rules.

For each label pair report a retrospective ceiling for a fixed choice
of louder label by full-sample majority, ties in choice half. Show
both louder-label directions and the minority or tied-majority cases.
Count pairs in which the louder identity actually changes. Show
lag credit on reversals against the earlier median and when the
RMS cost ties or fails. Report by date, pair and component weights.
As rough recording diagnostics flag clipping (absolute raw >=.999)
on any query cut, level contrast <=3 dB and whether the same four
marks survived the frozen 13-peak search in namechain. These do
not independently establish recording quality.

## Conditional control

Enumerate the 2^18 possible whole-component swaps of supplied names,
preserving per pair the observed count of the smaller label first
and the observed count of the smaller label louder. If any query
has tied RMS, condition only on non-tied louder-label counts.
Report retained patterns, mean lag credit and upper fraction reaching
the observed lag credit. Compare both by second and with equal
component weights. Require lag to beat both prior level rules and
the retrospective majority by second, plus conditional upper fraction
<=.05 and at least 20 admissible patterns, to motivate a further
check beyond binary level order. Level ratios, paths and labels can
remain confounded. Do not infer independence from this diagnostic.
