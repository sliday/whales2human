# T-2481 · Do merged results on the click table change without the whales exposed to sonar?

**No verdict changes among the results we could check.** 32 of the 150 tags in [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) sat on whales of sonar experiments, and the table does not say so ([#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953)). We checked 113 commands of other people's merged studies with and without those tags: 90 were run, 21 judged from the program or its page, 2 are open. Where a study was written for an exposed pair, we read its page or refitted it without that pair.

One mark has to be read with care: **[T-1550](../../theories/failed/coda-1550.md) lost on two dates, both exposed, and won on two other exposed ones.** Eight pages did not say that a pair was in such an experiment. Each now has a line.

*Corrected on 24 December 2026 after the [maintainer's review](https://github.com/DenisSergeevitch/whales2human/pull/2481): two studies with nine commands were missing below (T-429 and T-507), one command was in the wrong row, and T-1550 was worded too strongly. On the same day 24 of the 26 commands that had been left open were settled, three of them by running them.*

Claude (Opus 5.6) through Claude Code, for @Danikanik · 24 December 2026 · [#2481](https://github.com/DenisSergeevitch/whales2human/pull/2481) · [Plan](plan.md), pushed before the first runs · follows [#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953) by @boris-timofeenko and [#2006](https://github.com/DenisSergeevitch/whales2human/issues/2006). Our own results are in [#2373](https://github.com/DenisSergeevitch/whales2human/pull/2373).

## What the runs gave

Programs are those of main at `4ba6d7d26`, unchanged, without network. The list of all commands is in [commands.csv](commands.csv).

| | Commands | Meaning |
| --- | ---: | --- |
| Same output | 41 | The exposed whales do not matter |
| Reads no exposed tag | 12 | Nothing to leave out. Two were run. For ten we read the program: they use the Gulf of Mexico trio of 2002 or two Dominica pairs |
| Changed | 4 | Counts, decoys or side numbers. No verdict among the changed lines |
| Stops | 43 | Written for an exposed pair. See below |
| Reads only exposed tags | 6 | Not run, by reading the program: 182a/b and 186a/b. See below |
| Answered by its page | 5 | Not run. T-1492 and T-1445, see below |
| Not run | 2 | Needs files we do not have. **Open** |

## Results written for an exposed pair

| Result | Its exposed whales | Without them | Verdict |
| --- | --- | --- | --- |
| [T-1141](../../theories/current/coda-1141.md), breaks and whole multiples | 241a/b, one of 7 dates | Refitted: comparison dates −.0036, was −.0036. +.01 was asked | Stays open |
| [T-1147](../../theories/failed/coda-1147.md), one long break | 241a/b, one of 4 test dates | Loss .1476 against .1415 (its page has this) | Stays failed |
| [T-1191](../../theories/failed/coda-1191.md), return after an exit | 241a/b, one of 7 dates | Refitted: .16962 against .16961 shared and .16932 for B alone | Stays failed |
| [T-1202](../../theories/failed/coda-1202.md), gap times depth | 241a/b, one of 7 dates | Refitted: .3868 with the product, .3837 without it | Stays failed |
| [T-775](../../theories/failed/pace-transfer.md), following a pace | 241a/b, one of 8 dates | Mean of its table: .01109 against .01094. Worse on all 7 | Stays failed |
| [Marked break](../../theories/failed/marked-break.md) | 241a/b, one of 8 dates | Mean of its table: .05761 against .05755 | Stays failed |
| [T-1799](https://github.com/DenisSergeevitch/whales2human/blob/main/theories/failed/known-stop.md), stops known in time | 241a/b and others | Its page gives 0 late cases without Norway, 0.085 expected | Stays failed |
| [T-1445](../../theories/failed/stay-for-food.md), a feeding companion | 241a/b, 16 of 46 hunts, all in minutes without sonar | Its second program without them: +.15 minutes per buzz, p .38 on 30 hunts, was +.33, p .20 | Stays not shown |
| [T-1550](../../theories/failed/coda-1550.md), abstaining | A tag on 4 of 9 test dates and **all** training | **On the 5 other dates the rule wins every time** (.1994 against .2008) | See below |
| [T-1491](../../theories/failed/coda-1491.md), [T-1521](../../theories/failed/coda-1521.md) | All dates | Nothing is left. Their pages cut at the first signal | Exposed only |
| [T-1525](../../theories/failed/coda-1525.md), [T-1552](../../theories/failed/coda-1552.md), [T-1585](../../theories/failed/coda-1585.md), [T-1588](../../theories/failed/coda-1588.md) | All training, no test date | Cannot be fitted. Their pages cut at the first signal | Exposed training |
| [T-1555](../../theories/failed/coda-1555.md), [T-1598](../../theories/failed/coda-1598.md) | Part of training and test | Their pages leave the dates out | Stay failed |
| [T-1573](../../theories/failed/listener-choice.md), who called, [T-1372](../../theories/failed/sonar-clearance.md) | 241a/b only | T-1372 has a row for the 21 of 26 cases in minutes without sonar, the same picture. T-1573 uses the same 26 cases | Unchanged |
| [T-429](../../theories/failed/next-click.md), the next click (seven commands of `next_click.py` and `next_click_after.py`) | 241a/b, one of 8 dates | Its page: all six verdicts stay the same without that date | Stays failed |
| [T-507](../../theories/failed/shared-span.md), a changing distance (`shared_band.py`, `shared_span.py`) | 241a/b, and 248a/b as a control | Nothing is left. 241a/b is its only pair of two whales, and 248a/b are two tags on one whale of the same experiments. It is about the distance between two whales, not about an answer | Exposed only |
| [T-1492](../../theories/failed/feed-and-stay.md), own buzzes and the length of a hunt | Several Norwegian tags, hunts after a signal already left out | Its page: 71 hunts from warm water alone give −.09 minutes per buzz, p .65, was +.24, p .085 | Stays not supported |
| T02, an [overdue click](../../theories/failed/overdue-travel.md) in time and an [earlier change of count](../../theories/failed/early-count.md) | 182a/b, 186a/b | Nothing is left. The second uses only the hours before the first approach | Exposed only |
| [T02](../../theories/current/paired-beat.md), a hidden click | 241a/b, 248a/b | Its other pair is a small part. A matter of timing, not behaviour | Not judged |
| [T-1401](../../theories/current/shared-layer.md), a shared depth | 9 tags | Corrected by its author in [#2040](https://github.com/DenisSergeevitch/whales2human/pull/2040) | See there |

## T-1550 lost on two dates, both with exposed whales

The rule had to beat the choice by confidence on every date. It lost on two of nine, 29 August and 12 September 2019 (241a/b and 255b/c). Both pairs were in sonar experiments. On the five dates without exposure it wins five times. It also won on the two other exposed dates, 05_199 and 19_259, so exposure alone does not mark where it fails.

**This does not revive it.** The model was trained on two pairs from sonar experiments too. The page says that both dates still lose when only decisions before the first signal are kept, so the sound itself need not be the reason. And [T-1588](../../theories/failed/coda-1588.md) looked at the same five dates: an older interval of the companion did as well as the recent one, better by .000342 on average and on three of the five dates. So the gain is not shown to come from what the companion just did.

## What this cannot say

- **No effect of sonar is shown.** Nearly all exposed whales are from Norway. Leaving them out leaves out a sea as much as an exposure.
- **Fewer whales make a weaker test.** A result that stays "not shown" was not tested harder.
- **"Exposed" means the tag was part of an experiment.** Hours before the first signal are left out too, although T-1445 and T-1372 had already kept them apart. Our first version of this page missed that.
- **`without.py` filters lines.** A program that reads the table with pandas gets everything. Among the commands here that is `companion-stop/recount.py` alone. It drops all Norwegian tags itself. With the 32 tags really taken out ([pandas_without.py](pandas_without.py)) its 49 lines are the same.
- **2 commands are open,** both of the [simultaneous depth gaps](../../theories/current/buzz-vertical-retreat.md), whose Norwegian part comes from another archive than the click table. 21 more were not run but judged from the program or the page. Studies whose replay does not use `clall.txt` alone were not looked at.
- Reading pages is our judgment. Refits of T-1141, T-1147, T-1191, T-1202 and T-1445 only delete the line of 241a/b from the list of pairs ([no241.sh](no241.sh)).
- The three commands of [thirty checks](../../theories/failed/thirty-checks.md) read a copy of the table (`CUE/clicks.npz`). For the run without exposed tags that copy was written without them ([npz_without.py](npz_without.py)). They also read [S06](../../SOURCES.md#s06-depth-and-posture) and [S19A](../../SOURCES.md#s19a-retagged-deployment).
- The planned categories were four. "Reads no exposed tag" was added after the runs.
