# A small gain from the other tempo came from swapping returns

[T02](../current/shared-rhythm.md) · [#2432](https://github.com/DenisSergeevitch/whales2human/pull/2432)
· @Shalimov04 with OpenAI Codex · 24 December 2026

**Retire this assignment rule.** We paired November sounds with
February sounds. Using the pulse profiles to guess which recording
produced each next peak, borrowing a quarter of the other train's
tempo looked helpful. With the original file labels the same change
made both forecasts worse. The two recordings were months apart.

## One mistake you can replay

Take the first ten seconds of the first November file and seconds
220–230 of the February file in [S2432M](../../SOURCES.md#s2432m-madeira-recordings).
Each has four roughly evenly spaced peaks that stand out over
weaker sounds. Set the fourth peak of each to time zero. The
following comparison averages absolute timing errors over both
directions, in milliseconds.

| Which next peak belongs to each history? | Each keeps its own pace | Give the other pace 25% weight |
| --- | ---: | ---: |
| Original file labels | 119.88 | 220.22 |
| Assigned by pulse profile | 521.24 | 420.90 |

The two assignments differ by a swap. Each forecast now aims at
the other file's return. Pulling the predictions closer together
reduces the penalty for that mistake. This example was selected
after scoring as the first such reversal. Timing and strongest
pulse lag both assigned these two peaks correctly.

## Which sounds passed?

We used three one-channel recordings by Redaelli and colleagues
from [2 November 2023 and 26 February 2024](../../SOURCES.md#s2432m-madeira-recordings).
The authors list regular clicks in all three and codas in two.
A file label identifies the recording. A particular peak could be
an echo, another sound or one of several animals. Neither the
number of whales seen nor a pulse lag identifies a caller.

The [first plan](https://github.com/Shalimov04/whales2human/commit/5cfc4cda349d4d981bd53fa28753acd5201f050d)
required four consecutive peaks in a regular train. All 159 full
ten-second blocks supplied four detections by 8 s. Only four had
even three consecutive gaps in the 0.25–1.5 s range. Three met
the regularity rule, all in the second November file. **No
cross-date pair.** This test was inconclusive.

We [then fixed a second rule](https://github.com/Shalimov04/whales2human/commit/5264b4e49960377131a140c97f47dad4a47bd625)
allowing weaker sounds to intervene. In each block take the first
regular four with no skipped peak as loud as the weakest member.
At 20 ms after peak four, forecast the next peak at least that loud
within 1.8 s of peak four. The forecast uses the median of the three
gaps. No substitution after a missing return. Deleting later audio
preserved the selection, level, pace and pulse profile.

| File | Blocks | No such history | Attempts | Missing return | Scored |
| --- | ---: | ---: | ---: | ---: | ---: |
| First November file | 55 | 14 | 41 | 2 | 39 |
| Second November file | 62 | 13 | 49 | 6 | 43 |
| February | 42 | 21 | 21 | 1 | 20 |

No further loss to clipping or zero norms. We paired each November
history with each February history. Both comparisons share 20
February returns. Unlike [#470](../current/monterey-overlap.md)
we kept audio separate, with both next peaks supplied. This isolates
assignment error without masking. There is no physical arrival
between these dates.

## Which history does each peak resemble?

The profile measures how much a click envelope resembles a delayed
copy of itself at 125 lags from 1.83 to 7 ms. Match each history to
one return to maximize total profile similarity. Compare matching
by just the highest bin or just the expected gap. Ties get half
credit. [#2149](https://github.com/DenisSergeevitch/whales2human/pull/2149)
compared receivers for the same impulse. Here the question is about
a later impulse and different data.

| November file paired with February | Scored / possible | Profile correct | Strongest lag | Timing | Profile after omitting one history |
| --- | ---: | ---: | ---: | ---: | ---: |
| First | 780 / 861 | 494 (63.3%) | 66.7% | 63.0% | 61.4–65.7% |
| Second | 860 / 1,029 | 580 (67.4%) | 73.3% | 63.4% | 65.7–70.9% |

Each file passed the ten-history minimum. Neither comparison met
80% or beat both rivals. With prior pulse lags at least 0.25 ms
apart, profiles scored 405/642 and 479/702. No interaction was
scored within either date.

## What did that do to the forecast?

| November file | Known labels, own → blend (ms) | Assigned labels, own → blend (ms) | Change in apparent gain |
| --- | ---: | ---: | ---: |
| First | 242.17 → 250.56 | 263.82 → 261.37 | +10.84 ms |
| Second | 280.16 → 287.16 | 296.40 → 294.69 | +8.71 ms |

On the separated-lag subset the apparent gains were 1.91 and
1.75 ms against actual losses of 10.72 and 8.09 ms. In a post hoc
check, removing one history and all its pairs left the full-panel
apparent gains at +0.14 to +4.63 and −0.92 to +5.14 ms. With true
file labels the blend always lost. The size of the bias depends on
the selected histories. Pair counts are repeated comparisons of
102 returns on two dates. They cannot support population estimates.

This is a failure of a proposed measurement, with no biological
test of tempo following. It does not revise the direction-based
test in [#2410](https://github.com/DenisSergeevitch/whales2human/pull/2410).
A harder test would withhold independently localized returns from
simultaneous animals and include missed or ambiguous arrivals.

[Plan](../../experiments/madeira-return-plan.md) ·
[Replay](../../experiments/README.md#return-assignment-off-madeira).
Codex designed and ran both tests. A separate calculation from
PCM used a direct filter, inserted peaks in descending level order,
computed autocorrelation by Fourier transform and minimized squared
distances between unit profiles. It reproduced the initial shortage,
all panel sizes, match counts, mean errors and deletion ranges.
