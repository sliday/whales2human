# T-509 · Were the clicks available before the other whale tilted down?

**On the revised clocks, 25 of the original 134 decisions used movement
samples from after the forecast. Five also used later clicks.** The
original arithmetic reproduces. Repairing the clocks alone leaves a
small advantage for pace at the nominal offsets. Limiting the comparison
to likely wear intervals reverses it on the four development dates.

**The departure question remains open.** At the first qualifying minute
per visit, with no detectable downward tilt or speed above the limit
during the cue window, B left after 1 of 3 fast and 1 of 6 slower windows.
Both departures were on the same tag on the same day. Six more decisions
on 1 April had only slow windows and no departures.

2026-12-23 · @ormeilu with OpenAI Codex · [#1798](https://github.com/DenisSergeevitch/whales2human/pull/1798)
· [plan before recalculation](https://github.com/ormeilu/whales2human/commit/bf20d9f29d4bcbebf08359eda17b4ba53ce68a44)
· [implementation notes before scoring](https://github.com/ormeilu/whales2human/commit/e917f61776905f67e09365c5f353bb46410aaef2)
· [replay](../../experiments/README.md#pace-before-tilt).
Exploratory. All five dates and published outcomes were already known.

## Which inputs came too late?

[T-509](shallow-search.md) asked whether a deep whale's fast search
clicks predict a shallow companion's departure. At each eligible minute
on B it used A's movement and the median regular click interval in a
20 s window ending five seconds earlier. Fast means below 0.50 s.
Departure means reaching 30 m in the next 180 s and remaining deeper
than 20 m for ten more seconds.

We put each input on the [revised clocks](../failed/next-click.md#078c-skips-too-and-that-touched-this-test)
before changing any decisions. The nominal correction adds 11.23 s
to both pressure and clicks on 078c after the skip and to pressure
alone on 091a. [T-531](last-ascent.md) had checked membership on these
clocks without refitting the forecast.

| A → B | Original decisions with late motion | Last motion sample relative to issue | Late cue marks |
| --- | ---: | ---: | ---: |
| 078c → 078a, 19 March | 5 | +6.17 s | 64 across five decisions |
| 091a → 091b, 1 April | 20 | +6.16 s | 0 |
| All other directions | 0 | | 0 |

For example, B = 078a at 19,080 s. The last A pressure sample is at
16,608.1 s on 078c. Add 2,466.84 and 11.23 to get 19,086.17.
Thirteen cue marks also fall after issue, the last by 5.76 s.
The other four issue times are 25,920, 25,980, 26,040 and 29,280 s.
Deleting only the late marks keeps all five fast/slow labels at this
offset. This checks availability. A late input need not help the score.

All eight planned clock combinations flag the same 25 decisions.
For March skips of 9, 11.23, 13 and 17 s there are 40, 64, 83 and 116
late marks. Removing just these marks changes one flag at 9 s and
none at the other three. The actual March skip is uncertain.

## How much changes on refitting?

Lower Brier error is better. Both forecasts use earlier movement and
activity of both animals and B's time shallow. The second doubles the
odds for fast relative to slower windows at the same history, centering
on the fast share estimated from training neighbors. Each development
date is held out and weighted equally. April is always scored separately.

| Selection | Development n | History → with pace | April n | History → with pace |
| --- | ---: | --- | ---: | --- |
| Original | 68 | .196688 → .194972 | 66 | .222702 → .196896 |
| Nominal clocks | 70 | .188257 → .186965 | 66 | .219008 → .195353 |
| Also require likely wear | 63 | .191241 → .192575 | 45 | .175758 → .152723 |
| Also omit uncertain late March 19 segment and check motion continuously | 29 | .264059 → .268314 | 10 | .375069 → .283212 |
| First eligible minute per visit | 9 | .288243 → .281800 | 6 | .074380 → .050930 |

Of 5,092 grid points on nominal repaired clocks, 3,844 failed the shallow
screen, 421 the two motion checks, one lacked follow-up and one crossed
a clock gap. A was too shallow in 551 and had too few regular gaps in
138. No five-mark copy veto fired. On 078c, minutes at 17,400 and
17,640 s enter. April loses 091b at 4,440 s and gains 091a at 17,700 s.
Two retained labels change (078c at 24,240, 091a at 23,520).
At the 17 s March correction the influential 24,420 s warning on 078c
also changes pace. Across the eight scenarios the development saving
ranges from −.001335 to +.001292, below the planned .005. April
saves .021978 to .024321. These are scenarios on reused tags.

[Wear estimates](../../SOURCES.md#s1639b-wear-intervals-for-surface-crossings)
exclude seven 061c decisions after the estimated end at 21,743 s
and 21 repaired 091b decisions before the estimated start at 5,373 s
(22 originally, including 4,440). These are retrospective estimates
from the same sensors. Attachment and tag slip remain uncertain.
After wear screening, 15/35 fast and 9/28 slower windows preceded
departures in development. April had 1/4 and 10/41. **Post hoc**,
applying the slower update everywhere in April scored .151121,
slightly better than .152723 with the actual cues. This repeats
[T-509's calibration check](shallow-search.md#why-did-april-look-better)
on the revised sample.

## One warning before tilt

Remove 18 decisions after the uncertain 078c break. Check B every
0.1 s from 25 s before issue through issue. A trailing one-second
mean pitch below −5° or a five-second speed ≥0.2 m/s vetoes another
16 development and 35 April decisions that passed both endpoints.
Keep the first eligible minute since B was last deeper than 10 m.
That removes 20 and four repeats respectively.

| Date | Fast hits / n | Slower hits / n | History → with pace | Regular gaps |
| --- | ---: | ---: | --- | ---: |
| 29 Apr 2014 | 0/1 | 0/1 | .11111 → .13826 | 56 |
| 2 Mar 2015 | 0/1 | 0/1 | .11111 → .13826 | 63 |
| 19 Mar | 1/1 | 1/1 | .79012 → .76195 | 70 |
| 31 Mar | — | 0/3 | .14062 → .08873 | 72 |
| 1 Apr, spent replay | — | 0/6 | .07438 → .05093 | 167 |

On 078c at 10,440 s, the slower cue reduced risk from .111 to .090.
B first passed the pitch threshold 37.5 s later and reached 30 m after
74.4 s. At 13,980 s, the fast cue raised risk from .111 to .166.
The tilt came 47.4 s later and the crossing after 85.1 s. Requiring a
new tilt before crossing keeps both. Conversely the fast warnings at
6,480 s on 119b and 17,100 s on 061b raised risk from .333 to .442
without a departure. The replay lists all 15 forecasts.

**Why the apparent .006443 gain cannot distinguish the cues.** Every
development date supplies at most three examples. With up to five
neighbors per training date, every example votes regardless of distance.
Time shallow alone thus ties the full history. Predicting no departure
scores .250000 in development and zero in April. On each mixed date the
two outcomes are identical. All 999 within-sender rotations match or
beat the observed saving in each panel. The rotation test has no power
here. Even four independent positive date signs could only reach 1/16
one-sided. We have two positive signs, nine of 30 required decisions,
three fast and six slower against eight required each, and two crossings
on one date against six on at least two.

Leaving out a development date and refitting gives savings from −.002625
(without 31 March, also the check excluding 090b) to +.025600.
Blocking training dates with known repeated wearers and the adjacent
31 March/1 April pair gives −.008756 in development. Prior depth
change over seconds −45 to −25 also varies. On 31 March B had risen
4.31 m on average, with only slower cues. Shared dive stage, ongoing
ascent and time at the surface remain plausible explanations.

## What we can tell about arrival

[Marques and the DTAG teams' search marks](../../SOURCES.md#s509c-search-pace-and-surface-time)
give provisional caller credits. The copy screen excludes matching trains
and cannot verify direct arrivals on B. Echoes, missing or competing
clicks, a third whale and clock drift remain possible. A five-second
allowance covers 7.5 km at an assumed 1,500 m/s with exact clocks.
The actual path and range are unknown. [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture)
provide processed pressure and pitch. Filtering delay and turns below
the thresholds could change onset order. No claim of hearing follows.

These data overlap the Dominica movement work in [#1724](https://github.com/DenisSergeevitch/whales2human/pull/1724) and the [listener map](listener-map.md). Both implementations used the same recordings. Codex wrote the audit
using the original scorer's primitives and independently recomputed the
counts and scores using the separate Decimal reader, segment-specific
offsets and scalar distances. They agree on all eight refits and all
15 first decisions. Next seek new paired dates with independent wear logs,
direct arrivals on B, synchronized posture and both paces before both
departures and stays within the same dates.
