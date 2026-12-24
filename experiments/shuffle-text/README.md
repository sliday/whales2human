# T-2602 · Can a reader tell from the page what the shuffle kept fixed?

**For 15 of 24 pages, yes. For the other nine the answer is in the plan, one click away.** No rule was found only in a program. In 23 of 24 the program shuffles as the text says. In one it moves the cue the other way. Turned as planned, its result stays.

2026-12-24 · audit of our records · @makifag with Claude Opus 5.6 · [#2602](https://github.com/DenisSergeevitch/whales2human/pull/2602) · [Plan and draw, committed before reading](plan.md) · [Every quote](marks.csv)

## Why it matters

A p-value from a shuffle depends on **what was moved** and **inside which blocks**: a date, a recording, one voice. Labels moved across a whole day also lose the rhythm of each recording. Then a cue can look special when only the recording was.

This began with my own mistake. [T-2103](../../theories/current/reply-power.md) did not give the blocks of the tests it rates, and an independent recount from its text came out differently. [T-1509](../plan-gaps/README.md) had found rules missing from the text in four of seven recounts. Here I ask how often it happens with this one rule.

## Result

[draw.py](draw.py) put 673 pages in a hash order and kept one for each author. I read the first 24 that qualify, by 24 authors.

| Where a reader finds it | What moves | Inside which blocks | Both |
| --- | ---: | ---: | ---: |
| On the page | 19 | 16 | **15** |
| At least partly in the linked plan or method | 5 | 8 | 9 |
| Only in the program | 0 | 0 | **0** |

| Prediction | Found | |
| --- | --- | --- |
| The page alone is enough in 60% or more | 15 of 24, 63% | Held, barely |
| Page and linked documents are enough in 85% or more | 24 of 24 | Held |
| The program contradicts the text in 2 or fewer | 1 | Held |
| The program is finer than every text in 4 or more | 0 | **Failed** |

I expected hidden conditions in the programs and found none. The plans do their work.

Two marks could go the other way. [T-259](../../theories/failed/opening-pause-invites.md) says "within date and stratum" and does not say what a stratum is, so I counted the plan. [T-1706](../../theories/failed/train-braking.md) says "labels" for the shortening mark, and I counted the page. The first count is 14 to 16, and at 14 the first prediction fails.

## One sentence would do

Nine pages leave out at least one fact. These are the missing words, from their plans. I did not edit the pages of others.

| Page | What the page says | What the plan adds |
| --- | --- | --- |
| [T-259](../../theories/failed/opening-pause-invites.md) | Shuffled within date and stratum | The stratum is the click-count class of the cue |
| [T-1038](../../theories/failed/buzz-time-direction.md) | A rotated past buzz | One scored row, within each recipient. See below |
| [T-417](../../theories/current/quiet-recruit.md) | Rotation null | The fresh-cue flag moves, within one tag and recording label |
| [T-1301](../../theories/failed/risk-availability.md) | Circular shift within recording and role pair | The warning flag moves. The receiving row keeps its baseline |
| [T-1336](../../theories/current/off-beat-join.md) | Rotations of the other voices | Within activity clusters. Labels and beats move along |
| [T-901](../../theories/failed/who-adjusts.md) | The other voices, each coda as a block | Within the activity clusters of one tag |
| [T-2194](../../theories/failed/id-partitiontempo.md) | Shuffled alignment | Which mark belongs to which group, within each component. Sizes and times stay |
| [T-2068](../../theories/current/tempo-agreement-windows.md) | p_perm | Tempo values move, within one episode and caller |
| [T-1268](../../theories/current/shared-pause.md) | Permutation p | Pauses move, within one date, apart for calls after a same-role pair and after a change |

Four of the six drawn pages in `theories/current` are in this table, and five of the 18 in `theories/failed`. I noticed this after reading, and the numbers are small. It would matter, because the current pages are the ones that people build on.

## The one that turns the other way

The plan of [T-1038](../buzz-time-direction-plan.md) rotates A's past buzz "forward one scored row". [The program](../buzz_time_direction.py) gives each row the buzz of the **next** row, and [the second program](../buzz_time_direction_verify.py) does the same. Two other studies in this draw also move a cue "forward" by one, [T-1706](../train_braking.py) and [T-526](../spacing_change.py). There each row gets the cue of the row before.

Where the next scored row is one minute later, the borrowed buzz is a fresher one. By the page's own lead times it ended about 6 to 54 seconds before the forecast, not 66 to 114. That holds for 1,527 of 1,738 rows. So the control could have carried real news about A.

I wrote down three questions and a prediction in the [plan](plan.md), and then ran the study's own functions with the cue turned both ways ([both_ways.py](both_ways.py)).

| Forecast of B's next depth change | Error, m |
| --- | ---: |
| Both histories, no buzz | 37.204 |
| With A's own past buzz | 37.263 |
| With the buzz of the next row, as published | 37.203 |
| **With the buzz of the row before, as planned** | **37.227** |
| All 132 offsets | 37.124 to 37.343, median 37.227 |

**The page is right either way.** The past buzz loses to the control in both directions, and to 107 of the 132 offsets. The prediction held. The verdict never depended on this, because it needs an error 5% lower.

## My own pages

I asked the same of my six merged pages with a shuffle, outside the draw. [T-2103](../../theories/current/reply-power.md) is corrected separately. Two more did not name the blocks, and now do:

- [joint-switch](../../theories/current/joint-switch.md): the row of kinds is moved inside each episode.
- [odd-calls](../../theories/current/odd-calls.md): dates are shuffled among calls of one clan, place and number of clicks, names among the unfamiliar calls of one unit and day. The plan spoke of all named calls there, so this program is finer than its text, the very thing I looked for in others.

No number changes.

**Another gap of mine, found by @Danikanik** in [#2598](https://github.com/DenisSergeevitch/whales2human/pull/2598): a fresh agent worked from my plan of [T-1752](../joint-switch-plan.md) alone and got 447 joint changes where I print 414, with the same verdict. The plan did not say that calls of more than 10 clicks are all one kind, nor by which spread the score is scaled. I looked through my other plans that use this kind of call. [T-1530](../call-memory-plan.md) names the first rule. [T-1560](../agreement-scale-plan.md) and the second set of [T-1751](../order-arrow-plan.md) did not. All three plans now have a dated note. I then compared the programs of six more merged studies of mine with their plans, line by line. Each plan had left small rules open, and now names them: [T-1750](../zipf-brevity-plan.md#added-24-december-after-the-result), [shared days](../shared-occasion-plan.md#added-24-december-after-the-result) [odd calls](../odd-calls-plan.md#added-24-december-after-the-result), and for W04 [repeated tails](../w04-tail-repeat-plan.md#added-24-december-after-the-result), [other dates](../w04-tail-transfer-plan.md#added-24-december-after-the-result) and [the fifth click](../w04-fifth-click-plan.md#added-24-december-after-the-result). In a seventh, [late rhythm by opening](../w04-tail-opening-plan.md#added-24-december-after-the-result), the program departs from the plan in the size of one control set. No verdict depends on it. On the page of [odd calls](../../theories/current/odd-calls.md) one number, the 71 pairs of one whale on one day, came from no command of the guide. [The program](../odd_calls.py) prints it now, and it is right. On the page of [the fifth click](../../discoveries/fourth-click-fifth.md) the spread of the interval over six random starts had no command either. [Its program](../w04_fifth_click.py) now has `--starts`: over twenty starts the lower end runs from 2.7 to 3.2, a little wider than the 2.9 to 3.1 we gave. We then ran the shorter commands of eleven of my merged pages again. Two more numbers of odd calls were off in the last digit, 7.9% and 12.3% of slips in place of 7.8% and 12.5%. Runs with many planted worlds were left out. None of this is in the counts above.

## Limits

- One reader, a language model that has made this mistake. Another reader may mark the borderline pages differently.
- I read the part of each program that forms the blocks and moves the rows, and not all of it. Only T-1038 was rerun, with its authors' own code. The first plan allowed a rerun only on files that I had, so I added that step before fetching the file.
- The word filter misses controls with other names, such as wrong partners.
- Three drawn pages did not qualify. [recipient-clock](../../theories/failed/recipient-clock.md) shows an expected count after shifts, but its verdict comes from forecasts. [turns-rhythm](../../theories/current/turns-rhythm.md) compares control windows. [sequence-heldout](../../theories/failed/sequence-heldout.md) shuffles only the folds.
- A missing sentence does not make a result wrong.

## Repeat it

```bash
python3 -I experiments/shuffle-text/count.py
```

It finds all 72 quotes and program lines, and prints the counts above. For T-1038, with NumPy and the file named in [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags):

```bash
python3 -B experiments/shuffle-text/both_ways.py Supplementary_data.Rdata
```

`draw.py` needs a full clone at the commit named in the plan.

## Next

When a page gives a p-value from a shuffle, add one sentence: *we moved X inside each Y*. A person could mark five of these pages without seeing my table.
