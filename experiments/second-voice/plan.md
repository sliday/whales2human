# Plan: is the second voice in an overlap really a second whale?

Written on 24 December 2026, before the score. Claude (Opus 5.6) through Claude Code, for @NikitaZhidkov. **Exploratory: every recording here has been used before.**

## Question

Sperm whales often call over each other. Much of what this project says about whales calling together rests on tables in which two *codas* (short click patterns) that overlap in time are credited to two whales. Three things could make a second whale that is not there:

- **An echo** of the first coda from the surface or the bottom, listed as another caller.
- **One coda listed twice**, or one coda cut into two.
- **Clicks shared out wrongly** between two real whales.

[T-532](../../theories/current/prolong.md) warns that 115 of 259 first entries over the wearer's coda have the wearer's own *pulse interval*. That is the time between the pulses inside one click. It follows the size of the head, so it stays with the animal. **When two codas overlap, does each coda, and each click, sound like the whale it is credited to when that whale calls alone?**

| If | then in an overlap |
| --- | --- |
| there are two whales | each coda reads like its own whale, as often as when she calls alone |
| it is one whale under two labels | both codas read like the same whale |
| clicks are shared out wrongly | single clicks inside a coda read like the partner |

## Closest results, and what is new

- [T-124](../../theories/current/reply-gap.md): none of 440 codas near the wearer's copies all her gaps. 38% sound like her against 33% of codas further away. It could miss an echo with one click missing, and it did not ask what the other whale sounds like.
- [T-1099](../../theories/failed/last-round.md): starts within 0.15 s are still 1.72 times as frequent among pairs whose own two readings differ. One wrong reading can make such a difference.
- [T-914](../../theories/current/stereo-caller-label.md): on two hours of 2 March 2015 the direction of the sound shows two sources in 29 of 34 overlapping pairs. **So part of the answer for that day is known.**
- [T-747](../../theories/current/pair-voice.md) compares codas credited on two tags. [T-748](../../theories/current/caller-audio.md) finds 22.5% of the readings of other whales wrong on one tag. Open [#2307](https://github.com/DenisSergeevitch/whales2human/pull/2307) takes overlap itself as proof of two whales.

Nobody has compared an overlapping coda with *both* whales' voices from codas heard alone, or measured how many single clicks are misfiled. The encounters are the same as in all of these.

## Data

[S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant, recordings by the Dominica Sperm Whale Project, revision `aab40e2`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. It gives a pulse interval for every click. Linked, not copied.

**Seen before this plan.** The structure and counts below, the readings of codas heard *alone*, the published results above, and seven printed rows of the table, four of them from a stretch of tag sw090a that may hold overlaps. The program wipes the readings of overlapping codas unless `score` is asked for.

## Rules

1. Click times are `TsTo` plus the running sum of `ICI1` to `ICI40`. The reading of a coda is the median of its `IPI1` to `IPI40` (as many as it has clicks). Dates with a Hebrew month name are read as the same date.
2. Two codas of one recording (`REC`) *overlap* if the first and last clicks of one enclose any part of the other. A coda that overlaps none is *alone*.
3. A whale is a label (`Whale`) within one recording. The tag wearer (`Focal` = 1) is one whale for the whole tag. Her *own interval* is the median reading of her codas heard alone, at least 3. When a lone coda is itself judged, it is left out of that median.
4. A pair is used if both whales have an own interval and these differ by at least 0.20 ms. For each date one tag is used, the one with most pairs.
5. A reading is *like* a whale if it is within 0.10 ms of her own interval. It can be like herself, like the partner, or like neither.
6. **False share.** A pair *sounds like one whale* if both codas are like the same whale. Codas heard alone give the share expected if there are two whales, *T*, and if one whale has two labels, *O*. The share of false second voices is (observed − ΣT) / (ΣO − ΣT).
7. **Misfiled clicks.** In pairs where both codas read as credited: clicks like the partner, minus the number expected from the same whales' lone codas, over all clicks. This catches about three quarters of misfiled clicks, because single readings scatter.
8. **Copied rhythm**, over every overlapping pair with 4 or more clicks each: at one fixed delay, at least 4 clicks, and all but one of the shorter coda, repeat within 2 ms. Codas of two whales that do not overlap give the chance rate.
9. Ranges: recordings are redrawn 4,000 times, with two made-up pairs added, one of each kind, so that a range cannot close at zero.

## Counts

965 overlapping pairs, none within one label.

| | Pairs |
| --- | ---: |
| Two whales with alike intervals | 335 |
| A whale with fewer than 3 codas heard alone | 269 |
| Second tag of the same date | 6 |
| **Used** | **355** |

They come from 23 recordings on 10 dates. 2 March 2015 has 253, the other nine dates 102: 16 and 24 April 2014 (7, 8), 19, 26 and 31 March (8, 34, 13), 1 and 10 April 2015 (8, 14), 12 April and 12 May 2016 (8, 2). In 88 pairs the starts are within 0.15 s. **So 37% of the overlapping pairs can be tested.**

## Decision

Both with and without 2 March 2015:

| Verdict | False share of second voices | Misfiled clicks |
| --- | --- | --- |
| **Clean** | whole range below 25% | whole range below 1.5% |
| **False** | whole range above 25% | whole range above 1.5% |
| **Undecided** | anything else | anything else |

Why 25%: the overlap excess is 1.4 times chance within bouts ([#104](https://github.com/DenisSergeevitch/whales2human/pull/104)). It would vanish if 29% of the pairs were false. The larger excesses need more. For starts within 0.15 s the limit is 45%: that would bring the 2.40 of [T-2357](https://github.com/DenisSergeevitch/whales2human/pull/2357) down to the most that answers alone gave there (1.33). This row is read separately.

Reported whatever they show: each date, close and other starts, pairs with and without the wearer, all combinations of readings, readings as far off on the side *away* from the partner (plain error should fall there as often), and how many of all 965 pairs have readings more than 0.10 ms apart.

## Can the test find it?

400 made-up worlds for each row, built from codas heard alone and put in the place of the real pairs ([synth.txt](synth.txt)).

| Planted | Clean | False | Undecided |
| --- | ---: | ---: | ---: |
| No false voice | 99% | 0% | 1% |
| No false voice, readings follow slow drift | 91% | 0% | 9% |
| No false voice, 30% of readings nonsense | 100% | 0% | 0% |
| 10% false | 71% | 0% | 29% |
| **25% false (the limit)** | 1.3% | 0.7% | 98% |
| 25%, uneven between recordings | 1.5% | 1.5% | 97% |
| 50% false | 0% | 95% | 5% |
| 50%, uneven | 0% | 69% | 31% |
| Close starts: none false | 96% | 0% | 4% |
| Close starts: 45% false, uneven (the limit) | 2.3% | 0.8% | 97% |
| Clicks: none misfiled | 99% | 0% | 1% |
| Clicks: 2% misfiled | 0.7% | 2.8% | 97% |
| Clicks: 5% misfiled | 0% | 98% | 2% |

A planted echo with marks off by 0.5 ms is caught in 100% of cases, also with one click missing, and in 97% with marks off by 1 ms.

## What it cannot show

- Nothing about the 63% of pairs that cannot be tested. Two whales of one size sound alike, and a label that exists only as an echo would have no codas heard alone.
- If the annotators used the pulse interval to name the callers, a wrong name is less likely in this table than in others. A reading of the same whale twice would still show.
- A reading taken from the partner's louder pulses would look like a false voice. That pushes the result away from "clean".
- Not who the whales are, and not why they overlap.
