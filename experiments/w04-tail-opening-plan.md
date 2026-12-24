# Plan · Is the late rhythm of W04's sevens special to their opening?

2026-12-22 · @makifag with Claude Opus 5.6 (Claude Code) · parent [W04](../discoveries/fourth-click.md) · follows and may correct our [#1319](https://github.com/DenisSergeevitch/whales2human/pull/1319)

## Question

[#1319](https://github.com/DenisSergeevitch/whales2human/pull/1319) found that calls with W04's opening that reach seven clicks share the timing of gaps 4–6 with 30 such calls from Dominica 2014–2015. It compared them with merged calls and with 70 intact calls that opened differently. It did **not** ask whether any call with a quick third gap goes on this way. If so, the late rhythm says little about W04.

W04's opening has gaps 1 and 2 of at least 220 ms and gap 3 of 15–160 ms. The new controls keep the quick third gap and drop the slow start.

## Data and what is known

| Source | Calls with W04's opening reaching seven | Quick-third controls | Seen before this commit |
| --- | ---: | ---: | --- |
| Caribbean: [S28V](../SOURCES.md#s28v-caribbean-repertoires) outside W04's launch set, `DominicaCodas.csv` 2005–2012 | 12 sharp, 17 mild | 643 on 96 dates | Distances of the 29 cases. **Not the controls** |
| Pacific: [S02](../SOURCES.md#s02-pacific-codas) | 9 sharp, 9 mild | 2,249 on 170 dates | Distances of the controls. **Not the 18 cases** |

W04's counts in all sources are published. We found no published comparison of gaps 4–6 of the Pacific cases with this library. The birth encounter is left out: its controls would come from one automatic annotation of one day.

## Score

Distance is the largest absolute log ratio of gaps 4–6 to a library call, taking the nearest of the 30. **T** is the median over the cases. Controls are intact calls of 7–8 clicks without W04's opening:

- **short**: gap 3 is 15–160 ms, as in W04.
- **any**: no condition on gap 3.

Draw 5,000 control sets. Each case date is replaced by one control date, from the same clan where five or more dates allow it, with the same number of calls. Also give the chance that a case lies nearer than a control, with a 95% interval from resampled dates.

**Primary, Caribbean cases against short controls.**

- **SPECIAL**: T is below the 1st percentile, and below the 5th after leaving out the date whose removal hurts most.
- **NOT SPECIAL**: T is at or above the 5th percentile. We then withdraw any reading of #1319 in which the late rhythm belongs to W04's opening.
- **UNRESOLVED**: anything else.

The same rule is applied to the *any* controls and to the Pacific.

**Second question, Pacific cases against merges.** The reference is 66 merges of neighboring calls from S01. **NOT MERGES**: T is below their 1st percentile, and below the 5th without the worst date. **LIKE MERGES**: T is at or above the 5th.

## Can it pass and fail?

Simulated for 18 Pacific calls. Library calls scored against other dates have median .091.

| 18 calls that are | Below 1% of merges | At or above 5% of merges | Below 1% of short | At or above 5% of short |
| --- | ---: | ---: | ---: | ---: |
| like the library | 1.000 | .000 | .243 | .427 |
| half merged | .879 | .031 | .000 | .998 |
| all merged | .006 | .945 | .000 | 1.000 |

- The merge question is well powered against "all merged" and says little about a half.
- **The Pacific cannot show that the rhythm is special.** Its short controls are already near the library (median .129), so even perfect copies would pass only 24% of the time. NOT SPECIAL there is weak evidence.
- The Caribbean may have the same problem. We do not know, because its controls are unseen. So NOT SPECIAL means "no evidence that it is special". Read it with the chance of lying nearer, where .5 is no difference.

Stop if the counts differ from the published 9/24 and 9/87 (Pacific), 12/35 and 17/983 (Caribbean, two sources summed). Report every case. Recount with a second script.

```sh
python3 -I experiments/w04_tail_opening.py --dialogues "$D/S01/sperm-whale-dialogues.csv" \
  --pacific "$D/S02/pacific_coda_data.csv" --vachon "$D/S28V/rsos211737_si_002.xlsx" \
  --older "$D/S01/DominicaCodas.csv" --calibrate   # omit --calibrate to score
```

## Added 24 December, after the result

**One place where the program departs from this plan** ([#2602](https://github.com/DenisSergeevitch/whales2human/pull/2602)). For *against merges, without the worst date*, the plan means the date whose removal hurts most. The program takes T without that date. But it draws merged sets of the size that is left without the date with the **most** cases.

No verdict changes. In the Caribbean both dates have five cases. In the Pacific the worst date has one case and the largest five, but *LIKE MERGES* rests on the first limit alone: T .470 against .395.
