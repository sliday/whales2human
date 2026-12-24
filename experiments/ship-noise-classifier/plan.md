# Plan: can a coda tell that a ship is near, or only which stretch of recording it is from?

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · 24 December 2026 · written and pushed before any score on the real codas

A *coda* is a short pattern of clicks that sperm whales make when they are together.

## The claim

[Diamant, Gruber, Gero and Beguš 2026](https://doi.org/10.1016/j.ecoinf.2026.103881) ([S82R](../../SOURCES.md#s82r-recording-identifiers)) marked 1,398 codas of 15 tagged whales as made with ship noise (476) or without it (922). They trained a classifier (a support vector machine) on the click count, the duration and the first four gaps of each coda, and tested it on codas picked at random and kept out of training. Bars read off their Figure 6a: 84% of noise codas and about 92% of quiet codas put in the right class, mean about 88%, where guessing gives 50%. They conclude that "the presence of S-URN can be inferred with high accuracy from vocalizations alone" and that this shows an influence of ships on the codas. They add that picking test codas at random "ensures unbiased results". They also say that the study is observational and proves no cause.

## Two explanations

A coda resembles the codas made a minute before and after it: same whale, same company, same few forms. The noise mark also stays the same for minutes, because it covers five minutes on each side of a coda. In the table two neighbouring codas carry the same mark in 96.7% of cases.

| | Test codas picked at random | Whole stretches of recording kept out | Marks moved along the recording |
| --- | --- | --- | --- |
| **Ships change codas** | high | well above moved marks | clearly lower than with the true marks |
| **The stretch gives it away** | high | no better than moved marks | as high as with the true marks |

*Moved marks* are the test here. Each tag keeps its codas and its series of marks, but the series starts at another place. No ship stands behind the moved marks. If a classifier learns them equally well, its score says nothing about ships.

## Closest results and what is new

- [T-345](../../theories/current/ship-noise-vowel-audit.md) found that codas marked as noise were made about five times deeper, and that the link of noise with the two spectral kinds of coda ("a" and "i") mostly goes when depth is held fixed. It did not look at the classifier.
- [T-591](../../theories/failed/noise-gaps.md) asked whether gaps add to span and recent calling when forecasting the noise mark on held-out dates, in ten bouts with both marks. They did not. It did not rebuild the published score or say where it comes from.
- [T-477](../../theories/current/ship-noise.md) and [#1084](../../theories/current/noise-repeats.md) used the marks for questions about two callers and repeats.
- Search of LOG.md, SOURCES.md, theories, and open and closed PRs on 23 December 2026 found no check of the classifier.

These are the same recordings, so this is a check of a published number and not new evidence about whales.

## Data

- `Results.xlsx`, SHA-256 `eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29`, and `codasp_w_urn.csv`, `7da160c79c1ce76984fddc12e499163bdbf60920612a7372ff4cb4943219f55a`, from [Database-for-ship-noise](https://github.com/Project-CETI/Database-for-ship-noise/tree/3c0fe9dc49c08c315995ae92e4de9045e07f2b82) at `3c0fe9d`.
- The authors' programs, read and not run, from [Analysis-for-ship-noise](https://github.com/Project-CETI/Analysis-for-ship-noise/tree/cc526321b417b67655dcc9a8aa5dda240fbc370f) at `cc52632`: `CreateDataBase.m` (`8f3ec7e4…`) and `PredictVessel2.m` (`bc5b298e…`).
- No licence is stated in either place. Links only, no rows here.

**Already seen.** The paper with its figures, the pages above, and from the table: marks, times, tags, names, dates, counts of missing cells, and the three first rows. No score of any classifier and no comparison of noise with quiet codas was computed.

**A difference between paper and program.** The paper lists six features. The public program feeds ten: the six and four *pulse intervals*. A pulse interval is the echo time inside the whale's head. It follows the size of the animal, so it tells who is calling, and it is not part of the coda pattern the paper describes. We do not know which version made the figures.

## Counts fixed before the score

Printed by `noise_codas.py structure`. Rows of `allcodas` with `Focal` = 1 and `URN` 0 or 1, ordered by date, tag and time from tag start (`TsTo`). Empty and text cells ("Inf", five cells) are set to 0, the file's own mark for missing.

| | Number |
| --- | ---: |
| Codas, noise / quiet | 1,398, 476 / 922 |
| Dates / tag records | 13 / 21 |
| Records with both marks, and their codas | 14, 1,281 (92%) |
| Records with one mark only: 106b, 114a, 114b, 078b, 097a, 115b, 134a | 7, 117 codas |
| Unbroken runs of one mark | 67 |
| Bouts (a new one after more than 60 s without a coda) | 111 |
| Bouts in which the mark changes, and their codas | 11, 261 (19%) |
| Stretches (a new one after more than 300 s) | 87 |
| Codas that seem to be entered on two tags of one date | 109 |

So 1,398 codas hold at most 67 runs of the thing to be explained. No coda is left out of the main row.

## Method

1. **Classifier.** Least-squares support vector machine with a radial kernel, cost 10, gamma 1, each feature scaled to mean 0 and spread 1 over all codas of the row. It is a close relative of the machine in the paper and is solved for the true and all moved marks in one step, which makes 999 draws possible. Settings fixed now, the same for true and moved marks. Score: mean of the share right among noise codas and among quiet codas. 50% is guessing. The main row is repeated with the usual support vector machine and 99 draws.
2. **Random test codas.** Codas dealt at random into ten parts, each part tested once on a classifier trained on the other nine. Two deals, averaged.
3. **Whole stretches kept out.** The same with all codas of a stretch in one part. A training coda that is the twin of a test coda (other tag of the same date, same click count, first four gaps within 2 ms) is dropped for that part.
4. **Moved marks.** In each tag record, bout *j* takes the marks of bout *j + k*, going round at the end, with one random *k* per record, 0 included. If the noise starts or stops inside a bout, that point moves as a share of the codas. 999 draws. The chance level is the median. *p* = (1 + draws at least as high as the true score) / 1,000.

The stretch score is also compared with moved marks and not with 50%. When a stretch is kept out, the rest of its record leans to the other mark, and that alone can push the score under 50.

## Rule

*Excess* is a score minus 50. The main row is all codas, six features, sound-based marks.

- **YES, the score shows more than the stretch:** p ≤ .05 with random test codas and also with stretches kept out.
- **NO, the score does not show an effect of ships:** p > .05 in both, and moved marks reach at least two thirds of the true excess with random test codas.
- **UNDECIDED:** anything else.

NO would not mean that ships leave codas unchanged. YES would not mean that whales react to ships: noise goes with depth (T-345), and forms of coda go with depth, so a third thing could drive both.

**Reproduction.** With the published recipe (10% kept out, usual support vector machine, cost 1, 10 or 100 and gamma 0.1, 0.3, 1 or 3 tuned inside the rest by fourfold trials, 10 random splits) we call the number reproduced if our mean is within 5 points of 88.

## Planned further rows

All are printed whatever they show. They do not change the verdict.

| Row | Why |
| --- | --- |
| Ten features of the program | What the public code does |
| Four pulse intervals only | A whale cannot change its head size for a ship. A high score here can only mean that the classifier reads who is calling |
| Marks from sound or ship positions | The case the paper scores best. `AIS_Data` = 1 counts as a ship, as in the program |
| Codas of the form 1+1+3 only | Takes away the choice of form, which goes with depth |
| ATWOOD alone, FORK alone | The two whales the paper scores alone |
| Marks taken from the bout 2 or 1 places before, and 1 or 2 places after | A mirror in time. A ship that has not come yet should not be heard in a coda |
| Duration, share of a-codas (all, and 1+1+3), share with more than one mismatched click | The paper's other results. Noise minus quiet inside each record against the same moved marks, two-sided |

The paper's rise of the score with loudness cannot be tested. Those levels come from the sound files, which are not released.

## Tests of the method on made-up whales

Real times, tags and marks, invented codas. Dates have habits. In the hardest case a bout keeps to one or two forms and has its own fine timing that drifts from bout to bout. No whale reacts to anything unless a reaction is planted: each noise coda is then swapped for one fixed form, 5% faster, with the chance given. 199 draws of moved marks per data set, five parts, one deal. Two earlier versions were dropped on made-up data alone: moving whole runs of one mark, which gave too few bouts with a change, and the usual support vector machine for every draw, which was too slow.

| Planted | Data sets | YES | NO | Undecided | Score, random test codas: true / moved | Score, stretches kept out: true / moved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| No reaction, codas follow the habits of the date only | 400 | 3 | 203 | 194 | 50.8 / 50.4 | 49.5 / 49.8 |
| No reaction, bouts have weak habits | 400 | 10 | 357 | 33 | 60.6 / 59.5 | 49.0 / 49.8 |
| No reaction, strong habits of a bout | 400 | 4 | 367 | 29 | 76.4 / 75.4 | 50.0 / 50.3 |
| 15% of noise codas changed, strong habits | 200 | 23 | 137 | 40 | 76.7 / 73.3 | 53.6 / 50.2 |
| 30% of noise codas changed, strong habits | 200 | 87 | 56 | 57 | 78.3 / 72.3 | 59.3 / 50.6 |
| 50% of noise codas changed, strong habits | 200 | 189 | 4 | 7 | 80.8 / 70.9 | 67.5 / 50.8 |
| 70% of noise codas changed, strong habits | 200 | 200 | 0 | 0 | 85.5 / 70.7 | 76.6 / 51.1 |

- **False alarms.** Without any reaction the rule says YES in 0.8%, 2.5% and 1.0% of data sets. Each of its two parts alone passes in at most 7.5%.
- **The planted artefact** is the row "no reaction, strong habits of a bout". Its codas are classified at about 76% although no whale reacts. Judged against 50%, all 400 data sets would look like an effect of ships.
- **Power.** A reaction in half of the noise codas is found in 95% of data sets, in 30% of them in 44%, in 15% of them in 12%. **A NO is weak evidence against a small reaction:** with 30% of noise codas changed the rule still says NO in 28% of data sets.
- A real confusion this test cannot see: if noise comes when whales are deep and deep whales use other forms, the rule says YES without any reaction to ships.

## What it cannot show

- Whether any whale heard a ship or reacted to it.
- A small reaction. See the table for the size this test can find.
- Anything about ship noise and codas off other islands. All codas are from Dominica, 2014 to 2016.
- Whether the marks themselves are right.
