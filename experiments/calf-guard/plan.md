# Plan · When its companion dives, does a sperm whale stay up if a calf is beside them?

@NikitaZhidkov with Claude Code (Opus 5.6) · 24 December 2026 · written before the score

## Question

Sperm whale mothers hunt far below the surface. Young calves cannot follow. The textbook answer is babysitting: adults of a family dive in turns, so that one of them stays up with the calf. If so, one whale's dive depends on what its companion has just done. We test this on single dives of named whales off Dominica.

**A clear yes** would show, whale by whale, that one adult holds back because another has left. **A clear no** would mean that babysitting cannot be seen where it should be plainest, in a pair of adults with a calf between them.

## What is known

- [Whitehead 1996](https://doi.org/10.1007/s002650050238) is the source of the claim. Off the Galápagos the longest gap between two dives in an hour was 2.5 minutes shorter in groups with calves (P = .028). It treats 342 hours as independent, though many came from the same day and group. It says nothing about which whale waited for which. It also saw calves alone in 31% of sightings.
- [Gero and colleagues 2009](https://doi.org/10.1093/beheco/arp068) and [2014](https://doi.org/10.1111/mms.12086) describe who escorts whose calf, off Dominica too. We found no test of dives by named whales with and without a calf. Our search was short.
- In this project [T-2023](../../theories/current/dive-order.md) used the same photographs to ask who dives first. It did not use the calves. [T-1326](../../theories/failed/companion-wait.md) and [T-1540](../../theories/failed/dive-in-turns.md) asked on tags whether whales take turns at the surface, without looking at calves. The log and the open pull requests hold no test of babysitting.
- **Closest result and shared encounters:** T-2023, the same field days. What separates us is the calf column, which that study left aside.

## Data

- Photographs: Konrad, Frasier, Whitehead and Gero 2018, 25,001 rows, 2005 to 2016, [Zenodo copy of the Dryad set](https://zenodo.org/records/4937636), CC0, SHA-256 `10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f`.
- Families: Konrad, Gero, Frasier and Whitehead 2018, `GeneticData_byInd.xlsx`, [Zenodo copy](https://zenodo.org/records/4932377), CC0, SHA-256 `8311bd2328b095054605a8bc30f3512b4fb5318d2ebbfd34bb4b7859f1908fd1`. New to this project. We use the column Social Unit only.

A sperm whale lifts its tail (its flukes) when it leaves for depth, so a fluke photograph is the time of a dive. T-2023 checked this against tags: 49 of 58 photographs fell within 10 s of a dive.

## Rules

1. **Cluster.** The rows with one Cluster number: whales side by side at the surface. The table gives the number of adults, calves and mature males in it.
2. **Dive.** A row with Part `F`, Class `A` or `AA` and a whale number. The first such row of a whale in the cluster counts. The earliest is the first dive, and that whale is the first diver. At equal times the lower whale number, compared as text, is called first.
3. **Left out:** a cluster number used on two days, any mature male or an empty or odd entry for males, a number of adults or calves that is not one plain number in all rows, and clusters with 0 calves but a row of Class C, CC, CA or `C?`. Checked in this order.
4. **Main set.** Clusters with two or three adults and at least one dive. Larger ones are not used in the main row, because they almost never leave all at once (2 of 51).
5. **Calf beside them:** Calves is 1 or more.
6. **Outcome:** as many different adults as the cluster has dived within 60 s of the first dive, the first included. Then nobody stayed.
7. **Comparison.** Least squares: outcome on calf, with means taken out for number of adults, year and family of the first diver (`?` if it has none). Family is taken from the first diver alone. If it were taken from every whale photographed, it would give away whether a second one dived.
8. **Calf elsewhere that day:** no calf here, but the first diver was photographed on the same day in another cluster with at least one calf in some row.
9. **Error** by day: all clusters of a day are added before squaring, times k/(k−1) for k days. 95% range = estimate ± 1.96 errors.

The four rows of the score: the main row. The same adults, calf here against calf elsewhere. Calf elsewhere against no calf that day for this adult. And in clusters of three or more, whether at least a second adult dives within 60 s, four or more counted as one group. All use rule 7.

## Counts, known before the score

| | No calf | Calf beside them |
| --- | ---: | ---: |
| Two adults | 347 | 57 |
| Three adults | 59 | 20 |
| **Main set** | **406 on 200 days** | **77 on 50 days** |
| Four or more | 21 | 30 |
| One adult (cannot be tested, left calf alone) | 1,625 | 104 |

2,358 clusters hold a dive of a named adult. Left out: 4 on two days, 46 for males, 22 for adults, 14 for calves, 4 for a calf photographed but not counted, 5 with no adult counted.

**How much of the claim this covers.** It covers the moments when two or three adults are together with a calf and one dives. The 104 dives of a lone adult next to a calf are outside the test, but they already show that calves are left alone at times.

**What we have seen.** All cases together, with calves not told apart: everybody is gone within 60 s in 66.3% of 404 pairs and 34.2% of 79 threes, mostly within 10 s. Second dives after 60 s are rare. While looking for a second sign of staying we also saw that some other adult was photographed 1 to 20 minutes later in 32 of 77 cases with a calf and 117 of 406 without. That does not tell who dived, but it leans towards yes. We have not split the outcome by calf.

## Rivals, and what tells them apart

| Explanation | Calf beside them | Same adult, calf elsewhere that day | Second of three or more |
| --- | --- | --- | --- |
| The last adult holds back for the calf | fewer leave together | as usual | leaves as usual |
| Adults that keep calves are less in step anyway | fewer | **fewer too** | fewer |
| The second dive is missed more often near calves | fewer | as usual | **fewer** |
| No babysitting in pairs | as usual | as usual | as usual |

The third rival is the hardest. Part of the answer is a planned check without the clusters in which the calf or nursing was photographed, because a busy photographer would have left such rows.

## Decision

On the main row, difference in the share of clusters that all adults leave, calf minus no calf:

- **YES:** the whole 95% range is below 0.
- **NO:** the range reaches over 0 and stays above −0.19. That rules out that one group in three holds back.
- **OPPOSITE:** the whole range is above 0.
- **UNDECIDED:** anything else.

**After a YES** the reason counts as babysitting only if (a) the same adults with the calf elsewhere do not fall as well (their range is not wholly below 0), and (b) calf beside them against calf elsewhere, same adults, is wholly below 0. Otherwise the reason stays open. In no case do we claim more than "a second dive was photographed less often" unless the check for missed photographs also holds.

## What the rule does on made-up dives

Real clusters, days, families and years, invented outcomes, 1,000 rounds each. Families differ (spread 0.5 on the log-odds scale), years 0.3, days 0.6.

| Made-up world | YES | NO | Undecided | Opposite | Calf elsewhere falls | Here below elsewhere |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| No link | **2.6%** | **82.0%** | 11.7% | 3.7% | 2.9% | 3.7% |
| No link, families with calves dive together less | 3.5% | 82.2% | 11.5% | 2.8% | 3.8% | 4.1% |
| One in seven holds back | 28.9% | 40.7% | 30.3% | 0.1% | 3.6% | 23.7% |
| One in four | 61.0% | 12.0% | 27.0% | 0% | 3.8% | 49.0% |
| **One in three** | **82.5%** | 3.9% | 13.6% | 0% | 3.0% | 67.9% |
| One in two | 98.9% | 0.1% | 1.0% | 0% | 2.7% | 95.6% |
| Planted artefact: adults that keep calves always leave together 25% less | 34.2% | 32.7% | 32.9% | 0.2% | **75.5%** | 4.1% |
| Planted artefact: 10% more second dives missed near calves | 17.4% | 53.4% | 28.5% | 0.7% | 3.1% | 14.8% |
| Planted artefact: 25% more missed | **65.0%** | 10.4% | 24.6% | 0% | 3.4% | 52.3% |

An earlier version adjusted for number of adults and year only. It gave 10.9% false yes when families with calves dive together less, so family was added. The last two rows are the weak spot: the test cannot tell many missed photographs from holding back.

## Planned side checks

All are reported: pairs and threes apart, windows of 30, 120 and 300 s, without clusters where the calf or nursing was photographed (Part contains NN or FC), without calves that dived too, without 2015 (two cameras with clocks 150 s apart, see T-2023), without each family in turn. **Mirror in time:** adults seen with a calf only earlier, or only later, that day.

## What it cannot show

Whether the second whale knows that the first has left, or hears it. Which adult is the mother. How long anybody stays. Calves of all ages are one class in the table, and older calves need less company. It is one place, usually one boat, and eight known families with a calf case, besides whales without a family name.

## Replay

    python3 -I experiments/calf-guard/calf_guard.py PHOTOS.xlsx GENETICS.xlsx --design
    python3 -I experiments/calf-guard/calf_guard.py PHOTOS.xlsx GENETICS.xlsx --simulate
    python3 -I experiments/calf-guard/calf_guard.py PHOTOS.xlsx GENETICS.xlsx --score

## Notes added after the score, 24 December 2026

The plan above is unchanged. A review of the finished study found two faults in it.

- **"The same adults" in the second row of the score is wrong.** Rule 8 sets all cases with a calf against the cases without one whose first diver was with a calf elsewhere that day. The first divers of the two sides are mostly different whales. So the row does not compare a whale with itself, and it cannot do what "After a YES" asks of it. [check.py](check.py), part 2a, adds a comparison that does.
- **Rule 2 counts code `F` only.** We had seen `NNF` and `ESCF` rows of adults before the score and did not check what they were. They are dives too. The [result page](../../theories/failed/calf-guard.md) withdraws the verdict for this reason.
