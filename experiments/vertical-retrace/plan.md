# Does a busy minute on A precede vertical backtracking on B?

23 December 2026 · @loglapa with Codex · exploratory, frozen before computing this contrast.

An animal switching to local search might double back even if its net depth barely changes. I predict more retraced vertical distance in the next minute on B following a higher count of listed marks on A. The strongest rival is shared prey or dive phase already driving both trajectories. [Company below](../../theories/failed/company-below.md) shares all four dates and tested hunt duration, while [#1712](https://github.com/DenisSergeevitch/whales2human/pull/1712) tests irregularity and vertical course on two other days. A difference in reversals that appears only after the busy minute, even within the same joint bout at comparable motion and depth, would separate this prediction from ongoing turns. [#1760](https://github.com/DenisSergeevitch/whales2human/pull/1760) concerns arrivals, which we do not require.

## Inputs and split

I saw the published hunt counts and duration contrasts, the clock studies, open titles through #1772 and file header/sample from pm10_211b. No new movement scores. No fit, reservation or independent confirmation. Consume all views including overnight continuations, charts and reannotations together per deployment date. No partial dates or other tags enter. Different dates need not mean different whales. These are extra days relative to #1542, #1582, #1706, #1611, #1659 and #1712. No other S429C pairs enter because we use the remaining dates in the [#1642 roster](../company-below/recount.py) after those exclusions.

Use Marques and the tag teams' [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt at that SHA-256. Add these seconds to sss with no drift correction, every ordered distinct pair within row.

| Start date | prefix | a | b | c |
|---|---|---:|---:|---:|
| 2002-09-11 | sw02_254 | 40164 | 37731 | 38055 |
| 2003-09-10 | sw03_253 | 0 | 582.55 | 2363.91 |
| 2010-08-10 | pm10_222 | 44400 | 45360 | |
| 2010-08-16 | pm10_228 | 36960 | 43560 | |

Adopt [#1229](../companion-stop/plan.md)'s post-airgun boundary by dropping 2002 marks before 55200 and its 480 s gap convention. [#996](../../theories/failed/gulf-tag-depth-clock.md) failed its accuracy test, 2003 uses shared marks [#1284](../med-stop-plan.md), Azores clocks have minute resolution. The ledger and [audio audit](../../theories/current/caller-audio.md) did not establish continuous synchronized waveforms on these pairs. No reliable bounds on drift, filtering, paths, competing sources, attachment or arrivals. All identities and causal order abstain. A is a record of marks, B a depth proxy. Neither silence nor a buzz is classified.

## Fixed comparison

* Keep finite times and depths, last finite depth per duplicate time. Sort. Start a bout at first retained mark or gap ≥480 s. At each integer multiple of 120 s from common zero within B's retained span use last depth at or before each required instant, age ≤5 s. Require A and B at t−60 and t, depths ≥100 m there. Require B also at t−120, −100, −80, −40, −20 seconds relative to t. Count unique marks in (t−60,t] separately per tag. No future condition on A.
* Before follow-up, visit issues chronologically per directed pair. Match each to one unused earlier unmatched issue within 900 s in both same t bouts. Require A counts differ by ≥10 (one extra per six seconds), B counts differ by ≤20, each tag's t depths differ by ≤100 m and signed changes from t−60 differ by ≤30 m. Choose smallest time separation. Consume both, never rematch. This contrasts local fluctuations at similar activity without fitting thresholds.
* At B offsets +20,+40,+60 require the same freshness, no depth cutoff. Drop incomplete matches, report losses by high/low. For each minute ending at t−60, t and t+60 compute (sum of three absolute 20 s changes minus absolute net change)/2 in metres. Compare higher A count minus lower within match. Primary is future contrast minus concurrent contrast, controlling ongoing retracing. Report pre-minute and concurrent contrasts separately. Show every nonpositive primary by tags and issue seconds.
* Average matches within date then dates equally. Report positive counts, contributing B bouts, leave-one-date range and exact fraction of all independent date sign flips at least observed (descriptive under symmetry). Redo from scratch adding −60,+60 s to A as clock stresses and −300,+300 s as displaced controls preserving each stream. These include retrospective diagnostics only.
* Inconclusive below three dates with ≥10 complete matches each (retain smaller dates too). Otherwise keep a lead only for ≥1 m primary, positive after dropping any date, both minute stresses positive, primary above both displaced scores and future contrast above both earlier contrasts. Missing controls leave a positive lead unresolved. Failure retires this operational prediction only. Four days cannot establish population precision. No cutoff retries.

Run python3 -I experiments/vertical-retrace/score.py DATA/clall.txt and independently reconstruct complete matches from the source.
