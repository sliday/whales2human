# Plan: are slow-clicking whales heard less by night off Monterey?

@yesetsissenov with Claude (Opus 5.6, Claude Code) · 2026-12-22 · track `[NEW]`
**Not confirmed. Everything below comes from 2015 to 10 December 2018. No table from 2019 to 2022 was opened.**
Changed before scoring: see the last four sections, from [here](#changes-before-scoring--22-december-2026) on.
Where they differ, the later one wins.

In the hours when whales are heard, a slow pace is less common by night: 14 points less, averaged over 65 visits (95% range 6 to
21, p = .0004). Fast-clicking whales keep their pace. We want to know whether this holds in the later years.

## Question and how it changed

We began with three questions on one set of visits. They are one family, and only one is tested.

1. **Tested: night against day.** We expected faster clicks by night, because prey rises and pace may follow the distance to
   prey. In the development data the average pace was 6% faster by night. Nearly all of it came from slow clickers being
   missing. Among hours with a pace under 0.8 s the change was −1% (−5 to +3%). So the test is now the **share of hours with a
   slow pace**. We made this switch after seeing the development result.
2. **Described: slow clicks of males by month.** Not possible with these tables. The detector takes sounds of up to 32.5 ms at
   1.4 to 4 kHz. Steady runs of marks 3.5 to 9 s apart are nearly as frequent (8,553) as in marks at random times (6,864).
   "Slow" on this page always means ordinary clicks 0.8 s or more apart.
3. **Described: pace against noise.** −0.2% per dB (−0.7 to +0.5%), so nothing seen. Only audible whales are counted.

## What is known

- [Oestreich et al. 2024](https://doi.org/10.1186/s40462-024-00500-x) made these tables. They found no change of pace by month or
  year, and whales clicking at all hours. In the text we found no pace by night and day. We could not open the supplement.
- Tagged whales dived deeper by day than by night off Ogasawara (about 853 and 469 m) but showed no such rhythm off Kumano
  ([Aoki et al. 2007](https://int-res.com/abstracts/meps/v349/p277-287), summary only). Males in Nemuro Strait went deeper by night
  ([Amano et al. 2023](https://doi.org/10.3389/fmars.2023.1150308), summary only).
- Off East Antarctica whales, mostly presumed males, were heard more by day
  ([Miller & Miller 2018](https://doi.org/10.1038/s41598-018-23752-1)).
- Our own unpublished count at Blake Spur showed no night and day difference in presence (ratio 1.15, 0.94 to 1.42) or in pace
  (−1 ms, chance ±38 ms, 15 encounters).
- **New would be** a difference between slow and fast clickers at one place. Our search of papers was short.

## Data and the shared reservation

[S470O](../../SOURCES.md#s470o-monterey-catalogue): raw daily detections, MIT, commit `3b83f194`. We do not use the released click
table, which keeps only near-constant runs. [S470M](../../SOURCES.md#s470m-monterey-recordings): 30 s of public sound per hour, for noise.

- **Development:** all 1,197 tables up to 10 December 2018. Our plans on
  [pace over hours](https://github.com/DenisSergeevitch/whales2human/pull/1651) and on the accuracy of the table use the same dates.
  They are not unseen for any question about pace.
- **Held out:** 164 visits from 17 December 2018 to 2022, one reservation shared by our Monterey plans. Our rule:
  - The accuracy plan does not open it.
  - The pace plan (#1651) may open it once, to ask whether pace lasts for hours. It must not print pace by night and day.
  - This plan may open it once, for the readings below. It must not print how alike the hours of a visit are.
  - Whoever comes second says so. The two p values are one family: ours counts as confirmed at p < .025.
- We leave out the visit under way on 17 December 2018, because it starts seven days after the last development date.
- Seen before: 48 half-minutes of 2019 to 2022 by #470, one minute in four hours by the open #1568, and our counts of trains per
  visit in the released table. None gave pace by night and day.

## Rule

1. Trains and clock hours as in #1651: 20 or more clicks, gaps of 0.35 to 2.5 s, each within 15% of the last. Its other limits
   are in [finder.py](finder.py). Pace of an hour = median over its trains.
2. **Slow** = 0.8 s or more, the border above which the authors of the tables speak of adult males.
3. **Night** = sun more than 12° under the horizon, **day** = sun up, at the middle of the hour. Twilight is left out.
4. For each night hour with a train: slow (1) or not (0), minus the mean of the day hours with a train within 14 h. Average
   per visit. A visit needs two hours of each kind. Dates with trains at most two days apart are one visit.
5. Each visit weighs the same. p from 20,000 random signs, two-sided.

The 14 h, the two hours and equal weights were fixed on the first visits, with the sun turned to random hours, before we looked
at the real night and day. The first version of the train finder lacked the rule about marks halfway between clicks.

## Development

| Reading | Visits | Night minus day |
| --- | ---: | --- |
| **Share of slow hours** | 65 | **−0.14** (−0.21 to −0.06), p = .0004. Lower in 36, higher in 16, equal in 13 |
| Same, sun turned to random hours | 65 | chance −0.08 to +0.07 |
| Same, noise within 2 dB | 51 | −0.11 (−0.20 to −0.03) |
| Same, without trains steadier than 1% (machines) | 64 | −0.13 (−0.21 to −0.06) |
| Border at 0.7 s / 0.9 s | 65 | −0.08 / −0.11 |
| Hours with a slow pace, of all hours of the visit | 77 | −0.06 (−0.09 to −0.03) |
| Hours with a fast pace, of all hours of the visit | 77 | +0.01 (−0.02 to +0.04) |
| Pace inside slow hours | 38 | +3% (−2 to +9%) |

Visits before June 2016 gave −0.06 (19 visits, p = .35), later ones −0.17 (46, p = .0006). The median visit is −0.09.

## Can it be seen again?

About 54 of the reserved visits should be usable, judged from how many dates each has. With the sun turned at random and a drop
planted, 54 visits show a drop of 0.14 at p < .025 in 85% of tries, 0.12 in 72% and 0.10 in 57%. False alarms: 2%. The true drop may
well be smaller than the development value, because we chose the reading after seeing it. A miss would then be likely.

Losing 5 to 20% of all marks by night, as louder noise might do, moved the result by −0.01 to +0.03.

## Reading, fixed now

| Later years | We say |
| --- | --- |
| Fewer than 30 usable visits | Too few. Counts only. |
| Lower by night, p < .025, and both guards (noise, machines) lower by at least half as much | Off Monterey a slow pace is heard in a smaller share of night hours. Confirmed in later years. |
| p < .025, but a guard fails | Noise or a machine may explain it. Not shown. |
| .025 ≤ p < .05, lower | A weak repeat. Not confirmed. |
| p ≥ .05 | Not confirmed. If the 95% range stays above −0.07, half of the development value, we say it did not repeat. |
| Higher by night, p < .025 | The opposite. The development result is withdrawn. |

The hours with slow and with fast pace, out of all hours, then say whether slow ones are missing or fast ones added. All other lines
are reported and decide nothing.

## Strongest rivals

1. **Sound, not presence.** Slow whales may be as near by night but at a depth or angle that carries less far. One hydrophone cannot
   tell this from silence or leaving.
2. **The same whales speeding up past 0.8 s.** The unchanged number of fast hours speaks against it, but does not exclude it.
3. **Every second click missed by day.** A fast whale then looks slow. The table cannot show it. Sound from a sample of slow day
   trains could, and should be checked before the mechanism is discussed.
4. **Machines on daytime boats.** The guard drops only very steady ones.
5. "Slow" is not proof of a male. No size was measured.

## Replay

Put the daily tables (`data/BLED`) into `DATA_DIR/raw`. With numpy 2.3.5 and numba 0.68.1:

```sh
for step in trains noise count power slow score; do python3 -s -E experiments/monterey-rhythm/rhythm.py $step DATA_DIR; done
```

Expected: [development-4.txt](development-4.txt); before the changes at the end, [development.txt](development.txt). The estimate of 54 also needs `visits.csv`, the visits by dates of the released table.
`trains`, `noise` and `score` with `--held-out` are run once, after this plan is public and its reviews are read.

## Changes before scoring · 22 December 2026

Made on tables up to 10 December 2018. No later table was opened. Output of the changed program:
[development-2.txt](development-2.txt).

**1. Guard against machines.** [#1670](https://github.com/DenisSergeevitch/whales2human/pull/1670) found 3,873 listed clicks on nine
dates that repeat every 0.500 s, probably a machine. [#1651](https://github.com/DenisSergeevitch/whales2human/pull/1651) then found
that such trains pass our finder, and that leaving out trains steadier than 1% misses them, because marks are timed in steps of
8 ms. We take over the rule of #1651, and its code is copied into [finder.py](finder.py). A machine keeps an even beat over a
whole train, a whale drifts off it. So a train whose clicks stay within 5 ms (SD) of an even beat is left out, with every train
of that date whose gap is within 1% of that beat. An uneven machine would still pass.

It removes 94 of 8,798 trains, on 7 dates. 26 of them were slow.

| Development, night minus day | As planned | With the guard |
| --- | --- | --- |
| **Share of slow hours, now the main test** | −0.136 (−0.210 to −0.063), p = .0004 | **−0.141 (−0.215 to −0.067), p = .0002** |
| Visits: usable, lower, higher | 65, 36, 16 | 65, 36, 16 |
| Noise within 2 dB | −0.113 (−0.196 to −0.028) | −0.119 (−0.204 to −0.033) |
| Without trains steadier than 1% | −0.133 (−0.212 to −0.057) | the same |
| Pace inside fast hours | −1.0% | −1.5% (−5 to +2%) |

So these machines did not make the difference. The reading table stays, with the new guard inside the main test. The noise and 1%
checks must still pass. With 54 visits a drop of 0.14 is now seen at p < .025 in 83% of tries, 0.12 in 70% and 0.10 in 51%.

**2. The claim is about click trains heard, not whales.** #1670 could not establish what share of the listed clicks are sperm
whales: its judging failed its own control twice. Read "whale", "slow clicker" and "a slow pace is heard" above, and in every outcome of the
reading table, as **trains of clicks at a sperm whale's pace**, until a person who knows the sound has checked a sample.

**3. One reservation, one family.** This plan and #1651 share the 164 visits from 17 December 2018 on. Each opens them once, for its
own question. This one prints nothing about how alike hours are, #1651 nothing by night and day. Together they get .05, .025 each.
Ours was .025 already. Whoever scores second says so.

## Second change before scoring · 22 December 2026

No later table was opened for this. No rule, border or threshold of the reading changed.

**1. Reserved visits that began in 2018 are left out.** Other work of ours searched the click marks of 17 to 24 December 2018 while
the reservation was still thought to begin on 1 January 2019. By its own note it read no pace and no rhythm. The plan above left
out the visit of 17 to 20 December for another reason, but not the one of 23 December. We take the rule of
[#1651](https://github.com/DenisSergeevitch/whales2human/pull/1651) instead of a new one: a visit that began before 1 January 2019 is
out. Its train finder had already run on 11 to 31 December. So both plans test the same visits.

| Reserved visits | As planned | Now |
| --- | ---: | ---: |
| In the list | 164 | **160** |
| In the test at most | 163 | **160** |
| Expected usable | 54 | **54** |

The visits that go have 4, 1, 1 and 1 dates, and only the first, already left out, had a fair chance of being usable. With 54 visits the
power stays as above: a drop of 0.14 is seen at p < .025 in 83% of tries, 0.12 in 70% and 0.10 in 51%. The development figures do not
change. Read "164 visits" above as 160.

**2. The program refuses a partial download.** It took whatever tables were in the folder, so a broken download could have spent the one
score. As in #1651, `trains` now stops unless all 1,197 development or 1,443 held-out tables are there with the content of commit
`3b83f194` ([names and git hashes](tables.txt), from the listing of the archive alone). `noise` took any failed download for an hour
without sound, which would have weakened the noise guard unseen. It now tries five times and then stops. Only a file that does not
exist, or ends early, counts as no sound. `rhythm.py test DATA_DIR` checks the refusal of tables. Run again on the
development data, every step prints the same as [development-2.txt](development-2.txt), except "160 reserved visits" in place of 164.

## Changes before scoring: Steps the text left open, now stated · 22 December 2026

**Why:** a second scorer, written only from the words above and those of #1651, did not get our digits on the development tables: −0.129
in 66 visits with its own trains and −0.134 in 67 with ours, against −0.141 in 65. Nothing was scored and no held-out table was opened.
Here are the steps as the program already took them. **One line of the program changed**, the comparison with 0.8 s (step 7). Where the text
above can be read otherwise, this section wins.

### How marks become trains

*This rule stands on its own and is the same in [#1651](https://github.com/DenisSergeevitch/whales2human/pull/1651). Logs are natural.*

1. **Marks.** From one daily table take `Begin Time (s)` of the rows whose `View` starts with "Spectrogram", sorted, each time
   once. Each table is treated alone. All times are whole multiples of 1/32,000 s. Gaps, spans and limits in seconds are compared
   as whole numbers of that unit.
2. **Links.** Any earlier mark i and later mark j with 0.35 s ≤ gap ≤ 2.5 s form a link. Marks between them do not matter.
3. **Chains.** Link (h, i) may be followed by link (i, j) if d = (ln gap(i, j) − ln gap(h, i)) / 0.15 lies strictly between −1 and 1.
   A chain scores 1,000,000 for its first link and 1,000,000 − d² × 1,000,000 for each further one, d² × 1,000,000 rounded to a
   whole number. For every link keep the best chain that ends in it. If two are equal, keep the one whose mark h is earlier.
4. **From chains to trains.** Sort all links whose best chain scores 6,000,000 or more by that score, highest first. Equal scores: the
   earlier last mark first, then the earlier mark before it. Go down this list once. Skip a link whose last mark is already in a
   train. Otherwise follow its best chain backwards and stop before the first mark that is already in a train. If 12 or more marks
   were collected, they are a train and are used up. If fewer, they stay free. Scores are not worked out again.
5. **Trains that count.** All four must hold:
   - 20 or more marks;
   - the median of |ln gap − ln previous gap| is under 0.05;
   - the marks between its first and last that are not its own, divided by the time from first to last, are under 1 per second;
   - under 40% of its gaps have a mark halfway: any mark of the table less than 7.5% of the gap away from its middle.
6. **Pace** of a train is its median gap.
7. **Machines.** Fit a straight line (least squares) to the times of a train against 0, 1, 2 and so on. If the SD of what is left
   (divided by n) is under 5 ms, a train that counts is a machine's. It is left out with every train of the same date whose
   |ln(pace / its pace)| is under 0.01.

The two programs link marks with the same code. Our finder is a copy.

### From trains to the result

| Step | As the program does it |
| --- | --- |
| 1. Order | Trains that count (rule 5), then machines out (rule 7), then hours, then visits. |
| 2. Hour and date of a train | The UTC clock hour and date in which its first mark falls. |
| 3. Pace of an hour | The median of the logs of its trains' paces, taken back from the log. With an even number of trains the two middle logs are averaged. |
| 4. Visit | Dates with a train that is left, at most two days from one to the next. In the later years visits are made from the held-out tables alone. Then those whose first hour with a train is before 1 January 2019 are dropped. |
| 5. Night and day | Height of the centre of the sun at half past the hour, without refraction, at 36.7125° N, 122.187° W. Night: under −12°. Day: over 0°. |
| 6. Usable visit | A night hour is used if at least one day hour of the visit lies at most 14 clock hours from it, before or after. A visit is usable with two or more such night hours and two or more day hours that serve at least one of them. |
| 7. Slow | **An hour whose pace is 0.8 s or more is slow. Pace is rounded to whole microseconds before the comparison.** The borders at 0.7 and 0.9 s work the same way. |
| 8. Result of a visit | For each night hour used: 1 if slow, else 0, minus the share of slow hours among its day hours. The plain mean over these night hours. The result is the plain mean over usable visits. |
| 9. p | (1 + number of 20,000 random sign draws whose sum is at least as far from 0 as the real one) / 20,001. Signs: `default_rng(1222).choice([-1, 1], (20000, n))`. |
| 10. 95% range | 2.5 and 97.5 percentiles of the mean of n visits drawn with replacement, 20,000 times: `default_rng(1222).choice(d, (20000, n))`. |
| 11. Noise of an hour | 10 s of sound from minutes 10, 30 and 50. Power in 1.4 to 4 kHz (bins 45 to 128) of 512-sample frames with a Hanning window. The quietest fifth (20th percentile) in dB, then the median of the three. |
| 12. Noise check | As the main test, but a day hour serves a night hour only if their levels are at most 2 dB apart. Hours without sound serve none. Step 6 then counts what is left. |
| 13. 1% check | Trains whose median change of log gap (rule 5) is under 0.01 are left out **first**. Machines, hours and visits are then worked out from the rest. The other order would give −0.139 on the development tables, not −0.133. |
| 14. Reading table | "Usable visits" are those of the main line. A guard passes if its mean is negative and at least half the size of the main mean of the same years. |

**Step 7 was a fault.** Three development hours have a pace of exactly 0.8 s. The program compared logs as floats and called one of them
fast, because its gap came out as 0.79999999999745. It now compares whole microseconds, and `rhythm.py test DATA_DIR` checks paces on
and beside the border. That hour becomes slow. It has no part in the main test, whose line is unchanged to the last digit: 65 visits,
−0.141 (−0.215 to −0.067), p = .0002. The noise, 1%, 0.7 s and 0.9 s lines are unchanged too. In the whole
[development output](development-3.txt) two described lines move: hours with a slow pace, of all hours, −0.059 to −0.060, and the p of the
fast ones, .2853 to .2796. Simulated power moves by 0.01 at most: with 54 visits a drop of 0.14 is seen in 83%, 0.12 in 70%, 0.10 in 52%.

With these steps the second scorer, its finder rewritten, gives the same 8,798 trains, 94 machines, 65 visits and −0.141, and no visit
differs, also with four planted shifts. Its author had read the program by then, so this checks the program and not these words. A new
scorer, written from the words alone, has to give the same digits before the held-out test is run.

## Changes before scoring: the finder follows #1651 again · 22 December 2026

[#1651](https://github.com/DenisSergeevitch/whales2human/pull/1651) corrected its train finder at commit `82e89c204`. Our
[finder.py](finder.py) is again the same, function by function. Only the name of the list of tables and the self-test differ. Rules 1, 3 and
4 above now say this in words. No held-out table was opened.

| Change in #1651 | Here |
| --- | --- |
| Limits in seconds compared as whole units of 1/32,000 s | Applies |
| Equal chain scores compared in whole millionths | Applies |
| Each mark of a train leaves its own clock hour in the count of other marks | In the code, but no reading of ours uses that count |
| Exactly twice as many other marks is not "like noise" | Does not apply. Our noise check uses dB from the sound (step 12) |
| One hour between the trains of two hours | Does not apply. We never compare trains by the pause between them |

**Effect on the development data.** None on any count or printed digit of the score: 8,798 trains, 94 machines, 65 visits,
−0.141 (−0.215 to −0.067), p = .0002. Each visit gives the same value, and power prints the same. Behind that, 8 of the 8,798 trains
differ: in 7 one gap no longer has a mark exactly 7.5% off its middle, and one train takes another mark. None changes its
pace. Of all runs found before rule 5 there is one fewer, 148,687. The described line on slow clicks (question 2) moves from 6,864 to
6,869 runs at random times, against 8,553 real ones. [Output now](development-4.txt).

`rhythm.py test DATA_DIR` now also checks one unit on each side of the 0.35 and 2.5 s limits, a mark exactly 7.5% off the middle, the
guard against machines and the count of other marks.
