# Plan: does calling that is started from outside keep itself going?

24 December 2026 · @NikitaZhidkov with Claude (Opus 5.6) through Claude Code · written before the ten minutes of sonar were scored

## Question

Nearly every result here is a link between free whales: when one calls, others call more in the next seconds. Two explanations give the same picture.

- **Calls draw calls.** An animal hears the others and joins. A burst then feeds itself.
- **A shared mood.** The whole group is excited for a while, by food or by meeting. Everybody calls more, and nobody calls because of a call.

Watching alone cannot separate them. A burst that **we** start can. If calls draw calls, it should last as long as a burst the animals start themselves. If a mood does it, extra calls that no mood produced should be gone at once.

No open recording has sperm whales in such a trial with calls marked by the second. Dolphins have one. People played a sonar ping to groups of common dolphins every 25 seconds, and the dolphins whistled more just after each ping.

**The acoustic event** is a ping. **The recipients** are the dolphins of the group. **Prediction time** is the end of the seventh second after the ping begins. **The outcome** is the number of whistles per second in the 8 seconds after that. **The unit** is the group, one per date.

## Closest results

- **The source.** Casey and colleagues (2024) report more whistles in the 5 s after a ping than in the 5 s before (+1.43 a second), no clear change over 20 s (+0.47, standard error 0.27), and none over 10 minutes. They did not ask whether the burst lasts as long as a natural one, and gave no time finer than 5 s.
- **Here.** [T-268](../../theories/failed/switch-contagion.md) asked whether a change of coda type spreads, from free whales only. [T-737](../../theories/current/may-wearer-join.md) and its follow-ups ask whether a start draws a start, again from free whales. [T-89](../../theories/failed/positive-control.md), [T-1417](../../theories/failed/continuous-pos-control.md) and open PRs #1945 and #2056 use sonar on tagged sperm whales by the minute, to see whether feeding drops. PR #2184 asks whether an air-gun shot moves the next click. None compares a burst started from outside with a natural one.
- **Shared recordings:** none. This source is new here.

## Data

