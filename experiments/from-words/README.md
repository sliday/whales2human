# T-1449 · Can the four launch findings be rebuilt from their descriptions?

**Yes, all four, by someone who saw neither our programs nor our numbers.** Of 108 published figures 89 came back exactly. W01 and W03 returned every figure asked for. W04 returned all of its figures outside two samples. W02 returned the same contrast with six more dives. The six extra dives trace to one step that the W02 page names and does not define: **how to leave out a call that is credited to two whales.** The differences in W04 have other causes.

[T-1303](../replay-sample/README.md) replayed our calculations with our own programs. It could not notice a method that is wrong or a text that leaves something out. This page is the next step it asked for.

2026-12-22 · @boris-timofeenko · [#1449](https://github.com/DenisSergeevitch/whales2human/pull/1449) · [Plan and packets](plan.md) frozen in [29bbc70](https://github.com/boris-timofeenko/whales2human/commit/29bbc706cb562a4185749e7ed4cf2874ce380abb) before any rebuilt number existed

## Result

Four coding agents each got one [packet](packets/): the rule in the words of the published page, the files and a list of figures to return. They wrote their choices down first ([W01](rebuilt/W01/choices.md), [W02](rebuilt/W02/choices.md), [W03](rebuilt/W03/choices.md), [W04](rebuilt/W04/choices.md)) and then their own programs.

| Finding | Figures | Same | Near | Off | Main contrast, published and rebuilt |
| --- | ---: | ---: | ---: | ---: | --- |
| W01 · a slowdown near the end | 43 | 43 | 0 | 0 | Pacific 268/285, matched 123 against 105.17 · **identical** |
| W02 · five clicks and a long dive | 13 | 3 | 3 | 7 | Fast 19/20 away, slower 2/25 · fast **22/23**, slower **1/28** |
| W03 · two voices change together, Dominica part | 12 | 12 | 0 | 0 | 2 of 3 close pairs, 0 of 10 others · **identical** |
| W04 · a clue in the fourth click | 40 | 31 | 5 | 4 | Dominica 30/63 against 7.67 expected · **29/61** against 7.67 |
| **All** | **108** | **89** | **8** | **11** | |

*Near* means within 2% or one count.

- **R1 held.** 82% of the figures are the same. The plan asked for 75%.
- **R2 held.** Every main contrast keeps its direction and more than half of its size.

This says that the texts define the findings well. It does not say that the findings mean what we think. The same recordings and the same rule were used.

## Where the numbers part

**W02, 51 excursions in place of 45.** [#876](https://github.com/DenisSergeevitch/whales2human/pull/876) by @aklto had selected the excursions again before us, with [rules worked out from the published list](../w02-later-plan.md), and recovered 44 of the 45 rows. We missed that and first wrote that nobody had.

- 40 published excursions start with the same call. All three decisions agree on every one of them.
- 5 are the same excursions with an earlier first call. In two of these the earlier call is credited to the wearers of two tags. The page gives no reason to skip the other three (rows 1306, 1550 and 2392). #876 explains two of them: 1306 and 2392 each share a click with another row within 1 ms. Only 1550 is left without a reason.
- 6 are extra: three on sw119a, two on sw119b, one on sw090b. **All six start with a call credited to two wearers.**

The page says "exclude ambiguous duplicate assignments". The agent read this as two rows with one start time *on one tag* and could not know that copies on another tag are meant. The rule used in later work here is: the same clicks within 2 ms on two tags of one date, with one clock offset, both copies out.

**A later check by the two reviewers of this PR.** With both copies of every doubly credited call removed and the next call taken instead, the rule returns exactly the published counts: 45 excursions, 19 of 20 and 2 of 25 away, sound right on 42 and movement on 43. So the missing rule explains W02.

One consequence deserves a look. In the published table movement beats sound by 43 to 42. In the rebuild both score 49 of 51. On 31 March a published miss of the sound forecast (row 2552) becomes a hit, because the excursion then starts with an earlier fast call, which is one of the calls credited twice. The one-point lead of movement therefore depends on this exclusion. The page's conclusion, that sound adds nothing shown beyond movement, does not.

**W04, two samples.**

- Dominica: 62 sharp and 362 mild in place of 63 and 368. The page says that disputed duplicates are excluded and gives no rule. The agent aligned the tag clocks and dropped 1 group and 8 pairs. Its other readings give 57 to 68 sharp calls, always with 24 or more of the matched ones reaching seven against 7 to 9 expected. **Calls credited to two wearers are not the reason**, as we first wrote: @DenisSergeevitch finds none among the 448 eligible openings. The published 30/63 and 18/368 come back when the first of two matching tag views is kept (every gap within 2 ms).
- One matched call less, 29 in place of 30: row 110. The W04 page uses a nine-click reconstruction of it from WhAM clip 1301. As annotated it finds no peer. **Our packet did not mention this row,** so that difference is an omission of ours and not of the page.
- May 2018: 16 sharp and 70 mild in place of 11 and 47. The 23 May date agrees exactly (7, 4, 5, 1). On 20 May five sharp calls are extra, and all five are in worksheet `sw140b_Coda_33`. **The page does not say which May rows were left out.** @yesetsissenov gets the published 7 of 11 and 3 of 47 by dropping the worksheets without caller roles. That also covers the 20 mild calls we had not traced.
- Birth: 609 mild in place of 607. Not traced.

The other three samples, and the matched comparison in five of six, are the same or within the Dominica difference.

## What to change in the texts

1. State on the W02 page the rules of [#876](../w02-later-plan.md): both copies of a doubly credited call out, the next call taken, and no call that shares a click with another row within 1 ms.
2. State on the W04 page that the first of two matching tag views is kept, and which May worksheets were left out.
3. Say on the W01 page two things that the agent had to guess, and guessed as published. A peer whose gap ending at the forecast click is already 100 ms does not qualify; if it did, the Pacific would give 208/218 against 197.5. And a peer must pass the median test of step 3; without that the Pacific gives 137/144 against 117.17.

This PR changes none of these pages. The owner of the launch analysis can say which rows were meant.

*Update, 22 December 2026:* the rules are now on the [W01](../../discoveries/closing.md#could-a-listener-just-count-clicks), [W02](../../discoveries/dive.md#how-we-read-the-tag) and [W04](../../discoveries/fourth-click.md#how-the-conclusion-could-change) pages ([#1745](https://github.com/DenisSergeevitch/whales2human/pull/1745)). No published number changed.

## Limits

- I wrote the packets and knew the published figures. Four points marked "added here" are mine: the list of development tags, that number 1 is the wearer, that a role is a number within one recording, and that more tag files were supplied than needed.
- The agents were told not to look for the study or its programs. Their files and reports show no sign of it, and I did not log every step.
- One attempt was made per finding. Another reader could stumble elsewhere.
- For about half a minute, while the agents were starting, a file with the published figures lay one folder above theirs. It was gone before any of them wrote down its choices, and none reports having seen it.
- The May pairs of W03 rest on a manual reading of sound and were not rebuilt. The Dominica figures of W03 are compared with the Dominica rows of [paired-starts.csv](../paired-starts.csv). The mean under rotation is published for both parts together and is not compared.

## Repeat it

Give a [packet](packets/) with [common.md](packets/common.md) and the source files to someone who has not read the finding. The rebuilt programs are kept as they were written ([rebuilt/](rebuilt/)). They expect a folder with `data/` as the packet describes. The trace of W02 runs from the repository root with the [S01](../../SOURCES.md#s01-dominica-dialogues) dialogue table:

```sh
python3 -I experiments/from-words/trace.py "$D/S01/sperm-whale-dialogues.csv"
```

Expect copies on another tag for all six extra excursions and for rows 2259 and 2547.

**Two tag views in W04** ([#1745](https://github.com/DenisSergeevitch/whales2human/pull/1745)). [two_views.py](two_views.py) counts the Dominica part on [S19A](../../SOURCES.md#s19a-retagged-deployment), a later annotation of the same tags, in under a second. It prints the SHA-256 of the file and stops before counting if it is not the pinned release:

```sh
python3 -I experiments/from-words/two_views.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
```

| Call seen on two tags | Sharp | Mild | Matched |
| --- | ---: | ---: | ---: |
| Keep both views | 35/68 | 21/378 | 34/67 vs 9.00 |
| **Keep the first** | **30/63** | 20/365 | 29/62 vs 7.67 |
| Drop both | 25/58 | 19/352 | 24/57 vs 7.00 |
| Published | 30/63 | 18/368 | 30/63 vs 7.67 |

The one sharp call without a match is row 110, which the W04 page rebuilds from audio. The small difference in mild calls is not traced; S19A is not the table that was scored.
