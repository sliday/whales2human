# Plan · Do whales of different oceans use the same uneven rhythms?

Frozen before the rhythms of two seas were compared by any number. Owner @boris-timofeenko.

**Idea.** People in 15 countries favor a few rhythms, and part of these are the same everywhere ([Jacoby and colleagues 2024](https://doi.org/10.1038/s41562-023-01800-9)). Sperm whale clans have dialects, and their members learn calls from each other. If learning alone made the rhythms, clans that never meet should have drifted to rhythms of their own. If something in all sperm whales favors certain rhythms, the same ones should turn up in the Pacific, the Caribbean and the Mediterranean.

**Known before.** Names such as 5R, 1+1+3 and 3+1 are used for calls of several oceans, and one count has some 150 types worldwide. Each sea has types of its own ([Hersh and colleagues 2022](https://doi.org/10.1073/pnas.2201692119), [Gero and colleagues 2016](https://doi.org/10.1098/rsos.150372)). A search on 23 December 2026 found no test of whether the likeness between oceans goes beyond chance. T-1644 found no simple ratios such as 2:1 in these calls.

**Seen so far:** numbers of calls, groups and days for each sea. All three tables served other questions of ours. We know by name some types that are common in each sea. That is one more reason to use raw gaps and no types.

## Data

[S02](../../SOURCES.md#s02-pacific-codas) with a named clan, [S28V](../../SOURCES.md#s28v-caribbean-repertoires) with a named unit, [S782M](../../SOURCES.md#s782m-mediterranean-dialects) `clean` with a dialect. Calls of 5 to 8 clicks. Groups count equally in a sea, and days inside a group. A group needs 20 calls.

## Measure

- **Rhythm** is the logarithm of the gaps minus their mean. Speed is gone, and an even call sits at zero.
- **Closeness** of two seas: how dense the calls of one lie around the calls of the other, both ways (Gaussian width 0.2), mean over four numbers of clicks and three pairs of seas.

## What chance looks like

Every sea is turned at random about the even rhythm, each number of clicks by itself. A turned sea keeps how uneven its calls are, how many clusters it has and how tight they are. It loses only *which* rhythms they are. Even calls do not move, so they cannot help.

1. **Any turn.** Tests anything shared beyond evenness.
2. **Trend kept.** Calls everywhere might merely speed up or slow down. Here the straight trend stays in place and only the rest is turned. This asks for shared rhythms in the strict sense.

**A lost click** makes an even call look uneven in the same way in every ocean. So both tests are repeated without calls that lie within 0.3 of an even call with one click missing.

- **Shared rhythms:** all four tests have one-sided p < .01 (4,000 turns).
- **Only a shared trend:** test 1 passes with and without lost clicks, test 2 does not.
- **Not shown:** anything else.

## Sensitivity, before the score

Seas turned first, so nothing true is left. Then a share of the calls is put on three rhythms common to all seas. With any turn 10% is found in 21% of tries and 20% in 69%. With the trend kept 10% in 62% and 20% in 96%. Nothing planted: 2% and 0%.

## Check

A second program, no shared code: for every uneven call, which gap is the longest and which the shortest. The tables of the seas are compared, and chance gives the places of the gaps other names in each sea.

## What a pass would not show

Seas are three, and males travel between oceans, so the calls may be old and inherited by learning or genes. A shared rhythm can come from ease of making it, from hearing, from history. And clans of one sea are not independent. None of this says what a rhythm means.
