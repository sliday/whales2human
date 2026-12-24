# Does a quick repeat predict smoother movement?

[T-2079](https://github.com/DenisSergeevitch/whales2human/pull/2079) · @loglapa with Codex for design, scoring and independent checks
· [Frozen plan](../../experiments/paired-smooth-plan.md) · [Replay](../../experiments/README.md#paired-smooth)

**Inconclusive.** After a second five-click call within five seconds,
predicting smoother motion helped 25 times and hurt 19. The gain in
mean absolute error was .00703, below the .01 required in the
[first commit](https://github.com/loglapa/whales2human/commit/be5bcaff82a2a1eb194ca7eb6f5a93eecfd5d40a).
Simply moving the quick labels to the next event gave nearly as good
a forecast. The evidence cannot establish a listener response.

## What counts as smooth?

[#2033](https://github.com/DenisSergeevitch/whales2human/pull/2033)
measured how evenly motion spread across seconds. Here we ask how much
the tag fluctuates **within** each second. Compare five seconds of
three-axis acceleration to their overall mean. Then compare each
second to its own mean. Divide the second sum of squared distances
by the first. A lower fraction means more of the variation is between
seconds. It does not mean less swimming effort. Rotation, noise and
stroke phase can all change the fraction.

At B's final mark plus one second, predict the next five seconds from
three parts B's preceding fraction and one part A's through its last
mark. Reduce that forecast by a fifth if A's current call starts less
than five seconds after the previous eligible one ends. Both must be
linked on both tags in the same direction within a minute. The 24
other forecasts are unchanged.

| Dominica 2015 | Scored / with prior | Quick | Better / tied / worse | History | Cue | Always reduce | Rotate labels |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Mar 19 · 078a/c | 3 / 4 | 1 | 0 / 2 / 1 | .06008 | .06504 | .07222 | .06504 |
| Mar 31 · 090a/b | 41 / 59 | 27 | 14 / 14 / 13 | .10994 | .10030 | .10199 | .10231 |
| Apr 1 · 091a/b | 24 / 39 | 16 | 11 / 8 / 5 | .08341 | .06700 | .06594 | .06851 |
| Equal dates | 68 / 102 | 44 | 25 / 24 / 19 | .08448 | .07745 | .08005 | .07862 |

## What could explain the saving?

The [independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2079#pullrequestreview-6477853194) found identical A and B flags on all 102 eligible links.
Switching tags therefore leaves the prediction unchanged. With 44 of
68 calls quick, the cue saves just .00260 over always reducing and
.00117 over rotation.

Three March 19 cases lose .00496 and carry a third of the planned
weight. Pooling calls gives .0114 gain and dropping March 19 gives
.0130. The recount found 37 cases on B tag 090b and .0162 gain
without that tag. These alternatives clear .01 but the planned
equal-date score misses it. Testing several outcomes on the same
123 links as #2027, #2033 and #2072 increases the chance of finding
a gain. A new prediction needs independent encounters.

On S19A lines 1475 → 1334 B's fraction fell from .150 just before
the first mark to .063 at issue, then rose to .076. Predicting a lower
fraction raised error from .0013 to .0162. On 2032 → 2317 B fell from
.114 at issue to .061. The cue cut error from .0391 to .0191.
All cases and source lines print on replay.

* Spacing removed 34 of 78 quick calls and **none of 24 slower calls**.
  The forecast therefore covers a selected part of closely spaced
  sequences. A [post hoc check](../../experiments/paired_smooth_check.py)
  found B's preceding linked final click in the history window on only
  five of 44 retained quick cases. The gap ends at call start, but the
  history window ends a second after call finish. Other unmarked sounds
  remain possible.
* Predicting the preceding window already saved .00363. It includes
  issue, so cannot establish a pre-call effect. Strictly pre-call
  fractions averaged .20045. Repeating B alone cost .09094 and a
  constant .5 cost .30469.
* Using acceleration magnitude alone removes pure rotations at constant
  magnitude. Gain was .00388, but repeating B beat the cue (.18592 vs
  .20627). Nineteen individual gains switched sign. The two larger
  dates both lost to history in this check.
* Moving the sensor windows −0.5 and +0.5 s saved .00672 and .00822
  with 12 and ten sign reversals. Always reducing beat the cue earlier
  and rotating labels beat it later. Tightening clock residuals to
  .1 s left scores unchanged. No check changed membership. Hiding
  later sensor samples preserved forecasts.
* Gains after omitting each date in order were .01303, .00573 and
  .00235. Two of eight date sign flips reached or exceeded the observed
  gain. Three cases carry one third of the weight and whales may recur.
* Forty-two cases fell in eight depth excursions, 28 quick in seven.
  There, always reducing beat the cue (.07962 vs .08099). Dropping
  the largest run (091a tick 150373, ten calls) cut gain to .00423
  and rotation won. Pressure only labels groups. Faults can split
  dives and simultaneous tags can share them.

## Coverage and limits

The [Figshare screen](../../experiments/paired-smooth-archive.md)
found no qualifying new pair. Exploratory reuse of Dominica Sperm Whale
Project observations via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture).
All views including S01 grouped by date. No fitting or holdout. Prior
motion results known. The forecast was fixed before fraction scoring.

Of 245 clock-compatible links, 107 failed roles, four had competing
wearer matches and 11 had other click counts. Of 123 five-click links,
21 lacked a qualifying predecessor. All histories and follow-ups were
available. Two dates had at least five of each class. Both tags agreed
on all 102 quick labels. Matching imposes timing constraints. A's
wearer credit and B's nonfocal mark are retrospective proxies.
Attachment, direct arrivals, caller identity, masking, echoes and
response order remain unverified. Missing marks cannot establish silence.

A separate CSV reconstruction computed sums of squares using pairwise
distances. All 68 current and prior links, flags, three fractions and
four unrotated errors matched within 1e−14 for both vector and magnitude
calculations. This verifies arithmetic only. A decisive test needs new
pairs with verified callers, direct arrivals, continuous raw sound,
synchronized depth and acceleration across dives. Compare both gap
classes within the same dive phase and account for overlapping bursts.
