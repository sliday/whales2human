# Plan · A photograph shows which sperm whale dived. Do its clicks name the same whale?

@NikitaZhidkov with Claude Code (Opus 5.6) · 24 December 2026 · written before the score

## Question

A sperm whale's click is a short row of pulses. The time between two pulses (IPI, pulse interval) grows with the size of the head. Researchers use it as a name tag. In the Dominica coda table the callers of 2005 to 2010 were named this way ([Gero and others 2016](https://doi.org/10.1098/rsos.150372)): a coda belongs to a whale if its pulse interval is within 0.05 ms of that whale's own and every other whale present is at least 0.1 ms away.

**Does the pulse interval name the right whale when a photograph, not a sound, shows who it was?**

Two views give different numbers.

| View | What a whale's interval does from day to day | Forecast |
| --- | --- | --- |
| **A tight name tag** ([Gero 2016](https://doi.org/10.1098/rsos.150372), [Rhinelander and Dawson 2004](https://doi.org/10.1121/1.1689346), for large males) | stays within about 0.03 ms | About three of four dives named right with some bad readings, nine of ten without. Middle error 0.02 to 0.04 ms. |
| **A loose one** ([Bøttcher and others 2018](https://doi.org/10.1121/1.5047657): whales cannot be told apart unless they differ by some 0.2 ms) | wanders by 0.10 ms and more | About half to six of ten named right. Middle error 0.12 ms and more. |
| **No tag at all** | says nothing | Three of ten, as with shuffled names |

## Closest results and what is new

- [T-71](../../theories/current/voice-marker.md) compared the intervals of tagged whales over several days. Its names are the labels of the tags, which rest partly on the same interval. It asks for a check from outside.
- [T-1950](../caller-truth-screen.md) looked for callers known by something other than their clicks and found no open collection. [#2353](https://github.com/DenisSergeevitch/whales2human/pull/2353) and [#2523](https://github.com/DenisSergeevitch/whales2human/pull/2523) used lists of whales photographed on a day. A list for a day does not say who made a sound.
- **New here: a join by the second.** The [table of Mevorach and others 2025](../../SOURCES.md#s120-dominica-pulse-intervals) has 105 recordings of 2015 and 2016 called "1st clicks". A hydrophone was put into the water where a whale had just dived. The table does not name the whale. The [photographs of Konrad and others 2018](../../SOURCES.md#s1645b-dominica-sighting-records) show whose tail went up seconds before. We found no page or open pull request that joins them.
- These are echolocation clicks of dives, not codas. The step to codas is a side line below.
- Shared encounters: the recordings were used without names by T-120, T-772, T-773 and T-1646. The photographs were used by T-1645, T-1663, T-2023, T-2511 and T-2531.

## Data

| File | SHA-256 | Terms |
| --- | --- | --- |
| [IPI_dataset.xlsx](https://github.com/Project-CETI/Predicting-Mesoscale-Movements-of-Sperm-Whale-Units-in-the-Caribbean-Through-Social-Dynamics/blob/547f93d41a4d0c8fc4fa2dc1bd36a9dd1d3aef0c/IPI_dataset.xlsx) | `8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e` | none stated, link only |
| [Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx](https://zenodo.org/records/4937636) | `10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f` | CC0 |
| S19A, wearers' codas, side line only ([entry](../../SOURCES.md#s19a-retagged-deployment)) | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` | see entry |

## Rules

1. **Recordings.** Rows of 2015 and 2016 whose `Recording` is `1st clicks`. One file = one `Name` in one sheet. The start time is in the name.
2. **Clocks.** Recorder and camera are compared by time alone, before any interval. In 2016, 49 of 59 files start 20 to 80 s after a tail photograph. With any shift that differs by more than five minutes it is 7 at most. So the clocks agree. In 2015 the recorder is three hours ahead: after 183 minutes are taken off, the first click falls within a minute of a tail photograph in 20 of 46 files, at most 8 at other shifts. We take off exactly 180 minutes. The window of rule 3 takes up the rest, and the two camera clocks of [T-2023](../../theories/current/dive-order.md#camera-clocks-for-ten-tag-days).
3. **Name.** All photographs whose `Part` contains the letter F (tail) within 240 s of the start. The file gets a name only if they show one whale, with a number, with `Adults` = 1, and if the first click in the table comes 30 to 420 s after the last of these photographs. A calf beside it is allowed.
4. **Interval of a file.** Column `IPI [ms] - Phase`, the one the authors used. Values from 2 to 6 ms. The mode of a smoothed curve (Gaussian, 0.05 ms, grid 0.005 ms).
5. **Gate.** At least 20 values, and at least 40% of them within 0.1 ms of the mode. We chose rules 4 and 5 on the 149 first-click recordings of **2022 and 2023**, for which there are no photographs. There the two halves of a file differ by 0.05 ms in the middle case at this gate and by 0.11 ms without it.
6. **Reference.** For each whale of the same sheet (family), the median of its files on **other days** than the one tested. The photographed whale must have a reference and there must be one more whale at least.
7. **Test A: is there a name tag?** The nearest reference gives the name. Score: the share named right, averaged inside each whale-day, then over whale-days. Chance: names are moved between the whale-days of one family and one year, 5,000 times. One-sided.
8. **Test B: is it as tight as the rule needs?** The middle distance between a file and its own whale's reference. Range: 5% and 95% points when whole whales are drawn again, 4,000 times.
9. **The published rule itself.** Right, wrong or refused, with 0.05 and 0.1 ms, among the whales of the family that have a reference.

## Counts, known before the score

| | 2015 | 2016 | All |
| --- | ---: | ---: | ---: |
| First-click files | 46 | 59 | 105 |
| Two or more whales in the window | 18 | 12 | 30 |
| No tail photograph within 240 s | 2 | 4 | 6 |
| More than one adult in the cluster | 1 | 4 | 5 |
| Whale without a number | 0 | 1 | 1 |
| Clicks at the wrong time | 1 | 0 | 1 |
| **Named by photograph** | **24** | **38** | **62** |

39 of the 62 pass the gate. **32 can be scored: 9 whales, 23 whale-days, 16 dates.** They have 2 to 5 candidates each, 3 in half of the cases. So the test covers about one first-click file in three, the cleaner ones ([counts](design.txt)).

**What we have seen:** the first lines of each sheet of the table, the published results of T-71 (among them tag intervals of Pinchy, Fork and TBB) and of T-1646, and all intervals of 2022 and 2023. No interval of a named file has been set against its name.

## Decision

| Test A | When |
| --- | --- |
| **MARK** | p ≤ .02 |
| **NO MARK SHOWN** | otherwise |

| Test B, read only after MARK | When |
| --- | --- |
| **HOLDS** | the whole range of the middle error is at most 0.05 ms |
| **DRIFTS** | the whole range is above 0.05 ms |
| **OPEN** | otherwise |

The level is .02 because made-up recorders that differ from year to year gave 11% false yeses at .05.

## What the rules do on made-up whales

Real calendar, families and names, the intervals invented. 400 rounds for the first four lines, 150 for the others. "10% bad" = one reading in ten is nonsense. [Output](simulation.txt).

| Made-up world | Named right | Middle error | A: MARK | B: HOLDS | B: DRIFTS |
| --- | ---: | ---: | ---: | ---: | ---: |
| **No mark** | 30% | 0.09 | **0.5%** | 1% | 48% |
| No mark, a family sounds alike on one day | 32% | 0.17 | **1.0%** | 0% | 88% |
| No mark, each whale's day differs | 30% | 0.17 | **2.0%** | 0% | 88% |
| No mark, the recorder differs by year | 30% | 0.06 | **3.7%** | 4% | 13% |
| Tight, clean | 89% | 0.02 | 100% | 99% | 0% |
| **Tight, 10% bad** | 74% | 0.04 | **94%** | 23% | 1% |
| Tight, whales twice as alike in size | 63% | 0.04 | 71% | 23% | 1% |
| Day-to-day drift just at the limit | 66% | 0.07 | 77% | 5% | 31% |
| Loose, 0.10 ms | 58% | 0.12 | 58% | 1% | 69% |
| Loose, 0.15 ms | 51% | 0.17 | 33% | 0% | 90% |
| Planted fault: 30% of files hold another whale | 50% | 0.09 | 34% | 0% | 31% |

- **Test A can answer.** It finds a tight tag in 94% of tries and gives at most 3.7% false yeses.
- **Test B is weak.** With some bad readings it ends OPEN in three of four tries even if the tag is tight. We will not read OPEN as support for either side.
- NO MARK SHOWN would not refute a loose tag. That is found in one third to six of ten tries.

## Rivals

| Rival | What separates it |
| --- | --- |
| The same day sounds the same (gear, depth, place) | references never come from the day tested |
| The recorder changes from year to year | names are shuffled inside a year only |
| The photograph shows another whale than the clicks | wrong names lie near another whale of the family, with an error over 0.1 ms. Drift gives errors just over 0.05 ms |
| The table's readings are poor, and the whale is steady | the two halves of one file then differ as much as two days do |

**No mirror in time is possible.** References come from days before and after. A side line uses the same year only.

## Planned side lines, all reported, none decides

Gate at 0.3, 0.5 and none. References of the same year only. The autocorrelation column. 2015 and 2016 alone. The halves of each file. **Codas:** for tags of 2014 to 2016, the middle interval of the codas credited to the wearer against the clicks of the same whale after named dives on other days. 11 tags of 8 whales have such a reference.

## What it cannot show

- Whether whales use the interval to know each other.
- Who made any coda of 2005 to 2010. It can only say how far to trust the way in which they were named, and with other software and other recorders.
- Anything about the whales without a named dive on two days, or about recordings that fail the gate.
- The authors recorded single whales on purpose, right above them. Codas come from the side and from groups, so this is the best case for the rule.

## Replay

```sh
python3 -I experiments/photo-names/names.py join  IPI_dataset.xlsx PHOTOS.xlsx
python3 -I experiments/photo-names/names.py sim   IPI_dataset.xlsx PHOTOS.xlsx 400 0,1,2,3
python3 -I experiments/photo-names/names.py score IPI_dataset.xlsx PHOTOS.xlsx S19A.csv
```

Needs numpy and openpyxl (used: 2.5.5 and 3.1.5).

## Notes added after the score, 24 December 2026

The text above is as published before the score, in `342802636`.

- "Family" in rules 6 and 7 means a sheet of the interval table. Sheet F&U holds families F and U. Sheet R also holds TBB (5759) of family S. The program always used sheets.
- 14 tags of 8 whales have a reference on another day, not 11.
- "Within 0.1 ms" includes values exactly 0.1 ms away. The [result page](../../theories/failed/photo-names.md#corrections-to-the-plan) gives the other reading.
- The spread between whales of 0.27 ms was too large for these whales. The power in the table above is too high.
