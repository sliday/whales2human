# Does losing a shared click pattern warn of a change in vertical speed?

@loglapa with Codex · 23 December 2026 · exploratory plan before scoring

On Norway 241, [#1706](../theories/failed/train-braking.md) tested shortening gaps and [#1975](https://github.com/DenisSergeevitch/whales2human/pull/1975) tested shrinking delay. Here a run that stops matching while both lists remain active might mark a beam turning away during a manoeuvre. Predict larger departures from B's recent vertical speed. The key challenge is whether the gain exceeds that on 248, where **both devices rode one whale**. Body movement, missed detections and annotation differences alone could give warning there. [#1628](../theories/current/one-body.md) used these same dates to screen for separate bodies without forecasting motion.

## Evidence and limits

Use Marques [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and Wensveen et al. [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) locally after verifying both [SHA-256 values](pressure-time.sha256). Assign wearers by [3S field report Table 3.1](../SOURCES.md#s164f-double-deployments). Use both directions, A as reference list and B as measured wearer. Assume attachment throughout overlapping pressure records. Keep all conditions, including possible sonar exposure.

| Norwegian devices | Group including all overnight views and reannotations | a and b elapsed zero in UTC seconds from first midnight |
|---|---|---|
| sw19_241a/b | 29–30 Aug 2019, two wearers | 30765.4, 34995.4 |
| sw19_248a/b | 5 Sep 2019 and any continuation, one wearer | 16434, 23020 |

Origins follow [#1706](train-braking-plan.md) and [corrected #507](shared_span.py). Reviewed published results, plans, open titles, #1062 notes and file structure. Both dates are spent. No new scores viewed, fitting, reserved group, partial dates or other deployments. Exclude 250 because b lacks a click list. No continuous audio here to resolve caller, competing arrivals, clipping, echoes, timing drift or direct paths. Abstain on every verified A-to-B response. A lost match establishes neither silence nor loss of audibility. Even a successful forecast cannot separate common prey, exposure or sensor effects from interaction.

## Decisions

Read as in [#505](pressure_time.py), extending tag names. Sort unique finite sss with finite z per device and add origins. Use finite mtab.depth_first in metres positive down at datetime UTC, no interpolation. At every B pressure time t use latest A pressure u at or before t with 0 ≤ t−u < 60 s. Require exact consecutive minute readings back through t−360 and u−120 inclusive, both current depths >20 m. A B dive is a maximal uninterrupted run of B minutes >20 m including truncated runs.

Divide (t−70,t−10] into two right-closed 30 s halves. In each require ≥8 marks per list and median consecutive gap on each list in [0.2,2] s. Within each half use [#1706](train-braking-plan.md)'s elementary match with a fixed device order. Five consecutive marks on each device must lie wholly inside that half, b start minus a start in [−3,3) s, all a gaps >0.2 s and each corresponding gap difference strictly below 0.002 s in magnitude. Count any match once per half, flag multiple possible b starts per a start. Require a first-half match. Predict disruption if the second half has none, continuation otherwise. Issue every qualifying minute. No future clicks or selection by later depth. Record missing exact t+60 separately by class.

## Forecast and decision

Write v(j) = B(t−60j) − B(t−60(j+1)) in metres per minute. Target Y = |B(t+60) − B(t) − v(0)|. Forecast Y by h = (|v(0)−v(1)| + |v(1)−v(2)|)/2, adding 5 m on disruption only (a modest extra speed change of 0.083 m/s). Score G = mean of |Y−h| − |Y−adjusted| over complete issues per deployment. Report both errors and every loss, tie and gain.

For a shared-state check pair each complete disruption chronologically per B to the nearest unused complete continuation in that B dive within 600 s, ties earlier. Require both B current depths within 100 m, v(0) within 15 m/min, h within 10 m, A current depths within 100 m and A last minute displacements within 15 m of their counterparts. Report mean paired difference in Y−h, disruption minus continuation. Pairing is diagnostic only.

Require each deployment to have ≥5 complete issues per class, ≥3 B dives with disruptions and ≥5 matched pairs over ≥2 B dives. Otherwise inconclusive. Require G241 ≥1 m, G241−G248 ≥1 m and paired difference positive on 241 and greater than on 248. Require G241 to beat adding 5 everywhere, rotating disruption labels forward one complete issue cyclically within each B, and the same adjustment forecasting the minute ending at t−120 (target |v(2)−v(3)|, baseline (|v(3)−v(4)| + |v(4)−v(5)|)/2).

Repeat selection and scoring shifting b clicks alone by −3 and +3 s. Require positive G241 and positive excess over 248 under each shift and after deleting each occupied B dive singly at nominal clocks (fixed remaining issues). Insufficient shifted support by the same minima is inconclusive. Otherwise any failed requirement retires the rule. Show deletion ranges, direction and dive counts, exclusions, ambiguous matches and changed decisions. Dives overlap across devices. No population interval from one date per condition.

Planned replay with NumPy and rdata via `python3 -I experiments/paired_dive.py ROOT` using the pinned layout. Check first complete issue per class and direction independently from source times, truncate future marks to verify decisions and recount gains from issue rows. A decisive follow-up requires new paired continuous audio, bounded alignment to depth, independently identified emitters and direct arrivals over multiple dives.

## If matching is sparse

Independently of the decision on comparability, report a ceiling on G for the fixed 5 m adjustment. Each disruption can improve absolute error by at most 5 m and each continuation by zero. Also count the maximum number of disjoint matches in each B dive using all eligible edges, and again dropping the time and movement constraints but retaining class and dive. These diagnostics distinguish lack of class overlap from greedy matching losses. Never use them to rescue the primary decision. If support fails, give descriptive errors and abstain on the comparison.
