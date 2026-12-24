# Does prior motion reduce the chance of a complete second annotation?

Local exploratory T02 follow-up to #1112 and the matched-motion study.
22 December 2026. @eugeneasib and OpenAI Codex. The outside-coda URN
coverage gap is known in #1063, #556 and our intake audit. #655 tested
the preceding ship-noise label across excerpts, with zero within-excerpt
pairs in the main comparison. Its secondary clock rule informs this test.
All data were seen before. No new movement-visibility contrast computed yet.
This local plan predates publication. The two contrasts were scored before upload.

## Scope

S19A annotated coda times plus S06 v2 10 Hz motion on 119a/b, 078b/c,
090a/b, 091a/b. Four dates, all reused, same acoustic exchanges across
tables and tags. S82R allcodas via #1063's workbook join. Audit the 51
anchors first. Count actual URN by side. Do not copy own-call noise labels
onto external marks or interpret missing as quiet. Noise at the original
two receivers cannot be scored where unavailable. Distinguish the following
measurement-bias test from sound level, SNR, perception and behavior.

## Denominator independent of the target mark on the other tag

Prechoose alphabetically first tag A, second B per date to count each
opportunity once. Repeat in reverse as a sensitivity, never pool directions.
Take every complete S19A A mark with 5 to 40 clicks, positive gaps and
external role. Study all A roles separately as a wider sensitivity.
The wearer can be the source of a mark on the other tag. No listener ID.
To project onto B use the nearest complete 5–40-click rows on A 1 to 60 s
on either side, all roles, with no search for more favorable anchors.
Require all three A REC equal. Each anchor must have exactly one full
partner over B (equal count, gaps within 2 ms), both B partners in one REC,
correct order and B−A offsets within 100 ms. Average their offsets.
Do not use the target gaps or reverse degree for anchor selection.
Both B anchors must be outside the projected ±100 ms scoring window.
This conditions on two surrounding successes. Retrospective coverage
can be selective, and selection cannot demonstrate continuous recording.

## Measurements

At projected B time and actual A time take the RMS length of successive
three-axis tag-frame A increments over [-2.2,-0.2) seconds, 20 samples
and 19 differences, first index ceil(10*t)-22. Movement is not acoustic
noise. Keep finite coverage with a 30 s safety buffer, #1112 stop and
break rules, all motion checks including shifts ±0.1 s and prior baseline
[-7.2,-5.2). A full hit requires a mark in the anchor B REC within ±100 ms
(inclusive) with all gaps matched. Also count any start, any full match
marked external, and full hits around projected t ±5 seconds. Report
acoustic ambiguity and compare any versus full. No missing start can
establish silence. A different count or gap could be a different caller.

## Primary contrast

Stratify by day, both REC, A role and exact click count. Within stratum
compare every pair separated by >=2 s on A and >=2 s on B. Require
the higher B movement metric to be at least 1.5 times the lower, no ties.
For each contrast score full hit on quieter-moving B minus hit on
higher-motion B. Average pair scores within stratum, strata equally within
date and dates equally. Shared queries are dependent. Report query and
stratum counts, signs by date, leave-one-day-out gains, unweighted counts
and both directions separately. Expect at least +10 percentage points
overall and on each date omission, at least three dates positive.
Require at least three dates with >=5 distinct contributing queries each
and >=30 contributing queries total, else insufficient support. A miss
with support retires the stated contrast. No test on individual pairs
treated as independent. Need raw audio and fresh encounters to identify
actual detection or behavioral effects.

Controls: compare A rather than B activity, B 5 seconds earlier, clock
perturbations ±0.1 s, nearest disjoint comparison (within stratum greedily
take shortest time separation on A then A row IDs, no query reused).
Repeat restricting A to wearer calls and then permitting all A roles,
always preserving A role strata. Compare full interval fidelity conditional
on a nearby mark in both members. Also compare whether both B marks are
external in the sense of an external full hit as the endpoint.
No sensitivity can rescue the primary.

## Secondary ship-noise analysis on a separate denominator

For projected A wearer queries with an actual URN label on A, compare
full-match rate at B when A was labeled 0 versus 1. Use mean of each class
within common date and click count (no assumption that B carried that
label), then equal strata per date and equal dates. Also require common
A and B REC as a stricter comparison. Need >=3 dates with at least 3 per
class on each date in comparable groups. An association on A can reflect
selection, changes in emitted signal, environment or excerpt, not local
noise on B. This is a feasibility comparison. The ±5-minute vessel class
uses future audio and is not instantaneous SNR.
