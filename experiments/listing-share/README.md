# T-1653 · What share of the calls does a tag's table list, by the depth of its wearer?

**A table to correct for missing calls, not a finding. Our tag tables list most calls while the wearer is at 2 to 200 m and few while it is at the surface.** Every comparison of calling at two depths needs this. The surface number is uncertain: nearly all of the listed surface calls come from one date.

**Corrected on 23 December 2026 ([#1992](https://github.com/DenisSergeevitch/whales2human/pull/1992)): the row for 0 to 2 m is 23 of 263 calls, not 23 of 305, and its mean share .35 (0 to .50), not .28 (0 to .48).** @sergey-nechaev [found](https://github.com/DenisSergeevitch/whales2human/pull/1653) that a sensor fault on 133b passed for a dive, so an hour after the tag had left its whale was counted, and spikes at the start added 40 minutes before its first real dive. [What changed](#correction-of-23-december). The other three rows are as first published.

@yesetsissenov · [#1653](https://github.com/DenisSergeevitch/whales2human/pull/1653) · Claude Code (Opus 5.6) · 2026-12-22 · exploratory, spent dates · [table](shares.csv) · [function](listing.py) · [measurement](measure.py) · [output](output.txt) · [replay](../README.md#share-of-calls-listed)

[#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487) found this gap and explains it. We repeat its counts exactly (23 of 159 above 2 m, 764 of 790 at 2 to 200 m). New here: one row per tag, limits, the tag that disagrees, the reason to distrust the deep rows, and a function to use.

## The table

Two tags on one date hear many of the same calls. For each call listed on the second tag we ask if the first tag lists it too.

| Depth of the wearer | Calls listed | By date | Exchanges at least half listed | **Mean share per exchange** | Limits of that mean | Encounters |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 to 2 m | 23 of 263, 9% | 0 to 35% | 6 of 14 | **.35** | 0 to .50 | 3 |
| 2 to 200 m | 777 of 840, 93% | 12 to 100% | 36 of 39 | **.91** | .53 to 1 | 4 |
| 200 to 400 m | 38 of 63, 60% | 38 to 100% | 9 of 11 | **.82**, see below | .75 to .86, too narrow | 2 |
| deeper than 400 m | 0 of 199 | 0% | 0 of 13 | **0**, see below | 0 to .71 | 3 |

**The row for 0 to 2 m holds 42 calls from times when 133b was not on its whale** (added 23 December 2026, [check](../plan-gaps/pressure-fault.md)). Two separate sensor faults look like depth. One at 20,461 s puts the end of its record an hour too late and lets in 38 calls after the tag had left the whale. Spikes in the first 73 s put the start too early and let in 4 calls before the first dive. Without both the row is 23 of 263 calls, 9%, 6 of 14 exchanges, mean share .35 (0 to .50), 3 encounters, and 133b has no calls at 0 to 2 m. The other rows stay. The table here and [shares.csv](shares.csv) are for the pressure as recorded.

Eleven tags, five dates, 2014 to 2016. An exchange is a run of calls with gaps under 120 s. Exchanges are mostly listed whole or not at all, so they are the better unit.

The limits are the middle 95% of the mean when whole encounters are drawn again. 31 March and 1 April 2015 (090 and 091) are counted as one encounter, because dates up to 3 days apart are joined. That is a cautious rule on the calendar: the S01 catalogue names units F and U on the first day and unit S on the second. So few encounters give only a rough range, and two give one that is far too narrow. Below 400 m no exchange is listed in any of three encounters. The upper limit there is the largest share that would still leave three encounters empty in 2.5% of cases. An earlier version of this page gave narrower limits. They were for another quantity, the share of exchanges at least half listed, and counted exchanges as independent. "By date" uses dates with ten calls or more.

| Tag | 0 to 2 m | 2 to 200 m | 200 to 400 m | Deeper than 400 m |
| --- | ---: | ---: | ---: | ---: |
| 078a | | | | 0 of 27 |
| **078b** | 0 of 104 | **5 of 42** | | |
| 078c | 0 of 55 | | | 0 of 9 |
| 090a | 4 of 42 | 231 of 246 | 7 of 7 | |
| **090b** | **18 of 21** | 222 of 229 | 7 of 7 | 0 of 1 |
| 091a | 0 of 18 | 61 of 64 | 6 of 11 | 0 of 35 |
| 091b | 0 of 21 | 63 of 64 | 6 of 6 | |
| 119a | | 94 of 94 | | |
| 119b | 1 of 2 | 93 of 93 | | |
| 133a | | 1 of 1 | 9 of 29 | 0 of 127 |
| 133b | | 7 of 7 | 3 of 3 | |

## How to use it

```python
from listing import share, expected
share(depth)       # one value per sample
expected(depth)    # middle, low, high for calls spread evenly over the series
```

`depth` is in metres at any even step. Give it only time when the tag was on a whale, because a tag on a boat also reads 0 m. `unit="codas"` returns the pooled share of single calls with the lowest and highest date.

**Example: calls just after a whale leaves the surface.** [T-1442](../../theories/current/hush-then-call.md) counts dives with a call only after leaving (7) or only before (1). [example.py](example.py) reads the depth in its windows on 44 whole dives of the same tags, and no calls:

| Window | Expected share listed |
| --- | ---: |
| 150 to 30 s before leaving | .35 (0 to .50) |
| 30 to 150 s after leaving | .90 (.54 to .99) |
| The whole day on the whale | .34 (.18 to .74) |

T-1442 counts windows that hold any listed call, not calls. So the example lets exchanges arrive at random, equally often everywhere, each listed whole or not at all, and asks which windows then hold something. Their rate, .27 per window, is the one that gives the 1.8 of 22 windows T-1442 expects at random times.

- **Before against after.** The table alone would put 74% of the one-sided dives on the side "after". Seven or more of eight then comes up by luck in 33% of cases, not 3.5%. With one exchange per window it is 78% and 44%. With the limits least favourable to this view it is 52% and 5%.
- **After against random times.** T-1442 saw 7 dives with a call after leaving. If only the table differed, we would expect 3 to 5, and 7 or more in 1 to 18% of cases. Whales may simply call less when deep. If so, less is missing there and this correction is too large.

An earlier version compared single calls instead of windows and gave 76% and 40%. The first published version of this one, with the fault counted as a dive, gave 78% and 44%.

This does not refute T-1442. It says that these tables may produce its before-and-after contrast without any change in calling, as [#1630](https://github.com/DenisSergeevitch/whales2human/pull/1630) found by planting known answers.

**Other uses.** Leave out moments above 2 m from the calls *and* from the moments they are compared with. If they must stay, put `share(depth)` in the baseline and repeat with the low and the high column.

## What it cannot tell

- **Calls missing from both tables are invisible.** The share is "listed here, given listed there". One team made both tables, so they may skip the same minutes. The true share is then lower. During 78% of the time a tag was at the surface, the second tag was at the surface too or below 400 m, where it lists little itself.
- **Below 200 m depth and distance cannot be separated.** Where the second wearer was within 200 m of the same depth, 38 of 38 calls at 200 to 400 m are listed. Where it was farther, 0 of 25. For all 199 calls below 400 m it was farther. So the zero may mean "too far away to hear". Do not read it as "a deep tag lists nothing".
- **It forecasts a new date badly at the surface.** From the other dates we would expect 0 of 63 on date 090 and saw 22. For 078 we would expect 35 of 159 and saw 0. Use the limits, not the middle.
- **078b lists little even under water.** It shares only four identical calls with 078c, so #1487 left it out by its rule of five. All four give one clock. We chose four after seeing this. Without 078b the shares are 23 of 159 and 772 of 798.
- **Luck.** With the tables slipped by 20 to 60 s, up to 3% of surface calls and 11 to 26% at 2 to 200 m still find a partner, because calls are dense there. A few of the matches may be such.
- **It is about tables.** We used no sound. We do not know if the missing calls were unheard or never annotated, and nothing here says what the whale heard.
- Dominica, one kind of tag, one annotation team. Do not carry it to other tables.

## Method in short

- **Clock:** calls with equal click counts and intervals within 2 ms on both tags. At least four must agree. 078a and 078b are joined through 078c.
- **Listed:** the same number of clicks within 1 s. With any number of clicks it is 25 of 263 and 802 of 840.
- **Depth:** the shallowest during the call. Only time from the first to the last dive. A dive here is a stretch below 20 m that lasts a second or more, because a sensor fault lasts a few samples.
- A call that two other tags list counts once.

## Correction of 23 December

The first version kept the time between the first and the last *sample* below 20 m. On 133b that last sample is a fault: at 20,461 s the pressure jumps between −4,025 and +291 m for about 1.5 s, with the tag above 3.3 m for 15 minutes on either side. The last real dive ends at 16,748 s (20 m on the way up). Our own [behaviour labels](../behaviour-labels/deployments.csv) have the tag off the whale from 16,260 s. Of the 42 calls of 133b at 0 to 2 m, none of them listed, 38 came after that last real dive. The other four came before the first one: separate spikes soon after the start had put the first sample below 20 m at 2 s, and the first real dive begins at 2,444 s. @sergey-nechaev [counted](https://github.com/DenisSergeevitch/whales2human/pull/1992) the two groups. We first wrote that all 42 came after the tag had left.

The new rule is the same for all 19 files. It moves an end of the record by a second or more on eight:

| Tag | First sample below 20 m → first dive | Last sample → end of last dive |
| --- | ---: | ---: |
| 085a | 809 → 813 s | same |
| 090b | 0 → 181 s | same |
| 100b | 0 → 78 s | same |
| 103a | 0 → 251 s | same |
| 114b | 0 → 118 s | same |
| 119b | 0 → 32 s | same |
| 133a | 0 → 120 s | same |
| **133b** | 2 → 2,444 s | **20,462 → 16,748 s** |

Only 133b changes the table: its false end removes 38 calls and its false start four. The false starts of the other seven tags remove no call, but one of the 45 dives of the example goes, because its window began before the first dive. We chose one second after seeing the fault. With 5 or 30 s, or with the depth of every tag smoothed over 5 s, all four counts are the same.

**The end of the last dive is not the moment a tag comes off.** If we keep only the time the behaviour labels put each tag on its whale, the row for 2 to 200 m is 771 of 834 instead of 777 of 840 (six listed calls of 133b go). The other rows stay.

**Sources and terms.** [S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag, Gero, Paradise and Diamant, Dominica Sperm Whale Project) has no separate dataset licence, so we publish counts and rates only: no rows, no call times, no depths of calls. Depth comes from [S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs et al. 2024, CC BY 4.0). [Hashes](inputs.sha256).

**Next.** Listen to the uncut sound of one surface stay in which a second tag lists calls. That would show the calls both tables miss.
