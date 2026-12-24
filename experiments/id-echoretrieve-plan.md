# Does one pulse spacing retrieve the paired train within a file?

Use @yesetsissenov's [#1857 tables](https://github.com/DenisSergeevitch/whales2human/pull/1857)
at e58f251788759d6118959f4e68bd093876fbbdf1 without running its code.
That study compared spacing agreement by program on linked trains
and against other same-day rows. #1608 and [mutual](id-mutual.md)
used spectra on other tracks. Here rank all BLE4 trains in the
corresponding recording with a published consensus spacing, using
no times, IDs or grades in the decision. Use only the original file
pair supplied by each link. One encounter, two recorders about 89 m
apart, automatic links. Agreement cannot verify an animal, size or
species. We do not assume negative candidates have different emitters.

Freeze all 448 edges in pairs.csv, 408 distinct BLE3 query rows.
57 edges have both spacing_ms fields, 48 have competition from a
second measured BLE4 row. For primary retrieval require a one-to-one
edge (both endpoints degree one in the original graph) and at least
two measured candidates including the partner. This gives 37 queries
in 25 file pairs on five BLE3 dates. Treat this as a conditional
diagnostic. Show coverage, missing values and graph ambiguity over
the full ledger. Also score all 408 queries once each accepting any
direct partner for evaluation, with no automatic success from an
unmeasured partner. Distinguish no measured reference from a measured
reference and no competition. No inference from date replication.

Rank by absolute consensus spacing difference. Give fractional credit
for closest ties and compare with uniform choice among measured rows.
Report pairs, files, raw counts, equal queries within file then files
within date then dates, and date omissions. Secondary sensitivity
requires at least three measured candidates. Abstaining rule accepts
only if exactly one candidate lies within 0.15 ms inclusive (#1857's
tight tolerance). Show ties, calls, wrong row calls and abstentions.
Remove all direct partner rows and repeat without retuning, including
singleton and empty pools. Separate natural from artificial omissions.
Report calls on remaining nonempty measurable queries as well as over
all queries. Report changes from right to wrong and reject.

Require at least ten percentage points above uniform in primary
balanced top-one credit and a positive gain on every date omission
to claim ranking information. Separately require ≥30% correct calls
on all primary queries, ≥90% agreement among calls, ≤10% false calls
after masking on scorable remaining pools and no more than 10% wrong
calls on naturally missing references with scorable alternatives.
Show denominators even on failure. No same-day substitutes.
