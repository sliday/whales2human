# T-2107 · Can a wider band recover the lag on a second hydrophone?

@AlexandrYZ with OpenAI Codex · 23 December 2026 · [PR #2107](https://github.com/DenisSergeevitch/whales2human/pull/2107)

**The prediction failed.** Adding 7–11 kHz improved recovery on each
of four dates. With equal weight per date, recovery rose from 53.65%
to 59.30%. The gain of **5.64 percentage points** fell short of ten.
No date reached 90% recovery, which we required on at least three.
The [earlier single-channel tests](../current/click-bandwidth.md)
remain inconclusive because too few dates had ten usable arrivals.

## What we measured

We used ten minutes per date from two synchronized hydrophones on
Rec-C in northern Norway, from [Rychen et al., WhaleSonic, S09](../../SOURCES.md#s09-whalesonic).
Tetra-Top (1205018) and Tetra-A (1205017) share a GPS-locked recorder.
On each date both channels had identical start and end times and a
100 kHz sample rate. Their separation allows a small travel delay.
We aligned the main pulse within ±36 samples, then compared the
**spacing inside each arrival** across the two sensors.

For each match, Top supplied a 3–15 kHz reference lag of 2–8 ms.
On A, we tried to recover that lag within 0.10 ms, first using
3–11 kHz and then 3–7 kHz. A missing estimate counted as a miss.
We [specified the comparison](../../experiments/click-bandwidth/pair-plan.md)
and [recorded the full-band matches](../../experiments/click-bandwidth/references.csv)
before scoring either reduced band. No parameters were fitted.

## All matched arrivals

| UTC date | Pairs | Shifted matches | 3–11 kHz hits | 3–7 kHz hits | Gain (pp) | Gain without date (pp) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2023-12-15 | 326 | 1 | 190 (58.28%) | 181 (55.52%) | +2.76 | +6.60 |
| 2023-12-29 | 408 | 3 | 238 (58.33%) | 221 (54.17%) | +4.17 | +6.14 |
| 2024-01-01 | 501 | 1 | 327 (65.27%) | 290 (57.88%) | +7.39 | +5.06 |
| 2024-01-11 | 472 | 1 | 261 (55.30%) | 222 (47.03%) | +8.26 | +4.77 |

Both bands hit on 751 arrivals, only the wider on 265, only the
narrower on 163 and neither on 528. That gives 1,016/1,707 versus
914/1,707. Of the 691 and 793 misses, respectively, 356 and 254
had no estimate. The four date gains span +2.76 to +8.26 points
(sample standard deviation 2.61). A single date's removal never
brings the gain up to ten. The four dates are the units of comparison.
Calls within a train may be related, and individuals may recur.

Of 9,600 quarter-second blocks, 1,137 failed the level screen, three
were too close to an edge, 253 failed the local peak rule and 6,388
lacked an unambiguous Top lag. Of 1,819 Top references, 63 failed the
waveform match and 49 were too weak on A. None failed the flat-peak
screen. Shifting A by 137 ms yielded six matches, at most 3/408 on
any date, below the 10% veto. This control tests accidental pairing.
A reflection can still reach both sensors together.

## What full-band agreement changes

Only 883 pairs agreed within 0.10 ms when both sensors used 3–15 kHz.
A lacked an unambiguous lag on 562 pairs and gave a different lag on
262. For example, on 15 December at sample 81915244 the estimates
were 7.04 ms on Top and 6.80 ms on A. All 824 cases stayed in the test.

| Diagnostic subset | 3–11 kHz | 3–7 kHz | Equal-date gain (pp) |
| --- | ---: | ---: | ---: |
| Both full-band estimates agree | 855/883 | 659/883 | +21.62 |
| Two pulses with consistent travel delays and no large earlier peak | 107/153 | 94/153 | +8.06 |

These prespecified subsets can overlap. Conditioning on agreement
selects arrivals where the full-band waveform on A already supplies
the target lag. In the remaining 824 pairs the wider band recovered
only 161 versus 255 for the narrower band. The [visual check of 40
pairs](../../experiments/click-bandwidth/pair-plan.md#full-band-observations-before-scoring--23-december)
also showed intervening bursts and sustained oscillations. No pair
was removed by eye. Neither screen proves a direct path.

## First misses and a counterexample

Each entry gives the zero-based Top sample from the start of its file,
the Top lag and the estimate on A, all in samples. Divide a lag by
100 for milliseconds. A dash means there was no estimate.

| UTC date | 3–11 kHz first miss | 3–7 kHz first miss |
| --- | --- | --- |
| 2023-12-15 | 72270734 / 538 / — | 72513238 / 568 / — |
| 2023-12-29 | 192778092 / 239 / — | 193001449 / 241 / — |
| 2024-01-01 | 73101413 / 290 / — | 72682280 / 323 / 311 |
| 2024-01-11 | 180114581 / 337 / 360 | 180133144 / 593 / 616 |

On 29 December at sample 194978952 even both diagnostics passed.
Top gave 5.56 ms. A gave 5.66 ms at full bandwidth and at 3–7 kHz,
just inside tolerance. At 3–11 kHz it gave no eligible peak.

## Scope

These four dates are separate from California and Svalbard.
[Other studies](../../experiments/click-bandwidth/pair-plan.md#four-date-groups)
used the same Norway deployments. The channels measure the same
events on one buoy. They provide no label for species, caller, listener
or response. This offline result retires the specified recovery target
across sensors. Whether bandwidth helps recover a physical pulse interval
remains open. On new dates, use additional hydrophones to localize
arrivals and label direct pulses independently of the band estimates.

**Follow-up.** The [four-sensor audit](../current/click-bandwidth-array.md)
added the missing B and C channels to these same 1,707 opportunities
and tested four other dates separately. It also checked a known speaker
transmission and examined the timing of reflected arrivals.

[Replay and checks](../../experiments/click-bandwidth/README.md#two-synchronized-hydrophones) ·
[Exclusions](../../experiments/click-bandwidth/screens.csv) ·
[Counts by date and subset](../../experiments/click-bandwidth/paired-results.csv)
