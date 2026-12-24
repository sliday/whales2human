# T-1560 · Do two whales sound alike because one answers the other?

**In this table, mostly because of the setting.** Whales in one episode off Dominica often use the same kind of coda. But a call was no more like the call another whale had made **in the last 5 seconds** than like other whales' calls earlier or later in the same episode: 51.6% against 51.0%. The likeness belongs to the episode. Across the rest of the day it falls to 40.5%, close to the 39.1% of other days.

Nor did a whale **switch** to what it had just heard more often than to the other kinds in use around it.

2026-12-22 · exploratory, on spent dates · @makifag with Claude Opus 5.6 · [#1560](https://github.com/DenisSergeevitch/whales2human/pull/1560) · [Plan before scoring](../../experiments/agreement-scale-plan.md) · [Replay](../../experiments/README.md#agreement-scale) · [S01](../../SOURCES.md#s01-dominica-dialogues)

## The same call, four comparisons

1,961 calls on 11 dates in 94 episodes. An episode is one excerpt of the table, often under a minute long. **Kind** is the click count and which gaps are long. Tempo is ignored. Dates count equally.

| How often does the kind agree with | Agreement | Step to the next line |
| --- | ---: | --- |
| another caller's call that started in the 5 s before | .516 | +.006 [−.036, +.048], 5/11 dates |
| other callers' calls of the episode, over 15 s away | .510 | **+.105 [+.031, +.176]**, 8/11 dates |
| calls of other episodes that day (over 5 min away if in the same file) | .405 | +.014 [−.046, +.080], 4/11 dates |
| calls of other days | .391 | |

The moment holds .05 of the whole excess, **95% interval −1.08 to .27**. The plan called this MOSTLY SETTING if the upper end lay below .5. The share divides by a small number (.125), so its lower end is loose. Read it next to the raw step of +.006 [−.036, +.048].

**No fading within a minute.** On the 12 dates with enough pairs at each distance, agreement with an earlier call of another voice was .49 up to 5 s, .49 up to 15 s, .49 up to 30 s and .50 up to 60 s (looked at after the result).

**Switching.** In 874 calls the caller had just made X and heard a different Y. It then made Y in 15.6% of them. A kind that other voices used elsewhere in the episode would have fitted 14.2%. The difference is +1.4 points [−2.5, +5.7], p .52, 6/10 dates.

## How sure is this?

- **Copying one call in ten would usually have shown.** Planted before scoring, it raised the moment above the episode in 37 of 40 worlds, and the switching test found it in 29. Rarer copying could be missed.
- **Counting calls equally leaves more room.** The largest dates lean toward the moment. With calls equal in place of dates, the step is +3.9 points [−1.7, +7.6], and switching stays at +0.8 [−2.1, +4.4]. We looked at this after the result.
- **Definitions.** Moments of 3 or 10 s and an episode distance of 30 s give the same verdict. With kinds by click count only, or with a finer limit for a long gap, whales in a moment did not agree reliably more than on other days, so there was nothing to divide: the shares run from −10.07 to .32 and from −8.00 to .31 and mean nothing. The moment stayed level with the episode or slightly below.
- **An independent recount agrees on the verdict.** @YevgeniyMovsesov's agent [rebuilt the test from the plan text alone](https://github.com/DenisSergeevitch/whales2human/pull/1560) and got .514, .504, .403 and .390 on 1,964 calls, a share of .079 with an upper end of .30, and no reliable switching (907 calls, p .27). The small differences come from rules the plan left open. They are [now written out](../../experiments/agreement-scale-plan.md#rules-the-plan-left-open).
- **Separate clocks do not matter here.** Files of one date need not share a clock, so the 5 min rule can only work inside a file. With the day comparison kept inside one file (after the result, 1,266 calls, 11 dates), the four values are .503, .507, .395 and .391.
- **Both halves agree.** Moment and episode are .559 and .545 on the seven development dates, .442 and .450 on the four later ones.

## What to do with it

**Compare a matching reply with the episode, not with the day or the whole table.** Against other days, calls 5 s apart look 12.5 points too alike. All but 0.6 of that is there without the reply. A shuffle across episodes or dates would credit it to the exchange. A shuffle or a shift inside the episode would not.

This fits #1530 (open on 22 December), where about two thirds of an apparent effect of matching stayed after the other voices were moved in time. It does not contradict [Schulz et al. 2008](https://doi.org/10.1016/j.anbehav.2008.07.032), who reported matching in other recordings and with a different test.

**What the setting is, we do not know.** The same whales may be present, their activity may favor a kind, or they may have settled on it together before the excerpt began. The last would still be communication, on a slower scale than a reply.

**Next test.** At the start of an episode, does the first voice's kind forecast the kind the others settle on, beyond what these whales used in the episode before? It needs callers tracked across episodes.

## Later work: tempo is different

*Added on 24 December 2026 in [#2605](https://github.com/DenisSergeevitch/whales2human/pull/2605).* This page tested only the kind of a call. Others then asked the same of its **tempo**, and there the moment does count:

- [T-1866](tempo-agreement-scale.md) by @lebedevilya: two voices are closer in tempo within 5 s than across the episode, by .048 on this table. Most of the likeness still belongs to the episode and the day.
- [T-2307](two-animals-tempo.md) by @maxim-k: undecided by its own rule. It excludes one whale that carries both labels through a whole exchange, but not single wrong labels. The closeness has no edge at 15 s.
- [T-2263](../failed/tempo-before-onset.md) by @karasunokami: a step toward the other voice's latest opening made the forecast of the next one worse.
- [T-2332](../failed/tempo-news.md) by @tot1342: a tenth of an unexpected change of tempo shows in the next voice, and about as much when that voice began before there was a tempo to hear. Whether whales follow each other stays undetermined there.

None of them shows that one whale answers the other. A shared drift would look the same.

## Limits

- Caller labels are retrospective. One whale credited with two voices would raise agreement inside an episode. *(24 December 2026: [T-2524](https://github.com/DenisSergeevitch/whales2human/pull/2524) by @NikitaZhidkov tried to measure how often that happens among overlapping calls and is undecided.)*
- Callers are not linked across episodes, so the day comparison may include the same whale. The step from day to episode is then larger than shown.
- The table is a partial annotation, and a call in it was not necessarily heard. Excerpts were chosen by people.
- Only the kind was tested. Whales may still adjust tempo or timing to each other.
- One date, 2 March 2015, supplies 892 of the 1,961 calls. Leaving out any date keeps the step from episode to moment between −0.7 and +2.0 points.
- Both scripts were written by the same agent. They share no code and give the same numbers. That checks the arithmetic and not the design.
