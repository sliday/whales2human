# Plan: do different whales heard an hour or two apart click at a similar pace, at five deep places and two years?

Written on 2026-12-24, 08:29 UTC, before any pace of the test recorders was compared or shown. Owner @abarsegov, with a Claude Code agent.

**Why.** [T-2560](../../discoveries/pace-of-the-hour.md) found that hunting whales of the Gulf of Mexico share a click pace for some hours. It held on new hours of one season and not on independent encounters, as @siriusfreak [stressed](https://github.com/DenisSergeevitch/whales2human/pull/2560#pullrequestreview-6492783771). The arrays used there cannot tell the size of a whale, so size stayed open as the reason: groups of small whales and single large males may simply click differently. The deep recorders of the same programme can answer both. They sample at 197 kHz, so the time between the pulses inside a click, which grows with the size of the head, can be read.

**What it says about a listener.** Nothing directly. If the pace of a whale is foretold by *another* whale that was heard an hour before, the forecast needs no listening. Any later claim that one whale's clicks change another's must beat this.

**Recordings.** Rockhopper recorders of Cornell University and BOEM, one hydrophone 10 m above the bottom, files of about an hour ([source](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)).

- **Development:** S6, May to September 2018. The question, the measure and every limit below come from it ([output](development.txt)). The first 50 seconds of these hours were read before by @ponikarovskii for codas (#1765).
- **Test:** fourteen deployments from November 2018 to June 2020 at S1, S3, S6, S7 and S9, 430 to 2,150 m deep. By our search of LOG.md, SOURCES.md, #1062 and the open pull requests nobody here has measured paces in them. @antonakulov looked at about 15 files of the programme. Our arrays of 2019 lie 5 and 10 km from S7 and S6. Days on which they heard whales, and the day before and after, are left out at these two places ([list](known-days.csv)).
- **May to September 2018 at S1, S3 and S7:** same season as the arrays, other places. Shown apart, no vote.

**Trains.** The first 10 MB of every file (about 30 s), and if that holds six clicks or more the first 40 MB (about two minutes). Clicks 14 dB above the background, 4 to 20 kHz. A program looks for the longest chain with slowly changing intervals and levels, then for the next one. A train counts with 25 clicks or more, neighbouring intervals within 4.5% (median) and a pace below 1.2 s. **Spacing:** whitened autocorrelation of every click, averaged in each half of the train. A peak must stand out in both halves. An echo off the bottom moves and does not ([`rock.py`](rock.py), [`pace.py`](pace.py)).

**How good are the trains?** A single whale laid into crowded files of other days ([`mix.py`](mix.py)): with 100 to 200 foreign clicks in two minutes the pace is wrong by over 10% in 10% of tries, with 200 to 400 in 17%, with 400 to 800 in 40%. Clicks moved at random by a second give 6% as many trains as real files. So in a crowd a train is often a blend of whales. That blurs the pace, and it is why the test compares recordings hours apart and not whales heard at once.

**Different whales:** spacings that differ by 0.15 ms or more, about 5% of the head. In the development hours pairs one hour apart have like spacing (0.02 ms) in 12% of cases, pairs days apart in 7%. So few pairs are one whale heard again, and the rule removes these.

**Measure.** Logarithm of the pace less the mean of the deployment. Likeness: product of two values over their mean square, 1 for the same pace, 0 for strangers. A pair weighs 1 / sqrt(pairs of the one x pairs of the other). Whole weeks of a recorder are drawn, 4,000 times, 95%.

| | Prediction | Holds if | Development |
| --- | --- | --- | --- |
| **A** | Different whales 0.5 to 3.1 hours apart at one place have a similar pace | lower end above 0 | +0.16 (0.00 to 0.38) |
| **B** | They are more alike than different whales 1 to 3 days apart | lower end of the difference above 0 | +0.12 (-0.05 to 0.33) |
| **C** | A remains when spacing (with its square), number of clicks, noise, loudness and purity of the train are taken out | lower end above 0 | +0.13 (0.06 to 0.28) |
| **D** | Whales of the same hour at places 30 to 130 km apart are not alike (any size) | upper end below +0.10 | none, one place |

The finding needs A and B. C says whether size or listening conditions can be the reason. D says how far it reaches. In the Atlantic it did not reach 85 km ([#2150](https://github.com/DenisSergeevitch/whales2human/pull/2150)).

**It fails** if A or B does not hold. With fewer than 15 weeks that have such pairs there is no verdict. Power for these trains will be computed and published before the score, also for a third of the development effect, because effects here came back at about 0.37 of their first size ([#2563](https://github.com/DenisSergeevitch/whales2human/pull/2563)).

**Without a vote:** whales of like spacing, stricter spacing, loud trains, small whales only, other times apart, each recorder, intervals of large and small whales.

**Rivals this cannot exclude:** one group with a habit of its own that stays for hours, food, depth. A wrong spacing can make one whale look like two.

## Added on 2026-12-24, 13:29 UTC, still before any pace of the test recorders was compared

- **All 60,539 files of the fourteen test deployments are read,** none is missing ([inventory](inputs.csv)). They hold 12,294 clean trains, 4,192 with a clear spacing. Development and test share no date.
- **3,251 pairs of different whales 0.5 to 3.1 hours apart, in 194 weeks** of a recorder ([count](count.txt)). So there will be a verdict. The heaviest week has 4% of the pairs. S7 has 3 pairs, because most of its whales came near days on which our arrays heard some.
- **Power** ([output](power.txt)), 200 drawings with the real trains. As large as in the development hours (+0.16) A and B would hold practically always. **At a third of it, about +0.05, each would hold in about seven of ten cases.** Without any effect each holds in 4%. If only whole weeks have a pace, A would hold in 55% but B in 11%. That is what B is for.
- The three deployments of summer 2018 at other places are still being read. They have no vote.
- **False trains.** In our array tables some tracks turned out to be [chance rhythms in the clicks of dolphins](../../discoveries/pace-of-the-hour.md#tried-to-break-it). The limit of 4.5% from one interval to the next, in this plan from the start, keeps them out here: clicks at random give 17%.

## Values that this plan left in the program

Listed on 2026-12-24 after the score, as @siriusfreak [asked](https://github.com/DenisSergeevitch/whales2human/pull/2666#pullrequestreview-6497945342). All of them were in [`pace.py`](pace.py) and [`rock.py`](rock.py) at c507ffd666, before the score.

- **A spacing is clear** if its peak in both halves is above 5 times the scatter and above 1.3 times the next peak, and lies between 2.2 and 7 ms. The search runs from 1.7 to 8.4 ms.
- **Weeks** are 168 hours counted from 1 January 2018, 00:00 UTC, separate for each deployment. A pair counts for the week of its earlier train. In D the program took the train of the deployment that comes first in the table instead. That was not intended and matters only in summer 2018 ([both ways](repeat.txt)).
- **Weights** are counted anew for every subset of pairs.
- **C** takes the conditions out by one least-squares fit over all deployments, after the mean of each deployment is taken off. "Number of clicks" is the logarithm of all clicks in the recording.
- **D** pairs trains less than half an hour apart at any two stations. S9 in its first position, called S9_2 in the archive, counts as S9. No distance was tested by the program. By [the positions in the archive](positions.csv) the stations of one period lie 31 to 120 km apart.
- **Inputs:** `inputs.csv` holds one checksum for each folder, over the names, sizes and MD5 sums of all its files.
