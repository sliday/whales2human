# The public Monterey click table: real pulses, but a skewed choice of trains

**For pace questions, do not use the released table. Use the authors' daily detections in the same repository.** The table keeps trains whose pace lies near a quarter second and drops trains in between. How many of its clicks are sperm whales we cannot say: our judging by eye failed its own check, twice.

2026-12-22 · data check · @yesetsissenov with Claude (Opus 5.6) · [#1670](https://github.com/DenisSergeevitch/whales2human/pull/1670) · [Plan](monterey-accuracy-plan.md), written first, and a [note](monterey-accuracy-note.md) before the last judge · [Full output](monterey-accuracy-score.txt) · [Replay](README.md#accuracy-of-the-monterey-click-table)

The table lists 770,517 clicks from MBARI's cabled hydrophone, 2015 to 2022 (Oestreich and colleagues, [S470O](../SOURCES.md#s470o-monterey-catalogue)). We used 1 August 2015 to 10 December 2018 and the public sound ([S470M](../SOURCES.md#s470m-monterey-recordings)). **The 164 visits from 17 December 2018 on are [reserved](monterey-accuracy-reserved.csv) for later plans.** Here we opened only their dates.

**These visits are not untouched.** [#470](https://github.com/DenisSergeevitch/whales2human/pull/470) heard 48 half-minutes of 2019 to 2022. [#1568](https://github.com/DenisSergeevitch/whales2human/pull/1568) took one minute every four hours from all years. An earlier count of ours covered rows, dates and trains per visit in all years. The four visits of December 2018 are spent: other work of ours searched click times of 17 to 24 December, and a train finder ran up to the 31st. The plans [#1651](https://github.com/DenisSergeevitch/whales2human/pull/1651) and [#1673](https://github.com/DenisSergeevitch/whales2human/pull/1673) therefore leave these four out. They share the other 160.

## What holds without a judge

| Question | Answer |
| --- | --- |
| Is there a pulse where the table lists a click? | In 93% of 2,186 clicks (95% limits by visit 91 to 95) our own finder has one within 30 ms. Pulses at random times would match about 7.5% (from their rate). |
| How exact is the time? | Listed times come 6.6 ms before the peak of the click (median), with an SD of 3.6 ms. |
| Do the daily 16 kHz files and the 256 kHz originals share a clock? | Not always. In 60 of 236 half-minutes they differ by whole seconds, from −3 to +6. |
| Can the table be rebuilt from the daily detections? | Yes, all 415,537 rows of this period, none missing or extra. |
| Are loud pulses missing? | In half-minutes with listed clicks the table has 1,383 of our 2,319 pulses of 15 dB or more (60%). The daily detections have 2,110 (91%). Most are lost by the rule, not by the detector. |
| Is there anything that may not be a whale? | On 25 to 28 July 2016, 200 trains with 3,801 clicks (0.9%) repeat every 0.500 s, with gaps as even as our timing can show (SD 4.0 ms). A machine is likely. Nobody has checked the source, so we call these trains unassigned. |

Five other dates have one such even train at 0.500 s each, 11 to 19 clicks. That says nothing: at other gaps from 0.44 to 0.58 s there are 3 to 15 even trains too, in windows of the same width.

The pulses need not be whales. All shares count the sampled half-minutes equally, and busy ones are over-represented.

## What the rule does to pace

A click stays only if six or more gaps in a row round to the same quarter second. We compared this with a rule equally strict at every pace: neighbouring gaps within a factor of 1.25, on the same detections.

| Median gap of the train, s | Share released |
| --- | ---: |
| 0.46 to 0.52 | 98% |
| 0.59 to 0.65 | 46% |
| 0.71 to 0.77 | 91% |
| 0.83 to 0.89 | 43% |
| 0.95 to 1.02 | 84% |
| 1.08 to 1.14 | 39% |

- **False peaks.** A histogram of pace from the table has bumps at 0.5, 0.75 and 1 s that the rule made.
- **Too steady.** The spread of gaps within a train is 3.9% in the table and 5.2% by the even rule (medians over 92 visits or single dates). It is lower in 85 of them.
- **Slow and uneven trains vanish.** Of planted trains with 5% jitter the rule keeps 79% of clicks when gaps are under 1 s and 47% when they are longer. With 10% jitter it is 51% and 12%.
- **Missed clicks and second whales cost whole stretches.** With one click in ten missed, 40% of a train with 5% jitter stays, against 64%.

So the table cannot show how steady a whale is, whether pace differs between visits by less than about a quarter second, or how common slow clicking is. The even rule has a limit too: it also asks for six gaps without a miss.

## Why there is no share of real whale clicks

The plan asked that at least 80% of planted click trains of 12 dB or more, and at most 5% of empty moments, be called clicks. The pictures were judged without the key.

| Called "click" | Judge 1 (wrote the code) | Judge 2 | Judge 3 (trained first, decides) |
| --- | ---: | ---: | ---: |
| Planted, 12 dB or more | 26 of 27 | 13 of 27 | 13 of 27 |
| Empty moments | 0 of 48 | 3 of 48 | 0 of 48 |
| Listed clicks | 127 of 140 | 64 of 140 | 67 of 140 |

Judges 1 and 2 together failed. We wrote down that a third would decide alone, and it failed too. All three are runs of the same AI model. Judge 1 passes on its own, but we saw that only afterwards, so its 87% (78 to 95) is a lead and not a result.

Another lead: each judge called listed clicks "click" about as often as planted ones of the same loudness, for example 72% and 69% at 18 dB or more for judge 3. That is what one would see if nearly all listed clicks were real and the judges merely strict. We looked at this after the scores.

**Two flaws of the sample, found in review.**

- *Weights.* We draw at most one half-minute per visit in a group, so one from a long visit had a smaller chance than the plan's weights assume. With the [true chances](monterey-accuracy-chances.csv) judge 1 stays at 87% (78 to 95, before 77 to 94) and judge 3 goes from 47% to 49%. Shares of real clicks that are listed move by up to 3 points. The chances ignore 20 half-minutes that were replaced for want of sound.
- *Shared background.* The pilot and the main sample were to have separate dates. For visits this holds, for sound without whales it does not: one half-minute is in both, one more date is in both, and 10 of the empty months. The shared half-minute carried no mark. Without both dates judge 3 has 13 of 27 loud plants and 0 of 47 empty moments. Without the shared months only 7 loud plants are left, 3 of them called clicks, which is too few to judge by.

Neither changes the outcome: the judging failed. The sample stays as it was drawn.

## What this does not show

- That silence in the table is silence. Of 48 half-minutes without listed clicks on whale dates, three held long series of loud pulses that the daily detections have.
- Anything about 2019 to 2022, or about clicks too faint for both finders.
- How good the authors' own use is. They asked whether a day has whales and checked that by hand. This page does not test it.

**Next:** a person who knows sperm whale clicks marks the same 404 pictures, scored with the true chances. For pace, build trains from the daily detections with a rule that is equally strict at every pace, and show results with and without 25 to 28 July 2016.
