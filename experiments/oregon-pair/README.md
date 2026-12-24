# Sperm whales at Oregon Offshore: a second site, and what its two hydrophones can tell

22 December 2026, @yesetsissenov, [#1778](https://github.com/DenisSergeevitch/whales2human/pull/1778). A source and its method. **Exploratory.** Nobody has listened to the sound yet.

**OOI's seabed station off Oregon is free to use and hears sperm whales often: in about 40% of files in April to June 2024, 48% in July and August 2024, and 10% in October to December 2023.** We removed the station's own sonar pings, lined up its two hydrophones and wrote a train finder. **Our first limits failed on untouched autumn files**, because they took a faint noise of the station for whales. The corrected ones gave 0.98 false trains per 10 hours of shuffled clicks on the next untouched files. The limit was 1, but the 95% interval is about 0.2 to 2.2, so **we cannot say that they meet it**. Blind judges confirmed only 3 of 10 trains that both hydrophones were needed to find. So a file counts here only if one hydrophone alone finds a train too.

**Good for:** a second place for sperm whale presence and click timing, for example to repeat our Monterey plans [#1651](https://github.com/DenisSergeevitch/whales2human/pull/1651) and [#1673](https://github.com/DenisSergeevitch/whales2human/pull/1673) in other water.

![Share of files with a sperm whale train, by date](presence.svg)

## The source

- **Place:** NSF Ocean Observatories Initiative, Oregon Offshore, 44.369° N 124.954° W, 581 m deep. Two hydrophones on one seabed package, HYDBBA105 and HYDBBA110, 64 kHz, five-minute files of about 38 MB ([S-OOI](../../SOURCES.md#s-ooi-oregon-offshore-hydrophones)).
- **Both have files** on 293 dates, 30 August 2023 to 15 August 2024, but those before 5 October 2023 are nearly all empty. HYDBBA105 also runs before and after.
- **Terms, as read on 22 December 2026:** "All OOI data are freely available to everyone who has an Internet connection. The only requirement for use of OOI data is to acknowledge OOI as its source, provide citations where appropriate, and include acknowledgment of the US National Science Foundation's support." No named licence is given. So this folder has counts and times we computed, and no sound.
- **Not new:** [Ferguson, Clayton and Sakai (2023)](https://doi.org/10.3389/fmars.2023.1025464) already annotated sperm whale clicks on OOI's Pacific Northwest hydrophones to test acoustic indices. We found no published table of sperm whale dates for this package, after a short search.

## Presence

| Sample, five-minute files | Files | Files with a whale | Possible, not counted | Dates with a whale | Whale-minutes | With two or more at once | Stays |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 5 Oct to 31 Dec 2023, both hydrophones | 606 | 61 (10%) | 31 | 22 of 67 | 229 | 59 (26%) | 14 |
| 1 Apr to 28 Jun 2024, hydrophone 105 | 1,577 | 634 (40%) | | 72 of 87 | | | 12 |
| 150 of these, both hydrophones | 150 | 61 (41%) | 11 | | 268 | 105 (39%) | |
| 5 Jul to 15 Aug 2024, both hydrophones | 356 | 172 (48%) | 48 | 30 of 41 | 802 | 475 (59%) | 8 |

Autumn is the thin season here, but it is one autumn, and stays are few. Noise does not explain the gap: it has the same median in autumn and spring (51 and 52 dB at 2 to 7.4 kHz, not calibrated), and at every noise level autumn has far fewer files with whales ([output.txt](output.txt)).

[dates.csv](dates.csv) has one row a date: files read, files with a whale, possible files, whale-minutes, minutes with two or more at once, files with knocking, and stay id. Minutes come only from files read on both hydrophones. [files.csv](files.csv) has every slot, and [inputs.csv](inputs.csv) the name, size and SHA-256 of every sound file.

- **Stay:** a run of files with a whale, at most 24 hours from one to the next. **Count stays, not dates**: whales remain for days or weeks. Missing files can split a stay, and an even sample can miss a short one.
- **Whale-minute:** a train has ten clicks or more in that whole minute.
- **Two or more at once:** two trains sound together from two directions. In the time they share, each has ten clicks or more, and there their median delays differ by at least 0.03 ms. For three or more, this holds for every two of them. If the trains are real, this is a minimum: whales on one cone around the pair share a delay.
- **Corrected on 23 December, after review.** Our first count never asked whether the trains overlap, so one whale heard twice in turn, its delay drifting, could count as two. It gave 61, 110 and 479 minutes in the order of the table, and up to five at once. Now it is 59, 105 and 475, and up to four. The new rule uses the ten clicks and the 0.03 ms we already had. No other count changed.

## Does it work?

| Check | Spring, corrected rule, limits chosen here | Autumn, first rule, untouched | Autumn, corrected here | July to August and one September file, corrected rule, untouched |
| --- | ---: | ---: | ---: | ---: |
| Files taken for whales, counted or possible | 72 of 150 | **157 of 606** | 92 of 606 | 220 of 357 |
| False trains per 10 h of shuffled clicks, limit 1 | 0 | **1.78** | 0.92 | **0.98** |
| 95% interval, whole files redrawn | none found in 62 files | | 0.40 to 1.57 | 0.23 to 2.15 |
| 95% interval, if false trains were independent | 0 to 0.36 | 1.46 to 2.14 | 0.70 to 1.18 | 0.57 to 1.57 |
| The same in dense noise | 5.2 | 3.4 | 3.6 | **10.8** |
| Planted whale-minutes found by the pair, limit 80% | 93% | 93% | 92% | not planted |
| Found by hydrophone 105 alone | 59% | 58% | | not planted |
| Files with the station's knocking | 14% | | 17% | 13% |

- **Spring by the first rule:** 76 files, 0.18 false trains per 10 h, 96% of plants found.
- **0.98 is not a pass.** It is 17 false trains in 173 hours, from 7 of 105 files, 8 of them from one file. The 20 shuffled copies of a file are not independent, so the interval from redrawn files is the fairer one. Both reach above the limit of 1. We did not change any limit after this.
- **What failed in autumn.** 65 of 157 files rested on faint, uneven pulses, in 44 of the 65 with a train from the one spot where the station's knocking sits. The first rule let sparse uneven trains through. The corrected rule asks for a higher score, a whale-like spectrum, and never takes an uneven train from that spot.
- **Shuffled clicks miss real noise.** They ask whether chance makes a train. They cannot see a ship or a machine that makes one. The judges below can.
- **Guard for the knocking on one hydrophone.** Without it, 105 alone claims 15 files that the pair rejects (of 309 claims). With it, 1 of 269. It costs 26 files where the pair agrees.
- **Blind reading of pictures.** Fresh AI judges (Claude Opus) saw 30-second stretches as a spectrogram, click times and simple measures, two judges a set in opposite order, without our labels. [judges.csv](judges.csv) lists all 80.

| Drawn as | Set | Both judges: sperm whale |
| --- | --- | ---: |
| Train, found by 105 alone too | July to August | **10 of 10** |
| Train, only the pair finds it | July to August | **3 of 10** |
| Train the rule rejects | July to August | 3 of 10 |
| No train | July to August | 1 of 10 |
| Train, first rule | spring | 20 of 20 (16 found by 105 alone too) |
| Knocking | spring | 0 of 10 |
| No train | spring | 0 of 10 |

The two judges of a set never differed on "sperm whale or not". They are the same kind of model, so that is weak evidence. All seven unconfirmed trains are from 9 to 12 August 2024, in what the judges describe as ship noise or weak pulses. We made "found by 105 too" a condition after seeing this, so it has no untouched check yet. It is strict: it drops real faint whales. **A person who knows these clicks still has to listen.**

## Method

Every constant is in [pair.py](pair.py). In words:

1. **Read.** Join the packets of a file and do not place them by their time stamps, which are rounded to 10 ms. Subtract the median. In some slots the two files start 0.25 s apart (a lost packet): when the starts differ by more than 20 ms, shift the second file by the difference.
2. **Clicks.** Even out 3 to 8 kHz (300 Hz edges) by the file's own median spectrum. Average the envelope over 17 samples and divide it by its median in 2 s blocks, itself a running median of five blocks, joined by straight lines. A click is a peak of 3.3 or more that is the largest within 5 ms, at most the 2,500 loudest a file.
3. **Sonar pings.** The package sends a ping every 1.4354 s. Find peaks of 5 or more at 26.5 to 30.5 kHz, at most the 1,500 loudest, and fold them at periods of 1.42 to 1.46 s in 2 ms bins. If at least 35% of the beats have a pulse, drop clicks from 7 ms before to 13 ms after each beat. Repeat up to four times, each time without the pulses within 4 ms of the last beat. Then, also up to four times, drop clicks that keep such a strict period themselves (25% of beats, within 4 ms). No beat is sought among fewer than 20 peaks.
4. **Clock.** The ping comes from one fixed place, so its delay between the hydrophones (8 to 24 kHz, 4 ms before to 12 ms after, match above 0.3) shows how the two recordings are shifted. Fit a line through the pings of a file. The ping repeats itself every 2.76 ms, so group the delays within 0.15 ms, 15 pings or more, and take the group with the best mean match. Fit four times, each time leaving out pings more than three robust standard deviations (and 0.002 ms) off the line. Without such a group there is no clock: delays stay raw, no uneven train is a whale and no knocking is sought. The line fits to about 4 microseconds.
5. **Delays.** Match each click's wave, 1 ms before to 4 ms after, on the other hydrophone within 15 ms. Keep a match of 0.4 or more and subtract the clock line. If the median whale delay is outside −0.45 to 0.95 ms and one ping repeat of 2.76 ms brings it inside, shift by it.
6. **Trains.** Find the most likely chain of clicks. A link gains the log of how much better "the next click of this whale" explains a click than the local click rate (±10 s) and the file's usual levels and delays do. Intervals run from 0.28 to 1.7 s, up to two clicks may be missed in a row (chance to hear one: 0.85), and no gap exceeds 4 s. From click to click the log interval changes by 0.05 (one in ten: 0.15), the level by 3 dB (9 dB), the delay by 0.012 ms (one in twenty: 0.08). From click to click the log interval never changes by 0.4 or more. The click rate is taken as at least 0.15 a second. A new chain costs 2. A train needs ten clicks and a score of **50 on both hydrophones, or 25 on one**. On both, a train with uneven intervals (5% or more, step 7) needs 120. Take the best, remove its clicks and all within 12 ms, and repeat, for up to 20 trains on both and 8 on one. On one, only the first five can be whales.
7. **Sperm whale?** Take the change of the log interval from each interval to the next, without its sign. **Leave out changes of 0.3 or more**, which missed clicks make. **If four or fewer are left, the change counts as 0**, so the train is not a whale and not uneven. Otherwise their median must be above 0.2% and below 5%. On the pair it may be 5% or more, if the score is 120 and at most 2.5 matched clicks a second share the train's delay within 0.03 ms. The clicks stand out over the noise 10 ms before them by at least 3 dB more at 4 to 10 kHz than at 18 to 26 kHz, and at 6 to 8 kHz by at most 4 dB less than at 4 to 6 kHz.
8. **Knocking.** Some files hold a dense uneven noise, about five knocks a second, always at 0.31 ms: the package or something beside it. A train at 0.31 ± 0.05 ms whose intervals change by 5% or more is never a whale. If one has a score of 200, the file has knocking and other trains at that delay need 1,000. **On hydrophone 105 alone** (`lone()`), a file is flagged and not counted if all three hold: more than 2.5 clicks a second are left after step 3; the median click stands out over the noise 10 ms before it by at least 5 dB more at 2 to 6 than at 8 to 14 kHz; and no train has a score of 200 with a change below 5% (step 7).
9. **Count.** A file holds a whale if the pair and hydrophone 105 alone both find one. If only the pair does, it is possible. If only 105 was read, step 8's flag must be off.
10. **Echoes.** Within a minute, a train is an echo if half its clicks follow a stronger train's clicks by 5 to 790 ms, or half the stronger train's clicks are followed by its own, within 4 ms of one lag that drifts by at most 2 ms a second. Trains with fewer than eight clicks are not compared.

**How the limits were set.** The first rule was chosen on spring, with the plants and shuffled clicks shown for spring. We recorded hashes of program and limits, chose the autumn files from the calendar, and only then opened autumn. After it failed we changed three things: the score of 120 for uneven trains, the comparison of 6 to 8 with 4 to 6 kHz, and no uneven whale at 0.31 ms. We recorded hashes again before opening July and August. The hashes were not public at either time. The condition of step 9 came last. In [files.csv](files.csv), `first_rule` keeps the first answer for every file read on both; the program here cannot compute that column. [pair.py](pair.py) gave the same answers as the first program on all 756 files read on both hydrophones in spring and autumn, before the change, but that test used saved click tables, not sound.

**A fault the full replay found.** Until 23 December `pair.py` rounded click times to 32 bits before matching them on the second hydrophone, a shift of up to two samples. The program that made the tables rounded after it. From sound, 2 of the first 257 slots of both hydrophones came out different (12 October 2023 17:40 and 18 October 2023 18:50). The program now rounds after matching, and all 1,113 such slots agree. No number in the tables came from the fault.

**Planted trains:** clicks of 60 s from 31 development dates at [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), two of its channels standing for the two hydrophones, added to 12 real Oregon files without a whale at the loudness of ADEON's whale-minutes. A train is found if at least 70% of a chain's clicks, and ten or more, are planted ones. The spectrum rules were not tested this way; they reject 1.6% of 252 strong steady trains (score 100, change below 3%, away from 0.31 ms). **False trains:** clicks of real files moved at random by up to 1 s, 20 copies a file, on files where the rule finds no whale. Dense noise means knocking or an uneven train with a score of 200 that is no whale. For the corrected rule, `files.csv` gives the shuffled copies with a false train in every file, and `check.py` computes them again.

**Hydrophone 105 alone.** 1,427 of the 1,577 spring slots were read on 105 only. They give 573 of the 634 files with a whale; the flag of step 8 removes 69 more. Until 23 December the program here lacked that flag, and `check.py` left these slots out. Both are in now, and all 1,427 slots, read again from sound on 23 December, gave the same values.

**Inputs.** The archive is a live folder, and we first took the last file it listed for a minute, without keeping names or SHA-256 values. On 23 December we read all 3,653 files again (142 GB) and wrote their names, sizes and SHA-256 values into [inputs.csv](inputs.csv). Every slot has the same size in bytes as in our first reading, and every value the program computes equals `files.csv`. `check.py` reads files by these names and stops at another SHA-256. **What cannot be pinned:** the first reading of 22 December itself, for which we kept only sizes, and the folder's listing. OOI may still replace or remove a file; then the check says so.

**Samples**, fixed from the calendar: every 26th five-minute slot (130 min) from 1 October 2023 and from 1 July 2024 where both hydrophones have a file; in spring every 13th slot (65 min) from 1 April 2024 on hydrophone 105, and both for 150 of them drawn at random. OOI has no second hydrophone after 15 August 2024, so autumn 2024 could not test the pair. Of 60 sampled slots from 30 August to 30 September 2023, 59 held less than 30 s of sound and were left out.

## Limits

- **The false share is not known.** 10 of 10 confirmed trains leave room for about 3 in 10 false ones.
- **No range and no depth.** The hydrophones are about 1.0 m apart. That is our estimate from the span of whale delays (−0.41 to 0.91 ms in most files; at most 1.33 ms between two trains of one file); OOI does not publish it. The pair gives one angle, left and right not told apart.
- **In 14 of the 1,113 slots read on both, the zero of the delays is probably wrong** (found on 23 December, after all results). Whale trains there lie outside −0.45 to 0.95 ms, for example at −0.73 to −0.88 ms on 16 June 2024 10:05, and step 5 does not bring them back. We think the clock line sits on a wrong part of the ping; we have not shown it. Differences between trains of a file do not depend on this zero. The search for knocking at 0.31 ms does, so it may have missed knocking there. Ten of the 14 are counted as files with a whale, 1 of 61 in the spring sample and 9 of 172 in summer, with 3 of 105 and 40 of 475 minutes with two or more. We changed no rule and no number. The others counted: 18 July 23:10; 19 July 01:20, 03:30, 05:40 and 07:50; 28 July 10:40; 2 August 07:40 and 12:00; 9 August 08:40. Only the pair finds a whale in the remaining four: 15 October 2023 15:00, 31 December 2023 17:20, 12 August 2024 21:10 and 23:20.
- **Surface echoes do not help.** The echo arrives at the same delay as the click, so it adds no angle. In 131 spring minutes (first rule) with one whale, 27% had later clicks repeating the train at one lag, but so did 15% with earlier clicks, where no echo can be.
- Delay is not identity. A train is not a whale followed through a dive.
- Plants have no sound above 8 kHz and come from the louder ADEON whales. Slow clicks and codas were not looked for.
- Three seasons of one year. Nothing here says how presence changes between years.
- **No timing between whales was computed.**

## Dates kept closed

By date alone, before reading any pace here: **8 January to 24 March 2024** (both hydrophones) and **all dates from 1 January 2025** (hydrophone 105) are reserved for a later repeat of #1651 and #1673. We have not opened them. Please leave them too.

Replay: [guide](../README.md#oregon-offshore-hydrophones), [output.txt](output.txt). `table.py` needs no download.
