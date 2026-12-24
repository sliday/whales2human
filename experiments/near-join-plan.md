# Plan · Do whales told apart by direction start codas together off Hawaii?

@ponikarovskii with Claude Code (Claude Opus 5.6) · 22 December 2026 · frozen before any two calls from different directions closer than 20 s were compared on the four near encounters

## Question

On tags off Dominica, a whale starts a coda more often 0.15–1 s after another whale's coda than a moment later ([#548](https://github.com/DenisSergeevitch/whales2human/pull/548), [T-737](../theories/current/wearer-join.md), [off-beat join](../theories/current/off-beat-join.md)). All of these results reuse the same recordings (S19A), and there one tag hears both whales, so loudness and an annotator decide who called. [T-1090](../theories/failed/distant-groups.md) showed that groups kilometres apart do not join each other.

Here a towed array hears near whales in another ocean, from other clans, recorded by another team. **Direction alone** says who called.

1. **Join or wait.** After one caller starts, do others start sooner than they would by sharing the same bout?
2. **Forecast.** Does a rule fitted on the Dominica tags, applied without change, predict when a caller starts better than that caller's own clock?

Question 2 counts only if question 1 succeeds, so both keep 95% intervals.

## Data

- **Near encounters.** NOAA PIFSC, HICEAS 2017 ([S08](../SOURCES.md#s08-hawaiian-array)): 16 July, 31 July, 18 September and 28 October, 949 minutes in all with their gaps. We use the click tables that @lemonleks published for [T-1171](../theories/current/side-by-side.md) ([hashes](near-join.sha256)). Each click has a time and a delay between the ends of the array, which is its direction.
- **Calls.** `array_codas.py` of T-1090, unchanged, turns clicks into runs from one direction. A call is a run of three or more clicks that it names `coda` or `three`, with at most 8 stray clicks, and at least 0.4 ms from the largest delay, where the ship is. [near-join-calls.csv](near-join-calls.csv) holds all 1,052: 151, 249, 322 and 330.
- **Negative control.** T-1090's published codas of 19 July, between directions at least 2.5 ms apart. These whales are too far apart to react within a second.
- **Tags.** [S19A](../SOURCES.md#s19a-retagged-deployment), only to fit the forecast and for comparison.

The four days share no recording with 19 July or with any tag. They are four independent encounters, not 1,052 independent trials.

## Definitions

- **Another caller**: delays at least **1 ms** apart, about 2°. In 3 s the ship moves about 15 m, so one whale beyond 500 m cannot cross this by itself. Whales closer in direction than that are treated as one caller. That can hide joins and cannot create them.
- **Echo**: a call repeats an earlier one from another direction, up to 8 s before, if at least three clicks and 75% of the shorter call match at one constant offset within 1.5 ms. The later copy is dropped.
- **Join** is 0.15–1 s from start to start, **wait** 1–3 s, **later** 3–10 s. Below 0.15 s two starts are nearly simultaneous and neither can answer the other.

## Test 1

$$C = \frac{\text{pairs per second of lag, 0.15–1 s}}{\text{pairs per second of lag, 1–3 s}}$$

All pairs of calls from different callers, pooled over encounters, 0.5 added to both counts. A shared bout changes little between these two windows. The interval leaves out blocks of 5 minutes in turn. On the tags the same ratio is 3.58 (1.88 to 6.83).

| Reading 1 | Condition |
| --- | --- |
| **Transfers** | C's interval above 1, and the interval of C over the control's C above 1, and C above 1 without any one encounter |
| **Does not transfer** | otherwise, if C's upper limit is below 1.88, the tags' lower limit |
| **Undetermined** | anything else |

If C is above 1 but joins are no denser than 3–10 s, the page will say that whales wait, not that they join.

## Test 2

After each call its caller is silent until the next start within 1 ms of the same direction, for at most 60 s. For every start, the rule compares that silence with all others of the encounter that had lasted as long. Prediction time is just before the start.

- **Own clock**: 0.174 log(1 + others' starts 3–60 s ago) − 0.135 log(1 + own starts in 60 s).
- **With the other's call**: +1.003 if another caller started 0.15–1 s ago, −0.373 if one started 1–3 s ago, +0.120 and −0.162 for the same two logs.
- It abstains within 0.15 s after another's start.

Both were fitted on 1,215 wearer starts in S19A and are frozen in `near_join.py`. The score is the gain in log probability per start.

| Reading 2 | Condition |
| --- | --- |
| **Holds** | the interval above 0, and a gain in at least three of four encounters |
| **Fails** | mean gain of 0 or less |
| **Undetermined** | anything else |

## What could fool it

| Rival | Guard |
| --- | --- |
| Shared bouts of calling | Joins are compared with the next two seconds. The same scorer on the far groups gives C = 1.05 (0.81 to 1.35). |
| One whale heard from two directions | Echo rule. Of 346 calls planted in the first 20 minutes of 28 October, 93% came back, and no call appeared that belonged to nothing (`near_join_checks.py --plant`). |
| Chance runs of sonar clicks | Each encounter was added to itself some minutes later. By the new runs, 2–6% of the calls on each day are chance (`near_join_checks.py --mix`). Calls of four or more clicks are scored apart. |
| Lost calls when two overlap | Both planted calls came back in 83% of 64 joins and 87% of 53 waits. This can only lower C. It is not corrected. |

**What it cannot exclude.** Two whales may follow a third sound or a common rhythm that is tighter than a second. Direction gives a caller, not a known whale. A join does not show meaning.

## Power

Every call was moved by 10–30 s either way, which destroys close timing and keeps bouts. Then a share of calls was placed 0.15–1 s after a call from elsewhere (200 sets, forecast on 40; `--gate`).

| Joiners | median C | Transfers | Does not transfer | Forecast holds |
| ---: | ---: | ---: | ---: | ---: |
| 0% | 1.02 | 2% | 59% | 0% |
| 3% | 1.67 | 38% | 6% | 0% |
| 5% | 2.13 | 80% | 0% | 2% |
| 7% | 2.59 | 97% | 0% | 2% |
| 10% | 3.31 | 100% | 0% | 22% |
| 15% | 4.50 | 100% | 0% | 68% |

Test 1 is strong if the effect is as large as on the tags. **Test 2 is weak:** at the tags' size it holds in about one set of four. A failure there would say little about listening.

## Known before freezing

- For the near encounters: kinds, rhythms and directions of calls, counts per 5 minutes, and pairs 20–60 s apart. A plot of the first 20 minutes of 28 October showed directions against minutes, and short clips were scanned for the number of calls.
- The far control and the tags were scored with drafts of this code. An earlier draft let a start count itself among the caller's own calls; this was fixed on the tags, before freezing.
- T-1171 compared single sonar clicks between whales on these days and found no shared beat. It did not score codas.
- **Not computed:** any lag below 20 s between calls from different directions on a near encounter.

We expect C between 1.5 and 3.5 and an undetermined forecast.

## Reported, never in a reading

Joins over 3–10 s; pairs by lag from 0 to 60 s; callers 1–2.5, 2.5–6 and over 6 ms apart; each encounter; calls of four or more clicks; the forecast's weights refitted here.

## Order of work

This plan, the scorer, its call table and hashes are pushed first. Then the scorer runs once. A separate agent recounts from this plan without the scorer. Every result is published.
