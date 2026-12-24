# T-2082 · Can a feeding buzz predict movement away?

**The extra movement was not reliably predictable.** We tested whether, after one tag recorded a burst of fast clicks, the other whale would move farther from the first whale's depth than its recent swimming suggested. A five-metre adjustment reduced the average error of one model by 0.47 m. Off Norway, moving the warnings to other times worked better. A simple forecast that repeated the other whale's last minute of vertical travel got worse with the adjustment in both encounters.

@Waland2 with OpenAI Codex · [#2082](https://github.com/DenisSergeevitch/whales2human/pull/2082) · [T01](../current/dive-intention.md) · [plan before scoring](https://github.com/Waland2/whales2human/blob/7d7888f531537150e7a99b06e87420249d2dc1a2/experiments/before-buzz/plan.md) · [implementation and timing conventions](https://github.com/Waland2/whales2human/tree/9f475b9cd50f89204e2c0cc248d0e282515023b5/experiments/before-buzz) · [replay](../../experiments/README.md#t-2082--clicks-before-a-buzz)

## When could we have recognized the match?

[#2061](https://github.com/kateryna-che/whales2human/blob/a0cfd7b21df7cedc7009310ccf1e62ce1b02a3a6/theories/failed/towards-buzz.md) found no reliable **approach** after a feeding buzz. In one comparison it used 187 buzzes near matching sequences of ordinary clicks on two tags. The measured movement averaged **2.54 m away** from the apparent buzzer's depth relative to shifted times. That sign motivated this exploratory check. The earlier analysis deliberately looked five minutes either side of the forecast. Could a match already known before the buzz predict withdrawal, or did later joint activity select those cases?

I rebuilt the comparison on its two qualifying pairs. Out of 552 qualifying buzzes on the two pairs, 187 had a nearby match. The original 4,999 rotations gave −2.542 m (shift reference range −7.50 to +2.40). Averaging over all allowed shifts gave −2.504 m versus +2.840 m in the other 365 cases. Both methods subtract expected motion at shifted times after accounting for the second whale's history. Positive means toward the first whale's earlier depth. The model here was fitted on the same records it scored.

A match needs five clicks on each list. The fifth must arrive on **both** and remain isolated for more than 0.2 s. The first click alone cannot tell us a sequence will match. The forecast starts 5 to just under 10 s after the apparent buzz ends.

| First complete match in the window | Buzzes | Mean toward, m | Contribution to the 187-case mean, m |
| --- | ---: | ---: | ---: |
| Before the buzz began | 83 | −5.81 | −2.58 |
| From onset through forecast time | 0 | — | 0 |
| During the minute being predicted | 25 | −1.91 | −0.26 |
| Later or unconfirmed | 79 | +0.79 | +0.33 |

**The later matches do not explain the overall negative sign.** Those 104 cases averaged +0.14 m together. In 100, even the first marked click came after forecast time, and in 76 it came after the whole minute. Each row keeps the original comparison times so the contributions add back to the estimate before rounding. This is a breakdown of a retrospective contrast, not a new test of hearing.

| Apparent sender → other tag | Parent cases | Already matched | Mean toward in those cases, m | Mean in remainder, m |
| --- | ---: | ---: | ---: | ---: |
| Dominica 140a → b | 12 | 6 | −4.07 | +9.28 |
| Dominica 140b → a | 11 | 4 | +11.56 | +9.42 |
| Norway 241a → b | 102 | 41 | −5.63 | +3.85 |
| Norway 241b → a | 62 | 32 | −8.55 | −11.42 |

Among the 83, omitting one of 23 recipient hunting periods at a time gave −7.24 to −4.82 m. But **Dominica gave +2.18 m and Norway −6.91 m**. Requiring eight matching gaps instead of four left 54 cases (−8.79 m), **53 from Norway**. Moving one list by ±61, ±307 or ±911 s gave up to 5 early matches in Dominica and 2 in Norway with four gaps, zero with eight. Even a small number of spurious matches can qualify several buzzes.

## What could we predict using only earlier observations?

For a separate forecast I used only depths recorded at or before each required time, no later hunt information, and an earlier completed match. I fitted a linear forecast using both depths, their order, each tag's last minute of travel and the second tag's last 20 seconds. Each fit used the **other** encounter. Both had already been studied. I shifted the predicted endpoint 5 m away from the first tag's earlier depth, about half the largest directional effect that prompted the test. The target is the other tag's depth change in 60 s. The reference depth stays fixed even if the first whale moves.

| Encounter | Scored | Context error | With 5 m away | With 5 m toward | Away gain | Gain at rotated times |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dominica | 10 | 24.68 | 23.80 | 25.68 | +0.88 | +0.33 |
| Norway | 68 | 54.37 | 53.96 | 55.27 | +0.41 | **+0.93** |
| Pooled | 78 | 50.56 | 50.10 | 51.48 | +0.47 | +0.85 |

Errors are mean absolute differences in metres. Gains use unrounded values. The adjustment helped in 43 cases and hurt in 35, with no ties. For example, at eligible opportunity 77 with 241a as the apparent sender, 241b moved 57.46 m more toward the target than predicted. The adjustment increased the miss to 62.46 m. For the same direction at 205 it cut the miss from 30.47 to 25.47 m. The [scorer](../../experiments/before-buzz/audit.py) prints all cases with `--details`.

- **Timing failed twice in Norway.** Rotating the warnings over other eligible moments beat the actual gain. On 46 cases with an earlier comparison, the adjustment saved 0.97 m in the minute ending one second **before** the buzz versus 0.22 m afterward. In Dominica the corresponding nine gave −0.56 versus +0.42 m. The other 23 lacked a qualifying earlier comparison.
- **Direction mattered.** Gains by sender a and b were +1.46 and 0.00 m in Dominica, −0.76 and +1.88 m in Norway. Deleting any one recipient period gave +0.22 to +1.02 m pooled. The 23 periods come from just two encounters. Adjacent forecasts can overlap.
- **Timing uncertainty.** Shifting each b clock −1 or +1 s left 77 scored cases each time, 76 shared with nominal by sender and final buzz click. Two dropped out and one entered each time. No common win became a miss or vice versa. Pooled gains were +0.42 and +0.47 m. The Norwegian rotation still won (+0.88 vs +0.45 and +0.92 vs +0.40). At −1 s a single period deletion in Dominica gave −0.34 m. The fixed rule required both controls and all deletion checks to hold on both encounters and clocks. **Retire it.**

## Could a simpler movement forecast do as well?

These [checks came after scoring](../../experiments/before-buzz/check-plan.md). Each cell compares error without and with the same 5 m adjustment on exactly the same cases.

| Forecast | Dominica, 10 | Norway, 68 |
| --- | ---: | ---: |
| Hold depth | 18.30 → 19.86 | 53.68 → 53.09 |
| Repeat the previous minute's vertical travel | 27.97 → 28.38 | **25.61 → 26.47** |

Pooled over 78 forecasts, repeating the last minute gave **25.91 m** of error versus **26.72 m** with the adjustment. Even choosing the distance in hindsight could save **zero** against this baseline in either encounter. In 5/10 and 35/68 cases the actual endpoint was already on the target side of that prediction or exactly at it. Moving any fixed distance away adds that whole distance to the error in at least half the cases, and can save at most that distance in each remaining case. This bound covers constant nonnegative corrections to this one baseline on these examples.

Restricting rotations to the same recipient period still beat real timing in Norway (+0.51 vs +0.41 m), though not Dominica (+0.63 vs +0.88). Counting only the first forecast per period gave +2.19 and +0.60 m in 4 and 19 periods. Requiring eight gaps left one forecast in Dominica and 48 in Norway (+5.00 and +0.16 m). None of these checks changes the decision.

## Coverage and limits

[Marques and the original DTAG teams, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) supplied detection times and depths. Credit Shane Gero and the Dominica Sperm Whale Project and the Norwegian 3S-2019-OPS team. [Wensveen et al., S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) supplied Norwegian baseline minutes during a study that included sonar exposure. The checks apply the mask at specified instants, without asserting uninterrupted baseline or complete detection. The [plan](../../experiments/before-buzz/plan.md) groups 20 May 2018 and 29–30 August 2019 separately, including other annotations and both sides of midnight.

| Sender | Marks | Buzzes | Parent eligible ticks | Forecast ticks with buzz | With history | Earlier match | Scored | Wins / misses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 140a | 73,166 | 205 | 1,955 | 164 | 95 | 6 | 6 | 4 / 2 |
| 140b | 64,724 | 176 | 2,025 | 173 | 96 | 6 | 4 | 2 / 2 |
| 241a | 168,025 | 505 | 4,157 | 473 | 234 | 40 | 38 | 16 / 22 |
| 241b | 91,942 | 289 | 4,282 | 274 | 116 | 31 | 30 | 21 / 9 |

The parent counts buzzes. The forecast counts one decision per five-second tick, using the latest qualifying end. Its 83 warnings before follow-up are a separate selection. Five lacked follow-up. Truncating both lists at issue reproduced the buzz and match decisions at every eligible buzz tick. A [second program](../../experiments/before-buzz/check.py) independently searched all time-near starts and rebuilt the grids, fits and rotations from source. It recovered 83/187, −5.813054 m and the four nominal model errors by encounter to six decimals. The same agent wrote both programs.

[Shared sequences](../current/click-maker.md) do not identify their source. The match could come from either whale, a third whale, an echo or chance. A tag's records alone cannot prove continuous attachment, receipt of the quieter buzz, or that a change began afterward. The [May clips](../current/two-tag-labels.md) and [Norway pressure clocks](../current/pressure-time.md) do not settle that. Depth change also misses horizontal motion.

**Next test.** On new pairs, mark buzz arrivals on the second tag from synchronized audio independently of movement. Compare received and unconfirmed buzzes of the same caller at similar relative depths and prior speeds, using continuous pressure and the previous minute's motion as a baseline.
