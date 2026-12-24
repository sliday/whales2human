# What if only the later recording qualifies?

Exploratory follow-up to [#2225](https://github.com/DenisSergeevitch/whales2human/pull/2225)
and @rskvazh's [#2222](https://github.com/DenisSergeevitch/whales2human/pull/2222).
The original search used later files from other days even in the future,
requiring both sides to qualify. Reverse the direction, impose a past-only
pool and qualify each side separately. Existing paired results are known.
The target is the designated companion file, never an animal.

## Support and inclusion

Use the same pinned scalar CSV, excluding all DEV rows. Require joint
score >=4.5 on the later query only. For each query include every before
file with its own joint score >=4.5 at the same site, AMAR and season
starting before the query, even if its own later file failed. Parse UTC
timestamps from file names and verify against bracket offsets. No date
or gap in the acoustic score. Support by station-day gives 107 queries,
71 with the partner and 36 missing (three empty galleries). Report all
and separately galleries with at least three eligible files (60 and 28
expected). Keep small galleries visible. Repeat after excluding
BLIND_PEEKED and rebuilding pools.

## Comparisons

Use #2225 integer IPI distances and inclusive 0.25 ms. Primary rule
issues only a singleton within radius. Compare unique nearest in radius,
and nearest regardless of radius with fractional credit for ties.
Report correct, wrong with partner, issued missing, withheld, precision
and coverage. Compare with uniform candidate ranking and the most recent
eligible recording. Chronology structurally predicts a paired file
because of the sampling scheme. Also show a time-only ceiling by allowing
same UTC date only. No temporal control enters the acoustic methods.

For each radius rule separately match the call count within each
site, instrument and season among nonempty queries, pooling statuses.
Compare with the smallest elapsed time to the latest candidate, splitting
cutoff ties proportionally, and the expectation for random query choice
and random candidate. These require batches. Separate the effect of
qualifying reference files independently by reconstructing the same
chronological search restricted to before files with qualifying late
partners as a retrospective diagnostic. Report decision changes and
extra collisions on identical queries. This control uses outcome-side
quality and is unavailable for prospective enrollment.

Show site, season, size, and omission of each site and season. Ask
whether singleton acceptance achieves >=25% correct coverage, >=90%
issued precision and <=10% false links among missing partners overall
and in galleries of at least three. Record missing opportunities even
when a rule never issues. No new tuning or inference from dependent
queries, reused candidates and selected encounter days.
