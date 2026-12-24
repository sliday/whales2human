# T-191 · Does a more recent feeding buzz predict departure?

**The forecast failed.** In four [Norwegian experiments](../../SOURCES.md#s160w-norway-2019-paired-tags),
the shallow whale departed in **4 of 84** forecasts when the other
whale's rapid feeding clicks were more recent and **9 of 86** when
they were older. Raising the chance of departure for the more recent
buzz increased prediction error in three experiments. Counting the same
buzz twice can make a delayed response look more plausible than it is.

## One buzz, two wrong adjustments

On September 16, 2019, tag 259b had a minute with a buzz start between
two minutes without one. The same marked minute (row 16602) supplied
both forecasts on tag 259a. Times below are relative to the first decision.
Rows count from 1 in the released `mtab`, before any filtering.

| Decision on 259a | Rows on 259b | Both whales' history | With buzz order | Depth now → one minute later |
| --- | --- | ---: | ---: | ---: |
| Row 16305 | 16601–2, newer | 15.8% | 21.0% | 0.29 → 0.14 m |
| One minute later, row 16306 | 16602–3, older | 18.7% | 14.0% | 0.14 → 32.20 m |

The rule raised the forecast while the whale stayed shallow, then
lowered it just before departure. These were the only two decisions
in experiment 9. Giving each experiment equal weight as planned gave
this one episode **93% of the net increase in error**. Leaving it out
still increased error, from .062890 to .064051.

## What was predictable at the surface?

A is the whale producing the buzz. B is the potential listener.
At a minute boundary B had two consecutive depth samples at most 10 m
and had deepened by at most 2 m. Predict whether B will be at least
30 m deep one minute later. This endpoint can miss a brief excursion
and does not require a long dive. Take two consecutive minutes on A
ending 66.2–113.8 s before the decision. Compare a marked buzz start
in just the second minute (01) with one in just the first (10).
A zero can include ongoing clicks. We count minutes with starts, so
the number of starts within a minute can differ.

The [plan](../../experiments/surface-buzz-plan.md) fixes three forecasts.
H uses B's time shallow, depth, motion, detected strokes and recent buzz
activity. C adds A's motion, strokes, earlier buzz activity and the
number of positive minutes in the window. F multiplies C's odds of
departure by √2 for 01 and divides by √2 for 10. At equal C this gives
twice the odds for the newer buzz. Lower mean squared probability error
(Brier score) is better.

| 2019 experiment and tag pair | Shallow spells | Newer, departures / cases | Older, departures / cases | H | C | F |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 · Aug 29, 241a/b | 23 | 1/36 | 5/42 | .062925 | .065250 | .067661 |
| 3 · Sep 1–2, 244a/245a | 6 | 1/13 | 1/12 | .073507 | .074781 | .075902 |
| 8 · Sep 12, 255b/c | 13 | 2/34 | 2/31 | .045523 | .048640 | .048590 |
| 9 · Sep 16, 259a/b | 1 | 0/1 | 1/1 | .323618 | .343083 | .391990 |
| Counts and equal-experiment errors | **43** | **4/84** | **9/86** | **.126393** | **.132939** | **.146036** |

The dates are attachment dates. Both directions and any overnight data
stay together. A spell is a run of consecutive shallow samples within
coverage. Seven wearers supplied forecasts as B. There were none on
259b. All four experiments had both orders and departures. We required
at least three such experiments, 80 forecasts and ten departures.

F helped 81 times and hurt 89. Averaging minutes within each order, error
rose from .040374 to .041156 for newer and .086225 to .089074 for older.
At a .5 cutoff both C and F missed all 13 departures
and gave no false alarms. Time shallow alone gave .167481. Always raising
the odds gave .123720 and reversing the rule gave .119896. Even for a
smaller effect, the derivative of mean log loss at zero adjustment was
+.132172. Convexity rules out a gain in **log loss** for any positive
common step added to C's log odds for 01 and subtracted for 10.

## Why the older count is tricky

[Post hoc](../../experiments/surface-buzz-plan.md#after-transfer), 48 of
122 distinct positive minutes supplied **both** a newer and an older
forecast. A departure on the first would put B too deep to qualify for
the second. Within this selected subset the newer count must be zero.
The older count was six. Among minutes used only once the counts went
the other way, 4/36 newer and 3/38 older. Neither split is a prospective
comparison because later eligibility determines reuse.

Of 50 newer cases followed on A by a zero, two illustrate who drops out.
At B row 583, depth went from 0.27 to 47.41 m. At 5433 it went from
1.86 to 6.56 m, too fast to qualify again. Keeping the first use of each
positive minute without looking ahead still increased error on 122
forecasts, .045604 to .050357. This selection issue limits interpretation
of the raw counts. It does not invalidate the original minute forecasts.

## Challenges

| Check | Forecasts | Departures | C | F |
| --- | ---: | ---: | ---: | ---: |
| B did not deepen in the previous minute | 58 | 2 | .174156 | .193433 |
| B shallow at all samples back four minutes | 111 | 13 | .159414 | .173077 |
| Shift A clock −20 s and reselect | 167 | 11 | .122078 | .134454 |
| Shift A clock +20 s and reselect | 168 | 14 | .141753 | .154325 |
| Keep disjoint A windows in time order | 105 | 4 | .027256 | .031888 |
| Omit B's stroke features | 170 | 13 | .163887 | .167344 |
| Weight minutes equally, post hoc | 170 | 13 | .063569 | .065397 |

Dropping one experiment left excess error .001161–.017480. Dropping one
shallow spell left .001161–.013548. Rotating orders within each spell
could move 167 labels. In 1,761 of 1,999 draws the saving was at least
as good (add-one tail .881). These rotations keep B's trajectory and
the local order sequence around a circle, but can break A's connection
to its own movement. Four experiments give little population precision.

**Swap the whale.** Tag 254a from experiment 7 ran during part of
experiment 8. Both choices of A qualified at 14 identical times on B,
agreeing in order seven times. C to F gave .049478 to .061032 with
the original partner, .054453 to .047711 with 254a. Changing only
the order at fixed original C gave .038371. On the sole departure
(255c row 15291), 255b rows 14281–2 said older while 254a rows
13863–4 said newer. A simultaneous substitute can win here. We have
no evidence either whale was in earshot.

## Coverage and limits

Trained only on [Isojunno's tables](../../SOURCES.md#s148m-norwegian-minute-records)
from July 18, 2005 and July 1 and 5, 2017. Use the [2017 first pass
times](../../SOURCES.md#s101t-paired-tag-times) and within-release clocks.
The common 2005 offset discussed in [#100](buzz-depth.md#hour-labels)
cancels. Of 6,895 B rows, exclude 2,952 for history or period, six for
follow-up, 2,948 for depth, 29 for deepening and 121 for A coverage.
Fit on 839 with 28 departures, including tied windows. See the
[development decisions](../../experiments/surface-buzz-plan.md#development-decisions-before-the-2019-test).

In [Wensveen et al.](../../SOURCES.md#s160w-norway-2019-paired-tags) use
the baseline mask on both tags. Of 8,774 B rows the same exclusions
remove 1,921, 25, 5,167, 74 and 684 respectively. Of 903 left, abstain
on 647 double zeros and 86 double positives. No inferred behavioral
state enters. We rely on field assignments and the teams' acoustic
audits of wearer clicks. We cannot check echoes or direct arrivals
from minute tables. A surface turn may have begun between samples.
The baseline mask cannot exclude shared prey, similar dive cycles or
incidental sonar. Only four groups and 13 departures limit generalization.

This exploratory extension of [T01](../current/dive-intention.md)
uses deployments from [#148](https://github.com/DenisSergeevitch/whales2human/pull/148),
[#160](https://github.com/DenisSergeevitch/whales2human/pull/160),
[#163](https://github.com/DenisSergeevitch/whales2human/pull/163)
and [#179](https://github.com/DenisSergeevitch/whales2human/pull/179).
It tests a feeding cue at the surface and leaves the social coda question
open. On new synchronized tags, start once per isolated buzz received at
B, check pitch before arrival and follow B for two minutes even if it
dives in the first. Measure range and prey conditions.

@Waland2 with OpenAI Codex · [PR #191](https://github.com/DenisSergeevitch/whales2human/pull/191)
· [Replay and independent check](../../experiments/README.md#buzz-timing-and-departure)
