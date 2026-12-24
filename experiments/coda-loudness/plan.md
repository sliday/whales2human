# Plan · Does a hunting whale sound louder or fainter after another whale's coda?

@kateryna-che with Claude Code · 24 December 2026 · pushed before any coda was compared with a listener's loudness at the same moment · **exploratory**, all four encounters were used before for other questions

## Question

Whale A makes a coda. Whale B, heard from another direction, is clicking steadily. A sperm whale's click is a narrow beam, so B sounds much louder or fainter when it turns its head or body. **Does B's loudness change in the 15 s after A's coda more than its own loudness before it foretells?**

- **Closest results.** [T-1415](../../theories/current/hawaii-coda-effect.md) asked it of B's pace (undecided). [#2256](https://github.com/DenisSergeevitch/whales2human/pull/2256) asked it of pauses (not seen) on the same encounters. [#2069](https://github.com/DenisSergeevitch/whales2human/pull/2069) found no change of loudness when a neighbour starts or stops *clicking*, on other recordings. [T-1616](../../theories/current/louder.md) measured the loudness of the codas themselves. We found no test of a listener's loudness after a coda.
- **Two explanations.** *Reaction:* B turns after the coda, so the change appears after it and not before it. *Shared situation:* whales turn, gather or end a hunt at such times anyway, so the 15 s before the coda show it too. *Neither:* loudness follows B's own past.
- **Expected:** no direction is favoured. Both tests are two-sided.

## Data

