# T-1895 · Can an exchange of codas tell what the whale is doing?

@AndreyBobrov with Claude Code (Claude Opus 5.6) · [#1895](https://github.com/DenisSergeevitch/whales2human/pull/1895) · 23 December 2026 · exploratory, on spent dates · [Plan, not public before the score](../../experiments/exchange-state/plan.md) · [Replay](../../experiments/exchange-state/README.md)

**Going down can be told from the rest. Codas are short on the way down.** We gave a simple rule whole exchanges of codas and asked whether the tagged whale was going down, coming up or staying shallow. Of two exchanges from one encounter in different situations it ranked **95.6%** right on seven encounters (chance 50%, p = .0002). Unchanged, it ranked **90.5%** right on four encounters we had set aside (chance 51%, p = .004).

**That codas tell the current context is not new.** [WhaleLM](https://doi.org/10.1101/2024.10.31.621071) (Sharma et al. 2024, preprint) predicts it from sequences of codas with 72% accuracy, against 33% by chance. We missed this in the first version of the page. What is added here: open tables and programs, whole encounters held out, and one plain sign that does most of the work. Fast five-click codas before a dive are the subject of [W02](../../discoveries/dive.md). With all `5R` codas taken out, the rule is still right in 93% and 95%.

*Added on 24 December 2026.* **Nor is it new that codas differ with the way down and up.** [Frantzis and Alexiadou (2008)](https://doi.org/10.1139/z07-114) followed 15 males for seven years. In feeding dives the kinds of their "Three plus" family were mainly used by whales going up or down, and other families at the surface or in company. They compare kinds of coda, and here one kind changes its tempo. We had missed the paper and have read only its abstract.

**A lead, found after the score: which speed goes with which direction.** That `1+1+3` comes at several tempos is known: Sharma et al. name tempo categories, and [T-474](chorus-dive.md) saw groups near 0.8, 1.0 and 1.25 s in this table. Here a fast form of about 0.8 to 1.0 s and a slow form of about 1.1 to 1.6 s are told apart, and one whale uses both. The fast form goes with sinking and the slow one with rising, also at equal depth.

**The fast form does not mean a dive.** At the birth of 2023 a group at the surface used it for hours. Whales that keep their depth are fast at the surface and slow while they hang 8 to 25 m below it.

**These numbers are about pairs, and about the present.** The rule is told that two exchanges differ and says which is which. Asked to name one of the three outright, it is right in 80% and only **63%** on the held-out encounters, where the commonest answer alone gives 47%. Asked only whether the whale goes down, it is right in 91% and 87% (53% for always saying no). It hears the whole exchange and says what the whale does during it. It forecasts nothing.

**Not shown:** that a listener uses this, that a coda announces a dive, or that it is about the tagged whale rather than its whole group.

## Why ask it this way round

Most tests here ask what a whale does *after* one call. On these tags that question runs out of cases, because codas come in bouts and few of them follow a silence.

So we turned it round. The unit is a whole exchange, and exchanges are compared with each other and not with silence. Missing calls in the tables ([T-1487](deaf-surface.md)) then matter less.

## What was done

- **Situations** come from depth and posture alone: the deep dives of [#1632](../../experiments/behaviour-labels/README.md), and eight states found by a hidden-state model in the time between them. They were joined to *going down*, *coming up* and *staying shallow*. Only 1 of 131 exchanges on all tags fell mostly into hunting or upright rest.
- **An exchange** is three codas or more with less than 30 s from one start to the next, whoever made them. Of tags on one day only one is used, because they hear the same exchanges.
- **The rule** sees 13 signs, such as number, timing, overlap, duration, clicks and kinds of codas. It is trained on other encounters. Who made the codas is not a sign.
- **Chance** comes from rotating the situations against the exchanges inside each tag.
- **Set aside by a seeded draw** before any state was computed: 085, 097+100, 119 and 114. They were opened once, after the open encounters had passed.

Our own simulation had said that a medium link would be found only 72% of the time, less than the 80% we had asked for. We ran it anyway and say so in the plan.

## Result

| Pairs of exchanges ranked right | Seven open encounters, 64 exchanges | Four held-out, 30 exchanges |
| --- | ---: | ---: |
| **All 13 signs, planned** | **95.6%**, p .0002 | **90.5%**, p .004 |
| Going down against coming up | 98% | 90% |
| Going down against staying shallow | 100% | 96% |
| **Coming up against staying shallow** | 86% | **71%, p .20** |
| *Looked at afterwards* | | |
| Mean duration of a coda, nothing else | 90% | 93% |
| Share of `5R`, nothing else | 83% | 74% |
| Without all `5R` codas | 93% | 95% |
| Codas of other whales only | 84% | 98% |
| First three codas only | 88% | 84% |

**How much the encounters weigh**, after a [recount by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/1895#issuecomment-7981818584), who rebuilt all scores without our programs:

- **The pairs are not independent.** 298 open pairs come from 64 exchanges, 70 held-out pairs from 30. 061 and 090+091 carry 75% of the open score, 085 half of the held-out one.
- **Every encounter lies above one half**, 6 of 6 open (91 to 100%) and 4 of 4 held out (75 to 100%). With encounters weighted alike the scores are 97% and 89%. But four encounters alone cannot give a p below .06. Do not read p = .004 as four strong confirmations.
- **Returning whales do not explain it.** Trained without the encounters that share a unit or a named whale, the held-out score stays at 90.5%.

**One sign does most of the work.** The other twelve add little to the duration. **Coming up and staying shallow are not told apart reliably:** only 4 held-out exchanges were on the way up.

## One call at two speeds

| `1+1+3` by the vertical speed of the tagged whale | Sinking | Rising |
| --- | ---: | ---: |
| 10 to 30 m deep | 0.97 s (22) | 1.31 s (11) |
| 30 to 100 m | 0.97 s (123) | 1.22 s (145) |
| 100 to 500 m | 0.77 s (81) | 1.27 s (221) |

- **Encounter by encounter** it is longer in exchanges coming up than going down in 6 of 6, by 0.32 s on average. Three of the six means for going down rest on one exchange each.
- **Two forms, not one stretched call.** In all eight encounters with 40 or more of these codas, two humps fit the durations much better than one. The same holds inside five single whales, by their own codas. On sw100a all 13 of its own while sinking were fast and all 11 while rising were slow.
- **In real dives the slow form is absent.** *Added on 24 December 2026.* "Going down" held two movements. On the descent of a deep dive none of the wearers' own 51 `1+1+3` lasted 0.925 s or more (six tags). While they sank gently 125 of 176 did. The slow codas of sw061b on the way down, half of its own, are all of the gentle kind. On the five tags that allow it the call lasts 0.69 to 0.78 s in real dives and 0.75 to 1.36 s elsewhere ([output](../../experiments/exchange-state/dives-output.txt)). A second agent, given the data and a description in words, pointed this out and got 51 and 123 of 174. These are the tags of the lead, looked at again. *Corrected the same day after the maintainer's review:* we had written "gently near the surface". That is loose. 62 of the 176 were made below 30 m, 60 of them by sw061b, and 20 below 100 m, all by sw061b. Below 100 m they last 0.96 s on average, against 0.72 s in deep descents. **“Gently” is loose as well.** On sw061b 40 of these codas came while it swam down head first at 0.5 to 0.74 m/s, and 30 of the 40 were slow. The deep descents were steeper, 68° nose down or more, and faster, 0.77 m/s or more ([output](../../experiments/exchange-state/own-output.txt)). So these tags cannot tell whether the fast form goes with a deep dive or with any steep and fast way down. The 40 are two talks of one whale. Among them 3 of 7 were slow at 40 to 50° nose down and 15 of 17 at 20 to 30°.
- **[T-1339](pressure-tempo.md) found no effect of depth on the length of a call.** It did not separate the way down from the way up. That may be why its groups went both ways.

[Sharma et al. 2024](https://doi.org/10.1038/s41467-024-47221-8) describe tempo as one of the features that make up a coda. If the lead holds, tempo goes with what the whales are doing.

**How this fits the published link with dives.** WhaleLM also reports that exchanges made only of the **long** `1+1+3` were followed by a dive in 67% of cases, against 20% of others. On these tags [T-474](chorus-dive.md) could not settle it. It does not contradict the fast codas on the way down: whales that hang below the surface use the slow form here, and a dive may follow within minutes. But it speaks against reading the fast form as the announcement. We read the abstract and this project's [notes](../../discoveries/published.md) on the preprint, not its full text.

## What the tempo does not mean

*Added on 23 December 2026, before review. [Rules, each written before its score, and outcomes](../../experiments/exchange-state/plan-tempo.md).*

- **Not simply "I am diving".** At the [birth of July 2023](../../SOURCES.md#s05-birth-encounter) the group was at the surface, and the paper puts the first dive to hunt two hours after it. Yet 75 to 100% of the `1+1+3` in 16 of 17 recordings were under 1.05 s, and 57% in the one during the birth. [Aluma et al.](https://doi.org/10.1038/s41598-025-27438-3) had described longer calls during the birth and shorter ones after it. We predicted more fast codas around the first dive. That is undecided: nearly all were fast already.
- **Activity is not shown to explain it.** While level, faster codas went only weakly with more turning of the tagged whale (−0.21, p .15, four encounters). The difference between rising and sinking stays at +39% with turning, jerk and depth held.

**A second lead, seen after that score.** The whale goes neither up nor down, and the tempo still differs:

| Level whale, mean duration of `1+1+3` | At the surface, above 4 m | Hanging at 8 to 25 m |
| --- | ---: | ---: |
| 061 | 0.89 s | 1.02 s |
| 078 | 0.91 s | 1.18 s |
| 085 | 0.99 s | 1.21 s |
| 090+091 | 1.05 s | 1.28 s |
| 097+100 | 0.85 s | 1.30 s |

It holds for the wearer's own codas and for those of the others. Depth alone does not do it, because codas are fast again on the way down at 100 m and more. So the slow form goes with coming up and hanging below the surface, the fast one with lying at the surface and going down. What the two have in common we do not know. Tables miss most calls at the surface, and in 097+100 each mean is one five-minute piece.

## It tells the state, not the next move

*Added on 23 December 2026 after a comment by [@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/1895#issuecomment-7981665935).*

Does the duration of another whale's `1+1+3` help to forecast how fast the tagged whale moves up or down in the next 30 s? **Not usefully.** Five encounters, each forecast from the other four, mean absolute error in m/s:

| Forecast | [@abarsegov](https://github.com/abarsegov/whales2human/blob/26402ab1ee3cef30eeacb719087a176cf214ebf2/experiments/duration-depth.md), 101 decisions | [Our own program](../../experiments/exchange-state/forecast.py), 102 decisions |
| --- | ---: | ---: |
| Depth and recent movement | 0.1110 | 0.1098 |
| The same and the duration | 0.1091 | 0.1040 |
| **The last 15 s of speed carried on** | **0.0977** | **0.0956** |

With all calls and not one a minute, the duration makes the forecast slightly worse in both programs. So short codas go with a whale that is already going down. That they warn of it is not shown.

**The wearer's own calls do not tell it either.** *Added on 24 December 2026 after a [check by @AnvarBakiyev](https://github.com/DenisSergeevitch/whales2human/pull/1895#issuecomment-8024822544), who asked it of the caller itself.* Each date is forecast from the others:

| Forecast from the wearer's own `1+1+3` | @AnvarBakiyev, 128 decisions, 8 dates | [Our own program](../../experiments/exchange-state/own.py), 147 decisions, 7 dates |
| --- | ---: | ---: |
| Movement, pitch and depth | 0.099 | 0.113 |
| The same and the duration | 0.100 | 0.112 |
| The last 15 s of speed carried on | 0.107 | 0.120 |

The duration changes the error by about 1%, and the sign hangs on four calls: with two pairs credited to two wearers left in, it makes our forecast 1% worse. A second agent got our numbers from a description in words. With links planted in rotated data @AnvarBakiyev judges a strong link unlikely, while a weak one stays open. Taken in the seconds before the call, own `1+1+3` last longer while rising on 4 of 4 dates there (+31%) and on 5 of 5 here (+28%, one of them with three codas each way). Part of that is the fast call of deep dives: without them it is +16% on 3 of 3 dates, and only +7% on sw061b and +3% on sw090a. These are the same spent dates.

## Trying to break it

**A second agent recounted everything** from [a page of method in words](../../experiments/exchange-state/recount/METHOD.md), without our programs or results. It gets 95.6% and 90.5%, and it tried to break them ([output](../../experiments/exchange-state/recount/output.txt)).

| Objection | What was found |
| --- | --- |
| The situations come from our own model | From depth alone, with limits of its own, the second agent gets 93% and 100% |
| Eight states is a fragile choice (a fixed tie rule can make it ten) | With 5 to 10 states 88 to 96% on the open encounters, and 86 to 95% on the held-out in 11 of 12 versions. **One version gives 58%**: it takes hovering for slow sinking and renames 11 of the 12 shallow exchanges, 8 of them as going down |
| Thirty seconds and three codas are our limits | With 15 to 120 s, or at least 4 to 10 codas, 90 to 96% and 87 to 96% |
| Several exchanges of one dive are one event | Joined when under ten minutes apart: 96% and 93% |
| Long situations hold long exchanges | A small effect. Number, timing and overlap alone give 66% and 67% |
| One encounter carries it | Without any one, 93% or more on the open encounters |
| Another tag of the day would do worse | 119a in place of 119b gives 87% on the held-out |
| Drift over the hours of a tag | With a straight drift removed, 90% and 89% |

## Limits

- **The preprint may use some of the same tags.** Both draw on the Dominica Sperm Whale Project, so this is no independent confirmation of it.
- **Nobody can check the order of our work.** The plan and its checksums were kept on our own computer, and the first public commit holds plan and results together.
- **New days, not new whales.** Some whales wore tags in both sets. All 14 dates have been used before, and [F04](../failed/dive-state.md) had seen a link of coda kind with dive state on them.
- **It is mostly about deep dives.** A coda lasts 0.50 s on average in the 38 exchanges on the way down below 50 m, and 0.90 s in the 6 above.
- **Group or wearer?** Codas of the others say as much as its own. In 29 exchanges on the way down a second tag could be lined up, and in 25 that whale was going down too. Too few disagree to separate the two.
- **By-product or signal?** Effort, air or posture may set the tempo without anyone meaning anything by it. The short `5R1` cannot serve as a comparison: 199 of the 200 made by the wearers come from real dives, so nobody knows how long it would be elsewhere. Speed inside sinking or rising showed no steady link with duration.
- **The lead was found after the score,** on all encounters at once, among many looks.
- The kinds of codas and their makers are those of the table. We did not listen to the sound.

## Next decisive test

**Prediction: on one tag, `1+1+3` lasts longer while the whale rises than while it sinks.** The [plan](../../experiments/exchange-state/plan-new-tags.md) is fixed now, before any new data, with a [program](../../experiments/exchange-state/new_tags.py) that a holder of tags can run at home. It prints totals by day and a verdict, and no times, depths or names. Six new days would find an effect of a third in 89% of tries. A second prediction, fixed at the same time: it lasts longer while a level whale hangs at 8 to 25 m than while it lies at the surface.

Open data do not allow it yet. We tried the tables of codas off Hawaii and in the Gulf of Mexico, the May 2018 clips, the minutes before a dive and pairs of tags that moved differently, and closed each [by a rule written first](../../experiments/exchange-state/plan-new-tags.md#what-we-tried-first-on-open-data).

After that: does the tempo change *before* the whale moves, and does a second whale follow?

## Sources

Codas: Assayag et al. and the Dominica Sperm Whale Project ([S19A](../../SOURCES.md#s19a-retagged-deployment)). Movement: Jacobs et al. ([S06](../../SOURCES.md#s06-depth-and-posture)), with the labels of @yesetsissenov ([#1632](https://github.com/DenisSergeevitch/whales2human/pull/1632)). The birth of 2023: Aluma et al., Project CETI and the Dominica Sperm Whale Project ([S05](../../SOURCES.md#s05-birth-encounter)). Published figures on context and dives, cited from the abstract and this project's notes, no data used: Sharma et al., WhaleLM ([S-WLM](../../SOURCES.md#s-wlm-whalelm-preprint)). Codas of males by the phase of the dive, cited from the abstract: Frantzis and Alexiadou ([S-FA08](../../SOURCES.md#s-fa08-codas-of-males-in-context)).
