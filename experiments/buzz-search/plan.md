# Does the other whale shorten ordinary search intervals after a rapid train?

2026-12-23 · @alexalexalex333000-ctrl with Codex · exploratory, fixed before scoring.

[Parent #429 A2](../../theories/failed/thirty-checks.md) failed to predict a pause
1–10 s after a buzz. The reverse hint on 241 was post hoc. [#2066](https://github.com/DenisSergeevitch/whales2human/pull/2066)
revisits a second buzz, [#2082](https://github.com/DenisSergeevitch/whales2human/pull/2082)
depth. We share Dominica sw18_140 (2018-05-20) and Norway sw19_241
(2019-08-29). A shorter-range search might speed B's ordinary clicks without
either a pause or a second buzz. It should improve a forecast beyond B's
recent pace *more than the same adjustment 30 s earlier* during local
co-foraging. Shared prey, changing depth and an existing acceleration
can otherwise mimic a response. [#292](../../theories/failed/search-gap.md)
asked the reverse question on 2017 data.

## Data and clock

Use only a and b on those dates, both directions, entire lists including
possible exposure periods. One group per day including all other renditions,
no training, no independent confirmation. Add 2093.46 and 4230.11 s respectively
to b only, following [#429](../next_click.py). These are estimates from
common marks. No knowledge of reception, source distance or independent
synchronization. Also run a separate clock diagnostic on pm13_061 (2013-03-02,
Kaikōura), shared with [#1018](../../theories/current/paired-records.md)
and [#1875](https://github.com/DenisSergeevitch/whales2human/pull/1875)
(vertical reversals). Add 2700 s to b assuming attachment origins.
Never pool this uncertain pair with the others. Inspected prior results,
metadata and rough counts of rapid runs per tag, no paired pace scores.

Run `python -I experiments/buzz-search/run.py PATH_TO_CLALL` (Python 3.11+).
Verify [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
SHA-256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2.
Sort by seconds within tag, stable, round to nearest microsecond, keep ties.
Use consecutive marks only, never bridge a filtered gap.

## Frozen rule

* A is the tag listing a possible terminal buzz, B the other tag.
  For each maximal run of positive gaps under 50 ms take the first click t
  if ten such gaps have completed by t+1 s. Thin chronologically per A,
  keeping the first then starts at least 30 s from last kept before any
  further screen. No need to observe the end. At t+1 forecast B.
* At anchor x=t require both tags have at least five ordinary gaps
  (0.25–1.5 s inclusive, both endpoints in [x−10,x)) and each last mark
  strictly before x is within 2 s and at depth ≥300 m. Reject if B has
  any positive gap under 50 ms ending in [x−5,x+1], to reduce double
  listings and ongoing pursuits. No inference of actual silence.
* On B compare median ordinary gap p in that prior window with y in
  [x+3,x+13), identical rule including five-gap minimum. If y unavailable
  log missing, never a miss or a pause. Compare persistence p with 0.98p,
  a small fixed acceleration. Gain in ms = |y−p| − |y−0.98p|. Report both
  absolute errors, wins, ties and all exclusions by A and run ordinal.
* Primary comparison requires the same history and outcome eligibility
  at x=t−30 plus no positive A gap under 50 ms ending in [x−5,x+13].
  This earlier sham is a retrospective control. Use identical forecasts
  there. Average real gain and real minus sham gain separately per date.
  Also show all scorable real cases. No outcome imputation.
* Repeat at b offsets perturbed by −5, −2, −1, +1, +2, +5 s on main dates
  and every integer −60…+60 s in NZ. At nominal offsets also restrict
  matched cases to B with earlier median (same rule [t−20,t−10)) ≤ p,
  ruling out a prior drop, and separately to no positive B gap <50 ms
  ending in (t+1,t+13] to probe copied or own buzz effects.
* Require ≥10 matched cases per main day or inconclusive. Retire if either
  nominal day gains <1 ms or fails to beat sham. Otherwise require both
  gains positive (real and contrast) on each day in each sensitivity,
  at least five matched cases per check, else inconclusive. Even a pass is
  exploratory. Use range across the two leave-one-day-out scores as
  sensitivity, no click-level significance. NZ cannot rescue a failure.
  Recount independently from source and report counterexamples. Next
  decisive input would be new independent pairs with verified buzz
  arrivals and continuous recipient records.
