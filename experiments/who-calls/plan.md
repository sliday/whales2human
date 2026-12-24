# Plan · Does it matter to a dolphin who is calling?

Written on 24 December 2026, before any reaction was scored. @NikitaZhidkov with Claude (Opus 5.6).

## Question

The project hopes that a sperm whale's coda tells a listener who calls. No open table of coda playbacks to sperm whales was found. In a playback people choose the call, so a different answer is caused by the sound. The best open table we found is about wild male bottlenose dolphins: [King, Connor, Krützen and Allen (2021)](https://doi.org/10.1038/s41467-021-22668-1), "Cooperation-based concept formation in male bottlenose dolphins".

Each male has a personal whistle. The authors played such whistles to males who knew the caller. The caller was either a **team mate** (same "second-order alliance", males who fight side by side) or an **other ally** (a friendly team, "third-order alliance"). Males reacted for longer and came closer to a team mate's whistle.

**We ask: is the longer reaction due to who the caller is to this listener, and how large is it?**

Closest result here: none. No page, log row or open PR uses this experiment. T-2537 uses another King study, trained dolphins that press buttons, where nobody chose the calls. We share no recordings with other work here.

## Rivals, and what separates them

| Rival | What it predicts | How we separate it |
| --- | --- | --- |
| Some whistles are more exciting to everybody (longer, clearer, louder) | The same whistle works equally on team mates and on others | Each whistle is its own control (G1) |
| A few keen listeners were counted many times | No steady difference inside a listener | Each listener group is its own control and counts once (G2) |
| Getting used to the sound. The second playback of a day was an other ally in 10 of 13 cases | No difference in first playbacks | First playback of the day only (G3) |
| A male with a female does not leave her. 6 such trials for other allies, 3 for team mates | No difference without females | Planned check, reported beside the verdict |
| Time spent together, not the team | The same, except where an other ally is as close a companion as a team mate | **Cannot be separated, see below** |

The authors' model has a random starting level for each subject and each caller, and a term for order. It has no allowance for listeners who differ in how they treat team mates. The authors did not show the comparison inside each whistle or for first playbacks alone.

## Data

`41467_2021_22668_MOESM4_ESM.xlsx`, "Source data" of the article, CC BY 4.0, downloaded on 24 December 2026.
SHA-256 `f5f1451094315f0519454965832c8535d3676bf40f776fcb998fbc7641a0fb85`. The file stays outside the repository. The videos (60 GB, Dryad `10.5061/dryad.rbnzs7hb4`) are not used.

40 playbacks, 20 of each kind, 13 callers, 14 listening males in 3 teams.

- **Kind:** column "PB Type", `second` = team mate, `third` = other ally.
- **Reaction in seconds:** column "Response Duration (sec.)". From the first visible reaction until the animal goes back to what it did before. The authors scored this from video. `NA` is missing.
- **Listener group:** males who were ever tested together, except in one trial, are one group and count once. KS-1 = CEB, PAS, PON. KS-2 = DEE, MOG, DNG. PD = FRE, RID, BIG, NAT, WAB. SMO, COO and URC are one male each. Trial PB2 played to SMO, COO and URC together. The table does not say who reacted, so PB2 is left out of G2 only.
- **First playback of the day:** column "Playback order on a given day" = 1.
- **Female present:** the word "female" in the column "Number of focal males".

| Listener group | Team mate | Other ally |
| --- | ---: | ---: |
| KS-1 | 6 | 4 |
| KS-2 | 3 | 2 |
| PD | 5 | 6 |
| SMO | 2 | 3 |
| COO | 2 | 2 |
| URC | 2 | 2 |

Ten callers were played both to team mates and to other allies: BIG, CEB, COO, DNG, MOG, NAT, PON, RID, SMO, URC. DEE and WAB were played only to team mates, PAS only to other allies. These three do not enter G1 and G3.
Seconds are missing for PB23, PB24 (team mate) and PB25 (other ally). BIG then drops out of G1, so G1 has 9 callers. G3 has 7: COO, MOG, NAT, PON, RID, SMO, URC.

## What we had already seen

