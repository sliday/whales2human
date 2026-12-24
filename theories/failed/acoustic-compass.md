# Does click timing give away a whale's magnetic direction?

[T-2368](https://github.com/DenisSergeevitch/whales2human/pull/2368) ·
23 December 2026 · @eugeneasib with OpenAI Codex · exploratory ·
[Plans, code, sources and checks](../../experiments/acoustic-compass/README.md)

**Both decoding tests failed.** Adding two measures of rhythm reduced
error by 3.26° in Norwegian search trains, short of the planned 5°. It
raised error by 1.58° in social codas off Dominica. A whale could sense
the magnetic field without expressing its direction in these intervals.

[Magnetic storms](magnetic.md) considered daily call statistics and
[sleepers](sleepers-face.md) tested resting posture. Here the question
is whether a shared timing pattern recovers absolute direction on another
date. We do not observe a destination or test what a listener heard.
All recordings were used before. [Local plans](https://github.com/eugeneasib/whales2human/commit/4cb99166f01ee37344ca0d5dadf0a6f5a87ba648)
were uploaded after scoring. The second plan followed the first result.

## Two different observations

In Norway, [S299R](../../SOURCES.md#s299r-regular-search-trains) gives
estimated travel direction at the start of regular echolocation trains.
We treated the published bearing as geographic and subtracted east
declination from [WMM2015v2](../../SOURCES.md#s2368m-field-models). In
Dominica, [S06](../../SOURCES.md#s06-depth-and-posture) gives the tag's
estimate of body orientation relative to its magnetic vector. We averaged
from 1 s before to 1 s after the start of a [S19A](../../SOURCES.md#s19a-retagged-deployment)
coda attributed to the wearer. These targets and sounds differ. We fit
separate models and never pool the scores.

For each completed sequence, add its first and median inter-click intervals
to a model of movement and context. This is retrospective decoding.
Train duration and median spacing are unavailable at onset. We predicted
the sine and cosine of direction, took the shorter angular error and
weighted deployment dates equally. Uniform random guesses average 90°.
Holding out whole dates keeps simultaneous tags together. In Dominica we
also excluded every test wearer's other rows from training. Recorded
identity and caller assignment remain uncertain.

## Norway

[Detailed results](../../experiments/acoustic-compass/result.json) ·
[Plan](../../experiments/acoustic-compass/PLAN.md)

From 9,391 rows we kept 2,186 regular trains on seven tags from five
deployment groups in 2017, spanning ten UTC dates. We used baseline and
post-exposure periods, with and without focal status. The authors report
sensor failures and position interpolation in 2016. We excluded that
year and tags with more than half of adjacent bearings within 0.01°.
In 2017 only sw17_184a failed that screen (95.1%). The cause is uncertain.

- Depth, pitch, vertical speed, state and duration gave **96.21°** error.
  Adding timing gave **92.94°**. All five groups improved, by 0.83° to
  5.59°. On sw17_191 the error was still 106.44°. Timing alone gave
  96.55°. With just the first gap and without duration and mean vertical
  speed the gain shrank to 0.82°.
- Rotate each group's headings together, preserving turns. In 277 of
  4,999 rotations the gain was at least as large (p = .0556). Both the
  5° gain and .05 criteria failed. Geographic bearings gave **92.90°**
  full-model error. Magnetic bearings failed to improve that by 1°.
- Model declination spanned 5.65° to 7.73° and varied by at most 0.61°
  per tag. A constant rotation would leave the fitted errors unchanged.
  This small spread makes reference frames hard to separate. IGRF-14
  gave 5.71° to 7.78°, with less than 0.009° change for depth. Estimated
  tracks can themselves depend on the tag's magnetic sensors.

Two secondary checks used a .025 cutoff each. Mean distance to the nearer
magnetic north or south direction was 45.31° against 45° for a random axis
(p = .5654). Navigation to a destination need not favour that axis.
The second check matched turns over 2–6 minutes to the [GFZ three-hour ap
index](../../SOURCES.md#s1481k-magnetic-index). We kept 1,819 of 1,820
overlapping pairs in 34 bins. After adjustment r = −.015, p = .586 against
180 whole-day shifts. Dropping each group gave −.141 to +.151. Only two
bins reached ap 30. A planetary index is a weak proxy for local disturbances.

## Dominica

[Detailed results](../../experiments/acoustic-compass/social.json) ·
[Extension plan](../../experiments/acoustic-compass/SOCIAL_PLAN.md)

Of 3,933 rows, 1,423 had focal labels. The [compass exclusions](../../discoveries/compass-repair.md),
[T-686 filters](../../SOURCES.md#t-686-context-sources) and interval checks
left 1,051. Stable, sufficiently level orientation at depth of at least
1 m left 644. Requiring five per tag gave **635 codas, ten tags, nine
dates and eight wearer labels**. The sensitivity excluding sw103a and
sw133a changes nothing because both are already absent. No gap is read
as silence and we cannot rule out misattributed calls or echoes.

- Movement and click count gave **73.81°** error. Adding timing gave
  **75.39°** and helped on two of nine dates (rotation p = .6600, or
  .6914 linking dates with shared wearers). On sw134 the error reached
  166.16°. Count and timing alone gave 76.88°. Even a constant direction
  learned on training rows gave 74.82° in a [post-score check](../../experiments/acoustic-compass/diagnostics.json).
  A common direction of travel can make beating 90° misleading.
- At 20–25 s from onset, 572 rows passed the follow-up check. The
  minimum per tag left 569 on eight dates. All input codas ended by
  2.76 s. Keeping the original direction gave **27.50°** error. The
  baseline including initial direction gave 29.33°, adding timing 29.26°.
  This descriptive comparison concerns body orientation, not travel to a goal.

## What survives

Separate implementations agreed on counts, primary errors and rotation
tails. Synthetic timing tied directly to direction was recovered within
1° on average. A [post-score refit](../../experiments/acoustic-compass/influence.py)
without the largest date in each set gave +2.01° gain in Norway
(1,454 trains) and −1.32° in Dominica (377 codas). These are checks on
reused observations. Geography, prey, currents and shared movements could
break the rotation assumption. Few dates and many nearby calls limit
precision. No claim follows about other ways of encoding direction.

The next discriminating test needs matched journeys with similar goals
in regions where magnetic and geographic predictions diverge, independent
tracks and a local field record. This result leaves the sense itself open.
