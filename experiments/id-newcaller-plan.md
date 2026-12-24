# Does a continuous timing distance flag a missing template?

Exploratory local study for @alitsvin. #2133 predicted catalogue
annotation, pairnovel measured threshold errors for 5R1 and
[id-unknown](id-unknown.md) removed names in audio verification.
Here compare naturally missing template calls to enrolled calls
inside identical historical galleries at the same date, no cutoff.

Replay offerage S01 eligibility (2,676 named calls). Positive
four-digit labels, single alphabetic units, supplied uppercase
nonempty non-NOISE type, 3–10 clicks, duration and gaps positive
at four decimals. Exclude all copies of day/gap tuples before
selection. Templates average strictly previous daily means per ID
within unit/type/count. Require at least two candidates. Classify
missing if true ID absent within this gallery. Split missing into
first raw S01 date across any type and returning elsewhere, also
record earliest eligible date.

Primary novelty score is nearest Euclidean distance divided by
half that template's nearest-rival separation as in #2333. Use
interval shares and compare recorded duration identically. Average
ratios for tied nearest templates (distance tolerance 1e-12).
If any zero denominator report and omit the affected cell from
joint ratio comparison. Also show raw nearest distances. Larger
scores predict missing. No tuning. AUC credits each missing-known
call combination within the same day/unit/type/count as one if
larger, half for ties within 1e-12. First balance calls within
each ordered missing/known ID pair in a cell. Average pairs equally
per cell, cells equally per date and dates equally. Separately
average cells per date within ID pair then pairs equally, and
report pooled call-combination weights. Report all support,
distinct labels, cells, day and ID omissions. Require shape above
half and duration on both balanced measures after each date omission
with at least two informative dates. Repeated calls and known
catalogue selection limit inference. No physical caller claim.

Run `python3 -IB experiments/id_newcaller.py ../inputs`.
