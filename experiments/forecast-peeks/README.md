# T-2611 · Do merged forecasts use something that had not happened yet?

@Danikanik with Claude · [#2611](https://github.com/DenisSergeevitch/whales2human/pull/2611) · answers [#2007](https://github.com/DenisSergeevitch/whales2human/issues/2007) by @storozhukkk · 24 December 2026 · [Plan](plan.md), pushed before any program was tested

**About our programs, not about whales.**

**Rarely, and never the predicted event itself.** We drew 48 forecast programs and could test 41. In 37 no input depends on anything after the moment that its page names. Two read a value of the whole recording, later part included. Two more read some ten seconds ahead, because a clock in their tables is wrong. With that taken out, none of the four verdicts changes.

**A warning for readers of any forecast here:** in 29 of the 41 some rows are left out because of what happens later, in 9 of them at least a fifth. Most of the pages say so. Such a score answers "who calls next, given that someone calls soon". It is not what a forecast issued live would score.

| Planned prediction | Result (95% interval) | |
| --- | --- | --- |
| P1. Between 2 and 8 programs see the future | 4 of 41 (4 to 23%): two by their own rule, two by a clock | **Holds** |
| P2. At most one verdict changes | 0 of 41 (0 to 9%) | **Holds** |
| P3. At least a quarter score rows chosen by the future | 29 of 41 (56 to 82%) | **Holds**. Counting only programs that lose 5% of their rows or more, it is 17 of 41 (28 to 57%) |

## How it was tested

[peek.py](peek.py) takes a merged program unchanged and builds the inputs of each forecast twice: from the full source tables, and from tables without everything after the moment. If a number differs, the program had looked ahead. The idea is that of [T-2098](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/tools/cutoff-check.md) by @sergey-nechaev.

- **It finds a known case.** On T-548 before its correction the input moves in 1,617 of 1,617 forecasts, after it in 1 of the 200 tested. There another voice starts at exactly the same time.
- **It reads the tables.** Without the last thing that *was* known, an input moves in most forecasts of 40 programs. In number 68 it does in 188 of 667, because calls are counted in coarse classes there. A number that looks ahead on purpose moves in most forecasts of all 41.
- Eight fresh agents wrote one [adapter](adapters/) a program by [fixed rules](rules.md). I ran all 41 again, read the line behind every case that moved, repeated every repair, and read ten adapters in which nothing moved.

## For the owners

Nothing is edited on your pages. All lines at `bc7f460bc`.

| | What the program reads | Effect | Score, before → after | Verdict |
| --- | --- | --- | --- | --- |
| [T-1416](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/current/quorum-descent.md) @meowfield | The wearer's usual pulse interval is the median of **all** its calls on the tag, later ones too ([line 247](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/quorum_descent.py#L247), used in [472](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/quorum_descent.py#L472)). The plan says "fully causal" | Of 92 forecasts 77 are still built, 15 of them with other inputs | Gain −.0111 → −.0073 with the calls so far, −.0184 with those before each counted call | Inconclusive, as before |
| [T-1174](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/heard-coda-surfacing.md) @aklto | Which way pitch counts as nose-up is read at the steepest descent of the **whole** recording ([line 68](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/heard_coda_surfacing.py#L68)) | The sign of pitch in 75 of 997 | −.00123 → −.00118 with the descent so far. With the sign taken from other dates nothing changes | Not supported, as before |

Both values describe the animal or how the tag sat, not its next move. A reader may accept them as known. Then a line on the page is enough. For T-1416 the choice of rows matters more than the values: on the 84 anchors that stay possible the gain is +.0001 as published and +.0146 repaired, still inconclusive.

**Two more read some ten seconds ahead through a clock, not by their own rule.** They count as well: the plan draws the line at 1% of the rows and makes no exception for clocks. The first version of this page left them out, which @DenisSergeevitch [found in review](https://github.com/DenisSergeevitch/whales2human/pull/2611). `peek.py` does not see them, since it cuts by the listed times. Two depth records [skip a few seconds](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/next-click.md#a-clock-that-is-11-seconds-off). On `sw15_091a` it is 11.23 s, and after it the depths listed in the click file belong to a later moment. On `sw15_078c` clicks and depths skip together, by 9 to 17 s, so after it the usual offset to the other two tags of 19 March is wrong.

| | Rows | Score, before → after | Verdict |
| --- | --- | --- | --- |
| [T-1804](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/social-brake.md) and its parent LC-02 @siriusfreak | 10,484 of 255,554, all on `sw15_091a` after 6,432 s. Depth changes by 7 m (median). Not on the page yet | LC-02 −.003473 → −.003501. T-1804 −.004673 → −.004832 | Failed, as before |
| [T-509](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/current/shallow-search.md) @Waland2 | 5 of 68 that read `sw15_078c` for its neighbour after the skip. **Already found by @ormeilu in T-1798** and noted there | .00172 → .00129 if the skip is 11.23 s, .00445 without these rows | Inconclusive, as before |

**Does anything merged rest on the late depths of `sw15_091a`?** No. [Of 144 commands run on both tables](clock-sweep/README.md), 51 print other numbers and none changes its verdict. The sweep was planned after this audit, before any program ran on the mended table.

**One result sits in calls that had barely begun.** This is no error: the plan of [T-1806](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/current/after-overlap.md) (@venglov) takes a call as known from its first click, one second after the opener. By then 112 of the 262 joining companions had made only one or two clicks. Split that way, the overlap effect of −.52 is

| The joining companion had made | Companion next | Its clocks expect | Beyond the clocks (95%) |
| --- | ---: | ---: | --- |
| three clicks or more | 68 of 150 | 84.2 | −.29 (−.71 to +.13) |
| one or two | 30 of 112 | 54.2 | **−.89 (−1.43 to −.35)** |

If only calls with three clicks count as heard, the planned verdict goes from "turn rule supported" to "nothing to explain", partly because the other joiners then pass for "nobody joined". The page already says that it does not show a turn rule. Before anyone builds on the overlap effect, the clocks of a voice that has only just started deserve a check. I looked at this after the count. The same check on [T-403](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/size-reply.md) changes nothing.

## All 48

*Moves*: forecasts in which an input depends on something later. *Left out*: issued forecasts that are not scored because of something later. The number is the place in the [drawn order](screening.csv). [More columns](results.csv), [which inputs moved](runs.json).

| | Page | Owner | Moves | Left out by later events | Verdict on the page |
| ---: | --- | --- | --- | --- | --- |
| 8 | [mismatch-risk](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/mismatch-risk.md) | @mansurkadimov | 0 of 261 | 2 of 263 | retire |
| 11 | [delayed-buzz](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/delayed-buzz.md) | @vezmenov | 0 of 200 |  | retire |
| 14 | [paired-gates](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/current/paired-gates.md) | @weals-theater | 0 of 174 | some, not counted | inconclusive · panel #62 taken as primary |
| 15 | [thirdvoice](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/thirdvoice.md) | @weals-theater | 0 of 188 | 13 of 201 | failed |
| 21 | [w02-every-coda](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/w02-every-coda.md) | @aklto | 0 of 200 | 8 of 208 | failed |
| 23 | [chorus-dive](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/current/chorus-dive.md) | @gulldan | 0 of 85 | every row: the bout end is known 60 s later | inconclusive |
| 31 | [stroke-dip](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/stroke-dip.md) | @ildarshidullin-png | 0 of 200 |  | failed |
| 33 | [shared-pause](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/current/shared-pause.md) | @ashtukaturov | 0 of 200 | 10 of 510 | supported, exploratory |
| 35 | [type-switch](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/type-switch.md) | @Takexito | 0 of 298 | 12 of 310 | refuted |
| 37 | [return-clock](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/current/return-clock.md) | @vezmenov | 0 of 200 | 154 of 663 | inconclusive · transfer panel not held |
| 45 | [buzz-turnback](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/buzz-turnback.md) | @tsodus | 0 of 200 |  | retire |
| 49 | [next-role](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/next-role.md) | @ilyavyukhin | 0 of 174 | 56 of 230 | failed |
| 51 | [caller-acceleration](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/caller-acceleration.md) | @hege17 | 0 of 204 | 75 of 279 | failed |
| 59 | [heard-coda-surfacing](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/heard-coda-surfacing.md) | @aklto | **75** of 997 | 243 of 1,240 | not supported |
| 62 | [coda-exit-contour](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/current/coda-exit-contour.md) | @hey-dmitri | – | | not a forecast: ranks two past calls for a known exit, scores no forecast |
| 66 | [buzz-switch](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/buzz-switch.md) | @weals-theater | – | | not runnable: needs S148M and S174G |
| 67 | [paired-turn-cue](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/current/paired-turn-cue.md) | @ildarshidullin-png | 0 of 7 | 1 of 8 | inconclusive |
| 68 | [dialogue-unit](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/dialogue-unit.md) | @eugeneasib | 0 of 667 | 250 of 917 | retire |
| 73 | [buzz-recency](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/buzz-recency.md) | @GusevV1987 | 0 of 200 |  | retire |
| 77 | [bout-opening-repeat](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/current/bout-opening-repeat.md) | @SeiOkami | 0 of 349 | 137 of 486 | inconclusive |
| 81 | [buzz-maneuver](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/buzz-maneuver.md) | @SeiOkami | – | | not runnable: needs S148M |
| 88 | [later-repertoire](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/later-repertoire.md) | @vezmenov | – | | not runnable: needs S82R |
| 89 | [caller-ascent](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/caller-ascent.md) | @meowfield | 0 of 200 | 120 of 2,707 | held inconclusive, transfer failed · tag list rebuilt from the program's own stored rows |
| 90 | [dominica-order-gap](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/dominica-order-gap.md) | @noesskeetit | 0 of 200 | 15 of 979 | failed |
| 95 | [join-order](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/current/join-order.md) | @khakhulin | 0 of 200 | by design: only moments with a return | inconclusive; scheduled forecast loses |
| 103 | [size-reply](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/size-reply.md) | @Takexito | 0 of 267 | some non-replies | failed |
| 104 | [deep-rise](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/current/deep-rise.md) | @Takexito | 0 of 384 |  | evidence gap |
| 111 | [shallow-search](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/current/shallow-search.md) | @Waland2 | **5** of 68, by a clock |  | inconclusive |
| 114 | [sonar-restart](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/current/sonar-restart.md) | @ildarshidullin-png | – | | not runnable: needs S148M |
| 115 | [voice-stability](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/voice-stability.md) | @alitsvin | – | | not runnable: needs S58B |
| 116 | [w02-before-crossing](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/current/w02-before-crossing.md) | @SeiOkami | 0 of 15 |  | inconclusive |
| 118 | [recipient-roll](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/recipient-roll.md) | @levdikpavel | 0 of 337 |  | retire |
| 119 | [opening-instability](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/opening-instability.md) | @pereponkin | 0 of 89 | 43 of 132 | failed |
| 121 | [quorum-descent](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/current/quorum-descent.md) | @meowfield | **15** of 77 | 17 of 92 | inconclusive · 15 more forecasts are no longer built |
| 123 | [subdivision](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/subdivision.md) | @ERuban | 0 of 927 | 34 of 961 | retire · S01 part only |
| 124 | [social-brake](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/social-brake.md) | @siriusfreak | **10,484** of 255,554, by a clock |  | failed |
| 129 | [wearer-heard-type](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/wearer-heard-type.md) | @cheack | 0 of 155 |  | failed |
| 134 | [phrase](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/onset-order/phrase.md) | @Nafarion | 0 of 47 | 26 of 73 | no reliable gain |
| 135 | [after-overlap](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/current/after-overlap.md) | @venglov | 0 of 200 | 55 of 1,344 | turn rule supported (exploratory) |
| 144 | [continuation-time](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/continuation-time.md) | @ZabelinK | 0 of 200 |  | retire |
| 145 | [depth-context](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/experiments/depth-context/README.md) | @alitsvin | – | | not a forecast: classifies a call that is already over |
| 155 | [late-click](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/current/late-click.md) | @boris-timofeenko | 0 of 200 | some, not counted | undecided · tag folds are a stand-in |
| 171 | [buzz-locality](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/buzz-locality.md) | @Waland2 | 0 of 200 |  | failed · inputs only, losses not reproduced |
| 172 | [choice-of-ending](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/choice-of-ending.md) | @Nafarion | 0 of 200 | 1 of 966 | no reliable gain · two of the panels |
| 173 | [complementary](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/complementary.md) | @Nafarion | 0 of 200 | 286 of 1,460 | failed · S01 panel |
| 177 | [w01-listener-start](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/w01-listener-start.md) | @Serouce | 0 of 267 | 51 of 318 | failed |
| 178 | [unfamiliar](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/failed/unfamiliar.md) | @Waland2 | 0 of 60 | 16 of 76 | retire · stand-in for one table |
| 181 | [split-switch](https://github.com/DenisSergeevitch/whales2human/blob/bc7f460bc/theories/current/split-switch.md) | @storozhukkk | 0 of 7 | 2 of 9 (48 of 153 in the wider panel) | inconclusive |

## What to take along

1. **The slip to look for is a value of the whole recording.** Both cases found, and one of those that review had found before ([shared depth](../../discoveries/shared-depth.md)), are such values: a median, a sign, a fitted range. They do not look like the future.
2. **Mind two clocks.** On `sw15_091a` after 6,432 s take 11.23 s off the click times before you join them with depth, and do not use the listed depth. Do not join `sw15_078c` with 078a or 078b after 16,346 s. A program can pass its own check and still read ahead.
3. **Print the number of issued forecasts beside the scored ones.** Most pages here do.

## What went wrong

- **The second control came late.** I added the number that looks ahead on purpose to `peek.py` at about 12:22, when several readers had already reported. They ran it afterwards. It changed no result.
- **More than planned.** The plan says up to 200 forecasts a program. Where the table shows more, all or most were tested.
- **The tool did not find the late clocks.** By its page's clock T-1804 is clean. A reader who knew of the skip looked for it.
- **The first version of this page**, public for half an hour on 24 December, said that the listed depths of `sw15_078c` are late too. They are not.
- **Two counts were wrong until the review of @DenisSergeevitch.** The two programs with a wrong clock were named but not counted. And in number 181 I had missed two returns within a quarter of a second after the moment, which that program drops: 2 of 9, not 0 of 7. The other four programs with such a margin (37, 68, 119, 178) are counted right.
- Seven of the 48 could not be judged: two are no forecasts, five need tables that we do not hold.

## Limits

- **A clean result does not make a forecast right.** The test sees neither features chosen after looking at outcomes nor wrong labels. Fitted weights from other dates count as allowed.
- The moment is the one the page names.
- Ten programs were tested in part or with a stand-in for a missing table (last column).
- The sample leaves out second programs, follow-ups, stored tables and the fourth and later programs of one author. None of my own programs is in it. Tests that count what follows a cue were not drawn.
- Readers, adapters and most programs come from few model families, and I judged the cases that moved.

## Repeat it

```sh
python3 experiments/forecast-peeks/layout.py DATA --s01 S01 --s06 S06 --s19a TABLE.csv --s160w Supplementary_data.Rdata --s429c clall.txt
python3 experiments/forecast-peeks/peek.py experiments/forecast-peeks/adapters/59.py --repo CHECKOUT --data DATA --n 1000
python3 experiments/forecast-peeks/checks/repair_59.py CHECKOUT DATA past
```

`CHECKOUT` is the repository at `bc7f460bc`, `DATA` a folder of links to the [sources](../../SOURCES.md) S01, S06, S19A, S160W and S429C, which `layout.py` makes. Needs NumPy, SciPy, pandas and `rdata`. All 41 take four minutes on five cores. [Repairs and extra checks](checks/) · [their output](checks/output.txt). No source rows are published.
