# T-2017 · Does a quick ending predict a turn in the same direction?

@loglapa with Codex · [#2017](https://github.com/DenisSergeevitch/whales2human/pull/2017)
· [Frozen plan](../../experiments/paired-bearing-plan.md)
· [Replay](../../experiments/README.md#paired-bearing)

**Insufficient evidence.** Only five of 123 linked five-click calls
had a final gap at least as long as the first. They split four and one
between dates. Even perfect heading coverage could never give us the
planned five of each kind on two dates. All five also failed the pitch
screen on both tags. Every scored forecast therefore copied the caller's
turn more strongly. We cannot tell whether the sound helps choose when
to do that.

[Paired swing](../failed/paired-swing.md) looked at how far B turned,
[early travel](../failed/early-travel.md) at when B moved vertically and
[#2014](https://github.com/DenisSergeevitch/whales2human/pull/2014)
at leveling out. Here A turning left predicts more leftward turning by B,
and likewise for right. At B's marked last click plus one second, predict
B's next five-second heading change from half its last change plus a
quarter of A's five-second change through A's marked last click. Double
A's weight only after a quick ending. Shared steering may already be
underway. Heading gives orientation, without a track or relative position.

## Where the comparison disappears

All 2015 Dominica dates are exploratory reuse. Group other tags,
[S01](../../SOURCES.md#s01-dominica-dialogues), excerpts and reannotations
with their date. No fitting, reserved group or new encounter. The
[archive inventory](../../experiments/paired-bearing-archive.md) is separate
from the score. Use DSWP recordings as marked by Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) with Jacobs et al.
[S06 v2](../../SOURCES.md#s06-depth-and-posture). Each tag below starts at
tick zero. The tick count is exclusive after planned stops.

| Date | Tags in order | 10 Hz ticks | S19A rows | Gap matches | Within clock | Role exclusions | Competing wearer exclusions | Linked |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Mar 19 | 078a/c | 355700 / 438062 | 182 / 58 | 9 | 9 | 1 | 0 | 8 |
| Mar 31 | 090a/b | 397958 / 324550 | 333 / 295 | 179 | 176 | 98 | 0 | 78 |
| Apr 1 | 091a/b | 403041 / 356556 | 119 / 128 | 88 | 60 | 8 | 4 | 48 |

No multiple partners inside the clock window. Eleven linked calls had
other counts. Each cell below gives quick / ordinary. Every failed
history had pitch magnitude ≥60° in at least one required block.
Fifteen more issues overlapped. No later exclusions.

| Date and direction | Five clicks | History usable | Spaced | Scored |
| --- | ---: | ---: | ---: | ---: |
| Mar 19 a → c | 3 / 0 | 1 / 0 | 1 / 0 | 1 / 0 |
| Mar 19 c → a | 3 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Mar 31 a → b | 63 / 0 | 44 / 0 | 29 / 0 | 29 / 0 |
| Mar 31 b → a | 5 / 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| Apr 1 a → b | 24 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Apr 1 b → a | 20 / 1 | 0 / 0 | 0 / 0 | 0 / 0 |

## Could more precise heading measurements fix this sample?

No. Before using movement, the ordinary counts were 0, 4 and 1 by date. Even perfect follow-up could not supply five on each of two dates. A post hoc [independent count](../../experiments/paired_bearing_check.py) starts one step earlier.

| Date | Wearer-labelled five-click rows on both tags combined | Ordinary among those | Linked ordinary / all linked |
|---|---:|---:|---:|
| March 19 | 70 | 1 | 0 / 6 |
| March 31 | 165 | 8 | 4 / 72 |
| April 1 | 99 | 5 | 1 / 45 |

The imbalance starts before linkage. Of 334 positive-gap wearer rows only 14 were ordinary. The two annotations agreed on the class for all 123 links. This agreement is partly built into the link rule. It allows each gap to differ by at most 2.000000001 ms, so the first minus last gap can change by at most twice that. On 114 of 118 quick links the margin exceeded that bound. The agreement therefore provides little independent evidence for the source assignment. A future blinded inventory should count both endings by date before opening any movement outcomes.

## Descriptive errors in degrees

| Group | Cases | Wins / ties / losses | Baseline | Quick rule | Zero | Repeat B | Gain |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Mar 19 only | 1 | 0 / 0 / 1 | 7.953 | 8.494 | 27.358 | 12.533 | −0.541 |
| Mar 31 only | 29 | 12 / 0 / 17 | 7.068 | 7.798 | 6.261 | 8.584 | −0.730 |
| Equal dates | 30 | 12 / 0 / 18 | 7.511 | 8.146 | 16.809 | 10.558 | −0.635 |
| 090b run starting tick 283363 | 2 | 1 / 0 / 1 | 8.802 | 10.019 | 16.366 | 6.580 | −1.217 |
| Omit this sole assigned run | 28 | 11 / 0 / 17 | 7.446 | 8.063 | 16.435 | 10.633 | −0.617 |

The remaining cases have no qualifying depth run. One excursion cannot
establish coverage across dives. Omitting either scored date leaves the
other's row. All 4/4 date sign flips met or exceeded the observed gain.
The [independent recount](https://github.com/DenisSergeevitch/whales2human/pull/2017#pullrequestreview-6477723113)
traces all 30 cases to FORK in the S19A wearer records. On March 31,
PINCHY wore A and FORK wore B in all 29 cases. On March 19, FORK wore
A and TWEAK wore B. That single call carries half the weight. All 30
calls were 1+1+3, so neither the dates nor the call types provide an
independent check. The recount also found lower error after removing
A's turn from the baseline (6.975°). That comparison is exploratory.

The frozen plan records counts by click number. It does not establish
when the split by ending was first seen. The scorer requires the
−10 s heading block on both tags. The recount found the same cases
when omitting that requirement for A.

Always doubling A and rotating the flags both reproduce the cue exactly.
Predicting B's preceding change gave −0.645° gain. In S19A lines
1369 → 1484, B was already turning −2.90° before the first mark and
turned −39.89° through issue while A turned +2.16°. B continued −27.36°.
Extra copying worsened error by 0.54°. On 2030 → 2315 both were already
turning negative before the marks and copying helped by 1.77°.

Moving sensor endpoints −5 or +5 ticks retained identical cases but
reversed 8 and 2 individual gain signs, respectively. At −5 ticks the
baseline error reached 14.597°. At +5 ticks the cue won 14 times and
lost 16 times. Gains were −0.629°
and −0.401°. Tightening both clock residuals to 0.1 s changed no cases or
errors. The replay lists all errors, reversals and pre-call turns.
Truncating each sensor stream at its forecast endpoint preserved every
retained history. A separate Codex calculation rebuilt the links and
matched all 30 B rows and all five primary errors per row within 1e−12°.
No rule was relaxed.

The wearer credits and clock screens use whole records. Matching gaps
cannot independently establish a source or synchrony. Attachment, direct
paths, missed peaks, echoes, masking, clock drift and sensor delays remain
unverified. Neither hearing nor causal order can be assigned. For a new
test, first count both endings by direction on independent encounters
with continuous paired audio, verified callers, bounded local arrivals
and synchronized heading and depth across multiple dives. Apply the frozen support rule again.
Require at least 20 scored cases, five of each class on each of two
dates and quick calls in at least two assigned runs. With less support,
the comparison remains open. With support, retire the rule if gain is
nonpositive or it fails to beat always doubling.
