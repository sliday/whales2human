# What if the whale was on the other side?

[T-2480](https://github.com/DenisSergeevitch/whales2human/pull/2480)
· 24 December 2026 · @khakhulin with OpenAI Codex ·
[supplementary plan before this check](https://github.com/khakhulin/whales2human/blob/fab0462dc7c2cb1836341f764e938dff7e06ab86/experiments/contact-direction/SIDE-CHECK.md)
· [data and replay](REPLAY.md) · [full counts](results/side-check.json)

The [turn prediction](README.md) already lost on this single date.
Two possible objections are that the apparent side was wrong and that
a 5° turn was too large. We can bound how far either objection goes
without fitting a new prediction.

## The direction screen also accepts wearer calls

Run the same screen on **both** sets of labels, including the tag
wearer's own codas as a negative control. A pass means that the stereo
delay lies far enough from the expected wearer delay and clears the
horizontal side gate. Use only motion history, prefix quality and
orientation. No spacing or later movement requirement here.

| Marked role | Starts | History and delay available | Pass with fixed calibration | Pass with calibration from other chunks |
| --- | ---: | ---: | ---: | ---: |
| Wearer | 108 | 62 | 9 (14.5%) | 10 (16.1%) |
| Other | 110 | 54 | 12 (22.2%) | 14 (25.9%) |

Percentages use the measurable column. Of 108 wearer starts, 43 failed
motion history, one had too few marks and two had too few clear clicks.
The fixed screen excluded another 53 for ambiguous horizontal side.
[Other-role exclusions](README.md#a-very-small-denominator) include
four spacing exclusions after this diagnostic's 12 passes. These 12
supply the eight original forecasts.

| Recording chunk | Wearer, fixed | Other, fixed | Wearer, chunk omitted from fit | Other, chunk omitted from fit |
| --- | ---: | ---: | ---: | ---: |
| 124 | 8/29 | 4/21 | 9/29 | 5/21 |
| 3872 | 1/23 | 7/17 | 1/23 | 9/17 |
| 7071 | 0/5 | 1/7 | 0/5 | 0/7 |
| 7223 | 0/5 | 0/9 | 0/5 | 0/9 |

In one chunk the wearer passed more often. In another the opposite
held. Six of the ten original chunks had no candidate with both history
and a measurable prefix. Omitting the candidate's entire chunk from
the wearer calibration left seven of the eight primary assignments
on the same side and one ambiguous. None switched. The other chunks
still belong to the same deployment.

A good fit to **median delays by chunk** can coexist with many
individual disagreements. A passing wearer label challenges our screen
as a source check. It does not identify the cause. Labels may be wrong,
a competing path or a different click may dominate the measurement,
and the wearer's direction may differ from the model. This control
cannot estimate the rate of wrong sides among the eight selected calls.
It does not invalidate the two-delay comparisons in
[#914](https://github.com/DenisSergeevitch/whales2human/pull/914) or
[#1474](https://github.com/DenisSergeevitch/whales2human/pull/1474).
Their screens and questions differ.

## Even choosing flips after the turn rarely helps

Keep the same eight opportunities. Let a change of side also change
whether the rule activates. Try every pattern of side labels. The
table reports the **best** improvement over movement history achievable
after seeing the outcomes. A positive number is better.

| Number of individually changed labels | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Best gain in deg² | −40.72 | −20.59 | −6.09 | +0.76 | +1.81 | +1.81 | +1.81 | 0.00 | −22.15 |

Of 256 assignments, eight beat both movement history and automatic
reversal. The first possible win requires three carefully chosen flips.
Four are needed to reach the planned 1 deg² margin. Only by avoiding
the large misses can the contribution of line 110 dominate. None of
the eight ways to reverse entire recording chunks beat both controls.
Even the best such choice still loses 19.37 deg². These counts describe
a finite set of alternatives. They are neither probabilities nor tests
of significance. No assignment can meet the original support requirement.

## Would a smaller correction work?

Write e for the observed turn minus the history prediction, wrapped
into ±180°. Let a be +1 or −1 toward the measured side on a qualifying
turn away, zero otherwise. No residual crosses the wrap boundary from
step d = 0 to d = 45°. On these same cases the exact gain, up to
rounding of the coefficient below, is

~~~text
mean[e² − (e − a d)²] = 2 mean(a e) d − mean(a²) d²
                       = −5.019165 d − 0.625 d².
~~~

Both terms are negative for positive d. **Every fixed correction
toward the measured side above 0° through 45° loses** under this
activation rule. The result does not extend to different outcomes,
time scales, selection rules or unknown true directions.

The [second implementation](side_audit.py) reconstructed the stereo
prefixes, checked the chunk counts and independently summed the costs
of activating and deactivating corrections. [Audit output](results/side-audit.txt).
It uses the same source files and the same analyst. The way forward
is to measure the source independently of these role labels and track
both animals during the call. See the [prospective design](FIELD.md).
