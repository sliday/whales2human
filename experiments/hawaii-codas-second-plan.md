# T-1764 · A second coda finder for the Hawaii table: rules and test

@yesetsissenov with Claude Code (Claude Opus 5.6) · 22 December 2026 · for [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) · Parent: [the table of #1539](hawaii-codas-card.md) · [Program](hawaii_codas_second.py)

**What this is.** A repair of a data table. It tests no claim about whales, dialects or clans.

**The test is not on new data and not independent.** Its 24 encounters were scored before for another question ([T-1415](../theories/current/hawaii-coda-effect.md)) and tabulated by the first finder ([#1539](hawaii-codas-card.md)). They are untouched only for the second finder's rules.

- *Seen while writing the rules:* no row, picture or click of these encounters was opened for this work. For #1539 we had made the first finder's rows there and had 90 of them judged. The limits, the two keep rules and the bars use the five development encounters and published codas only. **We also knew counts from there:** the card's error rates (likely rows real in 20 of 46, without `endfire` in 18 of 18, with it in 2 of 28), and an unpublished summary of the first finder's rhythms by encounter, two of them among these 24.
- *What that can bias:* leaving out `endfire` comes straight from those counts, so the share of real rows may come out too good. The first finder's rows without the flag were nearly all real there, so these are known to be encounters where codas can be judged.
- *What it cannot show:* whether the second finder works for other ships, arrays or years. It says nothing new about the first finder.
- *Less exposed:* recall of hidden codas and false rows from hidden clicking, because we plant the answer. The sound around them is still sound chosen for sperm whales.

## Why a second finder

The first finder ([array_codas.py](array_codas.py) of @lemonleks, [#1090](https://github.com/DenisSergeevitch/whales2human/pull/1090)) lists regular rhythms best. The card's "Known bias" has the numbers and the four limits behind them.

## The rules, frozen

The clicks, their directions and the search for runs are those of `array_codas.py`, unchanged. For a run, "middle gap" here means: gaps sorted, the one at position n/2 counted from 0 and rounded down.

1. **Wide search.** The same search again with a longest gap in a run of 0.80 s (was 0.45), a median gap of 0.04 to 0.50 s (was 0.06 to 0.33) and three clicks or more (was four). All other rules stay: clicks of one run within 0.12 ms, no other click from within 0.15 ms closer than 1.5 times the longest gap, at most 12 clicks and 2.5 s unless steady.
2. **Joining the two finders.** Two rows touch if they overlap in time and their delays differ by less than 0.3 ms. A wide row replaces every first row that it touches. First rows that no wide row touches stay as they are.
3. **Group.** `same`: a row of the first finder. `longer`: replaces one. Else `three` (three clicks), `fast` (middle gap under 0.06 s), `slow` (a gap over 0.45 s or a middle gap over 0.33 s), `lone` (the rest).
4. **Keep.** `same` rows are kept. A new row is dropped if (a) it has four clicks or more and a middle gap over 0.33 s, or (b) the train carries on: a click within 1 ms of its delay comes one middle gap, give or take a fifth, before its first or after its last click.
5. **Use.** New rows count as listed if they are kept, `likely` is 0.5 or more, and none of the flags `endfire`, `loose`, `echo`, `double` is set.

*When each was chosen.* The limits: on half of the published repertoires. Rule 4b: after one false picture, before any verdict. Rule 4a: after a first sample of 158 pictures with one judge, where 0 of 28 such rows were real. The flags `loose`, `echo` and `double` in rule 5: after the second sample below. Rules 1 to 4 were hashed before the second sample was drawn (SHA-256 `bade414b…`, a private file with the same rules).

**In the published table** the rows of version 1.x stay, every one, unchanged. New rows go into a file of their own with the columns `group` and `replaces` (start of the first row that a `longer` row replaces). Nobody who used version 1.x has to redo anything. It will be called **version 2.0**, because the card is already at 1.2.

## What development shows

Run `python3 -I experiments/hawaii_codas_second.py`; it needs no audio.

**Recall.** 5,176 codas hidden in 1,294 minutes: published rhythms, laid out with the clicks of loud real codas, 6 to 24 dB over the noise. Found whole at 12 dB or more, drawn as often as the clan uses them:

| Clan | Every click heard | First finder | Second, all | Kept | Kept, no `loose` or `echo` |
| --- | ---: | ---: | ---: | ---: | ---: |
| Regular | .63 | .57 | .59 | .56 | .56 |
| Palindrome | .60 | .46 | .54 | .52 | .52 |
| Plus-One | .50 | .39 | .45 | .44 | .44 |
| Rapid Increasing | .64 | .38 | .57 | .55 | .55 |
| Short | .60 | .20 | .59 | .57 | .56 |
| Slow Increasing | .62 | .18 | .59 | .47 | .46 |
| Four-Plus | .65 | .21 | .57 | .48 | .48 |

The cut at `likely` is not in this table. It loses more real codas (about 22% of the first finder's, by the card).

**Are the new rows real?** Second blind sample: 190 pictures, two judges in opposite orders, [judge rule](hawaii-codas-judge-rule.md) of #1539. Real means that both gave C, B or T (T is a coda of three clicks). They agree in 97% of all pictures (kappa .93) and 96% of new rows.

| Rows | Real |
| --- | ---: |
| empty places | 0 of 20 |
| hidden codas | 15 of 16 |
| first finder's, `likely` 0.5 or more | 11 of 12 |
| **new, kept, `likely` 0.5 or more** (825 rows, weighted by group) | **72% (62 to 81)** |
| … three clicks / longer / slow / fast | 43 of 60 / 17 of 22 / 22 of 30 / 8 of 15 |
| … without a flag (seen afterwards) | 77 of 95, 81% (72 to 88) |
| new, kept, below 0.5 | 1 of 15 |

**The kept rows fail the 80% bar of #1539 on development.** Only the choice made afterwards, without flags, reaches it, and just so. That choice is what the test is for.

**False rows, with a control that can fail.** Sound played backwards is no test here: the finder has no arrow of time, so a coda backwards is still a coda to it (114 rows an hour against 115). Moving every click at random is none either, since it breaks trains and codas alike. **Instead we hide ordinary clicking**, whose rows are all false: one whale for 50 s in every minute, first gap 0.4 to 1.2 s, each gap within 5% (standard deviation) of the one before and never outside 0.35 to 1.5 s, 6 to 24 dB, changing by 2 dB from click to click and at most 6 dB from its start.

| Rows per hour | First | Second, all | Kept | Kept, no `loose` or `echo` |
| --- | ---: | ---: | ---: | ---: |
| of hidden clicking (18.0 h) | 0.5 | 54 | 15 | 9.5 |
| … first gap 0.4 to 0.6 s | 1.1 | 146 | 41 | 27 |
| of quiet minutes, no direction with five clicks (4.0 h) | 0.3 | 1.0 | 1.0 | 1.0 |

So the price is real: about 20 times as many false rows from ordinary clicking as the first finder, before `likely`. Quiet minutes are chosen by having few clicks, so they can hardly hold long rows and are the weaker control.

## The test, fixed now

**Sound.** The 37 detections of 24 encounters that are not development by `field_encounter` of [hawaii-codas-encounters.csv](hawaii-codas-encounters.csv): 1,481 files. The eight detections that continue a development encounter are left out. Detection 39 lies 12.5 hours before a development encounter of the same ship and counts as new by the six-hour rule of T-1415.

**Steps.** `table`, `plant`, `trains` and `draw` with `--others`, once each, in this order. No rule changes after the first. In `plant` and `trains` the clicks come from the five development encounters, because loud ones are rare elsewhere, from a random direction up to 85% of the largest delay.

**Sample.** Rows by rule 5: up to 60 three-click, 22 longer, 30 slow and 15 fast, at most ten of one date and group. Mixed with 15 kept new rows below 0.5, 12 of the first finder, 16 hidden codas (12 to 22 dB) and 20 empty places. Two new judges, opposite orders, same rule, told nothing about the mix. If they accept more than 2 empty places or fewer than 12 hidden codas, the sample is void: two other judges see it again, once.

**Reading**, in this order, by `score`. "Real" is the share for which both judges give C, B or T, weighted by group size; its 95% limits come from 10,000 resamplings within groups.

| Reading | When | What follows |
| --- | --- | --- |
| **too few rows** | fewer than 30 rows by rule 5, or rows from fewer than 4 encounters | Nothing is published as good. Bias note stays. |
| **dead end** | upper limit of real below 80%, or a gain in recall under .05 in Short, Slow Increasing or Four-Plus | The new rows are not published as a table, only the judged ones. No third finder on these recordings. |
| **publish 2.0** | real 80% or more with a lower limit above 65%; **and** in each of the seven clans, codas of 12 dB or more found whole are at least 65% of those with all clicks heard; **and** a gain of .10 or more over the first finder in Short, Slow Increasing and Four-Plus; **and** at most 12 false rows per hour of hidden clicking and 2 per quiet hour | New file, version 2.0. |
| **undecided** | anything else | Not published as good. The part that failed is named. |

Recall and false rows are counted for kept rows without `loose` or `echo`. On development they are 73 to 93% of heard, gains .27 to .36, 9.5 and 1.0. If a group has rows but none was judged, the sample is void too.

**Chance of passing.** If 81% of such rows are real, as on development, 48 of 60 or more come out in 65% of samples, and then the lower limit is above 65% too. At 72% real it is 11%, at 90% it is 99%. Weighting by group makes this somewhat worse. We do not know how many rows there will be.

**Even if it passes:** rates by clan stay unequal (.44 to .56 on development), so the table still cannot name a clan or compare dialects without a correction, and nothing about absence follows.

## Weak points

- The judges are agents of one model. They share its errors.
- Rule 5 was chosen on the same rows that give its 81%.
- Hidden codas are made from codas that the first finder had found: 16 to 38 donors per encounter, 113 in all.
- Hidden clicking has a pace that we chose. Real whales also pause, speed up and overlap.
- Most new rows have three clicks, the kind most easily made by chance.
- The rows of `longer` replace first rows that were sometimes right.

## Rebuild

`D` is filled as the [card](hawaii-codas-card.md#rebuild) says, `S02` is `pacific_coda_data.csv` of [S02](../SOURCES.md#s02-pacific-codas).

```sh
python3 -I experiments/hawaii_codas_second.py                                     # all numbers above but the causes, no audio
python3 -I experiments/hawaii_codas_second.py causes --s02 "$S02"                 # which limit drops which coda, no audio
python3 -I experiments/hawaii_codas_second.py plant "$D" --s02 "$S02" --procs 6 --out "$D"
python3 -I experiments/hawaii_codas_second.py trains "$D" --procs 6 --out "$D"
```

Compare the last two with [the planted counts](hawaii-codas-second-planted.csv) and [the false rows](hawaii-codas-second-trains.csv). About 15 and 10 minutes with six processes. The [judged rows](hawaii-codas-second-judged.csv) were drawn by an earlier program with the same rules, so `draw` gives other rows now.
For `score`, `hawaii-codas-second-judged.csv` is the `key.csv` of `draw` with `stratum` renamed `likely` and the two judges' letters as `judge_1` and `judge_2`.
