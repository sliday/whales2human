# Plan: do hunting sperm whales click faster by day in the Pacific too?

Written on 24 December 2026, before any pace was compared with the hour of the day. Owner @NikitaZhidkov, with Claude Code (Opus 5.6). New sound: nobody in this project has read these recordings.

## Why

A hunting sperm whale clicks about twice a second. Two whales heard within the same hour or two [click at a similar pace](https://github.com/DenisSergeevitch/whales2human/pull/1978). That looks like contact. It could also be a clock: if all whales click faster at noon than at midnight, one whale tells us about another without either knowing.

@abarsegov asked this in [T-2273](https://github.com/DenisSergeevitch/whales2human/pull/2273) (open). By day whales left less time between clicks than in the evening, in planned tests:

| | Interval by day against evening |
| --- | --- |
| Entrance of the Gulf of Maine, 2023 to 2025 | −9% (−13 to −4), and −8% for intervals below 0.8 s |
| Off Virginia to Florida, nearly all from one of seven places | −4% (−6 to −2) |
| Inside the Gulf of Maine | not confirmed |
| Off California and Mexico, 471 whales in 22 weeks | **+14% (−5 to +33)**, not confirmed |

So the Atlantic says faster by day, and the only Pacific test points the other way and is too small. Off Monterey slow trains were first [rarer by night](../../theories/failed/monterey-night.md), then that was not confirmed. **Fresh dates from another part of the Pacific can settle whether the day sets the pace of the species.**

| If | Interval by day |
| --- | --- |
| daylight sets the pace of hunting whales everywhere | 4 to 9% shorter |
| it is a matter of the place (its food, its depth) | anything, and nothing on average over four places |
| the Pacific is the other way round | longer |

**This is about a shared situation. No outcome would show that whales listen to each other.** A yes would mean that every test of a whale's pace after a call has to compare like hours. A no would remove the clock as an explanation there.

Closest work and what differs: T-2273 asks the same with recorders that tell directions, in the Atlantic. T-1673 (Monterey) counts slow trains. Ours is one hydrophone per place, another ocean, another program, 27 deployments. No shared date and place with any table of the project that we found: PIPAN appears once in [SOURCES.md](../../SOURCES.md), for five clips off Hawaii Island, a site we do not use.

## The sound

NOAA Pacific Islands Fisheries Science Center (2021), *Pacific Islands Passive Acoustic Network (PIPAN) 10kHz Data*, [doi:10.25921/Z787-9Y54](https://doi.org/10.25921/Z787-9Y54), public bucket `noaa-passive-bioacoustic`, folder `pifsc/audio/pipan_10/`. One hydrophone near the bottom, 10,000 samples a second, in blocks of 75 s with their own times, many with pauses between.

- **Places:** Wake, Saipan, Pearl and Hermes Reef (`phr`), Kauai. [Merkens, Simonis and Oleson 2019](https://doi.org/10.3354/esr00960) found sperm whales at all of them. We took these four after a trial of 150 random days at nine places had shown where a pace can be measured at all. We looked at counts only.
- **Not used:** three deployments that shaped the program (Ladd Seamount 2007, Saipan 2011, Wake 2010), other places, and the first 2 days of every deployment.
- **Sample:** all days of the 27 remaining deployments, 2009 to 2019. Program: [sound.py](sound.py), committed before the sample was taken (`d02d48b71`). It reads short pieces by byte range and keeps no sound.

## Every rule

1. **Solar hour:** the time in the file, taken as UTC, plus longitude / 15 (Wake 166.6, Saipan 145.3, Pearl and Hermes −175.6, Kauai −159.5). By day is 6 to 15 h and evening 18 to 24 h, as in T-2273.
2. **Peeks:** on each day one at a random moment in 6–9, 9–12, 12–15, 18–20, 20–22 and 22–24 h. If the recorder sleeps then, the next sound within 20 minutes, still inside the same half of the day. A peek is 6 s.
3. **Short sounds:** energy at 2 to 4.7 kHz in steps of 1 ms, mean of three steps, 9 dB or more over the median of 2 s, the highest within 30 ms either way, at most 25 of the 61 ms around it within 6 dB of the peak. What follows or precedes a louder one by less than 0.12 s counts as its reflection.
4. **Row:** the longest series in which each gap (0.35 to 1.6 s) is within 15% of the one before. A gap may be double, for a click not heard, but never two in a row.
5. **After a peek** with a row of 5 or more, where at some loudness limit 70% of the sounds above it belong to the row and the gaps vary by 0.15 or less (standard deviation of logarithms), we read 20 s at that place and 20 s about 15 minutes before and after.
6. **Pace of a piece:** the usual (median) gap of a row of 8 clicks or more over at least 5 s, where at some loudness limit at least 80% of the sounds above it belong to the row, and the gaps vary by 0.012 to 0.12. Steadier rows are machines. So a pace is only given if one whale stands out. Of several limits the one with the longest row counts.
7. **Unit:** the mean log pace of one place, one solar day and one half of the day, from **intervals below 0.8 s only**. Longer ones are left to large males, who may come at other hours. T-2273 gives −8% and −4% for this same cut.
8. **Difference:** by day less evening inside each deployment, deployments joined with weights n1·n0/(n1+n0). Interval: 4,000 draws of whole weeks of a place.
9. **Verdicts**, both can hold together:
   - **Faster by day:** the 95% interval lies below 0, the difference is 2% or more (crowds alone can make one or two, see below), and it stays below 0 without any one place. **Slower by day:** the mirror.
   - **4% or more is excluded:** the 95% interval lies above −4%.
   - Neither: **undecided**.

Scored once by `python3 -I score.py score`. [score.py](score.py) was tried on made-up tables only.

## What the program can and cannot hear ([output](plant.txt), [program](plant.py))

Real clicks of 16 clear whales were put into 90 quiet pieces of real sea, at known intervals.

| | Pace found | Error of the interval |
| --- | ---: | ---: |
| One whale 12 dB over the noise | 34% | +0.3% |
| 14 dB, 17 dB | 67%, 82% | +0.1%, 0.0% |
| 10 dB | 5% | +6%, up to +40%: missed clicks |
| Interval 0.42 s by day, evening | 57%, 50% | −0.2%, +0.1% |
| 0.60 s | 65%, 65% | −0.3%, −0.1% |
| 0.79 s | 72%, 71% | +0.1%, 0.0% |
| With 1, 2, 4 other whales | 33%, 13%, 8% | none of the paces off by more than 8% |

- It misses most whales in company and most faint ones. It hardly ever invents an interval. Faster whales are missed a little more often, by day and in the evening alike.
- It cannot tell whales apart, count them, or say where they are. A dive may give two pieces, and one whale may give several units.
- **Planted fault:** nobody changes pace, but by day one whale is heard and in the evening three to five. The program then makes the day +1.6% (+0.1 to +3.2) *slower*. So crowds can move the result by one or two percent, less than the 4 to 9% we ask about.
- Another species is unlikely below 5 kHz at these gaps, but no person has listened.

## Counts, before the score ([output](supply.txt))

The sample read 6,798 site-days (2.2 GB), every day of these deployments. In 1,480 of the 34,525 windows heard (4.3%) a peek had a steady row. 768 of the 3,155 pieces read after a peek gave a pace, 576 of them below 0.8 s. The other 2,387 pieces gave none, by rule 6.

| | Windows heard | With a row | Units by day | Units in the evening |
| --- | ---: | ---: | ---: | ---: |
| Wake | 6,661 | 342 | 46 | 37 |
| Saipan | 12,541 | 492 | 99 | 97 |
| Pearl and Hermes Reef | 11,257 | 593 | 80 | 59 |
| Kauai | 4,066 | 53 | 3 | 6 |
| **All** | **34,525** | **1,480** | **228** | **199** |

**427 units in 264 weeks.** The middle interval is 0.60 s with all paces, and the spread of the units is 12%. T-2273 had 22 weeks in the Pacific.

**Is the clock right?** The files name no time zone. With our reading the noise at 2 to 4.7 kHz peaks between 18 and 21 h solar time in nearly every deployment and at each of the four places ([table](clock.txt)). That is the evening chorus of fish and shrimp, so the hours are right.

Table [pieces.csv](pieces.csv), SHA-256 `fc2896019aa9e13f7afbcc606f8ae7070cae3ddeb91686ffe3be87058e46f679`, and [days.csv](days.csv), `359f02cfcbf6c3e484eaa4f521a5bdfa9224b0116317cf0b43112bb45d0510db`.

**Seen so far:** counts, the spread of all paces together without the hour, and the paces of the three shaping deployments. While shaping we saw the clock times of those 40 paces, but did not sort them.

## Made-up whales ([output](worlds.txt))

1,000 studies each with our own days, weeks and halves, and the real spread.

| | Faster by day | Slower by day | 4% or more excluded | Undecided |
| --- | ---: | ---: | ---: | ---: |
| no difference | **1.8%** | 1.9% | 96% | 2.5% |
| no difference, every unit on its own | 3.2% | 3.5% | 93% | 4.2% |
| 9% or 8% faster by day | **100%** | 0% | 0% | 0% |
| 5% faster | 99.7% | 0% | 0% | 0.3% |
| 4% faster, the smaller published value | **95%** | 0% | 2.5% | 2.1% |
| 3% faster | 76% | 0% | 16% | 8.7% |
| 8%, but only in half of the weeks | 93% | 0% | 3.0% | 4.1% |
| **fault:** crowds alone make the day 1.6% faster | **28%** | 0% | 59% | 13% |
| **fault:** 4% is real, crowds hide 1.6% of it | 57% | 0% | 31% | 13% |

So chance alone rarely gives a yes, and the published sizes are nearly always found. The planted crowd is the weak spot: a result near 2% would not be read as a day.

## Also reported, without a vote

All paces with large males. Each place alone and left out. Quiet and noisy pieces. Pieces with few and with many sounds (few: nearly alone). Two false splits, inside the day and inside the evening, where nothing should show. The curve over the six windows. And the question behind all this: how alike two pieces 1 to 3 and 3 to 18 hours apart are, against pieces at the same hour 1 to 7 days apart, before and after the clock is taken out.

## What it cannot show

- Why. Food that rises at night, light, depth and other whales at other hours look the same here.
- That a single whale changes its pace. A recorder knows no individuals.
- Anything about listening, or about whales that are silent, faint or in dense company.

---

**Note added after the score, 24 December 2026. Nothing above was changed.** The first table gives T-2273's Pacific result for all whales only. With the limit of rule 7 (intervals below 0.8 s) T-2273 has +1% (−10 to +5) there, 128 whales by day and 246 in the evening, and −8% (−12 to −3) inside the Gulf of Maine. So its like-for-like Pacific number did not point the other way. "None of the paces off by more than 8%" in company is measured against the nearest planted whale and says little with four others. See the [corrections](../../theories/failed/pacific-pace-hour.md#corrections).
