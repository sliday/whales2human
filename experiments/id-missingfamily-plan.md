# Does a two-name exclusion survive a multi-date verifier?

Exploratory follow-up to [#2136](https://github.com/DenisSergeevitch/whales2human/pull/2136).
That Jan 23 rank gate could make 5703 impossible. [#1538](id-verifier.md)
removed one ID, [#1414](id-pair.md) distinguished the two adults, and
[#1538 transfer](id-verifier-transfer.md) tested later outsiders.
Here remove two IDs before learning the pair scorer and test both
outsiders and retained labels on the same six held dates. The grouping
is an acoustic hypothesis without biological kinship implications.

Reuse #1538 S01/S07 full features, equal cell weighting, date averaging
and fixed 0.80 threshold. Score its 190 trials on six held dates once
per gallery. Fit on all 231 labelled clips less the entire held date
and every occurrence of the omitted names. Keep the extra training ID
as in #1538. Report support by name and date. Compare the intact gallery
and all six deletions of two among 5560, 5561, 5703, 5727.

Primary deletion 5560+5561. Average false issue rates by held date within
each excluded label then equally over those two labels. Compare on those
same targets with removing the true label and either nonpartner (both
comparisons equally). Require lower rates overall and after omitting
each test date from aggregation. Require <=10% false issues and >=25%
exact hits on retained labels with >=90% precision both pooled and
using equal label and date weights (precision is weighted hits divided
by weighted issues). Report retained performance, date omissions and
controls for every deletion. Show intact issued counts and binary group
errors for all three two-versus-two partitions with identical coverage,
counting an issued extra label as wrong. Show how many dates include
both sides. Day segregation would limit interpretation. No tuning.

## Diagnostic after inspecting primary assignments

38 of 43 false names were 5130 (two training dates). Refit all
deletions on the same held queries after also removing 5130 from
training. Keep the primary gate. Count retained hits and errors and
equal-label/day contrasts. A shift may reflect retraining as well as a
changed candidate set. This check cannot rescue the original screen.
