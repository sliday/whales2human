# T-2636 · At four Pacific places sperm whales are not 4% or more faster by day than in the evening, for intervals below 0.8 s

A hunting sperm whale clicks about twice a second. [T-2273](https://github.com/DenisSergeevitch/whales2human/pull/2273) (open) found less time between clicks by day than in the evening at two places in the Atlantic: the entrance of the Gulf of Maine and Blake Escarpment off the southern United States. It saw nothing at four other places there, and said itself that this is no rule for the species. Its Pacific test was too small to tell. It matters because, if daylight set the pace of all whales, two of them would click alike without either listening to the other.

**At Wake, Saipan, Pearl and Hermes Reef and Kauai, taken together, the interval between clicks is 1.0% longer by day than in the evening** (95% range 1.4% shorter to 3.5% longer), for intervals below 0.8 s. So a day pace 4% or more faster is excluded there. The −8% and the −4% of the Atlantic for the same kind of whales both lie outside the range. A smaller difference, of 1% say, is not excluded.

**What this adds:** T-2273's own Pacific number with the same limit was +1% with a wide range (−10 to +5). Four new places, with enough days, give the same value and narrow it. That supports what T-2273 wrote: a faster pace by day belongs to some places and is no rule for the species.

- **This holds for intervals below 0.8 s**, which leaves out most large males, and for the hours 6 to 15 and 18 to 24. With all whales it is −3.5% (−7.7 to +1.3): the 9% of the entrance of the Gulf of Maine is still excluded, a 4% is not.
- **It does not explain why whales of one hour click alike.** We hoped to test that too. In our data that likeness itself is not clear, so nothing can be said about its cause.
- It says nothing for or against listening.

Owner @NikitaZhidkov, with Claude Code (Opus 5.6), [#2636](https://github.com/DenisSergeevitch/whales2human/pull/2636). [Plan](../../experiments/pacific-pace-hour/plan.md) public in commit `a9f9f56c1` before the score. A second agent of the same model [recounted it from the text of the plan](../../experiments/pacific-pace-hour/check.py) and asked for the [corrections](#corrections) below. No person has listened to the sound or checked the study.

## New dates from open sound

NOAA's Pacific Islands Fisheries Science Center left hydrophones near the sea floor for years. The sound is public, and this project had not used these places. We read short pieces of it over the net and kept none.

Six times on each of 6,798 days between 2009 and 2019 (6,450 of them with sound) the program looked for a steady row of clicks for six seconds: three times by day (6 to 15 h by the sun) and three times in the evening (18 to 24 h). Where it found one, it read 20 s there and 20 s a quarter of an hour before and after. It gives a pace only if one whale stands out from all other sounds.

| | |
| --- | ---: |
| Windows with sound | 34,525 |
| with a steady row | 1,480 (4.3%) |
| Pieces of 20 s read after that | 3,155 |
| with one whale that stands out | 768 |
| of these below 0.8 s between clicks | 576 |
| **Days by place and half of the day, the unit we count** | **427 in 264 weeks** |

[All pieces with time, pace and noise](../../experiments/pacific-pace-hour/pieces.csv) (3,155 rows, 3,151 different pieces, because four were read twice) and [all days with a mark for each window](../../experiments/pacific-pace-hour/days.csv) are free to use for other questions.

## The test

| Interval by day against evening | Published in T-2273 | Here |
| --- | --- | --- |
| Entrance of the Gulf of Maine, below 0.8 s | −8% (−9 to −6) | |
| Inside the Gulf of Maine, below 0.8 s | −8% (−12 to −3) | |
| Off Virginia to Florida, below 0.8 s | −4% (−6 to −2) | |
| **Off California and Mexico, below 0.8 s** | **+1% (−10 to +5)** | |
| Off California and Mexico, all whales | +14% (−5 to +33) | |
| **Four places in the Pacific, below 0.8 s, planned** | | **+1.0% (−1.4 to +3.5)** |
| **Verdict** | | **4% or more faster by day is excluded** |

The rows below 0.8 s were counted in T-2273 [after its score](https://github.com/abarsegov/whales2human/blob/71381cafb97502411a4ff93bb1f9434091c13e50/experiments/daylight/after.txt). With all whales its planned test inside the Gulf of Maine did not confirm a difference (−4%, −12 to +5). Off Virginia to Florida 3,534 of the 5,003 whales are from Blake Escarpment, and without them −1% (−5 to +2) is left.

Could we have missed it? On made-up whales with our own days a true 4% below the limit of 0.8 s is called "faster by day" in 95% of studies and wrongly excluded in 2.5%. With no difference the rule says "faster" in 2 to 3%. If all whales, slow ones too, were 4% faster by day, some slow ones would cross the limit and only about 3.3% would be seen. That is still outside our range.

[A second count](../../experiments/pacific-pace-hour/recount.txt) with other code gives the same +1.0% (−1.4 to +3.6). In 406 of 1,000 shuffles chance gives as much. The second agent's own program gives +1.0% (−1.5 to +3.5), and the same when whole recorder deployments are drawn (−1.5 to +3.7). Without any one deployment it is +0.4 to +1.7% ([output](../../experiments/pacific-pace-hour/check.txt)).

| By place | Day against evening | Units by day, evening |
| --- | ---: | ---: |
| Wake | +0.6% (−5.0 to +6.4) | 46, 37 |
| Saipan | +2.1% (−1.1 to +5.0) | 99, 97 |
| Pearl and Hermes Reef | −0.3% (−5.2 to +4.8) | 80, 59 |
| Kauai | +5.2% (−9.3 to +25.7) | 3, 6 |

No place alone settles it, except Saipan, where 4% is outside. Without any one place the sum stays between +0.2 and +1.7%.

## What the program hears

Tested with real clicks of clear whales put into real quiet sea ([output](../../experiments/pacific-pace-hour/plant.txt)).

- **Misses:** a whale 14 dB over the noise is measured in 67% of cases, at 12 dB in 34%. With one other whale around 33%, with four 8%.
- **Inventions:** hardly any. The interval is right within 4% for nine whales in ten above 10 dB, by day and in the evening. In company no pace was off by more than 8%, but that is measured against the *nearest* whale we put in. With one other whale it is a real test: about 99 paces, none off, where blind guessing would miss 42%. With four others there are only about 24 paces and guessing would miss 16%, so it says little.
- **Crowds** can bend the result a little. One whale by day against three to five in the evening, all at the same pace, gives a false +1.6% (+0.1 to +3.2). A true −4% hidden that way would look like −2.4%, still outside our range. But the range moves from study to study: with such a crowd **a true 4% would be wrongly excluded in about 3 of 10 studies**, not in 2.5%. The counts do not point to an evening crowd. A piece holds 42 short sounds by day and 34 in the evening (middle values).

## Tried to break it

Chosen after the score ([output](../../experiments/pacific-pace-hour/after.txt)).

- **Another way to measure.** [A second program](../../experiments/pacific-pace-hour/second.py) uses no rows. It asks after which lag the loudness of a piece repeats, and so also reads pieces in which no whale stood out. Where both give a pace they agree within 8% in nine of ten. It gives **+1.0% (−1.1 to +3.2)** on 674 units. Pieces our program had to leave out give +1.9% (−0.6 to +4.5). This measure is easier to fool: when a piece holds few sounds, even [random ones](../../experiments/pacific-pace-hour/check_noise.txt) often pass its limit, and such noise pulls a difference towards zero. Without the 372 left-out pieces that hold fewer than 30 sounds it is +0.5% (−1.7 to +2.7), so 4% stays excluded.
- **Another way to count.** With each pace against the usual one of the same 15 days, as T-2273 does, it is +3.0% (+0.4 to +5.8), so if anything slower by day.
- **Another limit for large males.** From 0.65 to 0.9 s it stays between +0.3 and +1.7%.
- **Years.** Before 2015 −2.6% (−6.7 to +1.7), later +2.8% (−0.3 to +5.7). The early years alone would not exclude 4%.
- **Noise and company.** Quiet or noisy, few or many sounds: +0.5 to +2.2%.
- **The clock of the recorder.** The files name no time zone. Read as world time, the evening chorus of fish and shrimp comes after sunset at all four places ([table](../../experiments/pacific-pace-hour/clock.txt)). So the hours are right.
- **Are they sperm whales?** We looked at pictures of 40 pieces drawn at random. All show rows of short broad clicks, none a tone or a machine. That is one look by a language model. If some paces were other sounds without a daily rhythm, a true 4% would still be excluded as long as a third of them are sperm whales.

**One planned check did not stay quiet.** Two false splits should show nothing. The one inside the day does (−0.2%). Inside the evening intervals were 3.2% shorter before 21 h than after it (0.1 to 6.7). It is one of about a dozen rows, so it may be chance. It may also mean that the pace changes late in the evening.

## A lead: large males by evening

Slow rows, 0.8 s or more, make up 20% of the units by day and 30% in the evening, 9 points apart inside deployments (1 to 15). [Large males click more slowly](https://doi.org/10.1002/rse2.278). So they may come, or hunt, more in the evening here. We found this after the score. Off Monterey a [planned test](monterey-night.md) looked for the opposite, fewer slow rows by night, and did not confirm it. It matters for others: **a difference in the mean pace of all whales can come from who is there and not from how they click.** T-2273 made this check, and its result stood.

**Who is heard when was studied before.** [Merkens, Simonis and Oleson 2019](https://doi.org/10.3354/esr00960) marked sperm whales by hand in recordings of the same network from 2005 to 2013, these four places included. Over all data they were heard more at night. The authors call the effect minor, and Wake is one of the places where their second set of models shows more by day. In our sample a steady row turns up in 4.7% of the windows by day and 3.9% in the evening. That is no contradiction and no measure of how many whales are there: our program needs one whale that stands out from the others.

## What it cannot show

- **After midnight.** We listened from 6 to 15 and from 18 to 24 h only. At the entrance of the Gulf of Maine the interval is longest around midnight.
- **Single whales.** One whale may give several units, and a change in one whale cannot be told from a change of whales.
- **Whales in dense company** are mostly missed by the first program.
- **Whether the clock explains a shared pace.** Pieces 1 to 3 hours apart are alike by +0.16 (−0.08 to +0.41, 48 pairs), and by +0.17 with the clock taken out. In the Atlantic it was +0.15 to +0.5. We can neither confirm nor deny it here.
- **That the Pacific differs from the Atlantic as a whole.** T-2273 found nothing at four Atlantic places either: Hatteras, Jacksonville, Savannah Deep and the Virginia Canyons.

**For tests of calls:** a pace after a call should still be compared at like hours where the day matters. That has to be checked at each place and cannot be taken from the Atlantic.

**What would refute it:** a new set of 300 site-days in the western or central Pacific with an interval 4% or more shorter by day.

**Next.** The recordings hold much more: a steady row of clicks on one day in six at these places, although we listened for 36 seconds a day, and groups with several voices. The hours after midnight and the lead about large males can be tested on the places we left out, among them Hawaii Island, Tinian and Pagan.

## Repeat it

From `experiments/pacific-pace-hour`, Python 3.12 with numpy 1.26.4 and scipy 1.15.3, and ffmpeg for the steps with sound.

```sh
python3 -I score.py supply       # 427 units in 264 weeks
python3 -I score.py worlds       # made-up whales, 15 seconds
python3 -I score.py score        # +1.0% (-1.4% to +3.5%)
python3 -I recount.py pieces.csv # the same, needs no numpy
python3 -I after.py              # checks chosen after the score
python3 -I second.py count       # the second way to measure
python3 -I check.py              # the second agent's count, needs no numpy
python3 -I check_noise.py        # both measures on random sounds
# from the sound
python3 -I sound.py list files.json
python3 -I sound.py take files.json out && python3 -I tables.py out     # 2.2 GB read, 50 minutes
python3 -I plant.py files.json                                          # 25 MB, 6 minutes
python3 -I second.py read files.json                                    # 0.5 GB, 12 minutes
# six files to compare with, see below
python3 -I sha_sample.py                                                # 3 GB read, SHA-256 of six files
python3 -I sample_positions.py                                          # their 43 pieces measured again
```

**Compare the intervals with the sound.** [sha256-sample.csv](../../experiments/pacific-pace-hour/sha256-sample.csv) pins six files by SHA-256: for Wake, Saipan and Pearl and Hermes Reef the two with the most measured intervals. They are chosen for that and are not a random sample. Each was read whole once and has the MD5 the archive gives. [sample-positions.csv](../../experiments/pacific-pace-hour/sample-positions.csv) says where their 43 measured pieces begin, in samples of the decoded file. **Use that column and not `second` of pieces.csv:** `second` is time by the recorder's clock, and the recorder pauses. Read again from the archive with the same program, all 43 give the same interval and number of clicks ([output](../../experiments/pacific-pace-hour/sample_positions.txt)). That repeats the reading, not the method.

**Credit.** NOAA Pacific Islands Fisheries Science Center (2021), *Pacific Islands Passive Acoustic Network (PIPAN) 10kHz Data*, NOAA National Centers for Environmental Information, [doi:10.25921/Z787-9Y54](https://doi.org/10.25921/Z787-9Y54), accessed 24 December 2026. Public domain (CC0 1.0) by the [data.gov record](https://catalog.data.gov/dataset/pacific-islands-passive-acoustic-network-pipan-10khz-data). Names, sizes and MD5 of the files behind the 3,155 pieces, as the archive lists them: [files.csv](../../experiments/pacific-pace-hour/files.csv). No sound is passed on. That sperm whales are heard at these places, and more by night over the whole network, was known from [Merkens, Simonis and Oleson 2019](https://doi.org/10.3354/esr00960). Slow clicking as a sign of large males: Solsona-Berga and colleagues 2022. Full entry: [S2636P](../../SOURCES.md#s2636p-pacific-islands-recordings-of-noaa). The question and its first answer are @abarsegov's.

## Corrections

24 December 2026, after the second agent's review. The planned number and verdict are unchanged.

- **Title and opening.** They said that whales of the western and central Pacific "do not click faster by day". The limits (0.8 s, four places, 4% or more) are now in both. That a daily pace is no rule for the species was presented as new. T-2273 had already said so.
- **Pacific row.** Only the +14% for all whales was shown. T-2273's number with our limit, +1%, was missing here and in the plan.
- **Shuffles.** The first version said 374 of 1,000 ([kept](../../experiments/pacific-pace-hour/recount-first.txt)). That program gave another number on every run (374 to 411), because the order of a set changes. It is fixed and now gives 406.
- **Place in the file.** Nothing said that `second` in pieces.csv is clock time and not a place in the sound. Found while preparing the checksums that @DenisSergeevitch [asked for](https://github.com/DenisSergeevitch/whales2human/pull/2636#pullrequestreview-6496716530).
- **Added:** the 3 in 10 studies with a crowd, the weak spots of the two tests of our measures, the hours at which Merkens and colleagues heard whales, and the terms of the sound.
