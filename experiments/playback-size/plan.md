# Plan: how many plays, whales and days would a test with played codas need?

2026-12-24 · @NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [program](plays.py) · [counts seen before this plan](structure.txt) · [families met in a year](families.txt) · [the whole program on made-up whales](made-up.txt)

**A design calculation. It shows nothing about whales, and no real answer of a whale is scored. Nothing was played and nobody was contacted.** This project does not authorize playing sounds to animals ([AGENTS.md](../../AGENTS.md)).

## Question

Many pages here end with "needs a playback". A coda is a short group of clicks that sperm whales use as a call. If a team that is allowed to do it played single codas and single noises of equal loudness to tagged whales at the surface: how many days, families and plays would it need, what should it measure, and which way of doing it gives false answers?

## Closest results

| Result | What it did | What is new here |
| --- | --- | --- |
| [T-1331](../listener-days/README.md) | Days needed to see a reaction to **natural** codas on tags: 11 to 18 | Natural codas come in bouts and nobody can draw lots for them. Here the moment and the sound are chosen, so there is a control sound, a plan and a limit of plays |
| [T-116](../../theories/current/terminal-ornament.md) | What evidence a signal needs before anybody plays it. No design, no counts | Counts |
| [T-475](../../discoveries/published.md#the-coda-playbacks) | Read the one systematic coda playback: 4 groups, 66 bouts, power .26 | What another try would need |
| [T-2642](https://github.com/DenisSergeevitch/whales2human/pull/2642), [T-1667](../../theories/current/listener-map.md), [T-891](../../theories/current/injected-response.md) | How large an effect can hide in **old** recordings | A new experiment |
| [T-2652](https://github.com/DenisSergeevitch/whales2human/pull/2652) | Names this test as the one that would settle the question | Its size |

We found no tested design for a playback in LOG.md, theories/, experiments/, or the titles of open pull requests that mention one. **Shared encounters:** all 14 dates used here are in T-1331 and T-2642.

**What separates the explanations.** If a coda says something to a whale, codas are answered more than noises. If whales answer any sound, or the boat, both are answered alike. A design is honest if it says "yes" to the second in at most 5% of studies.

## Data

- **Movement:** [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al., version 2, CC BY 4.0, prh files of 22 tags, read with [tools/s06.py](../../tools/s06.md), all repairs on. Hashes are in [inputs.sha256](../inputs.sha256).
- **Codas and time of tagging:** [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag et al., SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. No licence stated, link only.
- **Families met in a year:** field log [S120](../../SOURCES.md#s120-dominica-pulse-intervals), `Unit_presence_absence.csv`, SHA-256 `e51b2361abfebf0857cee7e579634df2d68068fe67d6e52c778bc6ec3283a664`. Link only. Units F and U count as one, males and unknown whales are left out.
- **Left out:** 133b (the table does not say which calls are its own), and four S06 tags without a table of codas (061a, 061c, 090c, 115a).

14 dates, 22 tags, 5 families (A, J, S, F with U and N, and one of another clan). All dates were used before.

## The background: when could anybody play?

- **Clock.** A date has one clock: the time of tagging plus the second of the record. For two tags that share 20 codas or more (4 clicks or more, all gaps within 2 ms) the median difference is used. 133a has no time of tagging and gets 10:00.
- **Playing time.** From one hour after a whale was tagged to 17:30, and to three minutes before its record ends. The record starts at `on_whale_s` of T-1632 and ends where the tag came off.
- **At the surface.** A stay begins when a whale that was at 50 m or deeper is again at 10 m or less, and ends with the last second at 10 m or less before it is next at 50 m. A whale can be played to when it is in a stay and at 10 m or less.
- **At least 10 minutes between plays, at most 16 a day.** In all plans but the clock the whale has been up for 2 minutes, and the boat then needs 0 to 30 s and looks again.

| Plan | When the boat plays |
| --- | --- |
| clock | Every 10 minutes from a random start, if a tagged whale can be played to at that moment |
| soon | As soon as it is possible |
| quiet | As soon as it is possible and no coda is listed on any tag of that day in the last 180 s |
| talk | As soon as it is possible and a coda is listed in the last 60 s |

The plans use nothing from the future. Each date gets 200 random runs of each plan. "One tag" picks one tagged whale of the date at random in each run.

## Kinds of play and comparisons

A **lottery** puts one of each kind in every two plays (or three), in random order. A **silent play** is the whole procedure of the boat without a sound.

| Comparison | Score of a day |
| --- | --- |
| Coda against noise, by lottery | mean after codas minus mean after noises |
| Coda against silent play, by lottery | the same with silent plays |
| Four codas first, then four noises | the same without a lottery |
| After against before | mean after the play minus the same measure just before it, codas only |
| Moments picked later | mean after codas minus mean at moments that another run of the plan picks on the same date, with no boat |

A day without both kinds has no score, but it still counts as a day spent.

## Measures and made-up answers

One simple measure for each kind of answer. The answer is written into the record of a whale at the time of the play, and the measure is then taken from it.

| Answer | Measure | What is planted |
| --- | --- | --- |
| **call** | the whale starts a coda of its own within 30 s | a coda after a wait with median 4 s (spread .6 on the log scale) |
| **turn** | angle between the mean direction of the body in the 15 s before, and 10 to 25 s after | a turn of 60 degrees to either side, begun after 2 to 8 s and done in 5 s |
| **dive** | the stay ends within 120 s | leaving after a wait with median 40 s (spread .6). It is then away for the next four turns to play |
| **pause** | among whales that called in the last 60 s: no own coda for 60 s | no more own codas from 2 s on |
| **any** | a call, a dive, or a turn over 45 degrees | the call. For one row also the turn and the dive |

**Sizes: 10, 20, 33, 50 and 67% of the played codas are answered by a whale**, on top of what it does anyway. Published experiments:

| Who heard what | Answers | Delay |
| --- | --- | --- |
| Bottlenose dolphins, their own name whistle ([King and Janik 2013](https://doi.org/10.1073/pnas.1304459110)) | 8 of 12 called it back. Controls 2 of 12 and 0 of 10 | 3.8 s on average, 1.7 to 8 |
| Killer whales, calls of their own pod ([Filatova et al. 2011](https://doi.org/10.1111/j.1748-7692.2010.00433.x), abstract read) | 8 of 8 called, 7 of 8 turned to the boat. Calls of another pod: 0 of 6 called, 3 of 6 turned | not in the abstract |
| Short-finned pilot whales, sounds of their own kind ([Bowers et al. 2018](https://doi.org/10.1242/jeb.162479), abstract read) | no clear turn in 10 tagged whales. Some killer whale calls did turn them | |
| Sperm whales, codas ([Rendell and Whitehead 2005](https://doi.org/10.1111/j.1748-7692.2005.tb01230.x), through T-475) | some reaction noted at 17 of 66 bouts (26%), no control sound | 15 s windows |
| Sperm whales, hammered codas (André et al. 1997, through T-475) | clicks stopped after 7 of 39 (18%), no control | |

So 67% is a dolphin that hears its name, and **about 20% is all that the old reports on sperm whales hint at**. We found no experiment with codas and tagged whales.

**Waits, turn size and dive delay are our choice** where no number is published. Other values are tried below.

## The test

**The unit is one family on one day.** The score of a day is the difference above. Two-sided sign-flip test at 5% on the sum of the scores: all sign patterns up to 9 days, 999 random ones above. "Found" also needs the right direction. With fewer than 6 days no result, however strong, can pass.

A study of N days draws N dates with replacement and one run of each. 2,000 studies for each number. **Days needed** is the smallest N of 4 to 10, 12, 14, 18, 21, 25, 30, 40, 50, 60, 80, 100, 150 with 80% found, there and at the next step. Above 14 the same dates come again, so larger numbers are extrapolations.

## Decision

A design counts as fair if it says yes in at most 7.5% of studies when nobody answers, at 14 days (5% and room for 2,000 draws).

For each of call, turn and dive, at **one coda in three answered** (33%), noises not answered, one tag, up to 8 plays a day, take the fair plan with the fewest days:

| Days needed | Words |
| --- | --- |
| 7 or fewer | within one good season. 2015, the best year of these tags, had 7 dates with tags |
| 8 to 14 | within three seasons. The three years 2014 to 2016 had 14 |
| more | out of reach |

**Verdict: "within reach" if all three answers need 14 days or fewer, "out of reach" if none does, else "depends on the answer".**

**Recommended plan:** the smallest sum of days over the three answers. **Recommended limit:** the fewest plays a day (2, 4, 6, 8, 16) that needs at most a quarter more days than 16 plays, for the call. **Smallest honest version:** the days until every second coda answered is found with that plan and limit.

**What a "no" would rule out:** the share answered that such a study would have found in 95 of 100 tries.

**Predictions that can fail.**
- **P1.** The lottery against noise says yes in at most 7.5% in every one of the planned cases: nobody answers, the boat is answered, any sound is answered. If not, the design is not honest and is not recommended.
- **P2.** Against silent plays, against before, and against moments picked later, a yes comes in more than half of the studies with 14 days when any sound or the boat is answered.
- **P3.** A second tagged whale saves less than a quarter of the days.
- **P4.** When half of the families prefer codas and half prefer noises, 15 days with only 5 families give a false yes about families in general in more than 7.5%.

## What may break it, all planned

The boat itself is answered (33% of all trials, silent ones too). Any sound is answered (33%). Noise is answered half as often as codas. Each sound heard cuts the next answer by 30%. Half of the families answer and half never, with 1, 2 or 3 days for each. All tagged whales answer together or each decides alone, and the careless count that takes each whale at each play as its own case. Whales call by themselves after 10 or 20% more plays than listed, all of it on half of the days, because tables list few calls at the surface ([T-1653](../listing-share/README.md)). The boat needs 5 minutes to reach a whale. Half an hour between plays. Answers four times slower. Turns of 30 or 90 degrees. Three kinds of play. Three measures tested at once.

Also reported: the **lottery test**, with pairs of plays as the unit. It is honest about "do these whales answer", not about families in general.

## Seen before this plan

[structure.txt](structure.txt): hours, stays, own codas in stays and plays a day by plan. [families.txt](families.txt). It shows that **the plan "talk" has almost no plays** (11 of 14 days with fewer than two), so *pause* will most likely stay without an answer. **Not seen:** how often whales call, turn or leave after a play time, and every number of days. The program was tried only on made-up whales ([made-up.txt](made-up.txt)): there P1 to P3 hold and it finds more answers with more days and larger shares.

## What this cannot show

- Whether any whale answers any coda.
- What a tagged family does with a boat and a speaker beside it all day. The tags were worn with a boat near for part of the time only.
- Which coda to play, from whom, how loud, and whether a loudspeaker passes for a whale.
- Whether two whales a kilometre apart heard the same play. Whales at depth are not scored.
- Shares above 14 days rest on the same 14 dates and 5 families again.

## Replay

```sh
python3 -I experiments/playback-size/plays.py families LOG.csv
python3 -I experiments/playback-size/plays.py structure S19A.csv S06_FOLDER
python3 -I experiments/playback-size/plays.py test
python3 -I experiments/playback-size/plays.py score S19A.csv S06_FOLDER
```

Python 3.14, NumPy 2.5.5, SciPy 1.18.1, one core, about half a minute each.
