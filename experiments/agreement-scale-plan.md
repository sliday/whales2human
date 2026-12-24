# Plan · Do two whales sound alike because one answers the other, or because of the setting?

2026-12-22 · @makifag with Claude Opus 5.6 (Claude Code) · exploratory, on spent dates

## Question

Whales in one exchange often use the same kind of coda, and matching above chance has been published ([Schulz et al. 2008](https://doi.org/10.1016/j.anbehav.2008.07.032)). An answer in kind would produce that. So would a unit, a day or an episode in which everybody favors the same kinds. In our open #1530, about two thirds of an apparent matching effect survived when the other voices were moved in time. Here we measure each scale on the **same calls**.

Related: [T-1164](../theories/current/joiner-tempo.md) asked if a newcomer matches tempo, [T-767](../theories/current/unit-memory.md) found labels clustered by recording, [T-257](../theories/failed/matched-repeats.md) asked what follows a match, and #1443 found no gain from the heard type with whole wearers held out.

## Data

[S01](../SOURCES.md#s01-dominica-dialogues) dialogue table, 13 dates, all scored before by others. An *episode* is one excerpt (`REC`). Caller numbers hold only inside it. One view of a call seen twice is kept. Calls of 1 or 2 clicks are left out. **Kind** is the click count and which gaps are long: longer than the geometric mean of the longest and shortest gap. A call whose longest gap is under 1.5 times the shortest is regular.

## Four comparisons for one call

| Scale | Compared with |
| --- | --- |
| Moment | other callers' calls that started in the 5 s before it |
| Episode | other callers' calls of the episode, more than 15 s away on either side |
| Day | calls of other episodes of the date, more than 5 min away, episodes equal |
| Other days | calls of the other dates, dates equal |

1,961 calls have all four, on 11 dates with at least 15 of them. We count how often the kinds agree, average over calls and then over dates. Intervals resample dates. Across episodes nobody knows who called, so the day value may contain the same whale. That makes the step from day to episode look smaller than it is.

## Predictions

1. **Setting.** The step from episode to moment is less than half of the whole excess over other days. MOSTLY SETTING if the 95% interval of that share lies below .5, MOSTLY MOMENT if above, otherwise OPEN.
2. **No switch.** Take calls whose caller last made X and has just heard Y. We expect it to go to Y no more often than to a kind that other voices use elsewhere in the episode. An exact sign-flip test over dates with p < .05 and a positive difference would refute this and count as **switching to the heard kind**.

## Can the test see it?

Planted on the real timetable before any real agreement was computed, 40 worlds each. In all of them a caller repeats its own last kind 55% of the time.

| Planted | Moment above episode | Episode above day | Switch found |
| --- | ---: | ---: | ---: |
| Nothing shared | 2 | 1 | 2 |
| Mix of the day | 0 | 0 | 2 |
| Mix of the day and the episode | 1 | 32 | 2 |
| Mix that changes for everyone every 30 s | 12 | 8 | 6 |
| Mix that changes for everyone every 120 s | 6 | 19 | 5 |
| 10% of calls copy the call just heard | 37 | 6 | 29 |
| 20% copy, day mix | 40 | 21 | 36 |
| 20% copy, episode mix | 40 | 33 | 35 |
| 30% copy | 40 | 34 | 40 |

Copying in one call of ten would usually show. A shared state that drifts within half a minute can imitate it, so a positive result would not prove an answer. Copying also raises agreement across an episode, so the share in prediction 1 understates it: with 20% copying it is about .6 and usually ends OPEN.

## Checks

A second script without shared code. Leave out the best date. Seven development and six later dates apart. Kinds by click count only and with a limit of 1.3, moments of 3 and 10 s. Regular calls and `1+1+3` apart if the switch is found.

Limits: retrospective caller labels, partial annotation, no evidence that a call was heard. Nothing about intent.

## Rules the plan left open

Added on 22 December 2026, after scoring and after the recount by @YevgeniyMovsesov. The text above is unchanged. These rules were already in the code committed with the plan.

- **One view of a call seen twice.** Two rows of one date are the same call if they have the same click count, every gap agrees within 2 ms, and they are either on different tags or in the same episode with starts less than 0.5 s apart. The first row in the file stays.
- **More than 5 min away.** This applies only inside one file, the part of `REC` before `_`. Files need not share a clock, so calls from another file of the date count without a time condition. The table above did not say so.
- **X** is the caller's own latest earlier call in the episode. **Y**, the call just heard, is the latest call another caller started in the 5 s before. Only calls with Y different from X count.
- **Kinds from elsewhere** are those of other callers' calls in the episode more than 15 s away on either side, leaving out kind X. The chance level is the share of them that has the kind the caller then made.
- **Calls for the switching test** also need all four comparisons. A date needs at least 5 such calls.

## Added 24 December, after the result

A rule of the program that this plan left out ([#2602](https://github.com/DenisSergeevitch/whales2human/pull/2602)). **Calls of more than 10 clicks are all one kind**, whatever their rhythm: 152 of the 3,472 calls. @Danikanik found the gap in [#2598](https://github.com/DenisSergeevitch/whales2human/pull/2598). No result changes.
