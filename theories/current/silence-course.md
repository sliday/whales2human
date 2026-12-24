# T-2420 · A whale was not shown to leave its companion's course when the companion fell silent, on three other dates

**Not repeated, and not ended.** In the minute after a companion had fallen silent the listener's course moved 3.7 degrees away from the companion's (−14.2 to +6.9, one-sided p = .24). On the four dates that suggested it, it was 12. Both can be true: the interval still holds 12, and with 24 silences the test finds 12 degrees in 70% of tries and 8 in 41%.
**The second sign was not seen either.** While a companion clicks, the listener came no nearer to its course (−3.3, foretold above zero, p = .83).
**The silence is mostly the end of a dive.** After 21 of the 24 silences the silent whale rose by 100 m or more within three minutes. So even a clear yes would not have been about sound.

*Corrected 24 December 2026 after an independent recount by [@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/2420).* The numbers held. The first version called the lead retired, spoke for all nine sounds and took the common course for a tie from minute to minute. See [After the review](#after-the-review).

@Danikanik · [#2420](https://github.com/DenisSergeevitch/whales2human/pull/2420). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · 24 December 2026 · [plan, committed two minutes before the results](../../experiments/silence-course/plan.md) (the PR opened after both) · [output](../../experiments/silence-course/output.txt) · [replay](../../experiments/README.md#silence-course)

## Why

Of the sounds we have asked about, this was the strongest cell: 27 sounds and turns at once in [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931), and with corrected depth records the map passed its limit (p = .014). It hung on one date, and a second program did not show it. A cell picked from 27 has to show up on other dates.

## The test

Three pairs that our map had left out, because no shared clicks fix their clocks: 106a/b on 16 April 2014, 114a/b on 24 April 2014, 100a/b on 10 April 2015. @AndreyBobrov has since checked their clocks against cameras: within 2 seconds for 106a/b, 5 for 100a/b, and 2 for 114a/b from one dive of each tag ([#2023](https://github.com/DenisSergeevitch/whales2human/pull/2023)). Body direction and depth from [S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs et al. 2024, CC BY 4.0), clicks from [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), link only. Records end where a tag came off ([#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953)). The compass of 106b and 114b has a wrong sign on one axis. [#1613](https://github.com/DenisSergeevitch/whales2human/pull/1613) by @abarsegov shows two repairs that are mirror images and says that the tag alone cannot tell left from right. [#2118](https://github.com/DenisSergeevitch/whales2human/pull/2118) by @sergey-nechaev, with a companion test by @ponikarovskii, picks one because the two companions then swim alike. We use that one.

| | Silences | Falls silent, degrees nearer | p | Clicks now | p |
| --- | ---: | ---: | ---: | ---: | ---: |
| Four old dates, the same program | 58 | −12.3 | .002 | +7.8 | .001 |
| **Three new dates (decides)** | **24** | **−3.7** | **.24** | −3.3 | .83 |
| 106a/b | 8 | −8.9 | .12 | −9.7 | .98 |
| 114a/b | 9 | −6.2 | .26 | +7.4 | .11 |
| 100a/b | 7 | +1.6 | .55 | −6.7 | .78 |
| Only while the listener itself clicks | 13 | −2.9 | .36 | −4.2 | .77 |
| The magnetometer blamed for 106b and 114b | 24 | +3.6 | .75 | −0.3 | .52 |
| Their headings as published, not repaired | 24 | +1.7 | .60 | +3.8 | .15 |
| 106a cut after its last listed click | 23 | −2.5 | .33 | −0.4 | .52 |

- **The pairs share a direction, for hours.** Below 100 m their courses agree with a cosine of +.65, +.47 and +.56. But with one clock moved by 30 to 60 minutes it is still +.40 to +.59, +.15 to +.56 and −.01 to +.75. So this shows a common direction over the day, not a tie from minute to minute. For 106 and 114 it is partly circular too: the repair was chosen by it.
- **A second program** that counts events and shares no code gives −3.4 degrees after 25 silences, +2.2 for moved silences, p = .20. It splits by listener: 106a +15, 114a +5, 100a +9, but 106b −28, 114b −10, 100b −11, with three to six silences each. We cannot explain that, and 100b was not repaired.
- **The old number comes out of this program**: −12.3 and +7.8 where the map gave −12.1 and +7.8, but not on the same moments: here four dates and 24,887 moments, there six dates and 30,218.

## What this means for the question of the project

- The strongest of 27 cells did not show up on three other dates. The other 26 have had no planned repeat.
- A picked cell shrank from 12 to 4 degrees on new dates. That is what a lead found by looking at many cells usually does. The difference between old and new is itself within chance (8.6 degrees, error about 6.5).

## Limits

- 24 silences. Not ruled out: a change of up to 14 degrees. Chance is made by sliding whole records. With three dates there is no interval between dates.
- **The click list of 106a ends 54 minutes before its record,** and for 43 of these the whale was below 200 m. This cannot make a false silence, since the cue asks for 100 clicks before it. But it counts as "not clicking now", and without it the second sign is −0.4 and not −3.3.
- These dates are new to this question only. All pairs are from Dominica.
- Clocks are good to 2 seconds, for 100a/b to 5, and for 114a/b by one photo per tag. With the clock of 100b moved by 5 seconds either way the score stays −3.7 degrees, p = .24. The compass of two tags is repaired and not measured.
- Both programs were written by the same agent. The second had the sense of turning reversed at first. A control line showed it.

## After the review

[after_review.py](../../experiments/silence-course/after_review.py), [output](../../experiments/silence-course/after-review.txt). All of it after the score, none of it changes "not repeated".

- **The rival.** The silent whale rises by 256 m in the middle case. The listener itself rises 100 m or more after one of the 24. So the listener does not end its dive with it, but the cue is the caller's ascent as much as its silence.
- **Two more tags had come off earlier than we knew:** 114a at 27,988 s and 100a at 20,510 s (T-1632, taken over by #1953 after our score). Cut there, the result is −3.5 degrees (−14.0 to +7.0), p = .25, on 11,166 moments and the same 24 silences. The second program prints the same.
- **Rules that the plan left to #1931** and should have named: steady clicking means at least 100 clicks in the 300 s before the last one. Clicks count as listed on both tags after four equal gaps in a row (within 2 ms, delay under 3 s). A moment needs 400 s of record before it and 181 s after it. The caller's movement enters as depth, speed, at the surface or not, just under way down or not, below 200 m or not, and its turn. The near-zero ridge is 1e-6. Records slide by 600 to 2,400 s. "Clicking now" means a listed click within the last 10 s. The first six seconds of depth are bridged. The clocks and ends that decide the counts are in the next table.
- **Clocks and ends of the records**, in seconds. A clock is what is added to the tag's own seconds to get those of the first tag of its pair. New dates: differences of `TagOnTime` in [S19A](../../SOURCES.md#s19a-retagged-deployment), checked by cameras. Old dates: from clicks that both tags heard, as in #1931. Ends: the tag came off ([#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953)), except 078c, whose clock is lost after 16,346.

| Tag | Clock | End | Bridged or moved |
| --- | ---: | ---: | --- |
| **106a** | 0 | 30,625 | |
| **106b** | +12,898 | 32,120 | |
| **114a** | 0 | whole record (27,988 in the check above) | depth 11,973.3 to 11,975.4 bridged |
| **114b** | +4,286 | 23,360 | |
| **100a** | 0 | whole record (20,510 in the check above) | |
| **100b** | +2,751 | 33,920 | |
| 061b | 0 | 26,800 | |
| 061c | +3,833.84 | 21,860 | |
| 078a | 0 | 35,570 | depth at 3,999.1 bridged |
| 078b | +1,224.22 | whole record | depth 3,524.0 to 3,527.6 bridged |
| 078c | +2,466.84 | 16,346 | |
| 090a | 0 | whole record | |
| 090b | +1,449.72 | 32,480 | |
| 091a | 0 | 31,520 | 11.23 s missing from the record at 6,432 |
| 091b | +2,011.47 | 29,540 | |

- **What this rests on:** [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931) (open, at 9eda3577a), [#2118](https://github.com/DenisSergeevitch/whales2human/pull/2118) (open, at 93d48e646), [#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953) (open, at 9d685c7a4), [#2023](https://github.com/DenisSergeevitch/whales2human/pull/2023) (merged).

## What would settle it

New pairs with body direction and clicks. For 8 degrees at 80% power some three times as many silences.
