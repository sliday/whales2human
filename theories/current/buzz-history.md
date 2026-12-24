# Does a feeding buzz help predict another whale's next buzz?

**Inconclusive.** An earlier burst of rapid clicks improved the forecast
on three of four Norwegian tag pairs. But the second whale was already
more active **before** the first whale's burst. Using both whales'
movements beat the proposed update, and changing which minute counted
as the cue could erase the gain.

[T-1230 · #1230](https://github.com/DenisSergeevitch/whales2human/pull/1230)
· @storozhukkk with OpenAI Codex · 22 December 2026 · exploratory
· [Frozen plan](../../experiments/buzz-history/plan.md)
· [Decisions](../../experiments/buzz-history/decisions.md)
· [Replay](../../experiments/README.md#t-1230-running-feeding-history)

## Was the second whale already busy?

The [2019 field team](../../SOURCES.md#s160w-norway-2019-paired-tags)
marked the minutes in which each tagged whale started at least one
feeding buzz. A zero allows ongoing buzzing or other clicks. At the
start of a minute on whale B, predict whether it will start a buzz
in the next 60 seconds. Use the latest minute on A that ended at
least 30 seconds earlier. On the reported clocks the gap was 35–85 s.

| B minutes with a start | A start (956 windows) | A zero (1,918 windows) |
| --- | ---: | ---: |
| Last complete B minute before A's selected minute began | 471 (49.3%) | 688 (35.9%) |
| B minute just before prediction | 453 (47.4%) | 715 (37.3%) |
| B minute being predicted | 468 (49.0%) | 706 (36.8%) |

These pooled counts describe the same windows at three times. The
earliest gap is already larger than the forecast gap. Both whales
could be working a productive patch or at similar stages of their dives.

## Let the forecast learn during a dive

[#547](buzz-within.md) tried an update after its original prediction
failed. [#1208](buzz-placement.md) then asked which minutes it got
right given B's eventual total. Here we ask how much it adds once the
forecast tracks B's activity **as it happens**.

Start with five versions of each forecast, multiplying the odds by
¼, ½, 1, 2 or 4. Give them equal weight. After each observed B minute,
give more weight to the versions that assigned greater probability
to what happened. Start over after each gap in scored minutes.
The 85 stretches are parts of dives and can share a dive.

| Information available | Fixed loss | Running loss | Running misses at 50% |
| --- | ---: | ---: | ---: |
| H · B's depth, motion, strokes and earlier starts | .474051 | .462080 | 628 |
| D · H plus A's unexpected start or zero | .472404 | .460833 | 627 |
| C · H plus both whales' context, excluding A's latest flag | — | .460222 | 626 |
| F · C plus the same update | — | .458841 | 630 |

Lower log loss is better. Average minutes within each pair then give
each pair equal weight. Miss counts pool minutes. D corrected 30 H
misses and introduced 29. On 245a row 33624, a start on 244a row
32989 helped raise the running forecast from 48.5% to 56.1%. No start
was marked on B. On this pair both directions lost.

The update adds log(1.5) times the difference between A's actual flag
and its estimated probability given both histories. Thus D also uses
context through that estimate. C includes A's movements, four prior
start flags, the depth gap and lag. Comparing F with C holds those
inputs fixed. Each forecast learns its own running weights.

| Tags | B starts / minutes | H minus D, nats per minute | Omit this pair | After two B zeros |
| --- | ---: | ---: | ---: | ---: |
| 241a/b | 535/1,291 | +.002317 | +.000891 | −.000130 |
| 244a/245a | 121/471 | −.002910 | +.002633 | −.003265 |
| 255b/c | 314/727 | +.000824 | +.001388 | −.000180 |
| 259a/b | 204/385 | +.004758 | +.000077 | +.012718 |
| Overall | **1,174/2,874** | **+.001247** | | **+.002286** |

The gain cleared the planned .001, but D lost to C by .000611.
The central 95% of 256 ordered resamples of the four pairs ran from
−.001603 to +.003774. This measures sensitivity to four deployments.
Minutes share histories and both directions share whales. After two
zeros on B (179 starts in 1,284 minutes), the gain depended entirely
on 259. Omitting it gave −.001192.

Circular shifts within each stretch preserved the sequence of updates
up to a cut. Only 10 of 1,999 matched or beat the observed gain
(add-one tail .0055). A shift moves the contextual estimate too,
including information from B that can now come from a later minute.
This tests sensitivity to timing. It cannot measure the probability
that one whale responded to the other.

## A tenth of a second can change which minute counts

Keep the 2,871 B targets shared across clock settings. Apply −15, 0
or +15 seconds to the second device in each pair, reversing the
relative offset when roles swap. The gain ranged from −.000317
to +.001279. **Nine of 81 settings erased it**, all those moving
both 241b and 259b forward by 15 seconds. Only 36 met .001.
These offsets are hypothetical. Each setting updates from its own
prior minutes before restricting the comparison to common targets.

**After scoring**, we checked the boundary directly, following
[#1092](../failed/reciprocal-clocks.md). Move 241b forward by 5.1 s
and leave 245a and 255c unchanged. With 259b shifted by 6.0 s, H minus
D was +.001490. At 6.1 s it was −.000236. At exactly 6 s one direction
can use a later A minute while the other still meets the inclusive
30 s cutoff. Another tenth moves the second direction back a whole
minute. The animals' actions in the table stayed the same.

For example, at 241a row 28350, moving 241b from +5.0 to +5.1 s
substituted row 29685 (zero) for 29686 (start). D fell from 53.7%
to 45.0%, correcting a false alarm. Earlier updates can change too.
The apparently stronger F over C gain of .001381 shrank to .000021
without 259 and reversed in the same nine clock settings.

## What would settle it?

These are reused [2005 and 2017 training](../../SOURCES.md#s148m-norwegian-minute-records)
and [2019 evaluation](../../SOURCES.md#s160w-norway-2019-paired-tags)
records. We rely on the field teams' wearer assignments and annotations.
Only [241](../failed/norway-pair-separation.md) has strong evidence
of sustained proximity. The minute tables cannot show which clicks
arrived at B, whether B heard them or when a pursuit began.

On new nearby pairs, measure prey, track both animals continuously
and verify direct arrivals on synchronized audio. Freeze the F versus C
comparison before scoring. Require gains across measured clock
uncertainty and when B has yet to begin a pursuit. No inference about
intent or meaning follows from this test.

## Independent recording search

The [follow-up search](../../experiments/buzz-history/availability.md)
found no new pair with the synchronized feeding and movement histories
needed for a rerun. The strongest lead is the [Gulf trio](../../SOURCES.md#s344j-simultaneous-tags)
on 11 September 2002. Three tags overlapped for more than 11 hours
in one encounter. The published summaries leave clock drift, stroke
counts and coverage of buzz starts unresolved. No new forecasts were
scored. The original result remains inconclusive.

[T01 · Earlier feeding clicks](../failed/buzz-advance.md) · The five-point adjustment raised error on three of four pairs. See the [replay](../failed/buzz-advance.md#replay).
