# Plan: do clicks marked for two whales make the joint coda starts?

Written on 24 December 2026, before the score. Claude (Opus 5.6) through Claude Code, for @NikitaZhidkov. **Exploratory: every recording here has been used before, and part of the answer is published (see "Seen before").**

## Question

Sperm whales talk in *codas*, short patterns of clicks. Off Dominica a tagged whale (the *wearer*) starts a coda about **2.5 times** as often in the second after another whale starts one ([T-737](../../theories/current/wearer-join.md)). [A summary](../../theories/current/joining-summary.md) lists 18 pages about it. No other result here about two whales' codas is used as much.

[T-2524](https://github.com/DenisSergeevitch/whales2human/pull/2524) found a fault in the same table. In about one overlapping pair of codas in five, one click is entered for both whales. **A click marked twice ties two codas together in time. Does this fault make the joint starts, or make them look more common than they are?**

T-737 already dropped the 154 other-whale codas that share a click with the wearer. The ratio fell from 2.54 to **1.99**. Two readings fit that fall:

| If | then |
| --- | --- |
| **the marks are false** | dropping them removes false joint starts, and 1.99 is nearer the truth |
| **dropping is unfair** | a click can only be shared when two codas run at the same time, so this throws out real joint starts, and 1.99 is too low |

**What separates them:** dropping as many codas whose clicks *nearly* meet the wearer's (1 to 40 ms apart, a *near miss*) but are not marked twice. They run at the same time just as much. If the marks are false, dropping them should cost more than dropping near misses.

## Closest results, and what is new

- T-737: the 1.99, on the same encounters. No near misses, no repair, no made-up fault.
- A check by @aklto on T-737's page: starts within 50 ms, 17 of 52 pairs share a click. [T-548](../../theories/current/join-cycle.md): the other direction falls to 1.78 without shared clicks. [T-2357](https://github.com/DenisSergeevitch/whales2human/pull/2357) drops them before it counts, so this fault cannot carry it.
- In May 2018 no other-whale coda shares a click with the wearer, and the ratio is 2.10 (1.51 to 2.89) ([holdout](../../theories/current/may-wearer-join.md)). That set is small and comes from another table.

## Data

- [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant, recordings of the Dominica Sperm Whale Project, revision `aab40e2`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
- [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`, SHA-256 in [wearer-join.sha256](../wearer-join.sha256), for dates only.

Linked, not copied. The loader, the silences and the list of codas seen on two tags are T-737's program, unchanged.

**Seen before this plan:** all published numbers above. Our own faster program gives T-737's numbers again: 2.5381, 1.9879, and 2.99 and 1.91 for codas begun in the second before and after. We also counted where in a coda the double marks stand. We have **not** seen the repaired ratio, any ratio with near misses dropped, the range of the 1.99, or whether the marks fit their codas.

## Counts

2,353 other-whale codas on tags with a known wearer, 959 wearer starts, 14 dates.

| | All | 2 March 2015 | Other dates |
| --- | ---: | ---: | ---: |
| Other-whale codas | 2,353 | 863 | 1,490 |
| **with a click within 1 ms of the wearer's** | **154** | 45 | 109, on 11 dates |
| nearest click 1 to 40 ms away | 348 | 139 | 209 |

So **6.5% of the codas** are touched. A start can only be wrong if the doubled click is the *first* of a coda. That is so for 30 of the 154 other codas and 32 wearer codas. By date: [counts.txt](counts.txt).

## Rules

1. A *double mark* is a click of an other-whale coda (`Focal` = 0) within 1 ms of a wearer click (`Focal` = 1) on the same tag.
2. The ratio is T-737's: hazard of a wearer start with another coda begun in the last second, against the same time since the wearer's own last coda, given its four other covariates (a coda ended in the last 2 s; ends and starts of others and ends of the wearer in the last minute) and its penalty of 1.
3. **Repaired:** delete every double mark from *both* codas and build everything again. A coda left with fewer than 2 clicks goes. This is too hard on purpose: one of the two whales did click.
4. **Dropped:** the 154 codas no longer count as a cue, as in T-737.
5. **Near misses dropped:** as many near-miss codas as double-marked ones on the same tag. If a tag has too few, the rest is drawn from the near misses left on other tags. 500 draws, median.
6. Range: the widest of independent starts, leaving out one date and leaving out one whale (Student t). For the published number this gives 2.05 to 3.14, where [the audit](../../theories/current/wearer-join-interval.md) has 2.06 to 3.13. It is a sensitivity range, not a calibrated 95%.

## Decision

| Verdict | Rule |
| --- | --- |
| **Joint starts stand** | repaired range wholly above 1.5 **and** dropped range wholly above 1 |
| **They fall** | either range wholly below 1.5 |
| **Undecided** | anything else |

Why 1 for the dropped table: in made-up whales with no link that number is about 0.8, so 1 is already strict. Since 1.99 was known, only the repaired ratio can surprise us here.

**Second reading, only a hint: is the size inflated?** Dropped over near misses dropped: 0.97 or more is "alike", below 0.93 "inflated", else "between".

Also reported whatever they show: all of this without 2 March 2015; the mirror in time (codas begun in the second *after* the wearer's start, which it cannot have heard) in all three tables; and **whether the doubled click belongs**. For that last one we ask if a coda looks more like the other clean codas of its tag with the click or without it, next to true clicks and to extra clicks we planted in clean codas. On clean codas a planted first click is caught in 52 to 58% and a true one flagged in 10 to 11%; for a last click this does not work (10 to 12% against 6%). A repair that deletes only the clicks that do not belong is reported too.

## Can the test find it?

200 made-up worlds a row. The wearers stay as they are. All other whales are moved together round each spell of calling, which breaks any link and keeps everybody's rhythm, the busy minutes and the gaps in the record. A link is planted by moving some codas to begin up to 1 s before the wearer. Then about 154 double marks are made on the same tags:

- *merged*: two clicks within 20 ms are written at one time;
- *extra*: one whale's click is also written for the other, in 36% as a false first click, else inside;
- *false codas*: the other coda is no whale at all and lies on a coda of the wearer;
- *worst case*: the same, and every one is placed to count as a joint start.

| World | As listed | Repaired | Dropped | Near misses dropped | Stands | Falls | "Inflated" |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| No link, no fault | 1.06 | 1.05 | 1.02 | 1.03 | 0% | 86% | 0% |
| No link, merged | 1.05 | 0.99 | 0.77 | 0.78 | 0% | 97% | 26% |
| No link, extra | 1.11 | 1.03 | 0.78 | 0.80 | 0% | 97% | 28% |
| No link, false codas | 1.33 | 1.26 | 1.01 | 1.00 | 0% | 80% | 6% |
| No link, worst case | **1.71** | 1.55 | 1.04 | 1.38 | 0.5% | 80% | 100% |
| Link, no fault | 2.54 | 2.52 | 2.45 | 2.45 | 100% | 0% | 0% |
| Link, merged | 2.52 | 2.38 | 1.85 | 1.88 | 98% | 0% | 5% |
| Link, extra | 2.53 | 2.30 | 1.86 | 1.87 | 98% | 0% | 7% |
| Weaker link, false codas | 2.59 | 2.49 | 2.28 | 1.93 | 100% | 0% | 0% |
| Weaker link, half worst case, half merged | 2.47 | 2.30 | 1.89 | 1.96 | 99% | 0% | 13% |
| Weaker link, worst case | 2.46 | 2.27 | 1.78 | 1.95 | 96% | 0% | 63% |

([worlds.txt](worlds.txt)). Three things follow, before any score:

- **The fault alone cannot give 2.54.** Even the worst case stays below 1.94 in 97.5% of worlds.
- **Dropping is unfair.** With no link and harmless marks it pushes the ratio from about 1.1 to 0.8.
- **The second reading is weak.** It finds the worst case in 63% of worlds, and half of it in 13%. "Alike" will not prove that nothing is inflated.

## What it cannot show

- Whether one whale answers the other. Shared busy moments of a few seconds explain a good part of the ratio (T-737). The made-up worlds do not hold such moments.
- Whether other faults, such as codas given to the wrong whale, play a part.
- Nothing about other tables. All 14 dates are from Dominica and were used before. 2 March 2015 holds 378 of the 959 starts.
- Nothing was checked in the sound.

## Run

```sh
python3 -I experiments/double-marks/double_marks.py "$D" counts
python3 -I experiments/double-marks/double_marks.py "$D" worlds   # about 12 minutes on 3 processes
python3 -I experiments/double-marks/double_marks.py "$D" score
```

Python 3.11 or later with NumPy. `$D` holds `S19A/` and `S01/`. `counts` and `worlds` print no joint-start number of the real table.

## Notes added after the score

24 December 2026, after a review. Everything above is as pushed in `d40a74d51`.

- **The decision rule had an earlier form.** "Stands" also needed the near-miss comparison to be 0.97 or more, and there was a verdict "partly" (both ranges above 1, comparison below 0.93). On 200 made-up worlds a row it said "stands" in 66.5% (merged) and 69% (extra) of linked worlds and in 10.5% of the weaker-link worst case ([output](worlds-first-rule.txt)). We then split it into the two readings above. That was before any score of the real table. The table under "Can the test find it?" uses the same random draws, so its error rates are not from fresh worlds. By the earlier rule the real result is "undecided".
- **"Every one is placed to count as a joint start" is wrong.** The false codas are put on any coda of the wearer, also on ones the analysis does not count. Placed only on counted starts, the ratio with no link is 1.91 (95% of 60 worlds 1.67 to 2.24), not 1.71 ([check.txt](check.txt), part 6). Two tags have fewer counted starts than double marks, so this places 152 codas, not 154.
- **Rule 3, "build everything again", has one exception.** The list of codas seen on two tags is kept from the unrepaired table. Made again, it gives 2.39 instead of 2.41.
- **Rule 6:** each left-out group is fitted with one Newton step, and the Student t values for 14 dates and 15 whales are used throughout. Full refits are in [check.txt](check.txt).