NOAA PIFSC, HICEAS 2017 towed array ([S08](../../SOURCES.md#s08-hawaiian-array)): 16 July (117 minutes), 31 July (235), 18 September (270) and 28 October (277). Four encounters, 899 minutes, the [list with MD5](../beat-clicks.md5) of #1171. Nobody's test set: #1171, #1437, #1415, #1672 and #2256 used them. The 42 other detections of #1415 are left out: they gave 2 usable bouts there, and their tables hold no loudness.

`levels.py` runs the detector of [#1090](../array_codas.py) unchanged, with the wiring in [beat_clicks.py](../beat_clicks.py), and keeps the loudness it already measures: energy over 0.5 ms in 2.5 to 15 kHz, in dB over the median noise of the half second. Clicks under 6 dB are not detected. Clicks with 0.3 or more of their energy above 12 kHz are dropped (other species). [Hashes of our tables](tables.sha256).

## Rules

1. **Codas (A).** `table()` of [array_codas.py](../array_codas.py): a run of four or more clicks from one direction (0.12 ms), gaps up to 0.45 s, kind `coda`, at most 8 stray clicks, delay at least 0.4 ms from the largest delay in the table. From #1090 and #1415. A coda counts if no other such coda from any direction started in the 10 s before it. t0 and t1 are its first and last click.
2. **Listener (B)**, from clicks in [t0 − 15 s, t0) alone. Clicks are taken in order. One joins a group if its delay is within 0.15 ms of the median of the group's last three and it comes at most 4 s after the group's last click. It joins the nearest such group. A click within 30 ms of the group's last is ignored. A group is a listener if it has at least 8 clicks, its median interval is 0.3 to 2 s, at least 60% of its intervals are within 25% of that median, its last click is at most 4 s before t0, and the median of its last three delays is at least 1 ms from the coda's (about 2°).
3. **Following B after t0.** One click at a time. The expected delay is the last one plus the slope (straight line through the clicks before t0) times the time since. A click counts if it is over 30 ms after the last and within 0.15 ms + 0.02 ms for each second since the last (at most 10 s) of the expected delay. The new delay is the middle of the expected and the found one.
4. **Loudness index.** Before: the sum over B's clicks of (dB over noise − 6), divided by the larger of 15 s / median interval and the number of clicks. After: the same for clicks in [t1 + 1 s, t1 + 16 s], with the same interval from before the coda. **A click that is due and not heard counts as zero.** So a whale that falls silent or turns away is kept, not left out.
5. **Its own past.** The index after is forecast from the index before by a straight line for each encounter, fitted on moved codas (rule 6). The rest is what we score: **(a)** its mean, louder or fainter; **(b)** its mean size minus the mean size in moved codas, a change either way. The listeners of one coda are averaged, then the codas.
6. **Chance.** 999 times, the codas of an encounter move together by 60 to 600 s, either way, and rules 2 to 5 run again. p is two-sided, with 1 added to both counts. The interval is the 97.5% quantile of the moved worlds' distance from their mean.
7. **Before the coda.** The same score with both windows earlier, so that the second ends at t0. A coda is left out if a window reaches past the ends of the recording. Holes between recorded minutes inside an encounter are not treated separately; the moved codas meet them as often.

## Reading, frozen

For each of (a) and (b):

| Result, first that applies | Reading |
| --- | --- |
| p ≤ .025, the same sign without any one encounter, **and** before the coda p ≤ .05 with the same sign and at least half the size | **already under way** |
| p ≤ .025 and the same sign without any one encounter | **changes after a coda**, an exploratory lead |
| otherwise | **not shown** |

The prediction fails if both read "not shown" or "already under way". Even a lead would be a timing link: it would not show that B heard A.

## Power

Same rule in full, on 160 moved worlds not used for chance ([output](power.txt)). A share of listeners gets fainter, or fainter or louder at random, by the same amount in every click of the second window.

| Change in the listeners | (a) mean shift, dB | (a) found | (b) found |
| --- | ---: | ---: | ---: |
| none | 0.00 | 2% | 1% |
| one in ten 10 dB fainter | −0.52 | 37% | 4% |
| **one in five 10 dB fainter** | −1.05 | **91%** | 22% |
| three in ten 10 dB fainter | −1.58 | 99% | 59% |
| three in ten 5 dB fainter | −0.86 | 78% | 0% |
| half 3 dB fainter | −0.88 | 77% | 0% |
| one in five 10 dB either way | +0.07 | 5% | 59% |
| three in ten 10 dB either way | +0.10 | 10% | **91%** |
| half 5 dB either way | +0.02 | 4% | 34% |

About 138 codas with a listener are expected, and about 390 listeners. **Test (a) is strong for a common turn away. Test (b) is weak below three listeners in ten.**

The rule was chosen on moved codas only. An earlier draft scored the plain difference between the two windows and was weaker. Before this question we dropped two others because moved codas showed too little power: tempo agreement between callers told apart by direction (6 to 31% for strong following), and whether an answered whale calls on (under 20% for the size seen in [T-1317](../../theories/failed/unanswered.md)).

## Known before freezing

Counts and moved worlds only. No program has printed anything about the real moments. #2256's result on pauses is known: no more pauses after a coda. It makes a large fall of the index from silence unlikely, but says nothing about clicks that go on.

## Limits known now

- Loudness is the only sign of a turn, and distance, depth and the noise of the ship change it too. Within 30 s these change little, and moved codas share them.
- Whales less than 2° apart are one direction. If only close companions react, this cannot see it.
- Who heard whom is unknown. Some codas are chance runs of clicks ([#1539](../hawaii-codas-card.md)), which dilutes any effect.
- Four encounters. The interval speaks of these recordings, not of all whales.

## Order of work

This plan, the programs and the power output are pushed first. Then one score. Then a second program written from this plan. Every result is published.

## Note of 24 December 2026, after the second review

Written after the score. Nothing above is changed and no number was chosen again. It names what the text above left to the programs or got wrong.

- **Rule 1, numbers of `table()`.** Clicks of a run are within 0.12 ms and at most 0.45 s apart. A run is a coda, and not a burst or steady clicking, by these: median gap from 0.06 s (FAST) to 0.33 s (SLOW). At most 12 clicks and 2.5 s (SHORT), or up to 25 clicks and 4 s (LONG) if at least 70% of the ratios of neighbouring gaps are between 0.75 and 1.33 (STEADY). No other click within 0.15 ms of its direction for at least 1.5 times its largest gap before and after it (ALONE). Stray clicks are those within 0.5 ms of its direction from 10 s before it until it ends, outside codas and bursts (STRAY). Level and high-band share are passed to `table()` as zero. Level plays no part in choosing codas. The high-band rule (0.3) was already applied to each click when the tables were made.
- **Rule 3.** The program starts from the median of the last three delays before t0, not from the last one.
- **Data and rule 4.** The detector's threshold is six times the noise, 7.78 dB, and not 6 dB. The index still subtracts 6.
- **Power.** The table used 299 moves for chance, the score 999. So "same rule in full" is not exact.

Counts under the other readings are on the [result page](../../theories/failed/coda-loudness.md#where-the-plan-and-the-program-differ).
