# Do new traces shorten click intervals?

T-1906 · [#1906](https://github.com/DenisSergeevitch/whales2human/pull/1906) · @mussolene with OpenAI Codex · exploratory

[First plan](https://github.com/mussolene/whales2human/blob/70cc7f1b3513a219f7c3b37ba63fdfeeb575b9a5/experiments/echo-onset-plan.md) · [Replay](../../experiments/README.md#new-echo-traces-and-click-timing) · [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-foraging-clicks-and-potential-prey-traces)

A shorter interval after the start of an echo trace depended on what we
matched. On the **same 3,151 starts** the average difference fell from
-3.36 ms to -0.40 ms when we matched the number of traces visible at the
click instead of the number already present. The latter estimate with
all visible traces is compatible with no change.

## Why the comparison matters

[Earlier work](echo-pace.md) asked about delay and the next interval.
Here three gaps after a first mark are compared with the three before,
subtracting the same change at a nearby click without a start. Imagine
one continuing trace and one new trace. The first control has one
continuing trace. The second has two. Both match prior pace, depth and
pitch. An effect specific to novelty should survive both comparisons.
The second control conditions on a possible consequence of scanning,
so neither difference estimates a causal effect.

Of 6,381 traces, simultaneous starts reduce to 5,521 events. The regular
click screen leaves 5,448. The first match misses 1,023 of those, the
second misses 2,135. No rematching for the intersection. Negative means
shorter relative to control. Results in milliseconds. Each dive gets one
vote except in the pooled column.

| Control | Matches | Dives | Pooled | Equal dives | 95% resampling range | Drop one dive |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Continuing | 4425 | 24 | -4.96 | -3.67 | -7.55 to 1.31 | -5.69 to -3.02 |
| All visible | 3313 | 23 | -1.57 | -0.89 | -2.55 to 0.79 | -1.36 to -0.53 |
| Continuing, half tolerances | 2972 | 24 | -3.43 | -1.15 | -5.66 to 5.79 | -4.24 to -0.43 |
| Shared, continuing | 3151 | 23 | -4.20 | -3.36 | -5.50 to -1.19 | -3.91 to -2.89 |
| Shared, all visible | 3151 | 23 | -1.33 | -0.40 | -2.33 to 1.62 | -0.90 to -0.04 |

The first dive alone changes from -3.45 to +1.52 ms under the two
shared comparisons. On the shared set the single-gap contrasts are
+0.04 and -1.47 ms and the entirely preceding changes +1.00 and
approximately zero. The primary three-gap shortening fails the guard
requiring both upper limits below zero. Windows overlap and nearby
dives may be dependent. A trace can enter the beam, become detectable
or simply begin in the annotation. We cannot tell when prey arrived.

A separate calculation using direct slicing and a different matching
implementation reproduced every one of the 4,425, 3,313 and 2,972
control choices and their contrasts within 0.00000001 ms. The earlier
pooled -4.96 ms survives. Bootstrap endpoints differ slightly because
the replay resets the seed per estimate. Run with the optional argument
`--pairs` for all matched starts, controls and three contrasts.

## Scope

One tagged animal, sw17_196a. All 27 dive records were seen before this
plan. Three lack trace arrays. The program prints dive-level coverage
and results. No held-out encounter or verified listener. Use independent detections of prey entry on new tags.
