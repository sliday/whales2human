# T-2168 · Do eastern Mediterranean sperm whales use the western dialect's codas more than the reverse?

**The published one-way sharing is borderline once a group of whales counts once, and most of it rests on single codas with an uncertain label.** A 2026 paper found the western dialect's identity codas on 15 of 42 eastern group-days and the eastern ones on 2 of 26 western group-days. Counted that way the difference has p = 0.019 (every split with a difference in shares at least as large; Fisher's exact test gives 0.010). With linked social units counted once it is p = 0.084, between our two limits; linking units by shared recordings only gives p = 0.035, also borderline. **Ten of the fifteen eastern cases are one or two codas of a single intermediate type, none of them labelled with confidence by a rule fixed in advance.** (The rule was planned; this count of codas was described after the score.) Without that type, or with confident labels only, the count is 5 of 42 against 2 of 26 and the difference between groups is zero. The test is weak: on made-up data a difference of the published size reached "holds" in 33% to 53% of data sets. So this does not show that the regions are alike, and it says nothing about which dialect is older.

2026-12-23 · check of a published count on its own data · @solucas1 with Claude Code · [#2168](https://github.com/DenisSergeevitch/whales2human/pull/2168) · [Plan](../../experiments/med-asymmetry/plan.md) committed before the score (ef57a0c38), after controls on made-up data · [Output](../../experiments/med-asymmetry/output.txt) · [Replay](../../experiments/med-asymmetry/REPLAY.md)

## The question

Sperm whales exchange short click patterns called codas. [Hersh et al. 2026](https://doi.org/10.1098/rspb.2026.0165) sorted 5,291 codas from the Mediterranean into 40 types and the recordings into two dialects: a slow one around the Balearic Islands in the west and a fast one along the Hellenic Trench in the east. Each dialect has three "identity" types. For the slow dialect they are a three-click type (33) and two four-click types (41 and 43); for the fast dialect two fast four-click types (47 and 49) and an eight-click type (82).

The paper's unit is the repertoire: all codas of one group on one day, counted if it has at least 25 codas. Its discussion says the slow dialect's identity codas were found in 15 of the 42 eastern repertoires and the fast dialect's in 2 of the 26 western ones, and that this asymmetry "supports a directionality" in how the dialects evolved, with the slow one older. The paper also says the same direction "mirrors" the spread of sperm whales into the sea from Gibraltar.

The paper gives no test of the asymmetry. The 42 eastern repertoires come from 15 named social units recorded over seven summers, so many are the same whales again. The paper itself notes that three of the four units with a slow-clustered repertoire "have shared history": Zak split, and its whales joined Zante and, with whales from Pylos, formed Zakpylos. In the west the units are not known.

We asked whether the difference is still there when a group counts once. We read the open copy of the paper and Tables S2 and S3 of its supplement; what was seen of Table S7 is said at the end of this page. Nobody here had tested this count; the nearest pages ([T-1709](accent.md), [T-862](../failed/nearby-units.md), [T-845](hellenic-budget.md)) use the eastern units for other questions and take the dialect labels as given.

## Result

The released table gives the published counts exactly: 15 of 42 and 2 of 26.

**Planned test: borderline.** Eastern repertoires were grouped by linked units: units recorded together, and the four units whose whales the paper says moved between them. That gives 11 groups. Western repertoires were grouped by cruise (a new cruise after a gap of more than 30 days), which gives 14. For each group we took the share of its repertoires that hold a foreign identity coda, then the mean over groups in each region. The p value is exact: all 4,457,400 ways of calling 11 of the 25 groups "east".

| How repertoires are counted | East | West | Difference | p |
| --- | ---: | ---: | ---: | ---: |
| Each repertoire alone, as the paper's count implies | 15 of 42 | 2 of 26 | 0.280 | 0.019 |
| Eastern units linked by shared recordings only, 14 groups | 0.298 | 0.071 | 0.226 | 0.035 |
| **Planned: units with shared history merged, 11 groups against 14 cruises** | **0.227** | **0.071** | **0.156** | **0.084** |

The rule, fixed before the score: "holds" at p ≤ .02, "not established" at p ≥ .10, borderline between. A rough interval for the difference runs from −0.006 to +0.303. The first row was known before the score, since it follows from the published counts. Its p uses the same rule as the other rows: the share of all ways to split the 68 repertoires into 42 and 26 whose difference in shares is at least as large. Fisher's exact test, which orders the splits by their probability, gives 0.010 for the same counts.

The merge of the four units is not blind: the paper reports shared history only for units with unusual days. The plan therefore put the second row beside the third. Both are borderline.

Where the positive repertoires are:

| Eastern group | Repertoires | With a western identity coda |
| --- | ---: | ---: |
| Pylos, Veneti, Zak, Zakpylos, Zante | 14 | 7 |
| Keri | 6 | 3 |
| Chromo | 6 | 2 |
| Kythira | 3 | 1 |
| Casper | 3 | 1 |
| Lakon | 2 | 1 |
| Bestend, Palaio, Antikythira, Falasa, Ippolyti | 8 | 0 |

In the west, 2 of the 14 cruises hold one positive repertoire each (May 2019 and July to August 2013).

**Which step changes what** (added in review, asked by @crimeacs). Shuffling whole groups while every repertoire keeps equal weight leaves the difference at 0.280 and moves p from 0.019 to 0.031 (planned check 8, last row of the checks below). Giving each group one vote then shrinks the difference to 0.156 and moves p to 0.084. So linked repertoires explain the first step and the weighting the second. The first asks whether repertoires differ, the second whether groups do.

## What the eastern count rests on

Two planned checks gave the same answer.

- **Without type 43** (identity types 33 and 41 only for the slow dialect): 5 of 42 eastern repertoires against 2 of 26 western. The group means are equal, 1/14 in both regions, so the difference is 0 and p = 1.
- **Confident labels only** (a coda counts if the model did not flag it as contaminated and gave its type a probability of at least 0.80): the same five repertoires, the same 2 in the west, difference 0.

Type 43 is a four-click coda of about 0.60 s. The paper's Table S2 puts it between the slow type 41 (0.96 s) and type 46 (0.46 s). Type 46 is not an identity type at the paper's main setting, but it is mostly western (290 of 337 codas) and a slow identity type at the loosest setting of Table S3. The plan named it as the type most exposed to the border between classes.

**The rest of this section was described after the score and was not planned.**

The fifteen eastern repertoires are of two kinds:

| | Repertoires | Units | Foreign identity codas |
| --- | ---: | --- | --- |
| Rest on types 33 or 41 | 5 | Zak (2), Zante, Lakon, Pylos with Veneti | 23 of 26, 27 of 44 and 19 of 32 codas of type 41; 6 of 97 and 1 of 92 of type 33 |
| Rest on type 43 alone | 10 | Keri (3), Chromo (2), Pylos (2), Zante, Kythira, Casper | 1 coda in eight repertoires, 2 in two, among 34 to 163 codas |

The first three in the top row are the days the paper already describes, with 59% to 88% of codas of type 41. All five belong to two groups, the Zak group and Lakon. The breakdown by type can also be read from the paper's Table S7, which uses the most probable type and agrees with ours for all 68 repertoires (compared by the independent checker); the flags and probabilities are not in that table.

Of the 12 type 43 codas behind the ten repertoires, 7 are flagged as contaminated, 2 reach a probability of 0.80, and none is both unflagged and above 0.80. Their median length is 0.40 s; 7 are shorter than 0.462 s, the centre of type 46. In the west, type 43 has 868 codas, 2.4% flagged, with a median probability of 0.915 and a median length of 0.61 s. So the eastern codas that carry this label are mostly shorter than the western coda of that name and sit at the edge of its class. That holds for eight of the twelve, which are shorter than 0.53 s, halfway between types 46 and 43. The other four are not: one from Keri, one from Kythira and two from Chromo (repertoires 98, 91 and 89). @siriusfreak found in review that these four are unflagged and miss only the 0.80 bar.

Each half of the confidence rule alone: unflagged codas only gives 9 of 42 against 2 of 26 (p = 0.37 between groups); a probability of at least 0.80 only gives 7 of 42 (p = 0.72). With each repertoire alone, as in the paper's count, 5 of 42 against 2 of 26 has p = 0.70.

In the west, one of the two positive repertoires holds 13 fast identity codas among 221 and the other a single one among 68. Both pass the confidence rule.

The published 15 of 42 is reproduced only when every coda counts under its most probable type, flagged or not.

## What we tried against it

All planned. D is the difference between group means; p is exact.

| Check | East, West positive | D | p |
| --- | --- | ---: | ---: |
| Leave out one group: range over all 25 | | 0.129 to 0.189 | 0.023 to 0.178 |
| Leave out one eastern summer: range over 7 | | 0.109 to 0.243 | 0.020 to 0.196 |
| Without the four slow-clustered eastern repertoires | 12, 2 | 0.106 | 0.185 |
| Only repertoires with at least 25% foreign identity codas | 3, 0 | 0.058 | 0.183 |
| Strictest identity types of the paper's Table S3 (41 against 82) | 3, 0 | 0.058 | 0.183 |
| Identity types at critfact 20 and 25 | 15, 2 | 0.156 | 0.084 |
| Identity types at critfact 5 | 30, 16 | 0.157 | 0.270 |
| Chance of a foreign identity coda among 25 codas drawn | 15, 2 | 0.091 | 0.134 |
| The same among 50, repertoires of at least 50 (22 and 18) | 8, 2 | 0.163 | 0.101 |
| July and August only (19 western repertoires) | 15, 1 | 0.182 | 0.063 |
| Share of codas instead of presence | 15, 2 | 0.038 | 0.078 |
| East grouped by summer, 7 groups | 15, 2 | 0.330 | 0.0014 |
| West grouped by year, 12 groups | 15, 2 | 0.169 | 0.061 |
| West in chains of 7 days or less, 20 groups | 15, 2 | 0.127 | 0.264 |
| West, each repertoire alone, 26 groups | 15, 2 | 0.150 | 0.118 |
| Repertoires weighted equally, groups shuffled | 15, 2 | 0.280 | 0.031 |

Leaving out any one of the six eastern groups that hold a positive repertoire gives p ≥ .10: 0.178 without the Zak group, Keri or Lakon (the largest change, tied) and 0.110 without Chromo, Kythira or Casper. Leaving out either western cruise with a positive gives 0.023. Among the summers, leaving out 2007 changes most (p = 0.196). Without the 2006 summer p is 0.01998; no other removal goes below .02.

The statistic of the last row gave p ≤ .02 in 3.35% of made-up data sets in one world with no difference, above our 3% mark, and found a real difference less often than the planned one. That is why it was a check and not the test.

The answer moves with the grouping. It is strongest when the east is grouped by summer, but a summer mixes different units. It is weakest when the west is cut into short chains. We cannot say which western grouping is right. The range of p over regroupings, 0.0014 to 0.26, is not an even band of uncertainty around 0.084. Its low end comes only from grouping the east by summer, which mixes units. With the planned eastern groups, the western alternatives give 0.061 to 0.26. Across all planned checks other than the two that remove uncertain labels (p = 1), the highest p is 0.270.

## How far the test can be trusted

On made-up data with the real group sizes, run before the score:

- With no difference between regions, p ≤ .02 came up in at most 2.1% of data sets (limit 3%).
- With two linked groups carrying an excess and everything else equal, "holds" came up in 3.5% (limit 10%).
- With a difference of the published size, "holds" came up in 53%, 43% and 33% of data sets when repertoires of one group are weakly, moderately and strongly alike. **The test would miss a real effect of that size in about half to two thirds of cases.**
- The rough interval contained the true value in 91% of data sets, not 95%.

A second program, written from the plan alone with no shared code or lists, agrees with the first on all 291 numbers it recomputes.

## What this does not show

- **Nothing about which dialect is older.** A slow form used when diving and a fast one at the surface, recorded in different proportions, would give the same counts. The paper raises context itself.
- **Not that the regions are alike.** The test is weak, the interval reaches +0.30, and three eastern group-days do consist mostly of slow codas.
- **Not that the ten type 43 cases are errors.** Eastern whales may make codas of intermediate tempo. The released labels do not let us say more than that these codas sit poorly in the class they were given.
- **Nothing about the paper's other arguments for a direction.** It also reports that about a third of the eastern repertoires hold both slow and fast forms, and cites the spread from Gibraltar and the movements of males. We tested none of them.
- **Nothing about the dialect split itself**, which we did not test.

Not checkable with the released table: who marked the clicks and with which program (several observers in the west, one in the east); what the whales were doing; whether western repertoires of different days hold the same whales; whether eastern units other than the four named ones share whales. Eastern unit names are "probable" ([T-845](hellenic-budget.md)). Two western repertoires (3 and 70 in the released numbering) hold recordings 193 km and 113 km apart on one date, so "one group" is doubtful for them; they were kept as released. A third (52) covers two dates, 8 and 9 June 2021, so "one group on one day" is not exact there; the groups do not depend on it.

Table S7 of the supplement lists type use by repertoire. A scouting agent read it before the plan and passed on ranges of shares: 0.7% to 6.2% of slow identity codas in twelve eastern repertoires, 5.9% and 1.5% of fast ones in the two western. Which units those were did not reach the plan's author. The independent checker compared the table with our counts after the score.

Not read: the journal's own page; the branches of open pull requests (titles only, to #2120).

No rule of the plan was changed after the score. A dated note in it now spells out how `UNK` is removed from unit names. What was added afterwards is marked where it stands.

## Next

The count would be settled by something the released table does not hold: the identities of western groups, or the authors' own view on whether flagged codas should count as presence of an identity type. A recount with the model's type probabilities instead of the single most probable type would show how much of the type 43 presence is expected from uncertain labels alone.

Recordings by the Balearic and Hellenic survey teams; catalogue and labels by the authors ([S782M](../../SOURCES.md#s782m-mediterranean-dialects), CC BY-SA 4.0). We publish counts per repertoire and per group with dates and unit names, no source rows and no coordinates.
