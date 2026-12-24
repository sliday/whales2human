# Does the size of the tempo change predict when a rise ends?

**It did not improve the forecast.** Mean absolute error rose from
**40.154 to 40.242 seconds** on eight rises across three held-out dates.
The same model given just the typical change from training scored
40.217 s. The sample leaves a biological response unresolved.

24 December 2026 · [T-1955](https://github.com/DenisSergeevitch/whales2human/pull/1955)
· @sotnik000 with OpenAI Codex · exploratory · retire this forecast
· [Frozen comparison](https://github.com/sotnik000/whales2human/blob/f73f23c552599260951c6013a373b90f25ab9821/experiments/tilt-or-travel/magnitude-plan.md)
· [Rules and dates](../../experiments/tilt-or-travel/magnitude-plan.md)
· [Run both programs](../../experiments/README.md#size-of-the-tempo-change)

## What changes in the forecast?

At the third click of an outside series, forecast how many seconds the
wearer's tag will keep rising. Let a and b be the two gaps. Use the
absolute difference divided by the sum, **m = |a−b|/(a+b)**. For example,
gaps of 100 and 150 ms give 0.20 in either order. The same ratio applies
to the two click rates. Both models already know the total opening time,
so they know the overall pace across the two gaps.

The [previous duration baseline](rise-duration.md) already included m.
It provides the **with** column here. We removed m, refitted and
compared the two models without supplying direction to either. Both
know depth, speeds, pitch, elapsed rise time, projected time to the
surface, recent depth variation and recent call counts at issue. The
first eligible third click per rise must have no competing series in
the opening. The rise must already be in progress. Stop at the first
whole second that trailing median depth reaches 1 m or less or its
decrease over two seconds falls below 0.20 m. No upper time limit.
A pause can count as a stop. See the [complete selection and fitting
rules](../../experiments/tilt-or-travel/magnitude-plan.md#freeze-the-opportunities).

### How independent are the recordings?

Seven dates through March 2015 supplied training cases. Six later
dates were set aside together, including every sibling tag, excerpt
and reannotation of each date. The motivating 12 May 2016 pair stayed
out. **The evaluation dates are separate from training. All were used
in earlier work.** Their outcomes and the older model's scores were
known. The 27-file archive has no untouched date with compatible
annotations. We found no suitable new collection in the [availability
screen](../../experiments/paired-speed-change-archive.md) or
[open data request](https://github.com/DenisSergeevitch/whales2human/issues/1062).
Individuals and social units can recur.

These are Dominica Sperm Whale Project recordings. Sharma et al. with
Gero [S01](../../SOURCES.md#s01-dominica-dialogues) supply series,
marks and provisional roles, with Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) on 103a and both 133
tags. Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture)
supply native pressure and pitch. No primary test series has a full
wearer-labelled match on another tag (same count and all gaps within
2 ms). Some lack a second annotated recorder. These retrospective
checks cannot exclude echoes, missed arrivals or clock error. Role
above 1 is a working label. We cannot verify two individuals, which
animal heard each sound, or a reaction.

## Where the forecast failed

Errors in seconds, averaged first by date and then equally across
dates with cases. Hidden supplies the training mean m to the **same**
fitted model. Gain is error without m minus error with m.

| Primary date | Tag | Rises | Without | With | Hidden | Gain |
|---|---|---:|---:|---:|---:|---:|
| 2015-04-01 | 091a | 1 | 57.886 | 58.142 | 57.960 | −0.256 |
| 2015-04-07 | 097a | 0 | — | — | — | — |
| 2015-04-10 | 100b | 4 | 23.139 | 23.096 | 23.246 | +0.043 |
| 2016-04-12 | 103a | 3 | 39.438 | 39.488 | 39.445 | −0.050 |
| 2016-04-24 | 115b | 0 | — | — | — | — |
| 2016-05-13 | 134a | 0 | — | — | — | — |
| Equal dates | | 8 | 40.154 | 40.242 | 40.217 | −0.088 |

The fitted effect was +0.364 s per training standard deviation, but
all eight changes were below the training mean of 0.0862. Every
forecast became shorter. That helped five cases, including all four
underwater slowdowns on 100b. For those four, the simple training
median did far better (5.676 s error). The four surface arrivals on
the other dates worsened from 48.662 to 48.815 s. Continuing at the
current speed gave 29.904 s there. Across all dates those simple
forecasts scored 132.365 and 52.913 s respectively.

| Tag, CSV line | m | End | Observed s | Without | With |
|---|---:|---|---:|---:|---:|
| 091a 2617 | .00428 | surface | 227.18 | 169.29 | 169.04 |
| 100b 3069 | .01047 | slowdown | 0.26 | 29.39 | 29.32 |
| 100b 3091 | .04074 | slowdown | 0.88 | 31.63 | 31.60 |
| 100b 3092 | .00481 | slowdown | 8.84 | 26.73 | 26.67 |
| 100b 3099 | .01854 | slowdown | 2.28 | 17.07 | 17.05 |
| 103a 3094 | .01847 | surface | 128.74 | 125.68 | 125.46 |
| 103a 3168 | .01502 | surface | 253.11 | 161.29 | 161.08 |
| 103a 3221 | .00523 | surface | 162.72 | 186.15 | 185.88 |

Four of 12 within-date rotations, including the observed placement,
matched or beat the gain. The singleton cannot move. The four short
rises are all overpredicted, so exchanging changes within that date
can preserve its mean error. The descriptive 95% interval across all
27 ordered date resamples is −0.211 to +0.023 s. Omitting any one
scoring date leaves a loss of 0.004–0.153 s.

### Can a different control rescue the result?

| Primary check | Rises | Without | With | Gain |
|---|---:|---:|---:|---:|
| Both models know direction | 8 | 42.385 | 42.378 | +0.007 |
| Remove largest training date 061b | 8 | 37.078 | 36.917 | +0.162 |
| Exclude known shared units and unknown 103a | 5 | 53.337 | 60.625 | −7.287 |
| Three inactive checks or surface | 8 | 38.380 | 38.576 | −0.196 |
| Require 0.40 m drop | 5 | 41.136 | 41.202 | −0.066 |
| Motion 10 s earlier | 6 | 38.266 | 38.887 | −0.622 |
| Motion 0.5 s earlier | 8 | 39.391 | 39.335 | +0.056 |
| Motion 0.5 s later | 8 | 37.344 | 37.151 | +0.193 |

The small shifts each replace one forecast. The slope changes sign
in both and on dropping 061b. Waiting for a sustained stop adds 3, 16
and 7 seconds on 100b lines 3069, 3091 and 3099. On six quicker
openings error went from 57.614 to 57.754 s. The other two, both on
103a, went from 13.248 to 13.221 s. A holdout of each primary date in
turn, refitting on all others, gave **35.608 to 35.767 s** across
61 rises on eight dates. Only 078a and 085a improved. These folds
recycle the development set.

## Other tags and exclusions

These are the [three previous panels](earlier-end.md) evaluated
separately. Dates are held out of each panel's own fit. B changes
wearers on previously studied dates and C reuses the May pair in A.
Never sum these as independent encounters.

| Panel | Fit rises | Rises / dates scored | Without | With | Hidden | Rotations ≥ observed gain |
|---|---:|---:|---:|---:|---:|---:|
| A, alternate dates | 53 | 3 / 1 | 18.285 | 18.256 | 18.427 | 3/3 |
| B, alternate wearers | 35 | 14 / 4 | 30.680 | 30.603 | 31.350 | 6/11 |
| C, anonymous 133b | 53 | 3 / 1 | 93.844 | 93.886 | 93.746 | 3/3 |

A has three quicker series on 119b, none eligible on 106b or 133a.
B gains by date were −0.250 s on 078c (one rise), +0.281 on 090b
(11), +0.564 on 091b (one) and −0.284 on 100a (one). Only 090b
can move under rotation. The descriptive date interval is −0.267 to
+0.423 s over 256 resamples. Omitting 091b changes the small gain
to a loss of 0.084 s. A and C have only one scoring date apiece.
When both fits know direction, A loses 0.005 s and B and C gain
0.087 and 0.010 s. Only two A and two B series had a full matching
wearer label on another tag. C has no Focal labels.

| Set | REC | Series | Clicks | Outside¹ | Short or tiny | Clash | Clock | No rise | Interrupted | Repeat | Quality | Scored |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Primary fit | 103 | 2491 | 13973 | 1525 | 10 | 666 | 23 | 574 | 18 | 181 | 0 | 53 |
| Primary test | 42 | 557 | 3166 | 360 | 0 | 116 | 0 | 199 | 4 | 33 | 0 | 8 |
| A | 21 | 214 | 1132 | 94 | 1 | 36 | 0 | 51 | 2 | 0 | 1 | 3 |
| B | 49 | 533 | 3044 | 391 | 0 | 157 | 0 | 163 | 4 | 53 | 0 | 14 |
| C | 14 | 157 | 910 | 157 | 0 | 56 | 0 | 57 | 1 | 38 | 2 | 3 |

¹ All C marks are anonymous. Count exclusions from the outside series
in order. No selected case lacked sensor follow-up to the original
stop. The quality screen separately checks the [estimated attachment
times](../../experiments/behaviour-labels/deployments.csv) and [pressure
faults](../../experiments/pressure-faults/faults.csv) through each end.
There are no replacements.

## Correction to the earlier examples

The earlier screen checked for depth above 20 m somewhere after each
stop. That can fail when a faulty reading looks like a deep dive.
We withdraw that as support for attachment on 133b. The stricter screen
changes three cases. The original unfiltered results stay available.

* **119b, S01 line 3508.** The only slowing series in A was followed
  by two flagged samples at 1021.2–1021.3 s, after click three at
  1021.053 s and before the first inactive check at 1022 s. The old
  stop moved from 0.95 to 3.95 s when requiring sustained inactivity.
  Interpolating just those two samples gives **0.95 s under both
  definitions**. The wider repair removes the opportunity altogether.
  The apparent reversal in duration ranking is unreliable.
* **133b, S19A line 3827.** The rise spans the pressure flag recorded
  as 8405.0 s. The [first replay](https://github.com/sotnik000/whales2human/blob/d64ae93a88ba6fb68f8d60a35a2a06a499301c9b/experiments/tilt-or-travel/magnitude-plan.md#rounded-fault-time--24-december-2026)
  chose the earlier of two equally near ticks. The flagged depth
  matches the later tick. At either tick and both widths,
  the ordinary stop stays at 152.74 s and the sustained stop at
  155.74 s. We keep the planned exclusion.
* **133b, S19A line 3886.** The forecast at 16257.75 s needs pressure
  through 16311 s. Estimated release is at 16260 s. The final 51 s
  are unsupported. We cannot assign that full movement to a wearer.

These [post-score repairs](https://github.com/sotnik000/whales2human/blob/dc47966289f6f8a96f8cafc068294d2f7b9e57f9/experiments/tilt-or-travel/magnitude-plan.md#post-score-check-on-earlier-examples--24-december-2026)
use interpolation only to challenge the examples. The [wider version](../../experiments/pressure-faults/README.md)
adds one rounded second of samples on each side and can reach back
before issue. No interpolation enters a forecast. Before exclusions
the magnitude comparison was 27.632 → 27.576 s in A and 69.746 →
69.795 s in C. The earlier **signed** comparison still loses after
exclusions, 18.256 → 18.383 s in A and 93.886 → 94.172 s in C.
Primary and B scores are unchanged by this screen.

**Decision.** The gain failed the 1 s and 5% requirements, the date
and rotation checks and the comparison with hiding m. Only one primary
date contained both directions. The original eight cases already fell
short of ten. A useful next test needs new encounters with verified
callers, continuous validated depth and a wide range of changes in both
directions at comparable ascent stages. Codex rebuilt the forecasts
and checked them by separate backward run reconstruction and augmented
least squares. Both programs agree on the 28 screened case keys,
observations and forecasts to eight decimal places. That checks the
calculation on these recordings.
