# T01 · Does named donor timing improve a foraging forecast?

@SeiOkami with OpenAI Codex · [#1736](https://github.com/DenisSergeevitch/whales2human/pull/1736)
· [Frozen plan](../../experiments/donor-timing/plan.md) · [Replay](../../experiments/README.md#named-donor-buzz-timing)

Adding the timing of individual donors **raised forecast error in
both spent trios**. In 2005 Brier error went from .079534 to .080294
on 1,989 target minutes. The direct donor-exchange comparison had only
four positive target minutes over two hours, below the planned support
floor. The model lost on these records. The question of donor-specific
response remains open. The [active sonar audit](../../experiments/donor-timing-sonar/README.md) removed 135 forecasts and left the 2005 result negative. The donor-depth feature uses the latest available depth
without an age limit. In a post hoc check, the reviewer found that
four of the 1,989 forecasts from 2005 (two each for 199a and 199c)
used a depth 92–177 seconds old for one donor. Dropping those four
forecasts changed the Brier saving from −.000760 to −.000762.

## Hold one target fixed

On each tagged target B, forecast whether its next minute contains an
annotated feeding buzz onset. Fit separately by wearer on other hours
of the same encounter, with a five-minute purge on both sides of the
scored hour. Both models see prior marks and movement on B, elapsed
time and available donor depths and movement. Each donor contributes
three completed mark bins. The latest bin ends 60 to under 120 seconds
before the forecast. Donor bin edges can differ across tags. The
baseline sees the number of marked donors at each lag, how often the
same donor marked across slots, and the number of marks from each
named donor. The update adds which donor supplied the marks across slots.
The models are fit separately, so their predictions can also differ
when the added contrasts are zero.

[#95](../failed/shared-foraging.md) pooled donor residuals.
[#578](../failed/buzz-switch.md) compared switching donors with
repeating across two marked slots, with sparse outcomes.
[#1506](../failed/triad-buzz-choice.md) held the sender fixed and
predicted which of two peers buzzed. [#1691](https://github.com/DenisSergeevitch/whales2human/pull/1691)
tested an update from recent starts on active target animals.

Use [S148M](../../SOURCES.md#s148m-norwegian-minute-records) on 18 July
2005 across midnight with [S95T](../../SOURCES.md#s95t-norway-deployment-clocks)
clocks, and separately [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
on 12 September 2019. Both trios were used in #578. On 2019, 255d is
a mark donor only because its pressure record failed. The annotations
identify whose mark the analysis uses. The minute tables lack exact
emission and arrival times, direct-arrival or echo checks, and continuous
range between animals. Baseline masks restrict the retrospective sample.

## What happened?

| Trio and target | Positive minutes / forecasts | Group profile and donor totals | Add donor timing | Brier saved |
| --- | ---: | ---: | ---: | ---: |
| 2005 pooled | 349/1,989 | .079533893 | .080293733 | −.000759840 |
| 199a | 61/663 | .095993281 | .096463044 | −.000469763 |
| 199b | 141/661 | .089266880 | .090392460 | −.001125580 |
| 199c | 147/665 | .053449563 | .054135069 | −.000685506 |
| 2019 pooled | 173/466 | .135375638 | .136757186 | −.001381548 |
| 255b | 70/233 | .181444163 | .183581689 | −.002137526 |
| 255c | 103/233 | .089307112 | .089932682 | −.000625570 |

Before training, 3,110 target minutes in 2005 lost 492 to B history,
one to absent B outcome and 628 to incomplete donor timing. In 2019,
1,551 target minutes lost 235, four and 796 respectively, plus 50 to
missing or out-of-baseline donor marks. No remaining rows failed the
geometry filter and no folds had one-class training. The primary
timing contrast was nonzero on 708 eligible minutes, with 117
positives across ten hours, meeting its support floor. Loss increased
there from .074074 to .076184. In the deeper, not strongly rising
subset, loss rose from .152087 to .153330 on 635 minutes. At 199b
source row 3741, a positive outcome, adding timing lowered its
forecast probability from .327 to .201.

For equal donor totals, swapping their complete mark histories
preserves every baseline feature. Of 29 informative 2005 swaps,
four were positive in two hours. The plan required ten in three
hours. Observed timing scored .038575 versus .035471 with swapped
timing. The 2019 sensitivity had one positive in 13 swaps and
scored .041902 versus .027023. The limited support leaves the
planned swap comparison inconclusive.

Omitting one hour with predictions fixed gave gains of −.000864 to
−.000384 in 2005 and −.002096 to −.000914 in 2019. Omitting one
target left every gain negative. All four ±5 s relative-clock
perturbations also gave negative gains (2005 −.000760 to −.000399,
2019 −.001775 to −.001382). On common rows, using donor marks that
could only occur after the target outcome minute gave a gain of
−.000395 versus −.000765 for the actual earlier marks in 2005
(1,977 rows). In 2019 the corresponding gains were −.001589 and
−.001351 (454 rows). The two trios and adjacent minutes cannot
support a population interval or independent replication.

A separate scan checked every nominal and common-row target and donor
pointer, including the informative and swapped histories, against the
original minute grids. It reconstructed the Brier losses from the
exported probabilities. A decisive follow-up needs new close trios
with known buzz arrivals and enough opposite donor allocations at
equal activity, with target motion and local conditions measured
before the cue.
