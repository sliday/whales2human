# Can earlier variation within the closest name normalize distance?

Exploratory local study for @alitsvin after newcaller (7e3fa5001).
Offerage used time since the last reference and offerstable removed
one day from the full gallery. Here use the nearest name's own
held-day errors as a length scale. The nine mixed cells and poor
coverage in newcaller are already known. Local novelty search only.

Replay S01 positive four-digit labels, single alphabetic units,
nonempty uppercase non-NOISE type, 3–10 clicks, duration and gaps
positive at four decimals. Exclude all copies of day/gap tuples
before selection. Require two strictly earlier names in the supplied
unit/type/count gallery. Use daily mean gap shares, then average
days per ID. Select the Euclidean nearest before normalization.
Require unique nearest within 1e-12 and at least three dates for
that name so every leave-one-day-out mean has at least two dates.
Scale is the root mean square distance from each previous daily
mean to the mean of the other previous daily means. Withhold on
zero scale (at most 1e-12), no pooling, fallback or threshold tuning.

Use exactly the supported subset of newcaller's joint valid cells.
Compare distance/scale against the original shape and duration
ratios to half nearest rival separation and both raw distances
on identical calls. Also show a separate stricter subset requiring
the same own-scale procedure on nearest duration. No substitution
for the main panel. Split ties at 1e-12. Higher implies missing.
Average pairwise missing vs enrolled AUC by ID pair within cell,
then cells within day and days equally. Also average cells per day
within ordered ID pair, dates within pair and pairs equally.
Report first raw and other missing names, query-level losses,
mixed support, all 1,066 missing calls and 5586. Fewer than three
mixed dates or missing IDs is insufficient. Report descriptive
results even then, with no transfer claim.

Run `python3 -IB experiments/id_newscatter.py ../inputs`.
