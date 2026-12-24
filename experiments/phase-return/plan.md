# T02 · After a timing disruption

@Nafarion with OpenAI Codex · 2026-12-22 · exploratory follow-up to #1637.
Same seven earlier S19A views, S01 section recovery, zero collapse and three
incomplete blocks omitted as there. Use local roles 1 and 2 only, ignoring
others. Reused dates, no training or new holdout. Synchronized tag marks do
not establish different animals, sound arrival or hearing. Unlike #482 and
the within-series gap-payback test, predict relative starts across series.

1. Recovery first. For three consecutive starts of each role, align chronologically
by index. All four within-role periods must be 1–8 s. P is the mean of the
first period of each role. Signed B minus A offsets must be within half P,
with the first two agreeing within .10 P. After a displacement of at least
.15 P from their average, forecast the fourth offset from that average vs
the displaced value. Issue after both third starts, excluding already
started fourths. Require both next periods 1–8 s. Primary score is fraction
closer to old than displaced (split ties). Count returns within .10 P and
check the fifth pair too. Compare absolute errors and report missing follow-up.
2. Yield. At each A start in either direction estimate both periods from
the mean of each role's previous two 1–8 s gaps. Classify B age in its own
periods as ordinary [.75,1.25), late [1.25,1.75), silent [1.75,3].
Compare probability of next A gap exceeding 110% of A period when B late
vs ordinary. Require a later mark in REC at or beyond 110% of A period.
3. Takeover. Same but probability below 90% when silent vs ordinary.
Silence refers only to B's missing mark. Check truly quiet trios separately
if available. No use of later B to assign exposure.

Compare pooled scores against 499 independent adjacent-pair permutations of
each role's gaps per REC, preserving endpoints and local timing, seed 1640.
Rebuild cases. Require positive advantage over neutral (.5 or zero), at
least .05 above shuffle mean and above its 97.5th percentile, four informative
dates and positive direction on dropping any date. Otherwise inconclusive
or retire. Overlapping cases, no formal significance. Check phase without
shared starts, timing ±2 ms, and date breakdown. Verify case rows by
independent decimal enumeration. Run run.py INPUT_DIR > OUT then
check.py INPUT_DIR OUT with python3 -I. Print REC and source line identifiers.

## Sensitivity after first phase pass

Only 9/16 disruptions had a usable next pair (3 old wins). Before any tempo
scores, add an exploratory phase pass with baseline tolerance .15 P and
displacement at least .10 P. Keep the original recovery band and controls.
For a sensitivity to missed marks define quiet as no other role starting
strictly after B's last start up through issue except A. Also isolate cases
with a third role seen in the preceding eight seconds. REC coverage uses
any role. Shuffle only the tested pair in both analyses.

## After pooled tempo scores

Acceleration rose 14.2 points but reversed without 061b. To challenge
regression from a long own interval, match each exposed start to an ordinary
start of the same role in the same REC. Require both preceding own intervals
separately within a factor 1.20. Greedy lowest sum of absolute log ratios
then source line numbers, no reuse within each comparison. Report discordant
outcomes and coverage. Descriptive only.

## Replay clarification after scoring

Following [#1637](https://github.com/DenisSergeevitch/whales2human/pull/1637),
sort by TsTo within S19A REC on one view per date (106a, 114b, 119b,
061b, 078a, 085a, 090a). Use integer 0.1 microsecond ticks rounded
separately for TsTo and each ICI up to min(nClicks,41) minus one.
Remove zero gaps. Split sw061b00 using the unique S01 sw061b REC
characters 7–9 within 0.1 ms of each onset as in [the section
crosswalk](../half-second/sections.py). Exclude sw061b002_14375,
sw085a001_1109 and sw085a002_9376. The independent check uses
exact section matches and reproduces the counts. No propagation
correction. This documents the existing replay under updated guidance.
