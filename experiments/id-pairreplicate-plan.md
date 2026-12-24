# Does the rolling J result transfer outside J?

Local exploratory extension for @alitsvin of pairearly (43d202b9f).
[#1275](../theories/current/caller-by-type.md) checked same-day
name blocks with log features and also earlier references.
[#1360](../theories/failed/duration-shape.md) studied peer duration
and interval windows. Apply the fixed 365-day window with concurrent
returns outside J only. Other studies reused this archive. Local
search only. No independence or physical caller claim.

Exclude J before duplicate counts, training and evaluation. Use S01
2005–10 known single alphabetic units, positive four-digit names,
uppercase nonempty non-NOISE type, 3–10 clicks, positive duration
and gaps at four decimals. Remove every within-day gap copy before
label selection in remaining data. Primary is 1+1+3 five clicks.
Audit other types separately. Never train across units, types or
counts. Include all earlier qualifying names within 1–365 calendar
days. Average earlier daily mean gap shares or recorded duration
per name. Split nearest ties within 1e-12 squared cost. Also use
the #2333 strict half-nearest-rival gate with unique winner and
at least two templates.

Require at least two distinct returning names on the same test
date within unit/type/count. Score those names only. Show lost
support and missing-name offers separately. Average calls within
name, names within cell, cells within date then dates equally.
Also report unweighted call scores, each unit and calendar date
omission with forecasts fixed. Compare uniform guessing and duration.
Permute whole returning name blocks within each cell identically for
both scores, preserving all forecasts. Report exact expected accuracy
and inclusive shape and shape-minus-duration tails by both weights,
enumerating through 100000 assignments then using 50000 random
draws with seed 2510 and plus-one tails if larger. Conditional
diagnostic only as later forecasts can reuse earlier queries.
Require primary shape above duration and permutation expectation
on both weights and after each supported unit omission. A single
supported unit cannot establish multi-unit transfer.

Run `python3 -IB experiments/id_pairreplicate.py ../inputs`.
