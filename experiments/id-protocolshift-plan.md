# Can an alternative pulse estimator link a different part of a recording?

Exploratory reuse after [#2132](https://github.com/DenisSergeevitch/whales2human/pull/2132)
failed older-to-Remote group transfer. [#772](../theories/current/ipiclock.md)
checked shared timestamps across protocols, [#773](../theories/current/ipibudget.md)
sampling coverage, [#812](../theories/failed/coda-812.md) doubled peaks
and [#822](../theories/failed/coda-822.md) within-file pulse bands.
Here take different marks and try to recover the correct file against
another file from the same sheet, day and protocol. A good match could
reflect propagation, equipment, source mix or even repeated detections.
No animal identification, response, hearing or independence implied.

S120 all sheets, both systematic and first-click protocols, scored
separately in 2015–16 and 2022–23. Group by sheet, year, protocol,
calendar date and trimmed literal name. Drop any name in multiple
groups across the whole workbook. Parse finite numbers including text.
Remove invalid TOAs and every tied TOA within file before filtering.
Retain only rows where all phase (P), cepstral (C) and autocorrelation
(A) estimates lie in 1.5–4.5 ms inclusive. Order by TOA and take the
first and last 16 marks if at least 32 remain and last block starts
at least one second after first block ends. Keep groups with at least
two qualifying files. At recording end compare all unordered file pairs
within group. Use sorted 16-value vectors. Sum mean absolute coordinate
differences from each file's first P to its own last A versus swapped
last A vectors. Score one when the true pairing costs less, half within
1e-10 ms, else zero. Report P to C and P to P separately, median only
for all three, and same-mark first P to first A and C as diagnostics.
Report fraction of first marks within .10 ms of P for A and C as a
measurement check with equal file weights then equal dates.

Average scores across pairs per day then days equally. Use date
omissions without re-pairing. Require >=5 dates and >=10 pairs per
panel, P to A >=.60 and above .50 after each date omission, within
five points of P to P, and better than median-only P to A in each
panel. Show exclusions and per-date rates. No pooling of repeated
pairs as independent trials or release of source measurements.
