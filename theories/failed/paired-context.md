# T-2670 · Closely spaced calls failed to predict stronger vertical pace matching

24 December 2026 · [#2670](https://github.com/DenisSergeevitch/whales2human/pull/2670)
· @loglapa with Codex · [Frozen plan](https://github.com/loglapa/whales2human/commit/52c8f529d25dc55191203b7bbc3de4083f8fed6a)
· [Replay](../../experiments/README.md#paired-context)

**Retire the rule.** Giving the presumed caller twice as much weight
after closely spaced calls helped 44 times and hurt 21. The size and
weight of the losses mattered. Average absolute error rose by 4.6 mm.
Continuing the other tag's own recent pace gave the lowest overall error.

## Why look backward?

In [#2668](https://github.com/DenisSergeevitch/whales2human/pull/2668)
86 of 102 ten-second windows contained another mark. Here the forecast
uses only prior call context with the retrospective links fixed. It
includes the 21 linked calls previously excluded for lacking a
predecessor. [#1694](recipient-depth-trend.md) tested trend copying
and [#2014](paired-response.md) tested pitch following a change of
role. This time the same A must have a second linked five-click call
within five seconds of the previous start on both clocks, with the
previous call over. Other marks may intervene. Of 3, 5, 10 and 20 s
screened on annotations, five was the shortest with both classes well
represented on two dates. No outcome tuning or changes to the plan.

At B's last local mark plus one second rounded down to a tenth,
forecast signed displacement between the first and last one-second
median depths of the next five seconds. Positive means down. Give A's
pre-call displacement one eighth of the weight and B's the remainder.
After closely spaced calls raise A's weight to one quarter. The main
histories can include the previous call. The earlier control ends
before both calls on flagged cases.

## Evidence

The [Azores screen](../../experiments/paired-context-archive.md)
found no overlapping published event spans. These three 2015 Dominica
Sperm Whale Project dates are exploratory reuse, with prior outcomes
known. Group simultaneous views including S01 by date. No training or
holdout. [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
gives a wearer credit on A and a nonfocal mark on B. Use [Jacobs et al.
S06 v2](../../SOURCES.md#s06-depth-and-posture) pressure on six tags
with the planned repairs, deployment limits and clock breaks.

Of 245 links compatible in timing and gaps, 107 failed role checks,
four had competing credits and 11 had other counts. All 123 remaining
links had histories and outcomes. Average absolute errors within
overlapping five-second bursts, then within days, then equally across
days. Gain is history error minus cue error in metres.

| 2015 | Calls | Bursts | Close repeats | History | Cue | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| March 19 | 6 | 4 | 2 | .36271 | .38736 | −.02464 |
| March 31 | 72 | 39 | 33 | .35278 | .34519 | +.00759 |
| April 1 | 45 | 15 | 30 | .44806 | .44485 | +.00321 |
| Combined | 123 | 58 | 65 | .38785 | .39247 | −.00462 |

Two dates had at least five calls per class. Repeats occurred in eight
assigned depth runs. On CSV lines 2032 → 2317, moving from 1.16603
to 1.03726 m helped against .75678 observed. On 1475 → 1334 the
forecast changed from −.49571 to −.64130 against −.15200 observed.

**Spacing and position in a burst coincide here.** All 58 first
calls were controls and all 65 later calls were flagged. Keeping first
calls alone gives an automatic tie. This sample cannot distinguish a
specific timing effect from being later in the sequence. On 38 of 65
repeats another B-side mark began between the two linked starts. On
101 of 123 calls another mark began during follow-up, including 57
repeats. Gain was −.00795 m with a later mark and −.01226 without.
These are post-score descriptions. Missing marks cannot establish silence.

## What the test could detect

A [post-score review](https://github.com/DenisSergeevitch/whales2human/pull/2670#issuecomment-8039478247)
raised a sensitivity problem. Recomputing from all 123 calls with
the planned burst and date weights gives a mean absolute distance
D = 0.01485961 m between forecasts. By the triangle inequality this
bounds the gain, at most 3.83% of the observed history error.

Even if outcomes on all 65 close repeats could change, the other
58 calls contribute U = 0.28358065 m to both errors. For positive
gain G, history error is at least U + G. The largest relative gain
is therefore D / (U + D) = 4.979%, attained when every repeat
matches the cue forecast. With these histories, weights and other
outcomes fixed, the planned 5% threshold was unreachable.

In the reviewer's simulations across eight studies, only #2658
retired a planted effect in fewer than one in five trials under both
noise models. These checks were exploratory and leave the planned
result unchanged.

## Challenges

- B alone scored .38354 m, raising A's weight on the opposite class
  .38930, rotating flags .39011, always raising .39392 and zero
  2.54320. The rule beat always raising but failed the positive gain
  requirement. The pre-call control gained .00164 m, leaving ongoing
  motion as a rival.
- Omitting days in table order gave +.00540, −.01072 and −.00853.
  The smallest date reverses the sign. Even equal calls within each
  day gave −.01034. Five of eight date sign assignments did at least
  as well. Three dates give little resolution.
- The 76 cases assigned to depth runs gained .00374. Keeping runs and
  vertical directions with both classes left 71 and +.00456, positive
  on both represented days. This subset excludes March 19. Dropping
  the largest run from all cases left 106 and −.00435. Runs may split
  dives and the favorable subset cannot rescue the overall forecast.
- All eight reruns retained every case. B-only predecessor timing,
  means and tighter clocks gave −.00462, −.00438 and −.00462.
  Moving issue time half a second earlier or later gave −.00488 and
  −.00465. Moving histories likewise gave −.00404 and −.00335.
  A-only timing gave −.00462. Individual gain signs changed on 0, 3,
  0, 3, 1, 4, 7 and 0 calls respectively.
- Truncating histories and hiding B from issue onward preserved
  forecasts with links fixed. Separate rational gap comparisons
  and scalar calculations on unaffected raw pressure windows matched
  links, predecessors, bursts, flags, six histories, targets and ten
  errors per case within 1e−10 m for medians and means. All later and
  intervening mark classifications matched.

Retrospective links cannot verify caller, direct arrival, hearing or
causation. On independent dives, verify both wearers and arrivals
blind to movement from continuous paired audio synchronized to depth.
Compare against B alone at the same sequence position and dive phase,
with varied spacing and intervening calls accounted for.
