# T-2616 · Was the pulse difference there before the next start?

**Only 40 of 159 starts passed the three-click check.** In 111 cases
there was no third click yet, even before checking the tag, measurement
quality or pulse difference. That timing limit alone defeats the
[planned majority of 80](../../experiments/join-pulse-clock/plan.md).

A coda is a short series of clicks. Each click can contain several
pulses. The spacing **inside** a click can differ between whales.
[T-737](../current/wearer-join.md) found that the whale wearing a tag
often starts a coda within a second of another voice starting one.
[The measured-pulse check by @abarsegov](https://github.com/abarsegov/whales2human/blob/f7b3f2ff34390885c582c3c86cdd1cd16c917b46/experiments/known-intervals.md)
found 159 starts where the other voice's pulse spacing differed from
the wearer's. Those measurements used the whole call and a reference
from the whole deployment. We asked how often the **same cue** could
already supply three measurements before the wearer started.

@Serouce with OpenAI Codex · [#2616](https://github.com/DenisSergeevitch/whales2human/pull/2616)
· 24 December 2026 · [First commit](https://github.com/Serouce/whales2human/commit/c62db73fc3af54d83e55e519566ba357cd005408)
· [Replay](../../experiments/README.md#pulse-evidence-before-joining)
· exploratory audit of reused Dominica recordings.

## Two examples on 2 March 2015

Read the [S19A](../../SOURCES.md#s19a-retagged-deployment) table on
`sw061b`, counting the header as line 1. Use the first click on the
first line in each pair as zero.

- Lines 16 and 17. The wearer starts at 334.1 ms. The other call
  reaches click three at 737.075 ms, about 403 ms **too late**.
- Lines 52 and 53. The wearer starts at 321.5 ms. Click three is
  already marked at 184.225 ms, leaving 137.275 ms. The median of
  the first three measurements differs from the prior reference by
  more than 0.10 ms.

These are orders on a single recorder. Neither example establishes
which whale heard a click or why it started calling.

## Where the 159 went

For each of the 159 starts keep only the originally dissimilar cues.
A start passes a step if at least one of those same cues survives
all steps so far. We count starts once, including those with several
possible cues.

| Requirement | Starts left | Lost here |
|---|---:|---:|
| Dissimilar in the published whole-call comparison | 159 | — |
| Within estimated attachment, including 60 s before the interval | 152 | 7 |
| Cue onset strictly before the wearer start | 148 | 4 |
| At least three earlier measured wearer calls for a reference | 142 | 6 |
| Third click plus 20 ms strictly before the start | 44 | 98 |
| Three usable pulse measurements | 42 | 2 |
| Median more than 0.10 ms from the past reference | **40** | 2 |

Holding the whole cue fixed while changing only the reference keeps
140 of the 142. The timing limit is more restrictive. Across all 159,
only **48** have even one original cue with a third click strictly
before the start, with no 20 ms allowance or other restrictions.

The choice of evidence matters. With the same time allowance and
history rule, **one** reading retains **120** starts and **two** retain
**80**. Three allow the median to resist a single extreme reading.
We do not know how many clicks a whale needs. With three, dropping
the attachment requirement gives 43, omitting the two tags with clock
skips gives 36, and screening shared marks within 1 ms gives 40.
Each change was applied separately to the original 159.

## Does the difference add to timing?

The published comparison reproduces. Of 959 starts in 1,002 intervals,
262 follow another onset within a second, 159 with a measured mismatch.
The joint model gives a hazard ratio of **2.119** for the mismatch.
It compares the rate of starting at the same time since the wearer's
last coda ended, accounting for recent activity and the other classes
of onset. It does not compare two equally measurable openings.

The [second calculation](../../experiments/join-pulse-clock/plan.md#timing-comparison-and-independent-verification)
starts afresh with **all** onsets on the attachment-restricted
clock. For each of 925 starts we score its actual interval against
other intervals on that tag still at risk at the same elapsed time.
Across 99,281 risk-set entries, the 925 event rows include 249 with an
earlier onset, 62 with a measurable three-click prefix and 44 with
a dissimilar one. Those 44 include **four outside the original 159**.
Of the 249, 19 have a similar prefix and 192 an unresolved onset.
These indicators can overlap.

| Comparison | Hazard ratio for a timely difference |
|---|---:|
| Hold recent activity and similar and unresolved onset indicators fixed | 2.126 |
| Hold recent activity, any onset, three-click measurability and age of the earliest usable third click fixed | 1.177 |

The second comparison asks what pulse spacing adds once the model
already knows there was time to measure it. The fitted ratio ranged
from 1.004 to 1.768 when dropping one date. Adding the difference
**lost 0.001868 nats per start** in conditional log score on held-out
dates. Six of 14 dates improved. Leaving out the largest contribution
to the pooled score (the 2 March test rows) still gives −0.000210.
This misses the planned positive gain. The estimate is small and
does not rule out a useful cue in other recordings.

## By recording date

“Whole” counts the original 159, “early” their three-click upper
bound without any other checks, “kept” those passing the full rule.
The last two columns refer to the separate prediction comparison.
Positive gain favors including the pulse difference.

| Date | Starts | Whole | Early | Kept | Starts in fit test | Gain, nats/start |
|---|---:|---:|---:|---:|---:|---:|
| 2014-04-16 | 73 | 5 | 1 | 0 | 50 | −0.003451 |
| 2014-04-24 | 23 | 0 | 0 | 0 | 23 | −0.000472 |
| 2014-04-29 | 2 | 0 | 0 | 0 | 2 | −0.000240 |
| 2015-03-02 | 378 | 69 | 26 | 24 | 378 | −0.004267 |
| 2015-03-19 | 60 | 10 | 0 | 0 | 60 | −0.000853 |
| 2015-03-26 | 184 | 21 | 4 | 4 | 182 | +0.000040 |
| 2015-03-31 | 59 | 9 | 4 | 3 | 59 | +0.001592 |
| 2015-04-01 | 21 | 10 | 5 | 4 | 21 | +0.004270 |
| 2015-04-07 | 13 | 7 | 3 | 3 | 13 | +0.006780 |
| 2015-04-10 | 67 | 11 | 2 | 2 | 67 | −0.002391 |
| 2016-04-12 | 40 | 7 | 1 | 0 | 40 | +0.000682 |
| 2016-04-24 | 6 | 1 | 0 | 0 | 6 | −0.000086 |
| 2016-05-12 | 18 | 5 | 0 | 0 | 18 | +0.000321 |
| 2016-05-13 | 15 | 4 | 2 | 0 | 6 | −0.005171 |
| **Total** | **959** | **159** | **48** | **40** | **925** | **−0.001868** |

Removing any one date leaves 17.8–26.8% retained. The lowest is
16/90 without 2 March, which supplied 24 of the 40. These are
sensitivity bounds, not confidence limits. Dates may share whales.

## What remains open

The roles, duplicate screen, call boundaries and risk sets are
retrospective. Only the pulse comparison was put on a clock.
[T-748](../current/caller-audio.md) found substantial error in
non-wearer pulse measurements on the dominant tag. Timing alone
cannot separate direct arrivals from reflections or confirm identity.
The 20 ms guard lets a listed interval elapse and does not account
for processing or neural delay. Missing annotation cannot show silence.

The field observations are from the Dominica Sperm Whale Project.
We reused Assayag et al.'s [S19A](../../SOURCES.md#s19a-retagged-deployment)
table and Sharma et al.'s [S01](../../SOURCES.md#s01-dominica-dialogues)
date keys. Attachment estimates use [T-1632](../../experiments/behaviour-labels/deployments.csv)
from Jacobs et al.'s [S06 v2](../../SOURCES.md#s06-depth-and-posture).
These views of the same encounters cannot independently replicate
T-737. Its timing association stands. A new encounter with synchronized
tags or an array, continuous coverage and independently assigned
sources could test whether even the **first** pulse reading adds to
timing before another whale starts.
