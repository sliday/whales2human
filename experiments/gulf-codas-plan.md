# Plan · Do whales in the Gulf start codas together, and which comes first, the rapid run or the coda?

@ponikarovskii with Claude Code (Claude Opus 5.6) · 22 December 2026 · frozen before any call outside 7 July was timed, drawn or listened to

## Question

Whales tagged off Dominica start codas more often 0.15–1 s after another whale's coda than a moment later ([T-737](../theories/current/wearer-join.md), [off-beat join](../theories/current/off-beat-join.md)). Every such result reuses the same recordings (S19A). On four days off Hawaii we could not tell ([#1437](https://github.com/DenisSergeevitch/whales2human/pull/1437)): 1.19 (0.63 to 2.25). The Gulf of Mexico has had no coda table at all. We build one from public sound and ask two things.

1. **Join or wait.** After one caller starts, do others start sooner than they would by sharing the same bout?
2. **Run or coda first.** Whales here also make rapid runs: six or more clicks about 50 ms apart, usually slowing at the end. When one whale makes a run and another a coda, does either sound come first?

Both intervals are 97.5%, so that both together keep 5%. A third question on how runs end was added later, below.

## Data

- **Recorder.** Rockhopper RH401 at site S6, first deployment: one microphone 10 m above the bottom, in 685 m of water near Mississippi Canyon, 20 May to 25 September 2018, 197 kHz, 24 bits, 3,064 files of an hour with no pauses. Cornell University for BOEM, archived by NOAA ([doi:10.25921/5zsb-7z22](https://doi.org/10.25921/5zsb-7z22)). [gulf-codas-sources.csv](gulf-codas-sources.csv) has the archive's size and MD5 for each file we read whole.
- **Season sample.** The first 50 s of all 3,064 files, taken from their first 20 MB. [gulf-codas-minutes.csv](gulf-codas-minutes.csv) has the number of clicks and calls in each, and nothing about their times.
- **Hours.** 49 files hold at least three codas or runs of four or more clicks in their first 50 s, and at least two calls with a clear pulse spacing. Hits less than 12 h apart are one encounter. We take the fullest hour of each encounter, then the second of each, up to 40 hours: [gulf-codas-hours.csv](gulf-codas-hours.csv), 36 encounters. If the download stops early, the hours read so far are scored in that order and the page says how many are missing.
- **7 July 2018** is development. The detector was made on it, so the encounter that contains it is left out. [gulf-codas-7july.csv](gulf-codas-7july.csv) has its calls.
- No recording here overlaps S19A, S08 or any other source in the ledger. Encounters days apart may still be the same whales.

## Definitions

- **Click**: a peak 11 dB over the median of its minute, 3–15 kHz.
- **Call**: at least three clicks 36–450 ms apart whose waveforms are copies of each other (likeness 0.65 or more), with no further copy within 0.6 s. A **run** has six or more clicks with a median gap of at most 75 ms. A **coda** has up to ten clicks. Steady trains and longer series are not scored.
- **Caller**: the spacing of the pulses inside a click grows with the whale's head. We measure it on the call's averaged click. A call without a clear spacing (lead of 2 over any other) is dropped. **Two callers** differ by at least 0.2 ms. Whales of the same size count as one, which can hide pairs and cannot create them.
- **Echo**: a call repeats an earlier one, up to 8 s before, if three clicks and 75% of the shorter one match at one offset within 1.5 ms. The later copy is dropped. This matters here: the bounce from surface to bottom and back takes 0.91 s, inside the join window.
- **Join** is 0.15–1 s from start to start, **wait** 1–3 s, as on the tags and off Hawaii.

## Test 1

C = pairs per second of lag at 0.15–1 s over the same at 1–3 s, for all pairs of two callers, 0.5 added to both counts. The interval leaves out blocks of 5 minutes in turn. On the tags C is 3.58 (1.88 to 6.83).

| Reading 1 | Condition |
| --- | --- |
| **Transfers** | the interval above 1; C above the 98.75% point of 1,000 sets in which all calls of one spacing are moved together by 10–30 s; C above 1 without any one encounter |
| **Does not transfer** | otherwise, if the upper limit is below 1.88 |
| **Undetermined** | anything else |

## Test 2

Take every run and coda of two callers whose starts lie 0.15–10 s apart. The score is the share in which the run started first. If they only share a bout, it is about one half. A bout that opens with one kind and ends with the other moves it, so the same share at 10–60 s is the control.

| Reading 2 | Condition |
| --- | --- |
| **The run comes first** (or **the coda**) | the interval lies beyond both 0.5 and the control, and the share stays on that side of 0.5 without any one encounter |
| **No order** | otherwise, if the interval lies within 0.4–0.6 |
| **Undetermined** | anything else |

## Test 3, added on 22 December while the hours were still downloading

[W01](../discoveries/closing.md) says: in a rapid run, the first gap of 100 ms or more from click nine on leaves at most two clicks. It held on annotated calls from the Caribbean and the Pacific. One rival is that people cut recordings into calls by a similar pause. Here a program cuts the calls, by silence and by the shape of clicks, and the ocean is new. `gulf_codas_closing.py` applies [the frozen rule](closing.py) without change to all runs, with or without a clear spacing. The score is the share of right forecasts minus the share of up to three peers of the same date that ended at the same click, pace and elapsed time. The interval is 95% and leaves out dates in turn. This question stands apart from the first two.

| Reading 3 | Condition |
| --- | --- |
| **Holds** | the interval above 0, and the gain above 0 without any one date |
| **Fails** | gain of 0 or less |
| **Undetermined** | anything else, or matched forecasts on fewer than three dates |

A click that the program misses near a run's end doubles a gap and looks like a slowdown. So the gain is also reported without gaps 1.8 to 2.2 times the one before. On 7 July: 22 runs, 5 of 6 forecasts right; matched 5 of 5 against 3.00.

## Is the table real?

Two separate agents judge blind pictures (`gulf_codas_cards.py`): 72 calls of the table spread over the hours, 24 loud codas of 7 July hidden in the same hours at 20 dB, and 48 sham groups of clicks with coda-like gaps, drawn with no regard to waveform. The share of real calls is (calls − sham) / (hidden − sham), each being the share judged "yes". **Below 0.8, neither "does not transfer" nor "no order" may be read**, because false calls push both scores to the middle. They cannot create a join or an order. The judges are language models and not experienced listeners.

`--plant` hides 18 known codas in each hour and counts how many come back. It sets no gate.

## What could fool it

| Rival | Guard |
| --- | --- |
| Shared bouts of calling | Joins against the next two seconds; the order against 10–60 s. |
| One whale and its echo | Echo rule, and joins at 0.15–1 s of one caller reported apart. |
| One whale with two spacings | On 7 July the spacing of planted codas came back within 0.1 ms in 85–100%. Callers 0.3 ms apart are reported. An error splits one whale into two, and a whale does not start twice in a second, so it lowers C. |
| Clicks of feeding whales that fall into a pattern | Waveform, blind cards. In 50 s with 400 clicks or more and no hit there were 0.5 calls of four or more clicks and 0.3 of three, against 7.4 and 2.3 in the hits, so at most about one call in ten is chance. Calls of four or more are reported apart. |
| Calls that hide each other | Planted pairs came back equally at lags of 0.2 to 3 s and less often at 0.05 s, below the join window. |
| Runs are harder or easier to find than codas | This changes how many pairs there are, not which comes first, unless one kind masks what follows. Pairs that do not overlap are reported. |

**What it cannot exclude.** Two whales may follow a third sound. One microphone does not say where a caller is or that the other heard it. A spacing is not a known whale. Neither test shows meaning.

## Power

Each set copies the two hours of 7 July, thinned to 30–100% of their calls. All calls were moved by 10–30 s, then a share of them was placed 0.15–1 s after another caller, or the runs were put before their codas in another share than one half (200 sets, `--power`; here the 98.75% rule of reading 1 is left out). The hours of the season may be poorer than 7 July.

| Hours | Joiners | median C | Transfers | Does not transfer |
| ---: | ---: | ---: | ---: | ---: |
| 15 | 0% | 1.00 | 1% | 73% |
| 15 | 3% | 1.61 | 60% | 5% |
| 15 | 5% | 2.09 | 94% | 0% |
| 25 | 0% | 1.02 | 2% | 90% |
| 25 | 3% | 1.64 | 82% | 8% |
| 40 | 0% | 1.00 | 2% | 98% |
| 40 | 3% | 1.65 | 96% | 4% |
| 40 | 5% | 2.10 | 100% | 0% |

| Hours | Run first in | An order is found | No order |
| ---: | ---: | ---: | ---: |
| 25 | 50% | 0% | 14% |
| 25 | 35% | 40% | 0% |
| 40 | 50% | 0% | 38% |
| 40 | 40% | 16% | 4% |
| 40 | 35% | 57% | 0% |

**Test 2 is weak.** Only a strong order would show.

## Known before freezing

- **7 July, everything.** Two hours, 404 calls. With this scorer: 9 joins and 17 waits, C = 1.28 (0.21 to 7.87). The run came first in 0.42 of 31 pairs, and in 0.38 of those 10–60 s apart. The rules above were chosen after seeing this day.
- **The other hours, counts only.** Calls per 50 s, how many had a clear spacing, and their level. The rule for hours was chosen so that they fill the 40.
- C on the tags and off Hawaii.
- **Pictures of feeding.** While looking for a recorder we drew 16 four-minute pieces of this one from other days (22 May to 23 September) to check for whales. They showed clicks and no clear codas. One of the scanned pieces, the first minutes of 28 July 01:03, belongs to a chosen hour. A partial search of the NOAA recorder 10 km away found the same exchange of 7 July and no other clear codas.
- **Not seen:** any time, rhythm, spacing, picture or sound of any call found by this detector outside 7 July.

We expect C between 1 and 2 and no clear order.

## Reported, never in a reading

Pairs by lag from 0 to 60 s; joins against 3–10 s; callers 0.3 ms apart; one caller; calls of four or more clicks; a lead of 3; each encounter; the time after the first 50 s, which chose the hour; pairs that do not overlap.

## Order of work

This plan, the programs, the season counts and the list of hours are pushed first. Then the hours are read into `gulf-codas.csv`, the cards are judged, and the scorer runs once. A separate agent recounts from this plan without the scorer. Every result is published, also if codas are few.
