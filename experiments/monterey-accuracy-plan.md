# How accurate is the public Monterey sperm whale click table?

@yesetsissenov with Claude (Opus 5.6, Claude Code) · 2026-12-22 · a check of data, no hypothesis about whales

Oestreich and colleagues published 770,517 times of sperm whale clicks from MBARI's cabled hydrophone off Monterey, 2015
to 2022 ([S470O](../SOURCES.md#s470o-monterey-catalogue)). The sound is public too ([S470M](../SOURCES.md#s470m-monterey-recordings)).
Here [#470](https://github.com/DenisSergeevitch/whales2human/pull/470) used the table to pick 89 half-minutes. The open
[#1568](https://github.com/DenisSergeevitch/whales2human/pull/1568) searched the sound for codas with its own clicks.
Neither asks whether the table is right. The authors checked whether a day has whales, not single clicks. We want to use
the table for questions about click pace, so its errors come first.

## Reserved: 2019 to 2022

[monterey-accuracy-reserved.csv](monterey-accuracy-reserved.csv) lists 164 visits, 609 dates, that we keep closed for later
plans. It was made from the dates in the table and nothing else. Dates at most two days apart are one visit. Around the turn
of 2018 dates less than seven days apart are joined, so everything from 17 December 2018 on is reserved. This check opens no
click time and no sound after 10 December 2018. Already seen by others or by us: #470 heard 48 half-minutes of 2019 to 2022,
#1568 took one minute every four hours from all years, and an earlier count of ours (rows, dates, trains per visit) covered
all years.

## Sample

122 visits remain. Eight, drawn by seed, served as a pilot to choose the band, the 12 dB limit, the picture and the 4.7 ms
between a listed time and the peak of its click. They are left out. The rest is cut into half-minutes and grouped by year
(4), quarter of the day (4) and listed clicks (5: a date without any, none in this half-minute, 1-9, 10-19, 20 or more). We
draw three from each of the 80 groups, at most one per visit in a group. A half-minute without sound is replaced by the next
draw. Each counts by the size of its group.

## Method

The table was made from daily 16 kHz files. We stream the 256 kHz originals, find by correlation how far the two clocks are
apart, and find clicks with our own finder: 0.5 ms of sound at 1.4 to 4 kHz, 12 dB or more over the local noise. From each
half-minute one listed click and one click of ours that is not listed (none within 30 ms) are drawn. Mixed with them are 40
planted trains of real pilot clicks, 8 to 22 dB, in half-minutes from dates without whales, and about 50 empty moments. All
are shuffled and drawn as numbered pictures: 8 s around the mark, and 120 ms.

Two judges, both language models, mark each picture without the key: the main session, which wrote the code, and a fresh one
that is told only how to read the pictures. *Click*: a short pulse at the mark that looks like a sperm whale click or its
echo, alone or in a series. *Unsure*: a pulse, but its source is open. *No*: nothing there, or something else. A mark is real
when the mean is 0.75 or more (click 1, unsure 0.5). A second score counts 0.5 as real.

[The script](monterey_accuracy.py) holds the seed and every number above. [A second one](monterey_table_rule.py) applies the
table's own rule to planted trains and to the authors' raw detections of 2015 to 2018: a click stays only if six or more
gaps in a row round to the same quarter second.

## What we report

- The share of listed clicks that are real, and the share of real clicks that are listed. Real clicks are the listed ones
  judged real plus ours judged real. Fainter clicks that neither found are not counted, so the second share is an upper limit.
- Both by year, by loudness and by listed rate, with 95% limits from drawing whole visits again.
- Timing: listed time against our peak. Clock: daily file against original.
- What the quarter-second rule does to pace: share of a train kept, by pace, jitter, missed clicks and strays, and the spread
  of gaps inside runs against runs found by a rule that is equally strict at every pace.

## How we will read it

| Outcome | Reading |
| --- | --- |
| Fewer than 80% of planted trains at 12 dB or more judged real, or more than 5% of empty moments | The judging failed. No accuracy is stated. |
| Fewer than 60 listed clicks judged, or from fewer than 30 visits | Too few. Counts only. |
| 90% or more of listed clicks real, lower limit 85% or more | Listed clicks can be used as sperm whale clicks. |
| Less than 75% real | The table needs a filter first. |
| In between | Usable with this error stated. |
| 80% or more of real clicks at 12 dB or more listed | A gap in the table can be read as silence. |
| Less | A gap in the table is not silence. Later plans must go to the raw detections or the sound. |

**Strongest rival explanation** for a high share of real clicks: the table lists regular trains, and a judge who sees a
regular train calls it a whale. Machines that tick at 0.5 to 2 s would pass. The share is therefore one of clicks that look
and repeat like a sperm whale, not of proven whales. A test by itself this is not, and nothing here says what whales do.
