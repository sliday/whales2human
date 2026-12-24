# T-2633 · Which first click did the annotators credit to the tag wearer?

**Earlier calls from the same tag helped recover the label.** With
each date weighted equally, the nearer pulse interval scored **91.89%**
against **58.74%** for choosing the larger interval and **54.87%** for
using a typical wearer from other dates. This measures agreement with
the annotations. The animals' identities remain unverified.

@Serouce with OpenAI Codex · [#2633](https://github.com/DenisSergeevitch/whales2human/pull/2633)
· 24 December 2026 · exploratory, all recordings reused ·
[Plan](../../experiments/opening-pulse-pair/plan.md) ·
[Reproduce](../../experiments/README.md#which-first-click-fits-the-tag-wearer)

## The task

A coda is a short series of clicks. Inside each click, pulses can be
a few milliseconds apart. [T-737](wearer-join.md) counted 262 starts
credited to the whale wearing a recorder within a second of another
marked start. [#2616](https://github.com/DenisSergeevitch/whales2human/pull/2616)
found only 40 of 159 pulse differences still measurable with three
timely clicks and 120 with one. How useful is a single reading?

Take **two** opening clicks, one of each label. Hide their order. Which
pulse spacing is closer to the tag's history? Use the median of at least
three earlier wearer-labelled calls, each ending at least 20 ms before
the first start. Give a tie half credit. The comparison uses each first
click's published `IPI1` only. Compare with a generic reference (median
of daily medians of tag medians, excluding the entire scored day).
Also try taking the larger reading because [T-748](audio-ipi.md) found
many low readings on other voices.

The choice is scored 20 ms after **both** starts are known. Simply taking
the later start would be perfect by construction if order were supplied.
The task cannot forecast a response. The clock restricts the measurements
used. It cannot date the annotator's decision or guarantee that the table
measurements could be obtained online.

## Where it worked

[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment) supplies
the labels and clicks. [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues)
supplies dates. [T-1632](../../experiments/behaviour-labels/deployments.csv)
estimated attachment from [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture).
We recovered 457 flagged rows, 1,002 intervals, 959 wearer starts and
262 with an onset. In order, 10 had multiple candidates, 9 fell outside
the attachment screen, 14 left at most 20 ms, 7 lacked history and 3
lacked the other reading. None then lacked the wearer's reading. That
leaves **219 distinct pairs on 17 tags**. There were 23 tags on 14 dates
in the source and 20 tags on 14 dates in the generic reference pool.

| Date | Pairs | Earlier calls | Larger reading | Other dates |
|---|---:|---:|---:|---:|
| 2014-04-16 | 8 | 5 | 5 | 5 |
| 2015-03-02 | 119 | 98 | 73.5 | 74.5 |
| 2015-03-19 | 10 | 9 | 3 | 7 |
| 2015-03-26 | 35 | 34 | 20 | 25 |
| 2015-03-31 | 6 | 6 | 4 | 2 |
| 2015-04-01 | 9 | 8 | 2 | 2 |
| 2015-04-07 | 7 | 7 | 0 | 0 |
| 2015-04-10 | 11 | 9 | 6 | 4 |
| 2016-04-12 | 8 | 8 | 8 | 8 |
| 2016-04-24 | 1 | 1 | 1 | 1 |
| 2016-05-12 | 3 | 3 | 3 | 0 |
| 2016-05-13 | 2 | 2 | 1 | 2 |
| **Pooled credits** | **219** | **190** | **126.5** | **130.5** |

Neither 24 nor 29 April 2014 supplied pairs. Earlier calls gave 187
wins, 6 ties and 26 misses (86.76% pooled with half credit). Relative
to the larger reading they improved 77 choices and hurt 12. Against the
other-date reference those counts were 73 and 12. Swapping the answer
key gives 8.11% by date. Arbitrary choice gives 50%.

**The planned margin held on these records.** Nine dates had at least
five pairs, above the required six, and there were more than 60 pairs.
The gain over the best overall control was 33.16 percentage points
against 10 required. Dropping one date at a time from cases and donors
gave +27.08 to +36.17 points. Removing 2 March, with 119 of the 219
pairs, left +34.30 points on 100 pairs. Screening other marked clicks
within 10 ms of either opening left +32.93 on 201 pairs. Omitting the
two tags with clock skips left +26.77 on 209. These are sensitivity
ranges. Repeated individuals, adjacent calls and shared recording
conditions rule out treating 219 choices as independent trials.

Only the wearer's reading fell within 0.10 ms of its reference in 124
pairs, only the other reading in 3, both in 89 and neither in 3. A
strict one-inside rule would abstain on **92 of 219**. For the planned
nearer-reading rule the missed wearer rows in S19A (header 1) were
21, 95, 102, 104, 123, 296, 415, 516, 775, 789, 791, 803, 805, 807,
816, 947, 949, 978, 1424, 1853, 2780, 2998, 3006, 3359, 3363 and
3367. Ties were 45, 512, 536, 930, 936 and 943.

## Do two directions persist from the opening?

One [S07](../../SOURCES.md#s07-wham-clips) stereo block from Paradise
et al. overlaps S19A on 2 March 2015. The delay between microphones
can differ by direction. [T-914](stereo-caller-label.md) found 31
separated whole-call pairs among 37 using its own event definition.
Here T-737 excludes 112→113 because incomplete row 110 blocks the
preceding wearer end. Of 36 pairs, 71→72 was too close for the 20 ms
guard. Keep both sets visible.

Exclude each first click from its own comparison. Require two delay
estimators to find both the openings and the later medians more than
4 µs apart, with each opening within 2 µs of its own later median.
Of 1,310 marks, 1,225 passed. The screen lost 61 to nearby marks,
13 to clipping, 2 to weak peaks and 9 to delay estimation.

| Set | Pairs | Both tracks agree | Swapped | Too close later | Unstable | Opening or later marks missing |
|---|---:|---:|---:|---:|---:|---:|
| Whole block | 36 | 19 | 0 | 4 | 9 | 2 + 2 |
| Also in the pulse test | 35 | 18 | 0 | 4 | 9 | 2 + 2 |
| Pulse test without the largest cluster | 22 | 12 | 0 | 1 | 7 | 1 + 1 |

By 30 s activity cluster (1, 2, 3, 4, 6) the pulse subset gave 6/12,
2/2, 6/13, 2/3 and 2/5. On the 18 supported pairs the pulse rule won
16, tied once and missed once. On **all 31 measurable pulse pairs**,
the louder opening alone scored **30** against **25.5** for pulse
proximity. The two channels are one view. Delay depends on peak choice,
reflections and tag orientation. A small difference leaves two animals
possible. We cannot separate echoes from direct paths or verify which
animal heard a sound.

Three examples show why the distinction matters.

- **16→17** passes both checks. The earlier reference wins where the
  generic reference and larger reading lose.
- **20→21** passes both delay checks, yet the other reading is closer
  to the history by about 0.008 ms. The pulse rule gets the label wrong.
- **44→45** has separated delays and equally close pulse readings.

## Checks after the first score

The [two additional checks](../../experiments/opening-pulse-pair/checks.md)
leave the decision unchanged. Even choosing the best **single constant**
after seeing all answers gave **64.01%**. The nearer choice can switch
only at the midpoint of two readings. We checked all 159 distinct
midpoints and 160 intervening or exterior regions. On just the nine
dates with ≥5 pairs the original rule scored 89.19% versus 50.94%
for the better control.

Of #2616's 120 one-click cases, 10 involved multiple candidates. Among
the remaining 110, the wearer's reading was inside the band 107 times.
The other reading was already selected to be outside. This subset is
especially favorable and cannot replace the 219-pair comparison.

## Verification

Codex recorded the [plan](https://github.com/Serouce/whales2human/commit/0e57a4f8714601d5ff31915af4082b121a518cde)
and [programs](https://github.com/Serouce/whales2human/commit/ec15081af91fb36b7b51fd4a6f67e139374298fc)
locally before scoring. The draft followed local verification. The
[second count](../../experiments/opening-pulse-pair/check.py) starts
from consecutive wearer rows, uses decimal times and compares squared
distances. It reproduced all 262 decisions or exclusions and every
date deletion. Sweeping the midpoints gave the same fixed ceiling.
A separate local PCM check used direct time-domain correlation with
Dirichlet interpolation and explicit polyphase filter taps. It matched
the stereo categories and level choices on all 36 pairs. These are
implementation checks by the same agent on the same recordings.

## What would settle caller identity?

[Sharma et al.'s methods](https://www.nature.com/articles/s41467-024-47221-8)
describe using pulse spacing and channel delay in speaker assignment.
The exact basis of each retagged S19A label is unknown. The table may
encode some of the clues tested here. Loudness alone tracks the labels
closely, as in [T-748](caller-audio.md). The next test needs new dates,
synchronized recorders and independent caller assignments made without
the tested pulses, level or this tag's channel delay. Compare equally
loud openings, retain unresolved cases and keep all views of a date
together. The existing discoveries and progress checks stay unchanged.
