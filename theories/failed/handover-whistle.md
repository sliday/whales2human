# T-2653 · Some forms of a dolphin's name whistle hand over the turn

**We found no sign of it.** A 2024 preprint on five bottlenose dolphins says that certain variants of their whistles are used for turn-taking. We compared variants, here called forms, of the *same name in the same recording*. After the forms that should hand over, another name came within 6 s no more often than after the others: **+0.2 points (−3.2 to +3.7)** on 72 days.

**The forms are not meaningless, though.** They differ in how often the *same* name is whistled again: +5.8 points (+1.1 to +10.4), a look chosen after the score. Where one's own name is not repeated, the next whistle is more often another name, and that can move the paper's number without anybody being given the turn. The authors themselves describe such forms as single whistles instead of long rows of one name.

**What this leaves open.** A handover of about 6 points, shared by all names, could still be hidden. If only the three dolphins the preprint points to hand over, our main test could miss 12 points or more. We did not test two tunes that are *not* names, which the preprint compares to the word "over" on the radio.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2653](https://github.com/DenisSergeevitch/whales2human/pull/2653) · 24 December 2026 · [plan, public before the score](../../experiments/handover-whistle/plan.md) · [output](../../experiments/handover-whistle/output.txt) · [checks after the score](../../experiments/handover-whistle/after.txt) · [reviewer's recount](../../experiments/handover-whistle/review_check.txt) · [commands](../../experiments/README.md#t-2653-handover-whistle)

## The claim

Bottlenose dolphins have signature whistles, a tune of their own that works like a name. [Mustun and others (2024)](https://doi.org/10.1101/2024.10.15.618471) ([S2653M](../../SOURCES.md#s2653m-dolphin-whistle-variants)) recorded the dolphins of the Dolphin Reef in Eilat with one hydrophone. A program sorted the whistles by name and each name into several forms, small variations of the tune. The abstract says that of these forms "certain were used for turn-taking between the main whistle categories". A main category is a name, or a tune that is no name.

**Their number.** For each form: how often does the next whistle, within 5.94 s, belong to another category (figure 6b)? Some forms of Yosefa, Nikita and Nana lie above one half.

**What the authors say about them:**

- For Nana, Nikita and Yosefa: "these dolphins generate more individual whistles followed by the SW of another individual, rather than long sequences composed of the same SW main category". (SW is a signature whistle.)
- Some of these forms may be a dolphin's name whistled by *another* dolphin, for example Nikita's by Luna.
- "Similar to the word 'over' in radio communications" is said of NSW_3 and NSW_6, two tunes that are **not** names.

Our [plan](../../experiments/handover-whistle/plan.md) got the last point wrong. It says that the text compares forms of a name to "over". The plan stays as it was published. Our test compares forms inside one name, so it cannot speak about a whole tune. The release has only 45 whistles called NSW_3 and none called NSW_6.

We chose the claim because it is close to this project's goal: a particular sound that tells what another animal does next.

**The ordinary explanation.** If a name is rarely called, the next whistle is nearly always another name, whatever its form. The preprint has a chance model, which deals the forms anew over a whole recording, but it describes it for single steps from one form to another. We found no chance test for the turn-taking shares.

## Result

[OpenWhistle](https://huggingface.co/datasets/dolphinteam/OpenWhistle-Classification-Finetuning) ([S2653O](../../SOURCES.md#s2653o-openwhistle)), the later release by the same team: 8,354 whistles, 261 recordings, 72 days, 90 forms. A form gets its score on all other days and is tried on the day itself. "Effect" is the difference between forms with a score above zero and the other forms of the same name in the same recording.

| Planned test | Whistles | Effect, points | p | p without the day / the name that carries most |
| --- | ---: | ---: | ---: | ---: |
| A. The next whistle has another name (the paper's measure) | 5,049 | +3.8 (−0.6 to +8.3) | .0006 | .001 / **.090** (Luna) |
| **B. Another name starts within 5.94 s after the whistle** | 7,684 | **+0.2 (−3.2 to +3.7)** | .53 | .63 / .87 |
| M. B minus the same count before the whistle | 7,684 | −0.1 (−3.5 to +3.4) | .76 | .84 / .92 |

By the rule fixed in the plan the verdict is **"not beyond the name"**. It needs both A and B to fail. A fails only because it leans on Luna's whistles.

**A's small p depends partly on whistles that overlap.** In 1,038 of the 5,049 cases (21%) the "next" whistle starts before the first one has ended, mostly with the same name (819). That is no turn handed over. These rows were chosen after the score:

| Measure A, counting only | Whistles | Effect, points | p | p without Luna |
| --- | ---: | ---: | ---: | ---: |
| next whistles that start after the end | 4,011 | +3.4 (−1.5 to +8.4) | .048 | .55 |
| next whistles that start 0.5 s or more after it | 2,841 | +2.6 (−3.8 to +9.0) | .20 | .55 |
| whistles that no other name touches | 4,508 | +3.9 | .021 | .30 without Nikita |

**Only Yosefa, Nikita and Nana,** the three living dolphins with some forms above one half in the preprint. (Dana and Shy, the dead mothers, are high too. The authors think that others weave those names into their own rows.) Also after the score:

| | Whistles | Effect, points | p |
| --- | ---: | ---: | ---: |
| A | 1,040 | +1.0 (−10.7 to +12.7) | .037, without Nikita .44 |
| **B** | 1,761 | **−8.4 (−15.7 to −1.1)** | .84 |

This matters because the three make up only 23% of the whistles in B, and Neo and Luna 64%. B leans the opposite way here: another name follows the "handover" forms *less* often. That supports "no sign", but it is one look among many. A says almost nothing in these three, its range is too wide.

**About the ranges.** They are not the planned ones. The planned way, leaving out one day at a time, gives +0.7 to +6.9 for A and −1.9 to +2.3 for B. A check after the score showed that it is too narrow: with nothing to find it misses zero in 27% of made-up sets instead of 5%. The tables use the spread of the effect in made-up sets with nothing to find, for A and B about 1.8 times as wide. The verdict is the same with either. The p-values come from the finer scores and not from the two groups of forms, so A can have a small p and a range that touches zero.

**The published picture.** Forms with 10 or more whistles whose next whistle has another name in more than half of the cases:

| Name | All its whistles | Forms above one half | The same with forms borrowed from other moments |
| --- | ---: | ---: | ---: |
| Neo | 0.19 | 0 of 15 | 0.0 |
| Luna | 0.16 | 1 of 14 | 0.0 |
| Yosefa | 0.65 | 8 of 8 | 7.2 |
| Nikita | 0.40 | 5 of 15 | 2.1 |
| Nana | 0.40 | 3 of 9 | 1.3 |

We rebuild the picture, not each bar, since the forms were sorted again for the release. "Borrowed" means that each name keeps its times and takes its row of forms from another moment, so a form can mean nothing. Even then the published pattern appears in 75% of 1,000 sets. The real data miss our strict version of it by one form of Luna at 0.56, where we allowed 0.55. The paper's figure also has one of hers just above one half. The real forms do differ more within a name than borrowed ones, 0.51 against 0.34 between highest and lowest, which only 0.1% of the sets reach.

## What the forms may tell

All chosen after the score.

| Look | Effect, points | p |
| --- | ---: | ---: |
| The same name comes again within 5.94 s | **+5.8 (+1.1 to +10.4)** | < .0001, without Luna .0003 |
| The same, counting only starts after 0.5 s | +5.3 (+0.6 to +9.9) | .0001, without Luna .015 |
| Mirror of A: the whistle *before* has another name | +4.5 (+0.2 to +8.8) | .0003, without Luna .045 |
| A minus its mirror | +0.3 (−5.2 to +5.8) | .38 |

**One possible reading is rows of repeats:** some forms sit in long rows of one name and others stand alone. This is close to what the authors write about Nana, Nikita and Yosefa. The clearest single case is Luna's commonest form, 1,464 whistles: her name follows it 9 points more often than her other forms, and another name follows about equally often. Pieces of one long whistle listed as separate whistles could make such rows too.

**Forward or backward?** A sign for "over" should work forward in time. We could not see a difference between forward and backward, but the test is too coarse to rule one out: its range is wider than the effect it should explain.

## Would we have seen a handover?

Made-up animals with every real time and name, and forms that mean nothing until we build something in:

| Built into all names | The rule says "hands over" |
| --- | ---: |
| nothing | 0.0% (any yes at all: 3.9%) |
| handing over, +9 points in A | 74% |
| handing over, +14 points | 97% |
| a form that ends one's own row | up to 1.8% |
| a form used in busy moments | up to 2.8% |

Differences between forms in the paper's figure reach 20 points and more, read by eye. After the score we asked how large a true effect could hide behind a B as low as ours:

| Handover built into | True effect on B | B as low as ours in |
| --- | ---: | ---: |
| all names | 4.5 points | 14% of sets |
| all names | 7.7 | 1.3% |
| only Yosefa, Nikita and Nana | 12 | 16% |
| only Yosefa, Nikita and Nana | 20 | 4% |

So the limit is about 6 points if every name shares the handover, and nearly 20 if only the three do. The test on the three alone is sharper: B there is as low as ours in 0.5% of sets with 6 points built in. The upper end of B in the first table, +3.7, is on the scale of our test, which reports less than the true size.

## Attempts to break it

- **Leaving out touching sounds matters.** B leaves out 642 whistles with another name closer than 0.25 s, since one sound cut in two would look like an answer. With them B is +2.0 points (−1.6 to +5.6), p = .003, but p = .40 without Luna, and after minus before gives p = .26. A very fast or overlapping reply would sit exactly there, and we cannot tell it from a sorting fault.
- **Other windows.** 2, 3, 10 and 15 s: effects from −1.3 to +2.2 points, p from .13 to .39.
- **Luna alone** has B at +3.9 points, p = .018, one of eight names tried. A lead at most.
- **No single form** passes a limit for 79 forms in B.
- **Second program.** Plain Python with its own loops, and borrowed forms as the chance level instead of flipped days. It gives the same counts and effects, with p = .001 for A, .47 for B and .73 for M ([output](../../experiments/handover-whistle/check.txt)). It was written by the same agent.

## Limits

- **A name is not a caller.** The authors know the caller of 402 whistles, and Neo made his own name in only 53.5% of his. "Another name" can be the same dolphin, and "the same name" can be two.
- One hydrophone and one group of five. Days are independent, dolphins are not.
- **The release may not hold everything.** The preprint reports 224 hours on 115 days and 8,566 whistles. The release has 72 days and 8,354 whistles. We do not know the reason.
- We did not listen to the sound or check the sorting. The table named in the preprint could not be reached, so the original 86 forms were not tested.
- Not touched: the tunes compared to "over", hubs, bridges, communities, whistles of dead mothers, and that forms exist at all. Whether the dolphins answer each other is open too. Their names come together far more often than if nobody heard anybody, which may be an exchange or only company.
- The authors were not asked.

## What follows for sperm whales

The trap is the same. If one type of coda is often followed by another whale, the type may be rare, or end the caller's own series, or belong to crowded minutes. A fair test compares types inside one caller and one recording, asks whether another whale *starts*, and not only who is next, and looks backwards as well. [T-1832](type-change-turn.md) asked a related question of sperm whales, whether a change of coda type is a turn point, and did not show it either. The result itself does not carry over. Sperm whale codas are mostly shared by a group and not personal names, and nothing here says whether a whale hands over its turn.

**What would settle it for dolphins:** the same whistles with a known caller, from tags or several hydrophones.

## How it was checked

One agent did the study. A second agent of the same model wrote its own program from the plan ([program](../../experiments/handover-whistle/review_check.py)) and got the same counts and effects: +3.8, +0.2 and −0.1. A fresh download then gave the same table, byte for byte, and all programs run again gave the committed outputs. No person has checked it.

*Corrected 24 December 2026, after that review and before the PR was marked ready. No number of the planned tests changed, and the verdict is the same. The first version*

- *said that the preprint compares forms of a name to "over", which it says of two other tunes, and did not credit the authors for the reading with single whistles and long rows*
- *called A "far from chance" and the verdict "too blunt" for it, without saying that 21% of the next whistles overlap the first*
- *said that a handover of "about 5 points" could be hidden, which is too low and holds only if all names share it*
- *said that the pattern "looks the same backwards in time", which the test is too coarse to show.*

## Credit

- **The claim:** Faadil Mustun, Chiara Semenzin, Dean Rance, Emiliano Marachlian, Zohria-Lys Guillerm, Agathe Mancini, Inès Bouaziz, Elisabeth Fleck, Nadav Shashar, Gonzalo G. de Polavieja and Germán Sumbre (2024), [Whistle variability and social acoustic interactions in bottlenose dolphins](https://doi.org/10.1101/2024.10.15.618471), bioRxiv.
- **The data:** Faadil Mustun, Chiara Semenzin, Roberto Dessi, Pablo Robin Guerrero, Pierre Orhan, Alexis Emanuelli, Emanuele Rossi, Yair Lakretz, Gonzalo de Polavieja and German Sumbre (2026), [OpenWhistle](https://arxiv.org/abs/2609.34839), CC BY 4.0. We used times, names and forms, and publish only counts.
