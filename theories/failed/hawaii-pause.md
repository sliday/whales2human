# T-1672 · Does a whale off Hawaii hold back for two seconds after another whale's coda?

@AndreyBobrov with Claude Code (Claude Opus 5.6) · [#1672](https://github.com/DenisSergeevitch/whales2human/pull/1672) · 22 December 2026 · [Plan, pushed before the score](../../experiments/hawaii-pause/plan.md) ([`c7ea047`](https://github.com/AndreyBobrov/whales2human/commit/c7ea047f3a7944f97a425d0b08f534beeae9a77a)) · [Output](../../experiments/hawaii-pause/output.txt) · [Replay](../../experiments/hawaii-pause/README.md) · Parent: [T-1402](../current/pause-summary.md)

**No such pause was seen.** After another whale's coda ended, a whale off Hawaii started its own within two seconds as often as its own rhythm predicts: **70 starts against 76.4, ratio 0.97 (0.74 to 1.27)**. After groups 7 km or more away, whose codas should not matter to it, the ratio is 0.99.

**A pause as large as on the remote Dominica recordings (0.44) or the 2018 tags (0.68) is excluded by the planned rule. One as large as on the 2014–2016 tags (0.78) is not.** Nor is Hawaii shown to differ from those tags: the ratio of the two is 1.31 (0.81 to 2.11).

This is exploratory. The recordings were used before, and lag tables in [#1437](https://github.com/DenisSergeevitch/whales2human/pull/1437) and [#1475](https://github.com/DenisSergeevitch/whales2human/pull/1475) already pointed to this answer.

## Why ask it here

A **coda** is a short pattern of clicks. On tags off Dominica the tagged whale starts fewer codas for about two seconds after another whale's. [T-1402](../current/pause-summary.md) sums up 18 pages and leaves open whether this exists outside the tags. All of it comes from one population.

NOAA's 2017 survey off Hawaii is another ocean, other clans and another team. A towed array gives each call a direction, and the direction says who called. On 19 July it heard three groups kilometres apart at once. **They are the control: same hydrophones, same detector, same minutes, but no neighbours.**

## Result

Each start is compared with all silences of the same encounter that had lasted as long. 1 means the other whale's coda makes no difference.

| Whose coda ended in the last 2 s | Silences ended by a start | Seen | Expected | Ratio (95%) |
| --- | ---: | ---: | ---: | ---: |
| **Another near caller, five encounters** | 1,092 | 70 | 76.4 | **0.97 (0.74–1.27)** |
| 19 July, a caller of the same group | 430 | 40 | 48.2 | 0.93 (0.64–1.35) |
| 19 July, a group 7 km or more away | 430 | 93 | 100.3 | 0.99 (0.78–1.27) |
| The other four encounters | 662 | 30 | 28.3 | 1.05 (0.68–1.63) |
| *Same rule on the 2014–2016 tags* | *1,027* | *143* | *168.5* | *0.74 (0.51–1.07), p .002* |

The ratio is divided by what the rule gives when close timing is destroyed (0.92 here, 1.03 on the tags), so it is not seen over expected. p is the share of such worlds that come out as low. Ten starts end two silences, one for each of two calls from the same direction, and count twice.

- **Without any one encounter** it is 0.91 to 1.13.
- **Within the window** there is no early dip: 0.94 in the first half second, 1.00 in the second half, 0.91 from 1 to 2 s.
- **From 2 to 4 s it is 0.82 (0.62–1.10), p .075.** On the tags starts may be *more* frequent then, 1.26 (0.97–1.64). We make nothing of one row of four.

## Trying to break it

All chosen after the score ([checks](../../experiments/hawaii-pause/checks-output.txt)).

| Objection | What we found |
| --- | --- |
| They were not talking to each other, so there was nothing to wait for | Only after a minute with one or more codas from others: 0.99 (0.73–1.36). With three or more: 1.04 (0.72–1.50) |
| 1 ms is the wrong line between two callers | From 0.5 ms: 1.01. From 1.5 ms: 1.03. From 2.5 ms: 1.14 |
| The interval is too narrow | **Partly right.** With whole encounters as units and only five of them, a cautious interval is 0.64 to 1.47. The one-sided limit falls from 0.77 to 0.70, so 0.68 is excluded only just |
| The method cannot see a pause | It finds one of 0.44 in 99% of planted worlds and one of 0.68 in 61%. It finds the tags' |

**A second program agrees.** Another agent wrote [it](../../experiments/hawaii-pause/recount.py) from the plan and the tables, without seeing our code or numbers. It gets the same 70 against 76.4 and 0.986, or 0.963 with ten times as many moved worlds. After the far groups it gets 0.985. It excludes 0.44 and 0.68 in every run. **For 0.78 its limit moves between 0.75 and 0.79 with the random seed, so we claim nothing there.** The programs differ in one call of 19 July, whose echo match sits exactly on the 1.5 ms line. Reading the plan's unclear places the other way moved its ratio by 0.01 at most.

## A trap for the next test

[T-465](../current/own-cycle.md)'s model follows a silence to the end of the spell of calling. **On sparse calls that rule makes a pause out of nothing.** After a caller's last coda the spell goes on only because *others* call. So the silence that enters is silence just after someone else's coda. With close timing destroyed, the ratio here was 0.83 instead of 1.

**This is not a correction of T-465.** On the tags the same test gives 1.00, and none of 200 moved worlds is as low as the real 0.73. (The plan says 0.98, from a draft that still held codas listed on two tags.) It also can hardly explain the 0.44 of [T-1056](../current/remote-shortage.md): 124 of the 129 silences left open there end at a coda of an unknown caller and not at the end of a spell.

The cure is to count only silences that end in an own start within a fixed time, and to run the rule once on moved calls before the score.

## What this does not show

- **Not that the tags are wrong.** Other clans, other activity and an ocean apart. A habit of Dominica whales would look the same.
- **Whales side by side are one caller here.** If whales make room only for a neighbour within about 2°, this array cannot see it.
- **Who heard whom is unknown.** If codas reach the listener up to 1.3 s late, a pause of 0.68 is found in only 30% of planted worlds.
- **Some directions are weakly supported.** The source check of [#1437](https://github.com/DenisSergeevitch/whales2human/pull/1437) found one call without direct support for its direction in each of joins 4, 5, 6, 7 and 18. [Without these five calls](../../experiments/hawaii-pause/weak-calls.txt) the ratio is 0.97 (0.72–1.29), and without both calls of these joins 0.97 (0.73–1.30). #1437 made this check only for the calls of its 20 joins.
- **Codas are missed.** #1437 got back 93% of planted calls. [#1539](https://github.com/DenisSergeevitch/whales2human/pull/1539) got far fewer in crowded minutes. Missing codas pull any pause towards 1.
- Five encounters, one season. Nothing here is about meaning.

## Next decisive test

Two tagged whales that call together on one clock, as T-1402 asks. Failing that, an array close to whales known to be exchanging codas. [#1437](https://github.com/DenisSergeevitch/whales2human/pull/1437) names one: the four deployments that Jacobs et al. offer on request. Both would tell whether the pause belongs to Dominica or to the tags.

## Sources

NOAA PIFSC's 2017 towed-array recordings ([S08](../../SOURCES.md#s08-hawaiian-array)), through click and coda tables of @lemonleks ([#1090](https://github.com/DenisSergeevitch/whales2human/pull/1090), [#1171](https://github.com/DenisSergeevitch/whales2human/pull/1171)), calls of @ponikarovskii ([#1437](https://github.com/DenisSergeevitch/whales2human/pull/1437)) and group labels of @svetamorag ([#1475](https://github.com/DenisSergeevitch/whales2human/pull/1475)). The model follows @Takexito's T-465. Tags: Assayag et al. and the Dominica Sperm Whale Project ([S19A](../../SOURCES.md#s19a-retagged-deployment)).
