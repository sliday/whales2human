# Does age of the suggested template explain late #2333 errors?

Local exploratory study for @alitsvin after sightfilter (298a08034)
reported early and late aggregate scores. Pairdrift matched known
5R1 names, fourbalance examined historical return offers, priorcut
calibrated a different audio verifier and protocolshift matched
files across estimators. Here standardize all daily S01 shape offers
across eras without any photograph information. Local search only.

Use all 2,676 named queries, 2005–10 versus 2014–16. Positive
four-digit name, single alphabetic unit, uppercase nonempty non-NOISE
type, 3–10 clicks, positive duration and gaps at four decimals,
exclude within-day gap copies before selecting labels. Average
strictly previous daily means of gap shares per unit/type/count
and name. Require two names and a unique nearest (1e-12 squared
tie tolerance), distance strictly below half nearest-rival separation.
Never shorten the gallery. If an offer is over 365 days since the
winner's latest eligible same-cell call, veto it without replacement.
This single prespecified window follows pairearly. Also record last
eligible date across types for diagnosis. No threshold search.

Count coverage, precision and hits lost versus errors prevented by
date, unit, true and suggested ID. Separate known errors from missing
templates and split the latter into no earlier eligible ID anywhere
and an earlier ID in another cell. Also flag first raw S01 dates.
For each era compare all offers, known only and open only. Use
common unit/type/count, add exact roster size then winner lag bands
1–30, 31–365 and over 365 days, then exact day lag. Standardize
both eras with common weights proportional to the smaller offer count
in each shared cell. Show retained offers, dates and matched mass.
Never extrapolate absent cells. Check single test-date omissions
with frozen forecasts and recompute weights. A useful expiry should
increase precision while preventing more errors than hits lost in
each era. No inference about physical ageing or source identity.

## Replay

Use Python 3.11 from the repository root with Sharma et al. and DSWP’s S01 file at `../inputs/S01/DominicaCodas.csv`. The script verifies its checksum and regenerates the five CSV tables.

Run `python3 -IB experiments/id_offerage.py ../inputs`.
