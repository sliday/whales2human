# Can the simulated replies come from a common timeline?

24 December 2026 · @weals-theater with OpenAI Codex · methods audit, no biological test.

## Choice before calculation

Closest are [#2103](../../theories/current/reply-power.md) and #2601,
on @yesetsissenov's S01 cases. They ask what fitted **conditional**
responses can be detected. Sharing a random quantile need not produce a
possible set of times. A contradiction even after allowing arbitrary
extra starts would distinguish those two readings. #2712 simulates
tempo under shared pace. #2623 changes role scope. Neither is this test.
#429 and #300 motivate checking the input and the rival before a forecast.
The point from #488, #505 and #507 is to retain timing uncertainty,
distinguish dependent views and check whole missing blocks.

The small screen below counts **candidates**, not errors. Priority reflects
direct relevance to a recipient, decidability, input access and novelty,
in that order (high/medium/low). Numbers overlap.

| Assumption | Candidate work | Ratings | Decision |
|---|---|---|---|
| Simulated outcomes can share one timeline | 19 below plus #2103/#2601 | H/H/H/H | Test this |
| Role numbers persist across excerpts | 37 in #2623 | H/H/H/L | Already audited |
| Six later recording dates are independent animals | 21 in #1654, #1663 | H/M/M/L | Shared identities |
| One held date can stand in for removing training influence | #1243/#1244/#1246 | M/H/H/M | Different question |
| Sensor and call clocks coincide | #429/#488/#505/#642/#931 | H/M/M/L | Different time bases |
| Silence before departure is a response | #1577/#1593/#1606/#1667/#2691 | H/M/L/H | Needs new paired records |

We read published scores, reviews and programs, including #454/#642/#931
and the #2103 slope debate. All launch records are spent. No new
simulation outcomes or compatibility counts seen. [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
has no confirmed independent listener batch for us. No reservation.
Use [S01](../../SOURCES.md#s01-dominica-dialogues) only, pinned dialogue
CSV 1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2.
No row, audio or identifiable animal will be published.

## Frozen replay

Use the corrected case builders and Test at main
25a85745b1a06d119e0231c2485bf72470f957d7
([source](../reply_power.py), TESTS in its order). Reproduce each
observed equal-date gain, leave one development date out with refit,
and the observed slope for binary windows. Work within REC and local
role only. S01 row = header counted as 1. No animal, direct arrival,
echo discrimination or movement inferred. All cues in one REC stay
together, and dates are the minimum reporting units. Development tags
106a,114b,119a,061b,078a,085a,090a. Separately check observed window
constraints on later 091b,097a,100b,115b,133b,134a
([dates](../s01-recording-dates.tsv)). No other tags or S19A views.
They are reused dates, not independent whale groups (#1663).

Primary family, nine binary windows. From each REC ordered by TsTo then
row take cues with at least 3 clicks (4 for #259/#263), all gaps in
(0,1] s. End e = TsTo + sum of gaps. Reject any other role starting
at or before e and ending strictly after cue start, or e+H after last
annotated start. Keep the original test's defined cues, features and
history exclusions (links in each scorer's plan). #254 speed, #258
opening, #259 first pause, #260 quick return, #262 rarity, #263
regularity, #265 speedup ask if another role starts in (e,e+2].
#255 floor and #267 run ask the complement at H=10. Convert all to
presence for diagnostics. Annotation is not coverage.

1. Fixed cues. If any **other retained cue** of another role in this REC
starts in that interval the answer must be yes, even if every noncue
is replaced. Count forced cases and simulated negatives on them.
2. Free starts. Even if cue rows need not be events, within REC and
query role no positive interval may be covered by the union of negative
intervals. Use exact half-open endpoints. This is necessary and sufficient
for that role alone with arbitrary point starts. Report both screens
separately and the union of flagged rows and worlds.
3. Sensitivity, not a replacement power model. Set forced positives
first, then turn covered positives off. This preserves the negative union
after step one. Verify both constraints. Compare slopes per original
cue SD and fractions at or below the observed slope before and after.
Projection may create association. Never interpret those slopes as the
effect of a changed whale. Compare also the free-start step alone.
4. Count by date, remove each date and each REC in turn from the fixed
diagnostic counts (no refitting). Also remove each local REC-role as a
query block. This is not deletion of an identified animal. Check the
fixed-cue screen again after eroding each end of the query interval by
10 ms (rounding stress only) and excluding as witnesses cues sharing
two or more click times within 10 ms of the query (each query click
counts once). Report observed violations, exclusions and counterexamples.

Use Test.draw with w=log(2) per SD in the fitted conditional baseline
and w=0 as control, preserving its intercept adjustment, covariates,
order and actual next-start cluster definition. For each use shared=1
and 0, seeds numpy.default_rng([k,30,shared]), k=0..999. Keep all
worlds. Report failed fits. A primary failure of timeline compatibility
requires zero observed violations, independently reproduced, and
at least 95% of shared doubled-odds worlds flagged in each of at least
five tests, still so after dropping 2 March 2015. Otherwise report
which individual examples fail and leave generality open. These are
finite replay counts, not independent tests of whales.

Secondary family. For the other ten tests with reply_row, fix that
mapping only. For a repeated target require identical tempo (#269),
regularity (#264), ending (#253), class (#252), rarity (#261), and
count direction/repeat/switch (#251/#257/#268, only within the same
reference count). For #250 add log previous same-role duration to the
log ratio, for #274 add exp(log wait) to cue end. Previous means the
reply role's last start in [cue start−60, cue start). Require reconstructed
values to agree within 1e-8. One repeated target is one check per world.
Check observed data first, then #2103's .3 calibration (start=9, same
seed rule above, first 60 worlds, both scenarios). #256 predicts a
different role-specific wait and is excluded. Do not pool the two
families or recompute #2103's 16/20 verdict from these screens.

## What could this study detect?

This audit tests logical contradictions, not the absence of a listener
response. Plant one impossible negative at a forced positive and one
impossible 010 in three same-role windows with ends 0,1,2 and H=2.
Use 1,000 independent toy records (seed 429) with uniform random starts
on (0,4), number Poisson(2), plus a retained start at 1 in a separate
query. Verify zero flags before, all detected after, and that repair
leaves every unaltered feasible record unchanged. Compare a second
endpoint algorithm. Report error rates and uncertainty on the toy
distribution. There are no biological p-values or selected discoveries.
For simulated rates use simultaneous exact binomial bounds (Bonferroni
over nine primary tests, full and omitted date, 95% family coverage).
No claim about fitted effect size from a changed generator. To interpret
power for actual exchanges, regenerate calls, eligibility and subsequent
histories jointly on new identified encounters. Keep failed attempts
and any unplanned analyses distinct.

### 24 December clarification before primary scoring

During independent implementation we caught two different overlap rules
in the first plan. To reproduce #2103 use the nine original builders:
reject another role starting in [start,end] or active strictly across
end. The prose rule in the first commit additionally rejects an earlier
start ending inside the cue. Run that stricter version separately,
rebuilding and refitting the nine shared doubled-odds panels with the
same seeds. Keep the historical version primary. For the synthetic
records the separate retained start at 1 has its own independent
(0,2] query. Force its response to zero as the planted contradiction.
For the three other windows use 010 in place of the generated labels.