Casey, Fregosi, Oswald, Janik, Visser and Southall 2024, *Behavioral response of delphinids to sonar, supporting acoustic data*, [doi:10.5061/dryad.d2547d88r](https://doi.org/10.5061/dryad.d2547d88r), version 2, CC0, from the open [Zenodo copy](https://zenodo.org/records/10791008). `data.zip`, 357,547 bytes, SHA-256 `3da91aa602561a4b85ed4de795cbc702af929f24c61309c5e792332e32f75abc`, the same sum Dryad lists. Paper: [doi:10.1371/journal.pone.0302035](https://doi.org/10.1371/journal.pone.0302035).

One table per experiment, one row per second: how many whistles *started* in that second on the nearest of up to four drifting recorders. A program found the whistles between 5 and 20 kHz. It often cuts one whistle into pieces, so the numbers are pieces. The ping lies at 3.5 to 4 kHz. The authors removed its overtones by hand.

Each experiment has 600 s before, 600 s of trial and 600 s after. A ping lasts 1.6 s. The first starts at second 600 and the next ones every 25 s, 24 in all. The source stood about 1 km from the dolphins, so the sound took about 0.7 s to reach them. The groups used held about 30 to 300 animals. We cannot tell who whistled.

| | Experiments | Used | Left out |
| --- | ---: | ---: | --- |
| Copy of a navy ping | 10 | **8**, on 8 dates, 191 pings | 2019_10 and 2021_11: fewer than 100 whistle pieces in the 10 minutes before (45 and 0) |
| Same schedule, no sound | 9 | 8 | 2021_05: 26 pieces |
| Real navy ship | 2 | 0 | 2019_05 and 2019_11: the times of the pings are not published, and the paper leaves them out |

One ping of 2019_07 is lost because 25 seconds are missing. The same schools may have been met on more than one date. That cannot be checked.

## What we had seen

The paper's text and tables, with the results above. From the files: dates, row counts, missing seconds, and whistle numbers **outside sonar**: the 10 minutes before the first ping and the experiments without sound. We used those to choose the windows and to test the program. `check` mode cuts the sonar and later minutes off before anything is computed. We have not looked at whistle numbers after a ping, nor at the paper's figures of them.

An earlier version of the forecast failed on made-up cases and was dropped: with bursts that carry on fully it gave a share of 0.45 instead of 1, because the seconds it used as "the past" held earlier bursts. The version below skips them.

## Method

All numbers of a group are divided by the standard deviation (SD) of its counts in the 600 s before.

1. **Windows**, in seconds from the start of a ping, both ends included. *Burst* 3 to 6. *Later* 7 to 14. *Past*: three means, −5 to −1, −18 to −6, −43 to −26. These skip seconds 0 to 6 after earlier pings. Seconds 0 to 2 are not used at all, since leftovers of the ping could be counted there as whistles, or hide them.
2. **Learn from seconds without sonar**: 600 s before from the 8 sonar groups, 1800 s from the 8 groups without sound. Every second serves once as "ping". Each window has its group mean taken away. Least squares gives (a) the later level from the past, (b) the burst from the past, (c) the later level from the past and the burst. The weight of the burst in (c) is the **natural slope**: 0.420 on 17,763 seconds. After a natural burst of 1 SD the group is still 0.42 SD louder 7 to 14 s on.
3. **For every ping** take the burst above its forecast (b), and the later level above its forecast (a). A group's own level comes from its 600 s before. Average over pings, then groups count equally.
4. **Promised rise** = natural slope × extra burst. **Rise that came** = later level above forecast (a). **Share** = came ÷ promised, summed over groups.
5. The 95% range of the share holds every value s for which "came − s × promised" does not differ from zero in a t test over the 8 groups (7 degrees of freedom, grid −5 to 5 by 0.01).

**Why average first.** Some pings fall on a natural burst. Only the mean over a fixed schedule belongs to the ping.

## Rule

| Finding | Reading |
| --- | --- |
| Extra burst not above zero (t ≤ 2.365) | **Undecided**, there was no push |
| Range above 0, holding 1 or more | **Carries on.** Bursts feed themselves, or a ping lifts the mood. Both stay open |
| Range below 1, holding 0 | **Dies out.** A natural burst lasts because of something else than the whistles in it |
| Range above 0 and below 1 | **Part** of it carries on |
| Anything else | **Undecided** |

## Can the test say yes and no?

400 made-up sets each, all rows in the [full output](check-output.txt). Real counts without sound, laid out as an experiment, with a burst added after each made-up ping. Its size differs between groups, and a fifth of them have none.

| Made-up case | Carries on | Part | Dies out | Undecided | Middle share |
| --- | ---: | ---: | ---: | ---: | ---: |
| No burst | 0% | 0% | 0% | 100% | |
| Burst 0.36 SD, gone at once | 0% | 0% | 48% | 52% | −0.09 |
| Burst 0.36 SD, carries on | 39% | 2% | 4% | 55% | 0.90 |
| Burst 0.75 SD, gone at once | 0% | 0% | 73% | 27% | −0.11 |
| Burst 0.75 SD, carries on | 67% | 5% | 2% | 27% | 0.94 |
| **Artefact:** false whistles in seconds 0 to 2, no burst | 0% | 0% | 0% | 100% | |
| **Artefact:** the same with a real burst of 0.5 SD, gone at once | 0% | 0% | 62% | 38% | −0.14 |
| **Artefact:** all whistles in seconds 0 to 2 missed, burst 0.5 SD carries on | 46% | 6% | 4% | 44% | 0.91 |
| **Ping clock 2 s late**, burst 0.5 SD gone at once | **11%** | 0% | 2% | 87% | 0.84 |

- **Wrong verdicts are rare**: at most 0.3% "carries on" when nothing does, at most 5% "dies out" when all does.
- **Power is moderate.** 0.36 SD is about the paper's +1.43 whistles. A real effect of that size is missed about half the time.
- **A late clock, or slow answers to the ping itself, can fake "carries on".** The row with a later window (10 to 17 s) looks at that.
- **From nothing.** Two groups grown by computer look alike when left alone: likeness from one second to the next 0.56 and 0.49, natural slope 0.45 and 0.46. In one, whistles draw whistles: 200 of 200 sets give "carries on". In the other a hidden mood drives all: 96% "dies out", none "carries on".

## Rows that will all be printed, none of which decides

Each group; each group left out; first ping only; pings 2 to 24; burst 0 to 6; burst 2 to 5 with later 6 to 13; later 7 to 10; later 10 to 17; the 8 experiments without sound; the schedule moved 12 s earlier and later (**mirror in time**: no burst should appear); the burst at all 25 shifts of the schedule.

**How fast do they answer?** A second-by-second table of the level minus the 5 s before the ping. The first of seconds 0 to 6 with t > 3.75 over groups (95%, corrected for seven looks) gives an upper limit for the first answers of a group. It includes about 0.7 s for the ping to arrive and the way of the whistle to the recorder. In seconds 0 to 2 leftovers of the ping cannot be ruled out.

## What this cannot show

- These are dolphins and whistles, not sperm whales and codas. It tests a way of reasoning that is used on whales.
- A group is one voice here. Nobody can say which dolphin answered whom.
- Whistles after a ping may be of another kind than those of a natural burst, and may not invite an answer. Then "dies out" would not hold for ordinary whistles.
- "Carries on" does not prove that calls draw calls.
- "The clock of the ping" is taken from the paper's text. The files give no ping times.

## Replay

```sh
python3 -I experiments/push-from-outside/push.py CSV_DIR check
python3 -I experiments/push-from-outside/push.py CSV_DIR score
```

CSV_DIR holds the unpacked `data.zip`. Needs numpy (2.x used). About 30 s and 2 s.