The article with its tables: 20 of 20 against 15 of 20 reacted, 18 of 20 against 12 of 20 turned to the source, model effect +60.3 s (SE 13.4) and +20.5 m (SE 6.3), and that playback order had a positive term. While opening the file we saw the whole first row (PB1, team mate: reaction after 1 s, for 60 s, 40 m, turned). We counted missing cells by kind. We have not seen the other reactions, and we have not read the free-text notes.

## Test

One number per trial: seconds of reaction.

- **G1, same whistle.** For each caller: mean seconds when played to team mates minus mean seconds when played to other allies. Average over callers.
- **G2, same listener.** For each listener group: mean seconds for team mates minus mean for other allies. Average over groups.
- **G3, first of the day.** G1 again with first playbacks only.

Chance for each: flip the sign of each difference in all possible ways (512, 64 and 128 ways). p is the share of ways with a mean at least as large as the real one.

The published model corresponds to a plain difference of 32.9 s: its effect of 60.3 s, plus its terms for bond, joint herding and order times the difference in their averages between the two kinds of trial. Half of it is 16.5 s.

**Decision**

- **YES, who calls matters:** G1, G2 and G3 are each positive with p ≤ .05.
- **NO, not at the published size:** not YES, and the upper ends of the 90% ranges (Student's t over callers, over groups) are both under 16.5 s.
- **UNDECIDED:** anything else.

First we repeat the published numbers. We fit the same kind of model (REML; subject = column "PBTarget") and expect +60.3 s and +20.5 m.

**Reported beside the verdict, without changing it:** the same for metres of approach, for turning to the source and for any reaction, as the effect size in plain units with 95% ranges. Checks in seconds: missing values filled against the claim (lowest team mate value for a team mate, highest other-ally value for an other ally); trials without females; trials with one male; each listener group and each caller left out; the 3 × 3 table of teams; days with two different playbacks, by which came first. If a check turns the difference around or to less than half, the page says so next to the verdict.

## Made-up trials

Invented reactions on the real design, 2,000 per world, [output](synthetic.txt). A trial has a base of 18 s, a habit of its listener and of its whistle (spread 8 s each) and noise (spread 22 s), never below 0. The total spread is that of the published model, about 25 s.

| World | YES | NO |
| --- | ---: | ---: |
| Nothing but habits | 1% | 48% |
| Some whistles exciting to everybody | 0% | 38% |
| Each listener group likes or dislikes team mates by chance | 2% | 28% |
| Second playback of a day halved | 1% | 17% |
| Second playback of a day nearly ignored | 1% | 5% |
| Males with a female react half as much | 2% | 23% |
| **Effect of the published size** | **71%** | 0% |
| The same, groups differ in it | 66% | 0% |
| Half the published size | 17% | 2% |
| Only time spent together matters | 54% | 0% |

G1 alone would say yes in 12 to 21% of worlds with getting used to the sound. That is why G3 is needed.

## What it cannot show

- **Team or time together.** Of 400 pairs of a team-mate trial and an other-ally trial, only 4 have an other ally who was at least as close a companion. They rest on two trials, PB6 and PB8, both with a female present. A rule "react to males you spend more than about 14% of your time with" fits the design as well as "react to your team". The test says YES in such a world too. A YES is about who the caller is to the listener, not about teams.
- **A name or a voice.** The whistles were real recordings.
- **Blind scoring.** The table holds the scores of the observer who is not described as blind. A second, blind observer agreed closely (0.976), but these scores are not in the table.
- **Any call at all.** There was no silent trial, no stranger and no check of how often males turn without a sound. Reactions to other allies are not a zero level.
- **Events before the sound.** The table has no scores for the minute before, so we cannot run the test backwards in time.
- **Loudness and distance.** Played at one level from about 100 to 150 m. The distance of each trial is not in a column.
- **Sperm whales.** This is another species. It gives a size to compare with and no more.
- Three teams from one bay are few. The dates are not in the table.

## Commands

```sh
python3 -I experiments/who-calls/score.py synthetic "$D/41467_2021_22668_MOESM4_ESM.xlsx"
python3 -I experiments/who-calls/score.py score "$D/41467_2021_22668_MOESM4_ESM.xlsx"
```
