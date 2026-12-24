# Method for the outside author: planted sets with one pushing whale

Written 2026-12-24, revised after gate 1. Write your own program from this text, the base text named below and the data file. Nothing here says what we found or expect.

**Please do not open** any other file of this run, any results, plan, program or page about T-1171 or PR 2549, any free group's folder, or anyone else's code or notes on these tracks. If the text allows two readings, name both, choose one, and report what the other gives if that is cheap.

**Never compute any statistic of two whales at the same real time.** One whale of every pair is moved by 2 to 10 minutes.

## 1. The base text

`experiments/travel-time-limit/plan-outside.md` at commit `e75f67b6ecf264fe2fda2f53fb65caa82b7bd518`, SHA-256 `33cf100066827c0701f2a34415abe57199a7871d805474754b3784d606e3e894`. Read that one file and check its hash:

```sh
git show e75f67b6ecf264fe2fda2f53fb65caa82b7bd518:experiments/travel-time-limit/plan-outside.md | shasum -a 256
```

| Its section | Here |
| --- | --- |
| 1 Data, 2 The score (with all rules for exact ties), 3 The filled copy | hold unchanged |
| 4 Job A | not needed |
| 5 Job B | holds, except "Who pushes", "Cells to compute" and "Report", which are replaced by sections 2 to 4 below |
| 6 With either report | holds |

The random numbers, the seeds and the order of the draws are those of its section 5. All a and b are drawn for every whale that B hears, whoever pushes. As in the base text, "whale" means one followed track.

## 2. Who pushes

At most one whale pushes at each click k of B. **The minute is always that of B's recorded click k**, floor((t_k + 1e-9) / 60). The gaps are those of section 2 in that minute, at move M. Call a gap "good" if it is at least 0.5 - 1e-9 ms. s_k is the rebuilt click.

| Rule | Who can be chosen | If the chosen whale has no phase in the filled copy at s_k - 10M - L |
| --- | --- | --- |
| **A** | all whales that B hears with a good gap in that minute | nobody pushes at this click |
| **B** | the same whales, but only those that **have** a phase in the filled copy at s_k - 10M - L | cannot happen |
| **C** | all whales A for which the pair-minute (A, B, that minute) is **usable on the recorded tracks** | nobody pushes at this click. No other whale takes its place |
| **C muted** | as C, but in a muted minute nobody can be chosen | as C |

- **Always:** the whale with the smallest gap among those who can be chosen pushes. Whales within 1e-9 ms of that smallest gap are tied, and the first in the file wins. If nobody can be chosen, nobody pushes.
- **A** is the "nearest whale" of the base text.
- **B** is decided again at every click, during the rebuild, because it needs s_k.
- **C, "usable on the recorded tracks":** apply section 2 to B as recorded, before any push, at the same move M. The minute must be a counted minute of the recorded B, the gap must be good, and at least 15 clicks must remain under "Clicks used". This is settled once per minute before the rebuild. It uses A's clicks as recorded, not the filled copy, and does not depend on L.
- **C muted, which minutes:** use a second generator, `default_rng(2_000_000_000 + 10_000_000 * cell + i)`, so that the draws of the base text stay as they are. Go through the encounters by date and through every track B in file order, also one that hears nobody. For each B call `rng.random(n)` once, where n counts the minutes from that of its first recorded click to that of its last, both included. The values belong to these minutes in order. A minute is muted if its value is below 0.43.

## 3. Two shares of clicks that a push reached

Work them out for every planted set, from the rebuilt tracks. **"Reached" at click k** means: a whale was chosen at click k, and it has a phase in the filled copy at s_k - 10M - L. The push at click k-1 does not matter here. A cosine that happens to be 0 still counts as a push.

**Share 1, by any whale.** Take each counted minute of each rebuilt B that has at least one scored pair-minute. Each such minute counts once, however many pairs it has. Take **all** changes of that minute (section 2, "Changes"), not only those kept for a pair. Count the changes, and those reached at their click k.

**Share 2, by the scored whale.** Take the rows that the nearest-only beat uses: one pair-minute (A, B, minute) for each of the same minutes. Take only the clicks that this pair-minute **keeps** ("Clicks used", on the rebuilt B). Count them, and those where click k was reached **and the whale chosen at click k is this row's A**.

Report per set, over the three encounters together:

- the number of these minutes, of minutes with **fewer than one in ten** changes reached (exactly one in ten is not fewer), and of minutes with none reached
- share 1: number of changes, number reached
- share 2: number of kept clicks, number reached by the row's A
- for the weighted versions, with I and u of the nearest-only row of that minute: the sum of I / u^4, the sum of (share 1 in the minute) x I / u^4, and the sum of (share 2 in the row) x I / u^4

**Per cell, always pool as a ratio of sums:** add the numerators and the denominators over all sets first, then divide. This holds for both shares, for the minutes, and for the weighted versions.

**Clarified on 2026-12-24, before the freeze.** These are the readings meant in sections 2 and 3:

1. The minutes with "none" and with "fewer than one in ten" reached count pushes from **any** whale, over the same changes as share 1.
2. The nearest-only row of a minute is the **scored** pair-minute with the smallest gap. If the nearest whale has too few clicks left to be scored, a farther whale stands in. The minute is not dropped.
3. Rule B, ties: the 1e-9 ms is taken against the smallest gap among the whales that have a phase at that click.
4. Rule C: "all whales A" means those that B hears.
5. Rule C: the 15 clicks are counted with A's recorded clicks and B's recorded times. A minute that counts only after the rebuild has no pusher.
6. Muting goes by the minute of B's recorded click. It changes who pushes, never what is scored.
7. A change belongs to the minute of the **rebuilt** click k. Its pusher was chosen by the minute of the **recorded** click k.
8. Weighted shares: the minute's own fraction (share 1, or share 2 of its row) times I / u^4 of its nearest-only row.

## 4. Cells and report

All with L = 0 and i = 0 to 99. **Test your program on made-up tracks and on cell 24 only. Run the other cells on the data file when you are told that the plan is frozen.**

| Cell | Push | Rule |
| ---: | ---: | --- |
| 24 | 5 ms | A |
| 43 | 4 ms | B |
| 44 | 5 ms | B |
| 45 | 4 ms | C |
| 46 | 5 ms | C |
| 65 | 5 ms | C muted |

1. A CSV with one row per set: cell, i, the three moves, the pooled beat and the nearest-only beat, and the numbers and sums of section 3. At least 10 significant digits where a number is not whole.
2. For each cell, the number of sets with a pooled beat at or below **+9.1166**, with a nearest-only beat at or below **+12.1248**, and **with both**. Use these two published values as they are.
3. For each cell, the pooled shares of section 3.
4. Any set in which a click lands on the edge of a 1e-9 margin, if you notice one.
5. The program, versions, commands, running time, and every place where a text was unclear.

After your report is in, you will get our table of single sets and count the same numbers in all of its rows.
