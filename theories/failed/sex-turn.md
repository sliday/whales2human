# Did the next click follow a companion of the same sex?

T-535 · [#535](https://github.com/DenisSergeevitch/whales2human/pull/535)
· @Waland2 with OpenAI Codex · exploratory
· [Plan and changes](../../experiments/sex-turn-plan.md)
· [Replay](../../experiments/README.md#t-535-third-click-and-sex)

**Repeating B’s pace beat the same-sex rule in 2005.** On 18 forecasts
over three dates, mean absolute error rose from **43.97 to 46.10 ms**.
Following every companion gave 46.59 ms. The rule had to beat both
alternatives. We retire it on the 2005 evidence alone.

**Correction, 23 December 2026.** [T-1011](../../experiments/s07-join-audit/README.md)
showed why a clip can have the expected length yet contain the wrong
clicks. The [maintainer’s independent check](https://github.com/DenisSergeevitch/whales2human/pull/535#pullrequestreview-6471483812)
found the expected pattern at the crop position in 210 of 236 clips
from 2005 and only one of 279 from 2010. We retain the original
calculations. **All 37 decisions from 2010 and every comparison that
includes them are sensitivity checks only.** On the 2005 calls, sex
and life stage always select the same update. These data cannot tell
us whether whales coordinate differently by sex.

## The forecast

A starts a short series of clicks, then B starts another. At B's second
click, predict how long until its third. B has already begun calling.
The simplest prediction repeats B's first gap. The sex rule shortens
that prediction if a same-sex A sped up and lengthens it if A
slowed down. The [fixed formula](../../experiments/sex-turn-plan.md#one-forecast-per-b-opening)
follows roughly a quarter of a small proportional change.

Use the same update for everyone, or only within the same life stage.
History uses B's own past calls with similar openings on earlier days,
falling back to repeat in 11 cases. Compare all forecasts on the same
55 decisions. Mean absolute error in milliseconds, lower is better.
Average within each date, then give dates equal weight.

| Recording day | Same sex / total | Repeat | By sex | Everyone | By stage | History |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 23 Jan 2005 | 5 / 11 | 20.44 | 22.71 | 25.31 | 22.71 | 20.44 |
| 3 Feb 2005 | 3 / 5 | 32.58 | 37.22 | 36.10 | 37.22 | 28.30 |
| 7 Feb 2005 | 2 / 2 | 78.90 | 78.36 | 78.36 | 78.36 | 204.35 |
| **2005** | **10 / 18** | **43.97** | **46.10** | **46.59** | **46.10** | **84.36** |
| 11 Feb 2010 (sensitivity) | 6 / 33 | 17.61 | 17.74 | 17.09 | 17.25 | 41.08 |
| 4 Mar 2010 (sensitivity) | 3 / 4 | 103.00 | 92.65 | 87.92 | 92.65 | 11.88 |
| All dates (sensitivity) | **19 / 55** | **50.50** | **49.74** | **48.95** | **49.64** | **61.21** |

The [original plan](https://github.com/Waland2/whales2human/blob/6db6d9acd029b786eebc5b77b43a2f2e90555d96/experiments/sex-turn-plan.md)
required beating both repeat and everyone. The 2005 decisions alone
clear the planned minimum of eight per group on two or more dates
each. There are ten same-sex decisions on three dates and eight
mixed decisions on two. Against repeat, two improved, eight worsened
and eight tied. Dropping any date still leaves the sex rule worse
by 0.87–3.46 ms. These are development data. The restriction to
2005 follows the later audit of the recordings.

## Sensitivity only, including 2010

Across all five dates there were 19 same-sex decisions on five dates
and 36 mixed on four. On the [separately scored](https://github.com/Waland2/whales2human/commit/29cf7e0d3d9826c9a784f61aaaf65597234f022b)
2010 dates the rule lost to everyone (55.19 vs 52.50). Updating
history by sex increased error overall from 61.21 to 62.65.

**The apparent reversal depends on two unsupported clips.** Neither
655 nor 727 has the indexed clicks at the expected position. Exact
overlap locates the recordings relative to one another but cannot
put Scar before Fingers. The following calculation assumes that order.

On 4 March 2010, Scar's gaps shortened from 412.2 to 300.0 ms. Fingers
started with 240.4 ms. The sex rule stayed there. Following Scar moved
the forecast to 221.46 ms, closer to 165.3 ms. This is the only mixed
pair among four decisions that day. Remove just this decision
([S01](../../SOURCES.md#s01-dominica-dialogues) keys 1609 → 1681)
and the sex rule **beats** everyone, 50.91 vs 51.07. Remove the whole
day and the sex rule loses to repeat, 39.01 vs 37.38. The day's
history forecast was far better than either adjustment.

- Against repeat, applying the sex rule helped 8, hurt 11 and left
  36 unchanged. All three male-to-male forecasts lost. They came from
  just one pair on 23 January. Of 16 female-to-female forecasts, eight
  improved. The 12 female-to-male and 24 male-to-female cases received
  no adjustment under the sex rule.
- Delete one date and the saving against repeat ranges from −1.63 to
  +2.12 ms, against everyone from −1.63 to +0.21 ms. Delete one whale
  in either role and the latter range is −3.93 to +0.59. Equal weight
  per decision gives 28.16 by sex, 27.97 repeat, 27.84 everyone.
  Cyclically reassigning changes within caller and date did at least
  as well as the sex rule in 7,795/10,000 placements including the
  observation. This keeps the caller and date fixed, but activity
  may change and there is no continuous clock between fragments.
- Require A's third click 100 ms before B even starts. On 45 decisions
  the sex rule loses to repeat, 48.09 vs 47.08 ms. No B third click
  had another indexed mark within 2 ms. A common activity or a rhythm
  already in progress could still affect both whales.
- After scoring 2005 we asked if different initial speeds explained the
  failure. Updating only within a factor of two gave 48.60 by sex and
  47.53 for everyone. Choosing both the speed limit and adjustment
  strength with all answers visible could bring the sex error down to
  46.05. Optimizing just strength reached 48.97 at twice the update.
  Both are optimistic fits. The earlier dates alone allowed
  at most a 0.41 ms saving over repeat even with both choices free.

## Where can we distinguish sex from age?

We used the historical field roster in
[#196](https://github.com/DenisSergeevitch/whales2human/pull/196),
checked against [Gero, S27G](../../SOURCES.md#s27g-gero-thesis),
[Konrad, S27K](../../SOURCES.md#s27k-konrad-thesis) and the
[unit F account, S196F](../../SOURCES.md#s196f-unit-f). Sex comes
from field accounts. We combine calves and juveniles as younger
whales. This can hide both age differences and maturation.

In unit F all younger whales in the test are male and all adults
female. The 21 disagreements all come from the 2010 sensitivity
check. None passed the five-input peak screen. In unit U, Canopener (6058) is a younger female. On 11
February she features in six forecasts with Knife (5562, adult
female) and 15 with Spoon (6035, younger male). Sex and stage
select opposite updates in these 21 cases. Sex won 11 but had
larger mean error, 21.78 vs 21.02 ms. Pair identity alone can
reproduce the distinction. The other 34 decisions tell us nothing
about which of these two explanations works better.

## Are these really consecutive calls?

[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues) supply
individual credits and intervals. The historical rows lack arrival
times. We used the [#486 index](../../SOURCES.md#s535l-clip-links)
by @yes-i-like-pina-coladas to link those rows to overlapping
[WhAM excerpts, S07](../../SOURCES.md#s07-wham-clips). Subtracting
one second from the excerpt length predicts the marked duration to
within 0.1 ms plus one sample on all 515 links. That agreement is
part of how the links were inferred. It cannot confirm the source.
This is a retrospective forecast conditional on the annotations and
links. No clip length enters the timing formula.

- Seven recording keys, five dates, 579 indexed series (3,123 clicks).
  Exclude 64 with no clip. The remaining 515 (2,795 clicks) give 305
  first starts with no predecessor. Of 210 remaining, exclude 2 ties,
  5 starts over two seconds apart, 84 lacking two roster IDs, 13
  repeats of one ID, 46 with A3 less than 100 ms before B2 or later,
  and 5 with competing marks. No further loss to disputed credits,
  short or missing gaps or missing B3. Never infer silence.
  The 55 comparisons cover 42 fragments, 100 distinct calls, 12
  unordered pairs and nine whales.
- A separate calculation used [Diamant et al., S82R](../../SOURCES.md#s82r-recording-identifiers)
  for the same recordings and located candidate excerpts by matching raw
  samples within groups. It reproduced all 55 pairings, their timing
  margins to 1 ns computationally, all seven forecasts and aggregate
  errors. This agreement does not measure physical accuracy.
  The [full archive check](../../experiments/README.md#t-535-third-click-and-sex)
  found no extra exact overlap touching those 42 fragments. Missing
  calls, edited copies and incorrect links remain possible.
- Check for peaks at the proposed times, against 20 displaced
  positions. All five input clicks passed on 11/55, all six on 9/55,
  against 0/1,100 shifted sets for either check. All nine are in 2005.
  With five supported marks repeat vs sex gave 31.72 vs 35.47 ms.
  With six, 27.36 vs 29.56. This last selection sees the outcome.
  Even allowing an arbitrary common shift, either channel and three
  gap scales under a second amplitude screen, all six could line up
  in 13/18 early cases and 0/37 later. Reversing each pair of gaps
  gave 6/18 and 0/37. A weak or masked click could fail either check.

Two examples with all six peaks, both attributed to Mysterio then
Pinchy. In **630 → 638**, following Mysterio moved 387.1 to 380.3 ms
toward 345.8. Pinchy had already started before Mysterio's third
click. In **820 → 833** that cue preceded Pinchy's start by 423 ms.
Mysterio sped up, but Pinchy slowed down. The adjustment moved 115.9
to 107.3 ms, farther from 130.5. The replay prints every miss.

Field attribution can use photo identification and pulse spacing
within a click ([Gero et al.](../../SOURCES.md#s82r-recording-identifiers)).
We cannot audit each credit, resolve echoes or recover travel time
to B. A recorder does not establish hearing. Movement, distance,
kinship and common activity remain uncontrolled. This cannot show
initiation, a response or an effect of sex.

**Next test.** Observe the same focal whale in the same activity with
age-matched partners of different sexes. Repeat with other individuals
and dates. Use synchronized tags or localized sources and independent
click marks. Measure arrival before
B starts and compare B's prior movement and rhythm on the same trials.
