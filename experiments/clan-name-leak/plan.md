# Plan · Is the accent of a clan made by the way recording days get their clan name?

Written and made public before the real table was scored. Owner @NikitaZhidkov, with Claude (Opus 5.6) through Claude Code. 23 December 2026.

## The finding we challenge

[T-1709](../../theories/current/accent.md) reports that sperm whale clans have an *accent*. A clan that clicks fast in calls of four clicks also clicks fast in calls of seven (r = +.75, p = .002, seven Pacific clans). The page says that this cannot come from single days: "Halves share no date. So a slow day, or one whale met that day, cannot make the link."

## The rival

That sentence holds only if the name of a clan comes from somewhere else than the calls of the day. It does not. [Hersh and colleagues 2022](https://doi.org/10.1073/pnas.2201692119) made one repertoire of each recording day and grouped the days by the kinds of calls used. The kinds are sorted by the gaps themselves, so a fast call and a slow call of the same rhythm can be two kinds. The day then gets the name of its group.

So suppose that whales simply click faster on some days, at every length, and that no clan has an accent. Fast days use the "fast" kinds. They are put together and get one name. Now this "clan" is fast at four clicks and at seven, in any two halves of its days. The link is made by the naming.

T-1709 saw a part of this. It tested whether clans *choose* like kinds of calls, by looking inside kinds that several clans share, and it compared recordings up to 1995 with later ones. Neither step removes this rival. A fast day is fast inside every shared kind, and a name given by speed is given by speed in every year.

**What separates the two.** Name each day again by its rhythms alone, with speed taken out. If clans have an accent, days of one clan are still found together and the link stays. If the naming made it, the link goes to zero.

## Closest results

- T-1709 itself, same recordings, all of them used before. This can break the finding or fail to break it. It cannot confirm it anew.
- [#1959](https://github.com/DenisSergeevitch/whales2human/pull/1959) adds rows with an incomplete date. [#2313](https://github.com/DenisSergeevitch/whales2human/pull/2313) tests the likeness of call kinds inside one area and year. [#1719](https://github.com/DenisSergeevitch/whales2human/pull/1719) and [#1980](https://github.com/DenisSergeevitch/whales2human/pull/1980) predict speed from the clan. All use the published names. #1980 warns that these "may themselves depend on repertoire". None tests it.
- [Leitão and colleagues 2025](https://doi.org/10.7554/elife.96362.3) describe a vocal style of clans across kinds of calls. In the Pacific they use the same names.
- The second test of T-1709 used Caribbean family units, whose names do not come from the calls. The rival does not touch it. That test gave r = +.75, and +.48 without clan EC1.

## Data

[S02](../../SOURCES.md#s02-pacific-codas), `pacific_coda_data.csv` version 2, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`. Rows with a full date, a clan name, 4 to 10 clicks and all gaps above zero: 18,953 calls, 191 recording days (a day is a place and a date), seven clans.

| | FP | PALI | PO | REG | RI | SH | SI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Days | 26 | 15 | 15 | 50 | 19 | 51 | 15 |
| Years | 12 | 4 | 5 | 9 | 10 | 15 | 5 |

**Seen before this plan:** these counts, the published results of T-1709, and the description of the method in the paper. We have not looked at any speed or rhythm in the table.

## Method

1. **Speed** of a call: ln of its mean gap. **Shape:** ln of each gap minus the mean of these logs. Speed is not in the shape.
2. **Kinds of rhythm.** For each number of clicks the shapes are sorted into five kinds by k-means, days weighted equally. No name and no speed enters.
3. **Speed given the rhythm.** Within a number of clicks, speed minus the speed expected from the rhythm: a level for each kind and one common slope on the shape within kinds. So a clan that likes a slow rhythm does not count as slow.
4. **Name from rhythm.** For each day: the share of each kind of rhythm. For each clan: the mean share over its days *of other years* (at least three such days), plus .01. The day gets the clan under which its shares are most likely.
5. **Score**, as in T-1709: the value of a clan at one number of clicks is the mean over days with three such calls, minus the mean of all clans. Correlation of half A at one number of clicks with half B at another, mean of 40 random splits. Groups need five days. **Changed:** the halves share no *year*, so whales met on neighbouring days cannot be in both. Groups need two years.
6. **Chance:** the groups of half B get each other's names, all 5,040 orders. One-sided p. Reach: the distance from the mean of the renamed scores to their 95% point.

T-1709's own version (plain speed, published names, halves by day) is printed for comparison.

## Rule

Main measure: speed given the rhythm. r0 is its score with the published names, r with the names from rhythm.

- **The accent stands against this rival:** p < .05 and r at least two thirds of r0.
- **It falls:** p ≥ .05, r plus its reach below half of r0, and names from rhythm agree with the published ones on at least half of the days (clans counted equally).
- **Undecided:** anything else, or fewer than six groups left.

## Tried on made-up calls first

Every gap is made up. Only the number of calls on each day at each length, the place and the year are real. 100 trials each, [full output](planted.txt).

| Made-up whales | T-1709's test finds an accent | r there | r, names from rhythm | Stands | Falls | Undecided |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **No clans at all**, days differ in speed by 10%, days grouped by kind of call | **100%** | **+.72** | −.08 | 0% | 41% | 59% |
| No clans, days differ by 20% | **100%** | +.89 | .00 | 0% | 2% | 98% |
| No clans, days differ by 20%, days with even rhythms are a little faster (correlation .3) | 100% | +.89 | +.13 | 0% | 1% | 99% |
| Same, much faster (.6) | 100% | +.89 | +.43 | 5% | 0% | 95% |
| Clans with their own rhythms and no accent, names mix rhythm and speed | 100% | +.83 | −.01 | 0% | 18% | 82% |
| Clans with their own rhythms and no accent, true names | 1% | −.02 | −.06 | 2% | 17% | 81% |
| Accent of 5%, true names | 19% | +.17 | +.12 | 15% | 9% | 76% |
| Accent of 10%, true names | 86% | +.46 | +.40 | 52% | 4% | 44% |
| Accent of 15%, true names | 96% | +.66 | +.55 | 69% | 1% | 30% |
| Accent of 20%, true names | 99% | +.77 | +.67 | **79%** | 1% | 20% |

So the rival is real: **whales without clans pass T-1709's test every time, with the very r that was reported.** And the new test tells the two apart. It says "stands" for no accent in at most 5% of trials. It finds an accent of the size that gives r = +.75 in about 79%. It is poor at saying "falls": when speed made the names, the rhythms often cannot give them back, and the answer is then "undecided".

After these trials, and before the real table, we raised the bar for "stands" from half to two thirds of r0. With half, the world with a strong tie passed in 28% of 60 trials. We also dropped a measure that did not work.

**Weak point.** If fast days were also days of certain rhythms (the .6 row), names from rhythm would carry some speed. We print how well the rhythms of a day forecast its speed inside one published clan (*tie*). It is only a hint: median +.13 in the .6 world and .00 without a tie, with wide overlap.

Not used: a test backwards in time. The claim has no before and after.

## Second program

[check.py](check.py) shares no code. It names a day by the clan whose calls are nearest in rhythm, takes speed against the most alike calls of other years, and uses medians, ranks and one split into even and odd years. It is weak: it finds an accent of 20% in 2 of 10 trials ([output](check-planted.txt)). It has no vote.

## What this cannot show

- That whales notice an accent, or that the clans are real. Clans have other support, such as families that keep their dialect.
- Whether a remaining link belongs to the clan or to the few families that were recorded.
- Anything about new encounters.

## Replay

```sh
python3 -I experiments/clan-name-leak/run.py "$D/S02/pacific_coda_data.csv" --planted 100
python3 -I experiments/clan-name-leak/run.py "$D/S02/pacific_coda_data.csv" --real
python3 -I experiments/clan-name-leak/check.py "$D/S02/pacific_coda_data.csv" --planted
python3 -I experiments/clan-name-leak/check.py "$D/S02/pacific_coda_data.csv" --real
```

Python 3.12 with NumPy 2.5. The table is not in this repository.

## Added after the score, 23 December 2026

- The plan says 191 days. The table holds 194 days with a name. Three of them have no number of clicks with three calls, so they are never scored. Nothing in the program changed.
- [after.py](after.py) holds the checks chosen after the score: `python3 -I experiments/clan-name-leak/after.py "$D/S02/pacific_coda_data.csv"`, about six minutes. [Output](after-output.txt).

## Added after the review, 24 December 2026

- **Left out of method step 2, found after the score.** [run.py](run.py) starts k-means from random calls, keeps the best of 4 starts, and stops after 30 steps. The run on the real table uses seed 1. With seeds 1 to 40 the planned r of +.41 becomes +.15 to +.51, median +.37. With the best of 60 starts, each run until nothing moves, it is about +.24. The verdict is "undecided" in all but one of these runs. [starts.py](starts.py), [output](starts.txt).
- "With the very r that was reported" (under *Tried on made-up calls first*) says too much. The row with days that differ by 10% gives +.72, the row with 20% gives +.89. On the stricter measure these whales give +.94 and +.97, the real table +.73.
- "One repertoire of each recording day": 3 of the 190 repertoires among our calls hold several days, 7 days in all.
- Missing under *Closest results*: [Rendell and Whitehead 2003](https://doi.org/10.1098/rspb.2002.2239) first found Pacific clans with speed taken out, in families known from photographs. This weakens the rival. It does not remove it, since the names in the table come from the analysis of 2022.
- [review.py](review.py) is the reviewer's own program, written from this text, with [its output](check.txt). The last two entries of that output came from a script that was not kept. starts.py repeats them.
- **The replay command above is incomplete.** `--planted 100` without a list of worlds runs 60 trials and not 100. The published [output](planted.txt) comes from `--planted 100 0,1,2,3,4,5,6,7,8,9`, which can be split into parts. The program was not changed.
