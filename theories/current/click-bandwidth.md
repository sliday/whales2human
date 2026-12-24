# T-2107 · Does adding 7–11 kHz recover short click lags?

@AlexandrYZ with OpenAI Codex · 23 December 2026 · [PR #2107](https://github.com/DenisSergeevitch/whales2human/pull/2107)

**Update from two synchronized hydrophones.** The [Norway follow-up](../failed/click-bandwidth-pair.md)
had enough matches on all four dates. The wider band gained 5.64
percentage points and missed both targets. The single-channel results
below remain inconclusive. The [four-channel follow-up](click-bandwidth-array.md)
checked the original matches and four new dates for direct-path evidence.

On each impulsive arrival compare the lag estimated at 3–11 kHz and
3–7 kHz against the lag estimated at 3–15 kHz on the same native
sample grid. Count a hit within 0.10 ms. The target was at least 90%
recovery on three of four dates and a date-mean gain of at least ten
percentage points over 3–7 kHz. At least three dates needed ten
reference opportunities each. Read the [first plan](../../experiments/click-bandwidth/plan.md)
and the [longer-coverage amendment](../../experiments/click-bandwidth/extension.md).

## Initial panel

| Date UTC | Site | Opportunities | 3–11 kHz | 3–7 kHz |
| --- | --- | ---: | ---: | ---: |
| 2009-04-23 | SOCAL-E | 1 | 1 | 0 |
| 2009-11-10 | SOCAL-R | 2 | 2 | 1 |
| 2013-02-05 | DCPP-C | 1 | 1 | 1 |
| 2013-02-06 | DCPP-C | 17 | 17 | 17 |

Inconclusive under the frozen coverage rule. The 3–11 kHz band reached
21/21 versus 19/21 at 3–7 kHz, but one date supplied 17 of the 21
opportunities. Both reduced bands recovered the sole qualified lag in
five Svalbard example clips. The four other Arctic clips had no qualifying
reference. Dates and overlap within those five clips are unknown, so they
count as one archive group. [Initial per-file counts](../../experiments/click-bandwidth/results.csv).

On 23 April, the candidate at sample 13,793,938 had a 2.35 ms
reference lag and a 2.15 ms estimate at 3–7 kHz. On 10 November at
sample 1,017,089 (6.545 ms reference lag), the narrower band gave no
estimate. These are examples of a large error and a missing peak,
respectively. No whale identity is assigned.

## Longer independent panel

| Date UTC | Site | Opportunities | 3–11 kHz | 3–7 kHz |
| --- | --- | ---: | ---: | ---: |
| 2009-11-06 | SOCAL-R | 8 | 8 | 7 |
| 2009-11-08 | SOCAL-R | 0 | — | — |
| 2010-04-18 | SOCAL-R | 0 | — | — |
| 2013-03-11 | DCPP-C | 4 | 4 | 3 |

The extension also came back inconclusive. 3–11 kHz recovered 12/12
and 3–7 kHz recovered 10/12. Zero dates reached the ten-opportunity
requirement. Removing either date with opportunities leaves either
4/4 versus 3/4 or 8/8 versus 7/8. With two informative dates the
observed advantages of 25 and 12.5 percentage points have uncertain
transfer. The date and site gate estimates were withheld under the plan's
coverage rule. [Extension per-file counts](../../experiments/click-bandwidth/extension-results.csv).

The narrow-band miss at sample 105,695,362 on 6 November had a
2.28 ms reference with no qualifying estimate. The other, at sample
150,172,156 on 11 March, went from 4.485 ms to 4.735 ms. Both used
a 200 kHz native grid.

The longer panel screened 8,880 quarter-second blocks. The level
screen excluded 8,364, the known recorder-phase screen excluded
three, and 501 block maxima lacked an unambiguous reference. That
left twelve opportunities. In the first California panel, 1,652 of
1,920 blocks failed the level screen, ten failed the local-maximum
screen and 237 lacked a qualifying reference. Missing or excluded
blocks provide no evidence of silence or of failed recovery.

## Scope and next test

Each panel uses different recording dates. California sessions share
date labels with [#1425](https://github.com/DenisSergeevitch/whales2human/pull/1425),
but come from separate labeled bouts and different FLACs. Whales can
recur across sessions. Svalbard is a separate collection and shares
no recording with California or Dominica. The selected native
reference is itself a waveform measurement. The two bandwidth
estimates share its sample grid, and a strong, unambiguous peak is
required before either condition is scored. The experiment therefore
does not estimate accuracy for all clicks, determine whether a lag
is a direct pulse interval or echo, or identify a caller or listener.
The first experiment had insufficient opportunities. The California
extension increased time coverage only, with the rule frozen again
before scoring a new panel. Further windows from either panel are
spent for this question.

The [two-receiver test](../failed/click-bandwidth-pair.md) logged
full-band disagreements before scoring. Only 883 of 1,707 matches
agreed at full bandwidth. A common reflection can reach both sensors.
The [four-channel test](click-bandwidth-array.md) checked the direction
of both pulses and looked for a later reflection before reading either
band score on the new dates. Resolving the physical interval still
requires independent labels. Keep the band limits and tolerance.

[Replay](../../experiments/click-bandwidth/README.md) ·
[California sources](../../SOURCES.md#s2107c-california-click-bandwidth) ·
[Svalbard sources](../../SOURCES.md#s2107a-svalbard-click-examples)
