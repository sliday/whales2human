# Can arrival time on two tags label the caller without loudness?

[T-749] · [#749](https://github.com/DenisSergeevitch/whales2human/pull/749) · @egbred · 2026-12-21, revised 2026-12-22 after review · reanalysis of reused recordings · evidence gap

**Not on the public recordings, and we can say why.** The only public
audio from two whales tagged at once is two overlapping clip pairs from
20 May 2018 ([S04](../../SOURCES.md#s04-may-recordings)): sw140a clip 15
with sw140b clip 19, and sw140a 16 with sw140b 21, **290 s** in all.
Matching the same click on both tags by delay consistency raises the
cross-tag sample from 111 annotated click positions to **1,335 matched
clicks** in 68 trains. It still cannot label the calls the two wearers
exchanged:

- **The label-free clock zero is set by other whales.** The plan took
  the midpoint of the two most extreme delay clusters as zero, assuming
  those are the two wearers. In a15/b19 the three long trains of those
  two tracks are 48–55 dB below the codas credited to tag a's wearer on
  tag a, and 42–51 dB below those credited to b's wearer on tag b. The
  credited codas reach full scale, so the true gap is larger. The tracks
  are other whales. Moving the zero by its own uncertainty puts every
  decided view on one side (0/27 or 21/0). The first version gave
  16.6–28.5 dB, measured from the loudest quarter of matched trains
  rather than from the wearers' level ([corrected after review](#levels-corrected-after-review)).
- **The credited calls are too close in delay.** Codas credited to the
  two wearers differ in inter-tag delay by at most 3 ms within 30 s, and
  by 0.2–1.7 ms within 10 s. One source's own delay wanders by a median
  0.3–0.6 ms over 3–25 s, a far tag can time the wrong pulse (about
  3 ms, one pulse interval), and the nose-to-tag distance is a few
  metres. All three are as large as the contrast. That fits wearers
  calling within a few metres of each other, or credits that do not
  separate two sources; these recordings cannot tell which.

The focal flags (S1, 4 decided focal views in one window, 20 needed
across both) and the
[caller-from-audio tool](https://github.com/DenisSergeevitch/whales2human/pull/748)
(S3, 8 decided views, not scorable; the tool and its features come
from #748, merged 2026-12-22) are **inconclusive**. The "loudest =
wearer" rule (S2), scored as the plan was written, **fails on tag a**:
3/11 loud trains on the other side; tag b has too few decided trains
(3/7). We do not read that failure as evidence against "loudest =
wearer", because every side label rests on a clock zero set by other whales, and the
planned level reference sits 26–36 dB below the codas credited to the
wearers, so its "loud" trains include trains 35 and 38 dB below them.
As run, with a different reference, S2 gave 1/4 and 0/2; against the
credited codas (post hoc) 1/1 and 0/0. This is an evidence gap, not a
negative result about the labels. [What data would settle it](#what-would-settle-it).

[Plan and every attempt](../../experiments/two-tag-labels-plan.md) ·
[Script](../../experiments/two_tag_labels.py) ·
[Link recount](../../experiments/two_tag_recount.py) ·
[Replay](../../experiments/README.md#two-tag-arrival-labels)

**Why a caller without loudness matters.** In humpback whales with tags on several animals, quick "replies" are gone once only clearly louder callers count, and a few wrong labels could imitate them ([T-2408](../failed/humpback-reply.md), 23 December 2026). Another species, and no verdict here changes.

## Idea

A click from whale A reaches A's tag first and B's tag later; a click
from B does the reverse. After removing the clock offset between the
two clips, the delay `u = (t_b − t_a) − offset` says which tag the
source was nearer, with no reference to level. The plan estimated the
offset without labels as the midpoint of the two most extreme clusters
of delays, assuming those are the two wearers, and labelled each unit
by side (a, b or abstain when `|u|` is under 3σ or 0.5 ms).

## Changes after the plan was frozen

All are in the [plan file](../../experiments/two-tag-labels-plan.md),
with the frozen text unchanged above them.

- **Overlap threshold 3.0 → 2.0** (before scoring, label-free). The
  frozen rule found no overlapping clip pair at all. The two known
  pairs score 2.52 and 2.45, the best other pair 1.41, so 2.0 was set
  in that gap. No label had been compared with anything.
- **Attempt 1 → attempt 2** (after the first score). The first run's
  pulse-slip screen dropped whole tracks of other sources and decided
  one view. Attempt 2 changes only that screen (it counts candidates
  and keeps all trains). Both outputs are kept; both are inconclusive.
- **Recount v1 rejected.** The planned envelope cross-correlation
  recount read the same call up to 35 ms apart on the two tags. It was
  replaced by a link recount that times each annotated mark on its own
  tag and does no cross-tag matching.
- **Level reference (after review, 2026-12-22).** The plan defined
  loudness "as in caller-audio: 75th-percentile reference of all its
  clicks in the overlap clip". The script instead used the median of the
  top quartile of matched-train levels. Neither is the level at which a
  tag records its wearer, but the first version of this page called it
  that. Levels are
  now given relative to the codas credited to each tag's wearer on that
  tag, and S2 is rescored post hoc. The frozen S2 score stays in the
  table. See [Levels, corrected after review](#levels-corrected-after-review).
- Everything in [Levels](#levels-corrected-after-review),
  [Without a clock zero](#exploratory-without-a-clock-zero)
  and [Pulse intervals](#exploratory-pulse-intervals) was added after
  the score and is exploratory.

## Which recordings overlap

A search of all 210 pairs of the 21 sw140 clips by cross-correlating
detected click trains found exactly two overlaps, the ones known from
[T-202](../failed/sensor-shape.md): a15/b19 (offset +1.190 s, score 2.52,
169 s) and a16/b21 (−18.280 s, 2.45, 122 s). b26, listed at launch as an
overlapping view, overlaps no sw140a clip. sw143a (23 May) is a single
tag. No other public tag audio has two whales tagged at once: the S07
120 kHz clips are all sw061b, and the 2015 tag pairs have tables but no
public audio. DominicaCodas has no 2018 rows, so its individual IDs
cannot be compared here.

## What the clicks show

| Clip pair | Clicks a / b | Clipped clicks a / b | Matched clicks | Trains | Windows with two clusters | Drift (95 % bootstrap) |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| a15/b19 | 1,521 / 2,804 | 32 / 8 | 921 | 29 | 23 | +19.3 ppm (16 to 43) |
| a16/b21 | 1,263 / 802 | 34 / 12 | 414 | 39 | 9 | 0 ppm (−87 to +147) |

A synthetic pair with 30 ppm drift and a weak far-tag first pulse is
recovered at 29.3 ppm with every side right.

The delays in a15/b19 form two persistent tracks near +2.5 to +2.7 ms
and −2.9 ms (three long trains of 52–144 clicks), with small trains out
to −11 and +7 ms. After scoring we checked their levels against the
codas credited to each tag's wearer on that tag (next section): the long
trains are 48.6–55.2 dB below on tag a and 42.2–51.4 dB below on tag b.
They are not the wearers' own clicks, so their midpoint is not the clock
zero, and moving the offset by ±h puts every decided view on one side
(0/27 or 21/0). The small trains at the extremes do not help either.
The −11.3 ms train (9 clicks) is 24 dB below the credited codas on
tag b, its nearer tag. The +6.9 and +7.2 ms trains (4 and 5 clicks) are
34 dB below them on tag a. They are too faint to be the wearers' own
clicks and too few to set a zero.

### Levels, corrected after review

The first version of this page measured levels from the median of the
top quartile of matched-train levels on each tag and called that 0 dB
"wearer level". The plan had specified the 75th percentile of all
clicks in the clip, "as in caller-audio", although caller-audio's own
reference is the top quartile of annotated codas on each tag, not of
all clicks. Neither of the first two is a wearer level: most matched
trains and most clicks come from other whales. The levels above are now relative to the
**codas credited to that tag's wearer on that tag** (`Focal` = 1,
median level of the detected clicks at their marks). These credits are
used only as a level mark for the loudest calls each tag records.
Whether they name the caller is what S1 tests.

| Tag | Credited codas: median (range), with a clipped click | Reference the score used | Plan's wording (all clicks) |
| --- | --- | ---: | ---: |
| a15 | +0.3 dBFS (0.0 to +0.5), 8 of 9 | −31.7 dBFS | −35.3 dBFS |
| b19 | −2.1 dBFS (−7.4 to +1.1), 4 of 8 | −25.0 dBFS | −34.2 dBFS |
| a16 | 0.0 dBFS (−5.9 to +0.5), 7 of 13 | −14.9 dBFS | −32.3 dBFS |
| b21 | −0.4 dBFS (−4.2 to +0.2), 4 of 15 | −12.6 dBFS | −26.2 dBFS |

So the frozen 0 dB sat 12–32 dB below the credited codas, and the
plan's wording 26–36 dB below. Printed by `--stage levels`.

**What supports attachment.** S04 gives no tag-on or tag-off times.
Each tag records codas credited to its wearer at or near full scale
throughout both windows: from 34.5 to 152.0 s on tag a and 34.5 to
146.7 s on tag b in a15/b19, and from 9.8 to 125.8 s and 20.1 to
136.9 s in a16/b21 (a clock). A tag on its whale's body is expected
to record such levels, and the matched trains stay delay-consistent
through each overlap. Outside those spans attachment is not checked.
This does not change the result. The long train at 67–127 s lies
inside the span and is 48.6 dB (a) and 47.5 dB (b) below the credited
codas. All four decided focal views (35–45 s and 121 s) and the one
train still loud after the correction (38.5–39.9 s) are inside too.

### Controls that can land on the same click train

The planned decoy (K1) shifts all b clicks by ±0.73, ±1.71 or ±3.29 s
and expected matches to fall by at least 90 %. On a16/b21 they fall to
0–20 of 414. On a15/b19 they keep 56–117 of 921 (6–13 %), above the
target on three of six shifts. Regular echolocation trains rematch at
another shift, so this control can land on the same click train and is
not a clean null. A control that cannot do that is a clip pair that does
not overlap at all. A post hoc, label-free recheck matched the 16
best-scoring a/b clip pairs at their best lag: the other 14 accept
5–149 pairs, against 921 and 414 for the two overlaps. For a16/b27 the
K1 shifts accept as many as the best lag (107–149 against 149), so that
level is background. Matching therefore finds the two overlaps clearly,
but up to about a third of a16/b21's count could arise between
unrelated clips. Per-pair counts are printed by `--stage recheck`.

## Frozen scores

| Test | Decided units | Result | Verdict |
| --- | --- | --- | --- |
| S1 · focal flag on the other side | 4 focal views, a15/b19 only; a16/b21 decided none | 3/4 | inconclusive (one window, fewer than 20) |
| S2 as planned · loud on a tag (75th percentile of all its clicks), other side | 11 trains on a, 7 on b | 3/11, 3/7 | **fails on a** (27 %, Wilson lower bound 10 %); b inconclusive (fewer than 10). Not read as evidence against "loudest = wearer" (see below) |
| S2 as run · script's reference, not the plan's (superseded, see below) | 4 trains on a (3 a15/b19, 1 a16/b21), 2 on b (a15/b19) | 1/4, 0/2 | inconclusive (fewer than 10) |
| S2 rescored post hoc · level relative to credited codas | 1 train on a (a15/b19, 38.5–39.9 s, clipped), 0 on b | 1/1, 0/0 | inconclusive (fewer than 10) |
| S3 · tool vs physics side (tool and features from [#748](https://github.com/DenisSergeevitch/whales2human/pull/748), merged 2026-12-22) | 8 views, a15/b19 only | tool 0.333 abstaining, 0.533 forced; level only 0.375 and 0.533 | not scorable |

**S2 after the level correction (post hoc).** The frozen S2 called a
train loud within 3 dB of the score's reference, which was not a wearer
level. Two of the three loud decided a15/b19 trains on tag a were the
+6.9 and +7.2 ms trains, 34 dB below the credited codas. The a16/b21
one was 16.5 dB below. Against the credited codas only one decided train
is loud on tag a: the clipped link at 38.5–39.9 s, on b's side. It is the
train of a15 row 5, one of the three clipped S1 contradictions below. No decided
train is loud on tag b, and without clipped trains none is loud on
either tag. Against the credited codas S2 is inconclusive. The plan's
own wording puts the reference 26–36 dB below the credited codas. Under
it, tag a reads 3/11 on the other side, which is the frozen "fails"
outcome, and tag b reads 3/7, short of the 10 decided units the rule
needs. That is the plan's result as written and we record it. Those three
trains on a are the same clipped link and two trains 35 and 38 dB below
the credited codas, which are not the loudest sounds on the tag, so we do
not read the failure as evidence against "loudest = wearer".
The frozen 1/4 and 0/2 are superseded because their reference was not
a wearer level. Relative to the credited codas, the louder tag disagrees
with the arrival side in 5/20 (a15/b19) and 6/14 (a16/b21) decided
trains, against 12/20 and 3/14 in the frozen output.

All four decided focal views contain a clipped click; no unclipped
focal view was decided in either window. The three S1 "contradictions"
are the three clipped both-credited links at 35–45 s (a15 rows 3, 4
and 5). There the detector and the link recount disagree by
2.75–2.94 ms, about one pulse interval: the detector times an earlier
weak arrival on tag b, the recount the annotated strong pulse. With the
recount timing all three move to a's side. The two timings pick different
pulses on tag b. The detector's earlier weak arrival is most likely P0,
the pulse tag a times for the wearer's own click. Pairing P0 on tag a
with a later pulse on tag b biases the delay toward a's side by one
pulse interval, so the recount's move to a's side is expected from the
pulse choice. Clipping, which
[#389](https://github.com/DenisSergeevitch/whales2human/pull/389) found
in the same window, changes these clicks' levels but can move a timed
peak by only a fraction of a millisecond.

S3 and the [pulse intervals](#exploratory-pulse-intervals) use the
caller-from-audio tool and its per-view features from
[#748](https://github.com/DenisSergeevitch/whales2human/pull/748) (merged 2026-12-22).
Its merged replay writes the same `views.csv` (SHA-256 prefix `947bf8b2`)
as the one scored here. Every other measurement on
this page is rebuilt from the S04 files alone.

## Exploratory: without a clock zero

The offset cancels in the difference between two calls in the same
window, `D = u_X − u_Y`. If X is A's call and Y is B's, D should be
positive unless the whales are closer than the distance from a whale's
nose to its own tag (a few metres). The link recount uses only the 22
calls annotated on both tags and times each mark on its own tag; it
agrees with the detector within 0.5 ms on 15 of the 19 links both
measure (median difference 0.04 ms). The four disagreements are the
three clipped links above and one uncredited link (6.7 ms, another
source).

| Window | Credited A only vs B only, within 10 s | Louder on a vs louder on b (±6 dB), within 10 s | Same, within 30 s |
| --- | --- | --- | --- |
| a15/b19 | 1 expected (+1.43 ms), 1 unresolved | 1 expected, 1 unresolved | 2 expected, 1 unresolved |
| a16/b21 | 2 expected (+0.81, +1.74 ms), 2 reversed (−0.44, −1.37 ms) | 1 expected, 2 reversed | 1 expected, 4 reversed, 4 unresolved |

The detector's own version of the credited contrast (exploratory, same
units where it decides them) gives a15/b19 1 expected and a16/b21
2 reversed. Five of the six credited contrasts within 10 s involve a
call with a clipped click; the only one without is unresolved
(+0.20 ± 0.38 ms).

Every |D| within 30 s is at most 3.0 ms. Within one source's track in
a15/b19 the delay itself changes by a median 0.30 ms over 3 s, 0.44 ms
over 7–10 s and 0.58 ms over 15–25 s (95th percentiles 1.5–1.8 ms),
from movement and timing noise. The nearest pair in time, 0.8 s apart,
has the expected sign. The reversals are 3.3–26 s apart. So loudness
and arrival order disagree in a16/b21 (as in the 6/13 of the
caller-from-audio links in #748, merged 2026-12-22), never in a15/b19, and no
disagreement is larger than what movement, body geometry or one pulse
slip produces.

## Exploratory: pulse intervals

From [#748](https://github.com/DenisSergeevitch/whales2human/pull/748) (merged 2026-12-22),
whose estimator and per-view values these are. Audio pulse intervals
measured with the caller-from-audio estimator point the same way
(already seen before this plan, descriptive only):
calls credited to A only read 3.30 and 3.25 ms in the two windows,
calls credited to B only 3.36 and 3.33 ms, and for most of these calls
the two tags agree within 0.05 ms. That fits two emitters a few metres
apart, or one emitter. The same PR finds that single-estimator pulse intervals of
non-wearer clicks are unreliable on these 2018 tags, so this is not a
test. It mirrors [T-297](pair-range.md#exploratory-what-the-two-way-delays-imply)
on the 2015 pairs: credited codas from opposite whales with two-way path
differences of 0.4–2.7 m.

## What this means

- The 20 May focal flags can be neither confirmed nor contradicted by
  arrival time. The caller-from-audio links (9/9 and 6/13 in #748, merged 2026-12-22)
  were real patterns in the marks, and the full click sample does not
  turn them into identity evidence.
- The louder tag and the earlier tag disagree in some a16/b21 pairs, but
  only within the uncertainty set by close range and clipping. This does
  not show that a loud companion was credited as the wearer, and it does
  not show the opposite.
- The caller-from-audio tool cannot be scored against physics on these
  recordings. Its level-only twin scores the same on the eight decided
  views.
- The same limit appears on the 2015 tag pairs, from annotated marks
  only: [roles and arrival difference](role-arrival.md)
  ([#395](https://github.com/DenisSergeevitch/whales2human/pull/395))
  finds no two shared calls more than 2 ms apart in arrival difference
  in 37 of 41 recordings. In its one recording where the difference
  follows the role labels, one pair clears a worst-case allowance for
  tag motion. [Two tags, one start](two-tag-order.md)
  ([#81](https://github.com/DenisSergeevitch/whales2human/pull/81)) needs
  independently assigned tags for the same reason.

## What would settle it

Any one of these, on two simultaneously tagged whales:

1. **Geometry.** Tag position on the body and orientation (pitch, roll,
   heading) for sw140a/b on 20 May 2018. Each wearer's expected delay
   could then be computed instead of assumed from the extreme clusters.
   No 2018 orientation records are public (the S06 v2 release ends in
   2016).
2. **A third synchronized receiver** (a third tag or an array with a
   known shape) to localize sources instead of using one delay.
3. **Calls exchanged at range.** Two tagged whales calling while at
   least about 10 m apart separate by about 13 ms, far above one pulse
   interval and the 1.5–1.8 ms 95th-percentile wander. The frozen S1
   rule needs at least 20 decided focal views across at least two
   windows.
4. **Pulse-resolved, unclipped first arrivals.** P0 and P1 measured on
   the far tag for every click, so a slip of one pulse interval is
   detected rather than guessed, with clipped clicks set aside.
5. **A control that cannot land on the same train.** Decoys from clip
   pairs that do not overlap, or shifts off the trains' click interval,
   instead of fixed time shifts.

All counts reuse recordings that T-202,
[#389](https://github.com/DenisSergeevitch/whales2human/pull/389),
[#81](https://github.com/DenisSergeevitch/whales2human/pull/81),
[paired-tag SNR](paired-snr.md) ([#1087](https://github.com/DenisSergeevitch/whales2human/pull/1087))
and the caller-from-audio check analysed; this is a measurement on one
date, not a new encounter. Merged work citing this PR:
[depth-bound credits](depth-credit.md) ([#877](https://github.com/DenisSergeevitch/whales2human/pull/877))
tests credits with a depth bound on the 2014–2015 pairs instead, and
[focal band](../failed/focal-band.md) ([#787](https://github.com/DenisSergeevitch/whales2human/pull/787))
reads the same 22 links to check that no coda is scored twice.
