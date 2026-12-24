# Does deletion stability add information over simple margins?

Local post hoc test for @alitsvin on offerstable (97fd94db4).
Preliminary daily counts of 55 stable hits versus 52 normalized,
51 distance and 52 absolute-margin hits were already visible.
Calfquota matched output counts in a different gallery. Here use
the frozen 129 support survivors (winner and a rival survive every
reference-day deletion). No re-fitting or alternate threshold search.

On each date and separately within date/type/count keep exactly
the stable issue count. Rank by smallest distance divided by
original radius (primary), smallest Euclidean distance, largest
radius minus distance, and uniform selection. Also condition on
date/unit/type/count as a diagnostic. At the cutoff distribute
credit uniformly across ties within 1e-12 and report bounds and
tied slots. Count hits, wrong known and missing, overlap, paired
disagreements and days, IDs and types contributing the difference.
Compare with and without 5562 (exclude true label in evaluation,
recompute quotas, keep predictions fixed). Also omit offers to
5562 separately. A descriptive incremental lead must persist
within day/type, after each test date removal and without 5562.
These quota matches require the whole batch.

Chronological alternative on full support only. Before each date
take the number K of stable offers on all strictly previous support
queries (no use of correctness). If 0 < K < prior size take midpoint
between Kth and next prior ordered distance/radius, accept strictly
below it. Use 0 if no previous kept offers and 1 if all kept.
Withhold before any prior support. Update only after the whole date.
Evaluate full and post-start counts, year eras, retained overlaps
and without 5562 as a scoring slice only. No present-day quota
or labels. No claim of independent verification.

Run `python3 -IB experiments/id_offermargin.py experiments/id-offerstable-queries.csv`.
