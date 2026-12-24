# Does an early dominant pulse interval retrieve the same station-day?

Exploratory reuse of @rskvazh's [#2222](https://github.com/DenisSergeevitch/whales2human/pull/2222)
at 6199c3ac02a1cb99457d34ab0731019e24602125. H2b measured within-pair
differences and correlation against site-season shuffles. Those outcomes
are known. Here make every eligible later recording compete, matching
AMAR as well, and remove the true partner to test false links. #1570
used within-file inferred tracks. This target is the recording that
brackets the same primary file. No whale identity is observed.

## Frozen panel

Use the pinned CSV only. Exclude all DEV from both sides. Recheck
both joint scores >=4.5 against pair_both_qual. Of 229 non-DEV days,
71 qualify. Within site, AMAR and season there are ten groups. Require
at least three dates so at least two alternatives remain under masking.
Keep 68 pairs in eight groups and disclose the singleton and dyad.
Check object reuse, station-days, channel rates and bracketing signs.
Only absolute difference in reported before and after IPI may rank.
Work in exact units of 0.0001 ms. No metadata or time gaps as features.
Use the same eligible pool for references and queries, one independent
ranking per query, no global assignment constraint.

## Frozen decisions and controls

Primary outcome is fractional first-place credit, splitting nearest
ties equally. Report midrank, random rank (n+1)/2 and top credit 1/n,
and uniform permutations of entire later-day labels without replacement
within each group (9999 draws, seed 2222, one-sided plus-one tail).
Use query-weighted totals and show equal-group means. Report by group,
site and season and after dropping each site or season. Repeat after
excluding BLIND_PEEKED and rebuilding pools. Treat days within a
deployment as dependent. Seasonal trends can violate exchangeability.

Use #2222's inclusive 0.25 ms as fixed radius. Count same-day coverage,
all ordered cross-day collisions and queries with at least one.
Compare issuing a unique nearest within radius to requiring exactly
one within radius. Count true and false links, ties, ambiguities,
abstentions and issued precision. Repeat after removing the true partner
and report new false links created by removing ambiguity. As a size
control remove one nonpartner instead, averaging over all such removals.
No threshold search. Require above-chance retrieval overall (p<=.05)
and positive excess after each site or season omission. Separately
assess whether singleton acceptance keeps at least 25% correct links,
at least 90% issued precision and at most 10% false links with the
partner missing. No independent replication or biological attribution.
