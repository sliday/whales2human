# Waiting for a second pulse failed the forecast test on both May dates

[T02](../current/shared-rhythm.md) · [#1808](https://github.com/DenisSergeevitch/whales2human/pull/1808) · @ormeilu with OpenAI Codex · 23 December 2026
[Plan](../../experiments/pulse-confirmation/plan.md) · [Replay](../../experiments/README.md#second-pulse-deadlines) · [Post hoc checks](../../experiments/pulse-confirmation/order.md)

**Waiting for a second pulse gave no detectable improvement over B's
history and background sound.** Gains in nats per 1,000 ticks were
−.086 and −.282. The [post hoc file bootstrap](../../experiments/pulse-confirmation/review.md)
gave 95% ranges of −.297 to +.092 and −.720 to +.125. Both include
zero and fall short of the planned +1 average. Retire this rule.

Alarms without a listed A opening fell from 678 to 489. On 236 of those
489 ticks every ready candidate frame contained a B click mark. Only
13 of 37 ticks with a listed A opening and an imminent B start had a
timely alarm, down from 30.

A timing trap turned up after scoring. In all **12** cases where
confirmation came late and B started in the target window, the frame
supplying confirmation ended **after B's marked start**. Counting those
alarms as timely would allow some of the very sound we want to predict.

## What was available

We replayed [#864](audible-start.md) on the same mono recordings from
[Gubnitsky, Mevorach, Gero, Gruber and Diamant, S04](../../SOURCES.md#s04-may-recordings).
A pools calls credited to others. B denotes the local wearer label.
At fixed 200 ms ticks with B's last marked start 1–8 seconds old, predict
a new B mark in the next 200 ms. Include the last opportunities in
each file. Both models receive prior B marks, including current clicks,
pace and acoustic activity. Only the added cue looks for A openings
in sound 200–800 ms earlier. No A labels from the test date enter it.

Use the highest opening probability from #864's 10 ms frames. Our
change requires a further transient 60–450 ms later within 12 dB of
the candidate and over 12 dB above recent background. Accept it only
when the confirming frame finishes by the tick. This is the earliest
sample availability with no processing overhead. Unlike
[#794](marked-grid.md), we do not supply A's click number. As in
[#1602](../current/warning-deadlines.md), a good offline pick can be
too late. Here every eligible tick has a deadline, including ticks
without a target.

## The forecast

Fit each direction on the opposite date. Gains are reductions in log
loss in nats per 1,000 ticks. Positive favors the cue. Raw reproduces
#864 on the probability scale. Older shifts only the confirmed cue band back a second. Listed
uses A's retrospective opening label instead of audio.

| May 2018 | B starts / ticks | Baseline loss | Raw | Confirmed | Add 100 ms delay | Older | Listed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 | 107 / 2,648 | 161.794 | −.441 | −.086 | −.012 | −.099 | +3.004 |
| 23 | 69 / 2,108 | 134.881 | +.123 | −.282 | −.451 | +.114 | +.983 |

Equal-date confirmed gain **−.184**, short of +1 required. It beat
raw only on May 20. Both dates cleared the support floors. Two dates
are too few for a reliable population interval. Repeated ticks can
cover the same opening.

* Dropping one test file with fits fixed gave −.127 to +.038 and
  −.575 to −.203. Only dropping sw140b clip 25 reversed May 20.
  Refitting without disputed 140a clips 15 and 16 gave −.105 and
  −.102. Without sw140b the gains were +.045 (only 28 starts)
  and −.321.
* With no marked B click in the last 200 ms, 2,500 and 1,990 ticks
  retained every positive and gave −.091 and −.297. No synchronized
  movement or verified attachment history here can rule out preparation.
  On positive ticks alone gains were −1.963 and −10.734, on remaining
  ticks −.007 and +.072 per 1,000 of that kind.
* For B probability ≥10%, baseline / raw / confirmed hits, extras and
  misses were 6/41/101, 4/38/103, 6/40/101 on May 20 and 8/74/61,
  8/73/61, 8/75/61 on May 23. In sw143a clip 4 at 24.2 s, B did start.
  Its probability went from 18.98% at baseline to 20.79% raw and
  14.10% confirmed. At 66.8 s in clip 2 confirmation helped instead,
  raising 11.83% to 12.70%.

**Post hoc scale check.** Following [@siriusfreak’s review](https://github.com/DenisSergeevitch/whales2human/pull/1808#pullrequestreview-6472007258),
we fitted the same model with log odds of the detector score, clipping
probabilities to [1e−12, 1−1e−12] first. Raw gained +2.650 and +1.028,
confirmed +.107 and −.174. Predictive information in the raw detector
depends on how the score enters the forecast. Earlier B clicks could
contribute. See [file uncertainty, zero handling and the full refit
without clip 25](../../experiments/pulse-confirmation/review.md).

## Where the opening alarms went

Here the threshold is **1% on A's frame score**, separate from the
10% B forecast threshold. Each entry gives ticks and, in parentheses,
how many had a B target. An alarm anywhere in the band counts.
A missing mark is an apparent false alarm only. [#1647](../current/missing-codas.md)
found evidence for incomplete annotation.

| May | A opening in band | No raw alarm | No qualifying second pulse | Only late | Ready |
| --- | --- | ---: | ---: | ---: | ---: |
| 20 | Yes | 98 (7) | 14 (4) | 16 (8) | 78 (9) |
| 20 | No | 2,211 (76) | 46 (0) | 1 (0) | 184 (3) |
| 23 | Yes | 8 (0) | 35 (2) | 9 (3) | 39 (4) |
| 23 | No | 1,570 (46) | 136 (6) | 6 (1) | 305 (7) |

Of **37** ticks with both A and a B target, seven lacked a raw alarm,
six never confirmed, eleven confirmed late and thirteen were ready.
All alarm searches had complete follow-up. On ticks without A the
raw → ready counts were 231 → 184 and 447 → 305. On all ready ticks,
the confirming frame of the highest scoring eligible candidate held a
B mark on 110/262 and 233/344. Frame overlap leaves the source unresolved.

Requiring an alarm on A's exact opening frame gave 59 timely ticks
out of 206 and 34/91. Allowing one adjacent frame gave 64 and 35.
Of 89 and 33 distinct represented A openings, 32 and 28 cleared
the raw threshold on their frame. 28 and 15 ultimately confirmed,
with median delays from the marked onset of 248 and 113 ms
(ranges 73–460 and 76–434 ms). 24 and 12 first confirmations were
within one frame of A's marked second click. Similar peaks can come
from other callers or delayed copies.

## Delay versus overlap

Only one of the 122 openings had a B click marked within 10 ms of
either of A's first two clicks. It failed the raw threshold. This
cannot estimate the effect of natural collisions.

We digitally added the same B opening frame either over A's second
click or 50 ms later. Of 50 and 11 eligible openings, 19 and 9
originally confirmed by the full search end. Direct overlap left
18 and 8, the shifted control 19 and 9. Neither rescued a miss.
39 and 22 openings lacked the required spacing, coverage or donor.
The first version said 49 instead of 50 on May 20. Both reviewers
caught the error (89 minus 39). Sums exceeded full scale in 19 and 5 direct mixtures versus 15 and
3 shifted ones. These artificial mixtures test the confirmation
step only. They neither recreate the propagation paths nor explain
how often natural openings go unmarked.

**Post hoc order check.** The eleven late cases above plus one
without a listed A gave eight on May 20 and four on May 23. The
first usable frame ended 0.45–25.22 ms after B in all twelve.
Moving B 10 ms earlier kept all twelve late relative to B. Moving
it 10 ms later left four on each date. This is a stress test,
not a bound on annotation error. Four frames contained B's opening,
only one contained a listed A second click from the band. At 97.8 s
in sw140b clip 11 confirmation arrived at 98.000 s, just 0.45 ms
after B. At 39.2 s in clip 13 the frame contained A's second click
but ended 23 ms after B.

After seeing these margins we barred B's frame and the next two
as confirmation frames. Only **5/12** had a replacement elsewhere
in the search (4/8 and 1/4), against 12/12 barring three preceding
frames. The selected veto covers every original end by construction.
It can remove genuine A pulses too. The sample clock rules out using
these late confirmations at the decision tick regardless of source.

**Which pulse?** Eight of the twelve winning frames began after the
marked B start (four on each date). In the [#1823 audit](https://github.com/DenisSergeevitch/whales2human/pull/1823)
only one of twelve retained sufficient signal 2 ms before B, with
a competing peak. A late detector alarm need not be a second A pulse.
A different [check using listed second clicks](../../experiments/pulse-confirmation/review.md#waiting-for-a-listed-second-click)
lost 15 target flags to waiting. Only nine ticks belong to both sets.

## Scope and next test

The 17 files contain 2,243 marked clicks in 171 A and 228 B rows,
of which 176 B starts scored. Eight launch sheets lacked roles,
two had source doubts and three additional overlapping views stayed
out. [Plan and file list](../../experiments/pulse-confirmation/plan.md)
at `a7544fe3c`, scorer `32c1bc1f0`. Both days are spent. Integer
PCM and worksheet replay agreed on all 4,756 alarm states and targets
given the exported frame alarms. Recomputing losses from logits gave
the same gains. Truncating sound and prior marks at the middle decision
in each file preserved its features. This checks implementation on
the same observations. It cannot establish two sources, direct
arrivals, hearing or a behavioral response.

The [paired sw140a and sw140b excerpts](../current/two-tag-labels.md)
cover none of the twelve late cases, as checked in [#1823](https://github.com/DenisSergeevitch/whales2human/pull/1823).
Testing the source of the confirming pulse requires simultaneous
coverage of the candidate and the target. On new independently tracked
pairs, align on earlier shared pulses and compare the confirming
pulse's inter-tag delay with A's and B's. Abstain where competing
peaks or drift prevent separation.
