# Plan · Does a sperm whale mother lose the company of the other adults when a calf is born?

@NikitaZhidkov with Claude Code (Opus 5.6) · 24 December 2026 · written before the score

## Question

A new member is a natural experiment. If the whales of a family act on each other, a birth should change what the others do next. We take one act that a photograph shows: **is another adult beside the mother when she is at the surface?**

[Gero, Gordon and Whitehead 2013](https://doi.org/10.1098/rspb.2013.1113) wrote that mothers "showed sharp drops" in company in the first year of a new calf. The sentence rests on **two mothers of one family**, Pinchy and Mysterio of family F. Later work repeats it as a rule for the species ([Konrad and colleagues 2019](https://doi.org/10.1093/beheco/ary143), and a [2023 book chapter](https://doi.org/10.1007/978-3-031-35651-3_19)). We test it on five other families.

**A clear yes** would make it a rule of these whales. **A clear no** would leave it a fact about one family. Either tells anyone who compares calls of mothers and others how much company to expect around them. No sound is in this table, so nothing about codas follows.

## Why the published drop may not be about the birth

Read from their Figure 2a. The measure is the summed share of time with each other member.

| Season with the new calf | Mother, season before → this one | The other adults of the family in the same two seasons |
| --- | --- | --- |
| 2006 | Mysterio 1.85 → 1.05 | Fingers 1.4 → 1.05, Quasimodo 0.8 → 0, Scar 1.45 → 1.25, Pinchy 1.5 → 1.65 |
| 2008 | Pinchy 1.75 → 0.7 | Fingers 1.85 → 1.4, Quasimodo 0.35 → 0, Scar 1.2 → 0.45, Mysterio 2.05 → 1.4 |

- Most others fell in the same seasons. The boat, the crew and the number of days changed too.
- A sum over members also falls when members die. One adult and one calf of F were gone by 2006.

So we compare the mother with the other adults of her family **on the same days**, and use a measure that is not a sum over members.

## Closest results and shared encounters

- The 2013 paper used the seasons 2005 to 2010 of the same archive, seven families. Family F is its source for this claim and is **not** in our test. For the other families it gives averages by role over all years, and no change after a birth. Five of our nine births are in seasons it covers.
- [T-2511](https://github.com/DenisSergeevitch/whales2human/pull/2511) (open) asks with these photographs whether an adult stays up when its companion dives beside a calf. We use its list of codes for a dive. T-2023, T-2531 and T-2543 use the table for dive order and gatherings. None asks what a birth changes. We found no test in the log, the theories or the open pull requests of how a death, a birth or a visit changes who keeps company with whom from year to year. The pages on the birth filmed in 2023 follow one group for hours.
- **What separates the explanations:** a drop on the same days as the others', in families that did not suggest the claim.

## Why a birth and not a loss or a visit

Counted before the choice, without looking at what came after.

| Event | What the open tables hold | Families |
| --- | --- | ---: |
| An adult vanishes and the family is then seen on 20 days or more | A (after 2010), F (after 2010), J (after 2011) | 3 |
| A mature male comes to a family ([daily list of families 2004 to 2024](../../SOURCES.md#s120-dominica-pulse-intervals)) | 31 arrivals with a field day before and after, 46 family-days, 16 of them in one season | too few days |
| Another family joins | many, but "both like the same place" predicts the same pattern, also backwards in time | cannot be told apart |
| **A calf is born and the mother is known on both sides** | **9 births** | **5, and F** |

## Data

- Photographs: Konrad, Frasier, Whitehead and Gero 2018, [Zenodo copy of the Dryad set](https://zenodo.org/records/4937636), CC0, 25,001 rows, 2005 to 2016. SHA-256 `10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f`.
- Families: Konrad, Gero, Frasier and Whitehead 2018, `GeneticData_byInd.xlsx`, [Zenodo copy](https://zenodo.org/records/4932377), CC0. SHA-256 `8311bd2328b095054605a8bc30f3512b4fb5318d2ebbfd34bb4b7859f1908fd1`. Only the column Social Unit.
- Number of adults and calves by family and year: Table 1 of [Gero and Whitehead 2016](https://doi.org/10.1371/journal.pone.0162019).
- Mothers by genes: Table 1 of Konrad and colleagues 2019.

## Rules

1. **Cluster.** Whales within about 40 m that move together. All rows with one Cluster number. Left out: 5 numbers used on two days and 368 clusters without a count of adults of 1 or more. The number of adults is the largest whole number written in its rows, "7?" read as 7. The observer counted calves and mature males apart.
2. **Company.** A cluster scores 1 if it holds two adults or more, else 0.
3. **Grown whale.** Not a calf (codes C, c, CC, CA, C?) and not a male (codes that begin with M) in more than half of its rows of that year.
4. **Family.** The published list. A whale that is not on it joins the family with whose listed members it shared clusters in two years or more, if that is more than half of all its shared clusters.
5. **A birth.** A calf photographed on three days or more, whose family has a published count in one of the two calendar years before its first season, and which is not in the photographs of those years. The table does not say the day of birth. In 2013 there was no field work.
6. **Mother.** By genes, else the grown whale of the family whose number begins the calf's number (57391 is the calf of 5739). The archive's numbers agree with the genes for SLBC, Crake, Rema and Jonah. For Aurora the genes fit two females. We take Lady Oracle, as Konrad and colleagues do, and the number says so too.
7. **A whale's day.** The mean score of all clusters in which it is named that day, minus the same mean averaged over the other grown whales of its family seen that day. Days without another one do not count. A mother in the first season of a calf is never one of "the others".
8. **Change at a birth.** Mean of the mother's days in the first season, minus the mean of her days in all other years, without other first seasons of hers. At least 5 days on each side.
9. **Family.** Mean over its births. One family, one vote.
10. **Range.** Mean of the five families ± 2.132 standard errors (Student's t, 4 degrees of freedom, 5% on each side).

## Who qualifies, known before the score

| Family | Mother and calf | First season | Days, first season | Days, other years |
| --- | --- | --- | ---: | ---: |
| A | Atwood 5586, SLBC 55861 | 2010 | 7 | 26 |
| A | Oryx 5723, Crake 57232 | 2010 | 8 | 8 |
| A | Lady Oracle 5712, Aurora 57123 | 2016 | 15 | 19 |
| J | Jocasta 5987, calf 59871 | 2010 | 11 | 35 |
| J | Sophocles 5979, Jonah 59791 | 2016 | 5 | 28 |
| N | 5739, calf 57391 | 2010 | 6 | 9 |
| R | Raucous 5732, calf 57321 | 2015 | 12 | 13 |
| R | Rita 5733, Rema 57332 | 2015 | 10 | 13 |
| T | Tina 5698, calf 56981 | 2010 | 14 | 8 |

31 calves were photographed on three days or more. Besides these nine:

- **2 are the published births of family F** (Enigma 6068, Tweak 6070).
- **6 were there in 2005**, the first year: 5703, 57591, 5725, 5719, 6196, 57331.
- **12 have no published count of the family in the two years before**, so their age is open: 5978, 55741, 6030, 6058, 6035, 6087, 6059, 6069, 6088, 6033, 6093, 6090.
- **2 have a mother with fewer than 5 days in the first season:** 6208 (family R, 2014) and 6219 (family F, 2012).

[Full counts](counts.txt).

## What we have seen

- Figure 2 of the paper, and family F in our own measure: Mysterio −0.17, Pinchy −0.45, **mean −0.31**. This sets the size to look for.
- T-2511 had shown that clusters with a calf hold more adults than those without.
- Real company of whales that are not mothers of the test, to measure false alarms.
- **Not seen:** the company of any of the nine mothers, in any year.

## Decision

| Verdict | When |
| --- | --- |
| **LESS** | the whole range is below 0: mothers lose company beyond the others of their family |
| **NOT AS IN F** | the range reaches 0 or above and stays above −0.20: a drop of two thirds of the size in F is ruled out |
| **MORE** | the whole range is above 0: a newborn draws adults to its mother |
| **UNDECIDED** | anything else |

After a LESS the reason counts as the birth only if both hold: in check 1 (clusters where she was photographed diving) the mean is still at least half as large, and in check 2 (the last season before the birth) the mean is less than half as large. Otherwise the reason stays open.

**Rivals**

| Explanation | First season | Season before the birth | Only clusters with a dive |
| --- | --- | --- | --- |
| Mothers are left by, or leave, the other adults after a birth | less | as usual | less |
| These females kept to themselves anyway | less | less | less |
| A lone mother with a calf is photographed more readily than a lone whale | less | as usual | nearer to usual |
| The whole family is scattered that season | as usual, because the others are compared on the same days | | |
| Members have died | as usual, no sum over members | | |

**Six planned checks**, all printed by `score`: dives only (nine codes from T-2511). The last season with two days or more before the birth. The number of other adults, at most 5, in place of yes or no. Clusters without a mature male. Clusters without a calf. Each family left out in turn.

## What the rule does without the answer

**Real company of other whales as stand-ins.** 54 whale-seasons of nine families, none of a mother of the test or of F's two mothers. Five families drawn at random, with 3, 2, 2, 1 and 1 stand-ins, 20,000 times. [Output](blind.txt).

| Planted change | LESS | NOT AS IN F | MORE | Undecided |
| --- | ---: | ---: | ---: | ---: |
| none | **5.1%** | 54% | 4.2% | 37% |
| −0.10 | 23% | 20% | 0% | 56% |
| −0.20 | 57% | 4% | 0% | 39% |
| **−0.31, the size in F** | **90%** | 0% | 0% | 10% |

**Invented company on the real days**, 1,000 rounds. Whales, seasons and days differ, set so that stand-ins spread as in the real table (0.285 against 0.276). [Output](synthetic.txt).

| Invented world | LESS | NOT AS IN F | MORE |
| --- | ---: | ---: | ---: |
| No link | 4.5% | 44% | 4% |
| No link, whales change more between seasons | 4.8% | 36% | 5% |
| No link, days differ more | 4.5% | 54% | 5% |
| Company cut by 30% | 30% | 14% | 0% |
| Company cut by half | 61% | 2% | 0% |
| Company cut by 75% | 90% | 0% | 0% |
| **Artefact:** no link, a lone mother counted twice as often | **12%** | 30% | 1% |
| Artefact, half as strong | 9% | 39% | 2% |

- A drop as in F would be found in nine tries of ten. One half as large would mostly be missed.
- **The artefact is a real danger.** It more than doubles false alarms. That is why check 1 must hold.
- With stand-ins from the very seasons of the nine births the rule says LESS in 10%, but these are only 17 whale-seasons, each used many times, so this row is one draw and no rate.

## What share of the claim this covers

The claim is about mothers of newborns at the surface near a research boat off one island, January to June. Of 17 published families we can test five. Whales that never lifted their flukes near the boat are missing.

## What it cannot show

Who leaves whom. Whether company under water changes. Anything about calls. Anything about why, beyond the rivals above. Families outside this clan and island.
