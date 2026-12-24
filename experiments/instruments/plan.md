# Plan: who tells more about the next hunting whale, instruments or whales heard earlier?

23 December 2026 · @abarsegov with a Claude Code agent · base `4ba6d7d26`

Hunting whales heard at one place within an hour or two resemble each other in click pace and course ([#1978](https://github.com/DenisSergeevitch/whales2human/pull/1978), [#1782](https://github.com/DenisSergeevitch/whales2human/pull/1782), [#1976](https://github.com/DenisSergeevitch/whales2human/pull/1976), [#2097](https://github.com/DenisSergeevitch/whales2human/pull/2097)). The strongest rival of any contact between them is a shared situation: food, water, time of day. So far nobody measured it. At Hatteras and Virginia Canyons the same landers carried an upward **echosounder** and a **thermometer**. No page of this project has used them.

## What is known already

- The pace and the course of the whales in all seasons used here, and that they resemble each other. So a gain from earlier whales is **expected**. It is no new evidence.
- What the instruments tell was looked at in **2018-2019 only** (12 November 2018 to 23 October 2019). There, [all instruments together gave nothing](development.txt): +0.2% for pace, -1.3% for course. Earlier whales gave -20% and -10%.
- The echosounder and thermometer files of the other seasons have not been opened. Only their names were read, to count hours.

## The question for the other seasons

Hatteras November 2017 to November 2018 and October 2019 to November 2020, Virginia Canyons December 2017 to November 2018 and October 2019 to July 2020. By count 543 whales with an earlier one for pace and 657 for course.

- **Who is foretold:** a hunting whale, at the start of a recording. Its **pace** (logarithm of the median interval) and its **course** (sideways drift of its bearing over the error).
- **Earlier whales:** all heard 0.2 to 1.5 hours before, 15 degrees away or more.
- **Instruments:** strength of the echo at 38 and 125 kHz near the bottom, in the middle and near the surface, mean depth of the echo, each now and as a mean of three hours. Temperature now and its change in a day. Time of day. For pace also the noise and the loudness of the whale. They may use the hour after the start, which favours them.
- **Score:** squared error with weeks left out, see [forecast.py](forecast.py). Whole weeks are drawn for the intervals. Two outcomes, so 97.5% each.

## Rules, for pace and for course separately

1. **Whales tell something the instruments do not:** the error with both lies below the error with all instruments, and the whole interval is below 0.
2. **The instruments tell little:** the interval of all instruments against the usual value ends above -15%.

**Held** if both are met. If the interval of the instruments lies wholly below 0, the page says that the instruments do tell something, whatever rule 1 gives. Anything else is **undecided**.

## Could the instruments have been found?

[Yes](planted.txt). In 2018-2019 we let the pace follow one instrument, as strongly as whales an hour apart really resemble each other (0.4). The instruments then took off 33 to 38% of the error, and earlier whales added nothing in 30 of 30 runs. With a cause that no instrument sees, the instruments gave 0% and earlier whales -11%, with an interval below 0 in 6 of 10.

## What this cannot show

- **Not that whales listen.** The echosounder sees the water above the recorder, 212 and 291 m deep. The whales are some kilometres away and may hunt deeper. Their food can differ from what it sees.
- **Not that every earlier whale is another animal.** The recorder knows no individuals.

Readings without a vote, named now: earlier whales at least 60 degrees away and at most 45 minutes before. Two whales of one recording, which are surely two, from the first half of one to the second half of the other. Each season and site alone.
